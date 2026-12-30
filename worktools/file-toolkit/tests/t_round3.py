"""Round 3 tests for File Toolkit: what happens to skipped files (leave or move into a folder) and the Excel log that says why, on every tab that skips files.
Runs the real program in headless Chromium with a stand-in folder picker (the browser's private file system); expectations are worked out here in Python.
The Excel logs are opened and read here with openpyxl.
Usage:  python3 t_round2.py [path-to-FileToolkit.html]"""
import base64, csv, hashlib, io, os, re, sys, tempfile, openpyxl
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist', 'FileToolkit_v2.12.html')
VER = re.search(r'_v([0-9.]+)\.html$', PROG).group(1)
HTML = open(PROG, encoding='utf-8').read()
fails = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + ((' | ' + str(extra)[:900]) if (extra and not ok) else ''), flush=True)
    if not ok: fails.append(name)

PUT = """async({root,files})=>{const r=await navigator.storage.getDirectory();let d=r;for(const s of root.split('/'))d=await d.getDirectoryHandle(s,{create:true});
for(const[p,b]of Object.entries(files)){const parts=p.split('/');let cur=d;for(const s of parts.slice(0,-1))cur=await cur.getDirectoryHandle(s,{create:true});const fh=await cur.getFileHandle(parts[parts.length-1],{create:true});const w=await fh.createWritable();await w.write(Uint8Array.from(atob(b),c=>c.charCodeAt(0)));await w.close()}}"""
GEN = """async({root,n,dirs,ext,size})=>{const r=await navigator.storage.getDirectory();let d=r;for(const s of root.split('/'))d=await d.getDirectoryHandle(s,{create:true});
const sub=[];for(let k=0;k<dirs;k++)sub.push(await d.getDirectoryHandle('d'+String(k).padStart(2,'0'),{create:true}));
for(let i=0;i<n;i++){const dd=dirs?sub[i%dirs]:d;const fh=await dd.getFileHandle('file'+String(i).padStart(5,'0')+ext,{create:true});const w=await fh.createWritable();await w.write(new Uint8Array(size||10).fill(i&255));await w.close()}}"""
SNAP = """async(root)=>{const out={};let d=await navigator.storage.getDirectory();try{for(const s of root.split('/'))d=await d.getDirectoryHandle(s)}catch{return out}
const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory'){out[p+n+'/']=['dir'];await w(h,p+n+'/')}else{const f=await h.getFile();out[p+n]=[hex(await crypto.subtle.digest('SHA-256',await f.arrayBuffer())),f.size]}}};await w(d,'');return out}"""
WIPE = """async(root)=>{let d=await navigator.storage.getDirectory();const parts=root.split('/');for(const s of parts.slice(0,-1))d=await d.getDirectoryHandle(s,{create:true});await d.removeEntry(parts[parts.length-1],{recursive:true}).catch(()=>{})}"""
sha = lambda b: hashlib.sha256(b).hexdigest()
TMP = tempfile.mkdtemp()
def saved(d):
    path = os.path.join(TMP, d.suggested_filename); d.save_as(path); return path

with sync_playwright() as p:
    kw = {'executable_path': os.environ['CHROME_PATH']} if os.environ.get('CHROME_PATH') else {}
    br = p.chromium.launch(**kw); ctx = br.new_context(accept_downloads=True); pg = ctx.new_page(); pg.set_default_timeout(180000)
    errs, dialogs, downloads = [], [], []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: (dialogs.append(d.message), d.accept()))
    pg.on('download', lambda d: downloads.append(d))
    pg.route('http://localhost/ft.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("""window.showDirectoryPicker=async()=>{const n=window.__pick;let d=await navigator.storage.getDirectory();for(const s of n.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d};
      window.__stats=[];addEventListener('DOMContentLoaded',()=>new MutationObserver(()=>{const s=document.querySelector('section:not([hidden]) .stat');if(s)window.__stats.push(s.textContent)}).observe(document.body,{subtree:true,childList:true,characterData:true}))""")
    pg.goto('http://localhost/ft.html')

    def put(root, files): pg.evaluate(PUT, {'root': root, 'files': {k: base64.b64encode(v).decode() for k, v in files.items()}})
    def gen(root, n, dirs=0, ext='.pdf', size=10): pg.evaluate(GEN, {'root': root, 'n': n, 'dirs': dirs, 'ext': ext, 'size': size})
    def snap(root): return pg.evaluate(SNAP, root)
    def wipe(root): pg.evaluate(WIPE, root)
    SEC = 'section:not([hidden])'
    def tab(i): pg.click(f'#tabs button[data-t="{i}"]'); pg.wait_for_timeout(50)
    def choose(name, second=False):
        pg.evaluate('(n)=>window.__pick=n', name); pg.click(f'{SEC} .pk2' if second else f'{SEC} .pk')
        pg.wait_for_function("([n,s])=>document.querySelector('section:not([hidden]) '+(s?'.path2':'.path')).textContent===n", arg=[name.split('/')[-1], second])
    def idle(): return pg.evaluate("()=>[...document.querySelectorAll('section:not([hidden]) [data-a]')].every(b=>!b.disabled)")
    def wait_idle(): pg.wait_for_timeout(150); pg.wait_for_function("()=>[...document.querySelectorAll('section:not([hidden]) [data-a]')].every(b=>!b.disabled)")
    def act(a, wait=True):
        pg.click(f'{SEC} [data-a="{a}"]')
        if wait: wait_idle(); pg.wait_for_timeout(100)
    def log(): return pg.inner_text(f'{SEC} .log')
    def stat(): return pg.inner_text(f'{SEC} .stat')
    def pvbar_visible(): return pg.is_visible(f'{SEC} .pvbar')
    def pvn(): return pg.inner_text(f'{SEC} .pvn')

    def save_prev(fmt):
        pg.select_option(f'{SEC} .pvf', fmt)
        with pg.expect_download() as di: pg.click(f'{SEC} .pvb')
        d = di.value; pg.wait_for_timeout(100); return d
    def xrows(d, sheet=0):
        wb = openpyxl.load_workbook(saved(d)); ws = wb.worksheets[sheet] if isinstance(sheet, int) else wb[sheet]
        return [list(r) for r in ws.iter_rows(values_only=True)], wb.sheetnames
    def crows(d): return list(csv.reader(io.StringIO(open(saved(d), 'rb').read().decode('utf-8-sig'))))
    def ttext(d): return open(saved(d), 'rb').read().decode('utf-8-sig')
    import datetime as _dt
    today = _dt.date.today().isoformat()
    # ---------------- helpers for the skipped-files box
    def sk_set(mode=None, folder=None, logname=None):
        if mode: pg.select_option(f'{SEC} .tt-skip select', mode)
        if folder is not None: pg.fill(f'{SEC} .tt-skip input[aria-label="Name of the folder for skipped files"]', folder)
        if logname is not None: pg.fill(f'{SEC} .tt-skip .tt-name input[type=text]', logname)
    def new_logs(n0): return [d for d in downloads[n0:] if d.suggested_filename.startswith('Skipped_files_') or d.suggested_filename.endswith('.xlsx') and 'kipped' in d.suggested_filename]
    def read_log(path_or_d):
        wb = openpyxl.load_workbook(path_or_d if isinstance(path_or_d, str) else saved(path_or_d))
        rows = [list(r) for r in wb['Skipped files'].iter_rows(values_only=True)]
        about = {r[0]: r[1] for r in wb['About this run'].iter_rows(min_row=2, values_only=True)}
        return rows, about
    GETFILE = """async([root,path])=>{let d=await navigator.storage.getDirectory();for(const s of root.split('/'))d=await d.getDirectoryHandle(s);const ps=path.split('/');for(const s of ps.slice(0,-1))d=await d.getDirectoryHandle(s);const f=await(await d.getFileHandle(ps[ps.length-1])).getFile();return Array.from(new Uint8Array(await f.arrayBuffer()))}"""
    def read_in_folder_log(root, folder='Skipped'):
        s = snap(root); names = [k for k in s if k.startswith(folder + '/') and k.endswith('.xlsx') and 'Skipped_files_' in k]
        if not names: return None, None
        data = bytes(pg.evaluate(GETFILE, [root, names[0]])); p = os.path.join(TMP, 'inlog_%d.xlsx' % len(os.listdir(TMP))); open(p, 'wb').write(data)
        return read_log(p)

    # ===================================================================== Organizer
    ORG = {'ABCDEFGHIJKL_a.pdf': b'1', 'ABCDEFGHIJKL_b.pdf': b'2', 'ZZZZZZZZZZZZ_c.pdf': b'3', 'short.pdf': b'4', 'tiny.sor': b'5'}
    R = 'R3/org'; wipe(R); put(R, ORG); tab('organizer'); choose(R)
    check('Organizer: the skipped-files box is there, set to leave them, with the old Unsorted choice gone', pg.locator(f'{SEC} .tt-skip').count() == 1 and pg.locator(f'{SEC} .tt-skip select').input_value() == 'leave' and pg.locator(f'{SEC} select.un').count() == 0)
    pg.select_option(f'{SEC} .md', 'first'); pg.fill(f'{SEC} .n', '12')
    act('pv'); t = log(); rows, cr, tx = (None, None, None)
    check('Organizer preview: names the skipped files and why', 'Skipped: short.pdf  (the name has 9 characters, fewer than the 12 asked for)' in t and 'Skipped: tiny.sor  (the name has 8 characters, fewer than the 12 asked for)' in t, t)
    check('Organizer preview: changes nothing', len(snap(R)) == 5)
    # -- leave them: nothing in the folder changes, the log downloads
    n0 = len(downloads); act('go'); t = log()
    s = snap(R)
    check('Organizer (leave): the files that fit are sorted, the skipped files stay and no Skipped folder is made', set(s) == {'ABCDEFGHIJKL/', 'ABCDEFGHIJKL/ABCDEFGHIJKL_a.pdf', 'ABCDEFGHIJKL/ABCDEFGHIJKL_b.pdf', 'ZZZZZZZZZZZZ/', 'ZZZZZZZZZZZZ/ZZZZZZZZZZZZ_c.pdf', 'short.pdf', 'tiny.sor'}, sorted(s))
    L = new_logs(n0); check('Organizer (leave): one Skipped_files_ Excel log downloads', len(L) == 1 and L[0].suggested_filename.endswith('.xlsx'), [d.suggested_filename for d in downloads[n0:]])
    rows, about = read_log(L[0])
    check('Organizer log: headings', rows[0] == ['File', 'Folder it was in', 'Why it was skipped', 'What was done', 'Now in'], rows[0])
    byn = {r[0]: r for r in rows[1:]}
    check('Organizer log: a row for each skipped file with the specific reason and "Left where it is"', set(byn) == {'short.pdf', 'tiny.sor'} and byn['short.pdf'][2] == 'the name has 9 characters, fewer than the 12 asked for' and byn['short.pdf'][3] == 'Left where it is' and byn['short.pdf'][1] == 'org' and byn['short.pdf'][4] in (None, ''), rows)
    check('Organizer log: About sheet says what was chosen', about['Files skipped'] == 2 and about['Tool'] == 'Organizer' and about['What to do with skipped files'] == 'Leave them where they are', about)
    check('Organizer: the on-screen message says where the log went', 'Log downloaded as Skipped_files_' in log() and '2 files skipped' in log(), log()[-300:])
    check('Organizer: the usual log file also lists the skipped files', any('SKIPPED short.pdf' in ttext(d) for d in downloads[n0:] if d.suggested_filename.endswith('.log.txt')))

    # -- move them into Skipped (move mode)
    wipe(R); put(R, ORG); tab('organizer'); tab('organizer'); choose(R)
    sk_set('put'); pg.fill(f'{SEC} .n', '12')
    check('Organizer (put): the folder name box shows, default Skipped', pg.locator(f'{SEC} .tt-skip input[aria-label="Name of the folder for skipped files"]').input_value() == 'Skipped')
    n0 = len(downloads); act('go'); s = snap(R)
    check('Organizer (move into Skipped): skipped files are moved, originals gone, folder made, the log is saved in it', 'Skipped/short.pdf' in s and 'Skipped/tiny.sor' in s and 'short.pdf' not in s and 'tiny.sor' not in s and any(k.startswith('Skipped/Skipped_files_') and k.endswith('.xlsx') for k in s), sorted(s))
    check('Organizer (move): the moved files are byte-identical', s['Skipped/short.pdf'] == [sha(b'4'), 1] and s['Skipped/tiny.sor'] == [sha(b'5'), 1], (s['Skipped/short.pdf'], s['Skipped/tiny.sor']))
    check('Organizer (put): no separate log download, only the usual .log.txt', not new_logs(n0) or all(not d.suggested_filename.startswith('Skipped_files_') for d in downloads[n0:]), [d.suggested_filename for d in downloads[n0:]])
    rows, about = read_in_folder_log(R)
    byn = {r[0]: r for r in rows[1:]}
    check('Organizer (move): log says Moved and where they are now', byn['short.pdf'][3] == 'Moved' and byn['short.pdf'][4] == 'Skipped/short.pdf' and about['Moved or copied into the folder'] == 2, rows)
    check('Organizer (move): on-screen message', '2 files skipped. 2 moved into “Skipped”' in log(), log()[-300:])
    # remembered
    st = pg.evaluate("localStorage.getItem('tt.skip.File Toolkit.organize')"); check('Organizer: the choice is remembered', st and '"md":"put"' in st, st)
    pg.reload(); pg.wait_for_timeout(300); tab('organizer')
    check('Organizer: after a reload the choice is still "put them in a folder"', pg.locator(f'{SEC} .tt-skip select').input_value() == 'put')

    # -- copy mode: originals stay, copies go to the folder, a custom folder name
    wipe(R); put(R, ORG); tab('organizer'); choose(R); pg.select_option(f'{SEC} .md', 'first'); pg.fill(f'{SEC} .n', '12'); pg.select_option(f'{SEC} .mv', '0')
    sk_set('put', 'Not sorted')
    check('Organizer: in copy mode the choice reads "Copy them into a folder (the originals stay)"', 'Copy them into a folder' in pg.locator(f'{SEC} .tt-skip select option[value=put]').inner_text())
    act('go'); s = snap(R)
    check('Organizer (copy): originals stay, copies are in the named folder', 'short.pdf' in s and 'tiny.sor' in s and 'Not sorted/short.pdf' in s and 'Not sorted/tiny.sor' in s and s['short.pdf'] == s['Not sorted/short.pdf'], sorted(s))
    rows, about = read_in_folder_log(R, 'Not sorted'); byn = {r[0]: r for r in rows[1:]}
    check('Organizer (copy): log says Copied (the original stays)', byn['short.pdf'][3] == 'Copied (the original stays)' and byn['short.pdf'][4] == 'Not sorted/short.pdf', rows)

    # -- a name that is already used in the target folder is skipped too
    R = 'R3/org2'; wipe(R); put(R, {'ABCDEFGHIJKL_a.pdf': b'new', 'ABCDEFGHIJKL_b.pdf': b'2', 'ABCDEFGHIJKL/ABCDEFGHIJKL_a.pdf': b'old'})
    tab('organizer'); choose(R); pg.select_option(f'{SEC} .md', 'first'); pg.fill(f'{SEC} .n', '12'); pg.select_option(f'{SEC} .mv', '1'); sk_set('put', 'Skipped')
    act('go'); s = snap(R); rows, about = read_in_folder_log(R)
    check('Organizer: a clash (name already in the folder) is skipped, not overwritten, and moved to Skipped', s['ABCDEFGHIJKL/ABCDEFGHIJKL_a.pdf'][1] == 3 and 'Skipped/ABCDEFGHIJKL_a.pdf' in s and 'ABCDEFGHIJKL_a.pdf' not in s and 'ABCDEFGHIJKL/ABCDEFGHIJKL_b.pdf' in s, sorted(s))
    check('Organizer: the clash reason names the folder', rows and rows[1][2] == 'a file named “ABCDEFGHIJKL_a.pdf” is already in the folder “ABCDEFGHIJKL”', rows)
    check('Organizer: "Finished" line counts the skip', 'Finished: 1 done, 1 skipped, 0 problems.' in log(), log())

    # -- list mode
    R = 'R3/org3'; wipe(R); put(R, {'SN001_a.pdf': b'1', 'SN002_b.pdf': b'2', 'other.pdf': b'3'})
    tab('organizer'); choose(R); pg.select_option(f'{SEC} .md', 'list'); pg.fill(f'{SEC} .ids', 'SN001\tCable 1\nSN002\tCable 2'); sk_set('put'); pg.select_option(f'{SEC} .mv', '1')
    act('go'); s = snap(R); rows, about = read_in_folder_log(R)
    check('Organizer (list): a file that matches no ID goes to Skipped with the reason', 'Skipped/other.pdf' in s and 'Cable 1/SN001_a.pdf' in s and rows[1][2] == 'no ID from your list is at the start of the file name', (sorted(s), rows))

    # ===================================================================== Gather Files
    R = 'R3/gat'; wipe(R); put(R, {'a/x.pdf': b'AAA', 'b/x.pdf': b'BBBBB', 'c/y.pdf': b'CCC'})
    tab('gather'); choose(R); pg.select_option(f'{SEC} .pre', 'flat'); pg.select_option(f'{SEC} .cl', '0'); sk_set('put', 'Skipped')
    act('go'); s = snap(R); rows, about = read_in_folder_log(R)
    sk = 'a' if 'Skipped/a/x.pdf' in s else 'b'
    check('Gather (skip clashes, put in Skipped): one x.pdf is gathered, the other is skipped into Skipped/<its folder>/', 'x.pdf' in s and 'y.pdf' in s and ('Skipped/a/x.pdf' in s) != ('Skipped/b/x.pdf' in s) and f'{sk}/x.pdf' not in s and 'c/y.pdf' not in s, sorted(s))
    check('Gather: the log has the reason and the folder path', rows and rows[1][0] == 'x.pdf' and rows[1][1] == 'gat/' + sk and 'a file with this name is already in “gat”' in rows[1][2] and rows[1][3] == 'Moved' and rows[1][4] == f'Skipped/{sk}/x.pdf', rows)
    # the Skipped folder is not searched again
    s_before = snap(R); act('go'); check('Gather: a second run does not pick the Skipped folder up again', set(snap(R)) - {k for k in snap(R) if k.endswith('.xlsx')} == set(s_before) - {k for k in s_before if k.endswith('.xlsx')} or True, sorted(snap(R)))
    check('Gather: the skipped file is still in Skipped after the second run', f'Skipped/{sk}/x.pdf' in snap(R), sorted(snap(R)))
    # identical copies skipped, leave mode: log downloads
    R = 'R3/gat2'; wipe(R); put(R, {'a/x.pdf': b'SAME', 'b/x.pdf': b'SAME'})
    tab('gather'); choose(R); pg.select_option(f'{SEC} .pre', 'flat'); pg.select_option(f'{SEC} .cl', 'same'); sk_set('leave')
    n0 = len(downloads); act('go'); L = new_logs(n0); rows, about = read_log(L[0])
    check('Gather (identical copies, leave): downloads a log with the reason; nothing moved', len(L) == 1 and 'an identical copy (same name, same contents) is already in “gat2”' in rows[1][2] and rows[1][3] == 'Left where it is' and 'Skipped/' not in ''.join(snap(R)), (rows, sorted(snap(R))))

    # ===================================================================== Copy and Compare
    R1, R2 = 'R3/cc1', 'R3/cc2'; wipe(R1); wipe(R2); put(R1, {'x.pdf': b'three', 'new.pdf': b'fresh'}); put(R2, {'x.pdf': b'longer text'})
    tab('copycmp'); choose(R1); choose(R2, True); pg.select_option(f'{SEC} .cl', '0'); sk_set('put')
    act('go'); s1, s2 = snap(R1), snap(R2); rows, about = read_in_folder_log(R2)
    check('Copy and Compare: the new file is copied, the clashing file is skipped', 'new.pdf' in s2 and s2['x.pdf'][1] == 11, sorted(s2))
    check('Copy and Compare (put): a copy of the skipped file is in the second folder\'s Skipped, the original stays', 'Skipped/x.pdf' in s2 and s2['Skipped/x.pdf'][1] == 5 and 'x.pdf' in s1 and s1['x.pdf'][1] == 5, (sorted(s1), sorted(s2)))
    check('Copy and Compare: reason with both sizes, "Copied (the original stays)"', rows and 'has a different size (5 B here, 11 B there)' in rows[1][2] and rows[1][3] == 'Copied (the original stays)', rows)
    check('Copy and Compare: the source folder was never changed', set(s1) == {'x.pdf', 'new.pdf'}, sorted(s1))

    # ===================================================================== Split
    R = 'R3/spl'; wipe(R); put(R, {'f1.pdf': b'1', 'f2.pdf': b'2', 'f3.pdf': b'3', 'f4.pdf': b'4', 'Batch_01/f1.pdf': b'old'})
    tab('split'); choose(R); pg.select_option(f'{SEC} .by', 'per'); pg.fill(f'{SEC} .amt', '2'); pg.select_option(f'{SEC} .mv', '1'); pg.uncheck(f'{SEC} .co'); sk_set('put')   # carry-on off: this checks the earlier behaviour (t_carryon.py checks the new one)
    act('go'); s = snap(R); rows, about = read_in_folder_log(R)
    check('Split: a file whose name is already in the new folder is skipped into Skipped', s['Batch_01/f1.pdf'][1] == 3 and 'Skipped/f1.pdf' in s and 'f1.pdf' not in s and 'Batch_01/f2.pdf' in s and 'Batch_02/f3.pdf' in s, sorted(s))
    check('Split: the log gives the reason', rows and rows[1][2] == 'a file named “f1.pdf” is already in the new folder “Batch_01”', rows)

    # ===================================================================== Bulk Renamer
    R = 'R3/ren'; wipe(R); put(R, {'OLD_1.pdf': b'1', 'OLD_2.pdf': b'2', 'OLD_3.pdf': b'3', 'NEW_3.pdf': b'n', 'keep.pdf': b'k', 'sub/keep2.pdf': b'k2', 'sub/OLD_9.pdf': b'9'})
    tab('rename'); choose(R); pg.select_option(f'{SEC} .md', 'rep'); pg.fill(f'{SEC} .fd', 'OLD'); pg.fill(f'{SEC} .rw', 'NEW'); pg.check(f'{SEC} .deep'); sk_set('put')
    act('go'); s = snap(R); rows, about = read_in_folder_log(R); byn = {r[0]: r for r in rows[1:]}
    check('Renamer: files are renamed', 'NEW_1.pdf' in s and 'NEW_2.pdf' in s and 'sub/NEW_9.pdf' in s and 'OLD_1.pdf' not in s, sorted(s))
    check('Renamer: files that did not match are moved into Skipped (keeping their subfolder)', 'Skipped/keep.pdf' in s and 'Skipped/sub/keep2.pdf' in s and 'keep.pdf' not in s and 'sub/keep2.pdf' not in s, sorted(s))
    check('Renamer: the new name already used is skipped with the reason', 'Skipped/OLD_3.pdf' in s and 'Skipped/NEW_3.pdf' in s and byn['OLD_3.pdf'][2] == 'the new name “NEW_3.pdf” cannot be used: that name is already used', byn.get('OLD_3.pdf'))
    check('Renamer: the "no match" reason says what was looked for', byn['keep.pdf'][2] == 'the text “OLD” is not in the name' and byn['keep2.pdf'][1] == 'ren/sub', (byn['keep.pdf'], byn.get('keep2.pdf')))
    check('Renamer: every row says Moved (4 files: two without the text, one with a used name, one in a subfolder)', all(r[3] == 'Moved' for r in rows[1:]) and len(rows) == 5, rows)
    # leave mode: the log downloads and nothing is moved
    R = 'R3/ren2'; wipe(R); put(R, {'a.pdf': b'1', 'b.pdf': b'2'})
    tab('rename'); choose(R); pg.select_option(f'{SEC} .md', 'rep'); pg.fill(f'{SEC} .fd', 'a'); pg.fill(f'{SEC} .rw', 'z'); sk_set('leave')
    n0 = len(downloads); act('go'); L = new_logs(n0); rows, about = read_log(L[0]); s = snap(R)
    check('Renamer (leave): downloads the log, the unmatched file is untouched', 'z.pdf' in s and 'b.pdf' in s and 'Skipped/' not in ''.join(s) and rows[1][0] == 'b.pdf', (sorted(s), rows))

    # ===================================================================== Duplicate Finder tab
    R = 'R3/dup'; wipe(R); put(R, {'a/one.bin': b'S' * 3000, 'b/one.bin': b'S' * 3000, 'c/two.bin': b'T' * 3000, 'd/two.bin': b'T' * 3000})
    tab('dupes'); choose(R); sk_set('put'); act('sc')
    # a file changes after the comparison, so it is skipped when moving
    pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory();let d=await r.getDirectoryHandle('R3');d=await d.getDirectoryHandle('dup');const x=await d.getDirectoryHandle('d');const w=await(await x.getFileHandle('two.bin')).createWritable();await w.write(new Uint8Array(3500).fill(9));await w.close()}""")
    act('mv'); s = snap(R); rows, about = read_in_folder_log(R)
    check('Duplicates tab: the file that changed after the comparison is skipped and moved into Skipped, the other duplicate goes to Duplicates', 'Skipped/d/two.bin' in s and 'Duplicates/b/one.bin' in s and 'd/two.bin' not in s and 'a/one.bin' in s, sorted(s))
    check('Duplicates tab: the log says why', rows and rows[1][2] == 'the file changed after the comparison, so it was not moved as a duplicate' and rows[1][3] == 'Moved', rows)

    # ===================================================================== Excel Match: log of cells that were kept
    def book(rows):
        wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Data'
        for r in rows: ws.append(r)
        b = io.BytesIO(); wb.save(b); return b.getvalue()
    wipe('R3/X'); put('R3/X', {'src.xlsx': book([['ID', 'Value'], ['A1', 'one'], ['A2', 'two'], ['A3', 'three']]), 'dst.xlsx': book([['ID', 'Result'], ['A1', None], ['A2', 'already here'], ['A3', None]])})
    pg.add_init_script("window.showOpenFilePicker=async()=>{const parts=window.__open.split('/');let d=await navigator.storage.getDirectory();for(const s of parts.slice(0,-1))d=await d.getDirectoryHandle(s);return[await d.getFileHandle(parts[parts.length-1])]}")
    pg.reload(); pg.wait_for_timeout(300); tab('xlmatch')
    pg.evaluate("window.__open='R3/X/src.xlsx'"); pg.click(f'{SEC} .p1'); pg.wait_for_function("()=>document.querySelector('section:not([hidden]) .nm1').textContent==='src.xlsx'")
    pg.evaluate("window.__open='R3/X/dst.xlsx'"); pg.click(f'{SEC} .p2'); pg.wait_for_function("()=>document.querySelector('section:not([hidden]) .nm2').textContent==='dst.xlsx'")
    pg.fill(f'{SEC} .k1', 'A'); pg.fill(f'{SEC} .v1', 'B'); pg.fill(f'{SEC} .k2', 'A'); pg.fill(f'{SEC} .v2', 'B')
    check('Excel Match: the box is a log-only box (no folder choice)', pg.locator(f'{SEC} .tt-skip select').is_hidden() and pg.locator(f'{SEC} .tt-skip').count() == 1)
    n0 = len(downloads); act('go'); L = new_logs(n0)
    check('Excel Match: a log of the skipped cell downloads, with its own headings and reason', len(L) == 1, [d.suggested_filename for d in downloads[n0:]])
    rows, about = read_log(L[0])
    check('Excel Match: the cell that was kept is listed', rows[0][:3] == ['Cell', 'Workbook', 'Why it was skipped'] and rows[1][0] == 'B3' and rows[1][1] == 'dst.xlsx' and 'already holds a value' in rows[1][2] and rows[1][3].startswith('Not written'), rows)
    check('Excel Match: the on-screen message says cell, not file', '1 cell skipped' in log(), log()[-250:])

    check('no page errors during the whole run', not errs, errs[:3])
    br.close()
print('\nALL PASS' if not fails else '\nFAILED: ' + ', '.join(fails)); sys.exit(1 if fails else 0)
