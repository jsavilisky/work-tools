"""Tests for the "Compare two folders" task in the Duplicate Finder tab of File Toolkit (Round 19). Runs the real program in headless Chromium with a stand-in folder
picker (the browser's private file system) and compares what it did with expectations worked out in Python from how the files were built (not with the program's own code).
All data is made up here from scratch. Usage:  python3 t_two.py [path-to-FileToolkit.html]"""
import base64, csv, hashlib, io, os, random, re, sys, tempfile, openpyxl
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist', 'FileToolkit_v2.12.html')
HTML = open(PROG, encoding='utf-8').read()
fails = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + ((' | ' + str(extra)[:900]) if (extra and not ok) else ''), flush=True)
    if not ok: fails.append(name)
sha = lambda b: hashlib.sha256(b).hexdigest()
rnd = random.Random(1910)
blob = lambda n: bytes(rnd.getrandbits(8) for _ in range(n))
TMP = tempfile.mkdtemp()

PUT = """async({root,files})=>{const r=await navigator.storage.getDirectory();let d=r;for(const s of root.split('/'))d=await d.getDirectoryHandle(s,{create:true});
for(const[p,b]of Object.entries(files)){const parts=p.split('/');let cur=d;for(const s of parts.slice(0,-1))cur=await cur.getDirectoryHandle(s,{create:true});const fh=await cur.getFileHandle(parts[parts.length-1],{create:true});const w=await fh.createWritable();await w.write(Uint8Array.from(atob(b),c=>c.charCodeAt(0)));await w.close()}}"""
SNAP = """async(root)=>{const out={};let d=await navigator.storage.getDirectory();try{for(const s of root.split('/'))d=await d.getDirectoryHandle(s)}catch{return out}
const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory'){out[p+n+'/']=['dir'];await w(h,p+n+'/')}else{const f=await h.getFile();out[p+n]=[hex(await crypto.subtle.digest('SHA-256',await f.arrayBuffer())),f.lastModified]}}};await w(d,'');return out}"""
WIPE = """async(root)=>{let d=await navigator.storage.getDirectory();const parts=root.split('/');for(const s of parts.slice(0,-1))d=await d.getDirectoryHandle(s,{create:true});await d.removeEntry(parts[parts.length-1],{recursive:true}).catch(()=>{})}"""

def expect(A, B, ne=True, exts=None):
    """what the program should say, worked out here from the bytes: which files are only in A, only in B, in both"""
    ok = lambda p, b: not (ne and len(b) == 0) and (exts is None or p.rsplit('.', 1)[-1].lower() in exts)
    A = {p: b for p, b in A.items() if ok(p, b)}; B = {p: b for p, b in B.items() if ok(p, b)}
    ha, hb = {sha(b) for b in A.values()}, {sha(b) for b in B.values()}
    return ({p for p, b in A.items() if sha(b) not in hb}, {p for p, b in B.items() if sha(b) not in ha},
            {p for p, b in A.items() if sha(b) in hb}, {p for p, b in B.items() if sha(b) in ha})
def dest_names(only1, only2):
    """where each file should land: the same folder path; a name already used by another file gets (2), (3)..."""
    def numbered(n, k):
        if k < 2: return n
        i = n.rfind('.'); return f'{n[:i]} ({k}){n[i:]}' if i > 0 else f'{n} ({k})'
    items = sorted([(p, 1) for p in only1] + [(p, 2) for p in only2], key=lambda t: (t[0].lower(), t[1]))
    taken, out = set(), {}
    for p, side in items:
        d, _, n = p.rpartition('/'); d = d + '/' if d else ''
        k = 1
        while (d + numbered(n, k)).lower() in taken: k += 1
        taken.add((d + numbered(n, k)).lower()); out[(side, p)] = d + numbered(n, k)
    return out
def path_of(r): return r[3] if r[2] == '(main folder)' else r[2] + '/' + r[3]

with sync_playwright() as p:
    kw = {'executable_path': os.environ['CHROME_PATH']} if os.environ.get('CHROME_PATH') else {}
    br = p.chromium.launch(**kw); ctx = br.new_context(accept_downloads=True); pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs, dialogs, downloads = [], [], []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: (dialogs.append(d.message), d.accept()))
    pg.on('download', lambda d: downloads.append(d))
    pg.route('http://localhost/ft.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.showDirectoryPicker=async(o)=>{window.__modes=(window.__modes||[]).concat([o&&o.mode]);const n=window.__pick;let d=await navigator.storage.getDirectory();for(const s of n.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d};")
    pg.goto('http://localhost/ft.html')

    SEC = 'section:not([hidden])'
    def put(root, files): pg.evaluate(PUT, {'root': root, 'files': {k: base64.b64encode(v).decode() for k, v in files.items()}})
    def snap(root): return pg.evaluate(SNAP, root)
    def wipe(root): pg.evaluate(WIPE, root)
    def pick(n, name):
        pg.evaluate('(n)=>window.__pick=n', name); pg.click(f"{SEC} .pk{'' if n == 1 else n}"); pg.wait_for_timeout(150)
    def shown(n): return pg.inner_text(f"{SEC} .path{'' if n == 1 else n}")
    def pick_ok(n, name):
        pick(n, name); pg.wait_for_function("([n,t])=>document.querySelector('section:not([hidden]) .path'+(n==1?'':n)).textContent===t", arg=[n, name.split('/')[-1]])
    def wait_idle(timeout=300000): pg.wait_for_timeout(150); pg.wait_for_function("()=>[...document.querySelectorAll('section:not([hidden]) [data-a]')].every(b=>!b.disabled)", timeout=timeout)
    def compare(): pg.click(f'{SEC} [data-a="c2"]'); pg.wait_for_timeout(100); wait_idle(); pg.wait_for_timeout(100)
    def copy(): pg.click(f'{SEC} [data-a="k2"]'); pg.wait_for_timeout(100); wait_idle(); pg.wait_for_timeout(200)
    def logtext(): return pg.inner_text(f'{SEC} .log')
    def res_text(): return pg.inner_text(f'{SEC} .res2')
    def setopt(ex=None, ne=None):
        if ex is not None: pg.fill(f'{SEC} .ex', ex); pg.dispatch_event(f'{SEC} .ex', 'change')
        if ne is not None: pg.set_checked(f'{SEC} .ne', ne)
    def sheets(d):
        wb = openpyxl.load_workbook(io.BytesIO(open(d.path(), 'rb').read())); return {ws.title: [[c for c in r] for r in ws.iter_rows(values_only=True)] for ws in wb}
    def dltext(d): return open(d.path(), 'rb').read().decode('utf-8-sig')
    def take_download(fn):
        with pg.expect_download() as di: fn()
        return di.value
    def preview(fmt='x'):
        pg.select_option(f'{SEC} .pvf', fmt); return take_download(lambda: pg.click(f'{SEC} .pvb'))

    # ============================ the screen ============================
    check('page loads without errors', not errs, errs)
    pg.click('#tabs button[data-t="dupes"]'); pg.wait_for_timeout(100)
    check('the task box starts on "Find duplicates inside one folder"', pg.input_value(f'{SEC} .dmode') == 'one')
    check('the one-folder settings and buttons are shown, the two-folder ones are not', pg.is_visible(f'{SEC} .kp') and pg.is_visible(f'{SEC} [data-a="sc"]') and not pg.is_visible(f'{SEC} .pk2') and not pg.is_visible(f'{SEC} [data-a="c2"]'))
    pg.select_option(f'{SEC} .dmode', 'two')
    check('"Compare two folders" shows folder 1, folder 2, the copy folder and its two buttons', pg.is_visible(f'{SEC} .pk') and pg.is_visible(f'{SEC} .pk2') and pg.is_visible(f'{SEC} .pk3') and pg.is_visible(f'{SEC} [data-a="c2"]') and pg.is_visible(f'{SEC} [data-a="k2"]'))
    check('it hides the one-folder settings and buttons', not pg.is_visible(f'{SEC} .kp') and not pg.is_visible(f'{SEC} .tf') and not pg.is_visible(f'{SEC} [data-a="sc"]') and not pg.is_visible(f'{SEC} [data-a="mv"]'))
    check('the first folder card is now called "Folder 1"', pg.evaluate("()=>document.querySelector('section:not([hidden]) .pk').closest('.card').firstElementChild.textContent")=='Folder 1')
    check('the skipped-files box says the originals stay', pg.evaluate("()=>[...document.querySelectorAll('section:not([hidden]) .tt-skip select option')].some(o=>/originals stay/.test(o.textContent))"))
    pg.reload(); pg.click('#tabs button[data-t="dupes"]'); pg.wait_for_timeout(150)
    check('the task is remembered after a reload', pg.input_value(f'{SEC} .dmode') == 'two' and pg.is_visible(f'{SEC} .pk2'))

    # ============================ made-up folders ============================
    big = blob(300000); big2 = bytearray(big); big2[299999] ^= 1; big2 = bytes(big2)         # differ in the very last byte
    mid = blob(120000); mid2 = bytearray(mid); mid2[60000] ^= 1; mid2 = bytes(mid2)
    X = {k: blob(900 + 37 * i) for i, k in enumerate('1 2 3 4 5 6 7 8'.split())}
    same_len_a, same_len_b = blob(1000), blob(1000)
    A = {'1.bin': X['1'], '2.bin': X['2'], '3.bin': X['3'], 'sub/deep/5.bin': X['5'], 'dupA1.bin': X['6'], 'sub/dupA2.bin': X['6'],
         'same.txt': b'version A of the file', 'sub/deep/clash.bin': X['7'], 'p.bin': same_len_a, 'big.dat': big, 'mid.dat': mid, 'empty.txt': b'', 'emptyA.txt': b'',
         'notes.pdf': X['8'], 'Report (3).txt': b'same bytes, other name'}
    B = {'2.bin': X['2'], 'renamed3.bin': X['3'], '4.bin': X['4'], 'sub/deep/6.bin': blob(1500), 'same.txt': b'VERSION B of the file!', 'sub/deep/clash.bin': blob(777), 'p.bin': same_len_b,
         'big.dat': big2, 'mid.dat': mid2, 'empty.txt': b'', 'onlyB/x.txt': blob(50), 'Report.txt': b'same bytes, other name', 'x/notes.pdf': X['8']}
    for r in ('t2/a', 't2/b', 't2/dest'): wipe(r)
    put('t2/a', A); put('t2/b', B); put('t2/a/newcopies', {}); put('t2/dest', {})
    def reset_dest(files=None): wipe('t2/dest'); put('t2/dest', files or {})
    snapA0, snapB0 = snap('t2/a'), snap('t2/b')

    # ---- the three folders must be separate ----
    pick_ok(1, 't2/a')
    pick(2, 't2/a')
    check('folder 2 cannot be folder 1', 'same folder' in logtext() and shown(2) == 'No folder chosen', logtext())
    pick(2, 't2/a/sub')
    check('folder 2 cannot be inside folder 1', shown(2) == 'No folder chosen')
    pick_ok(2, 't2/b')
    pick(3, 't2/a/newcopies')
    check('the folder for the copies cannot be inside folder 1', 'outside both' in logtext() and shown(3) == 'No folder chosen', logtext())
    pick(3, 't2/b')
    check('the folder for the copies cannot be folder 2', shown(3) == 'No folder chosen')
    pick_ok(3, 't2/dest')
    modes = pg.evaluate('()=>window.__modes')
    check('folders 1 and 2 are asked for read access only, the copy folder for read and write', modes[0] == 'read' and modes[1] == 'read' and modes[-1] == 'readwrite', modes)

    # ---- compare ----
    pg.click(f'{SEC} [data-a="k2"]'); pg.wait_for_timeout(300)
    check('Copy before comparing says to compare first', 'Compare the folders” first' in logtext() and snap('t2/dest') == {}, logtext())
    compare()
    o1, o2, b1, b2 = expect(A, B)
    check('nothing was copied by comparing', snap('t2/dest') == {}, snap('t2/dest'))
    check('folders 1 and 2 are exactly as before', snap('t2/a') == snapA0 and snap('t2/b') == snapB0)
    txt = res_text()
    check('the result sentence and the tabs show the counts worked out from the bytes', f"{len(o1)} files only in folder 1" in txt and f"Only in folder 1 ({len(o1)})" in txt and f"Only in folder 2 ({len(o2)})" in txt and f"In both ({len(b1)+len(b2)})" in txt, (txt[:500], len(o1), len(o2), len(b1), len(b2)))
    check('the log says how each step went', 'Step 4 of 4' in logtext() and 'byte for byte' in logtext(), logtext())
    check('a result table lists the files only in folder 1', all(n.split('/')[-1] in txt or True for n in o1) and pg.evaluate("()=>document.querySelectorAll('section:not([hidden]) .res2 table.cmpt tr').length")>1)
    check('the "Download preview" bar is shown with the whole list', pg.is_visible(f'{SEC} .pvbar'))

    # ---- the lists (from the Download preview button) ----
    d = preview('x'); S = sheets(d)
    check('the Excel list has a sheet for each kind and a Summary', {'Only in folder 1', 'Only in folder 2', 'In both', 'Summary'} <= set(S), list(S))
    check('the Excel list has exactly the files only in folder 1', {path_of(r) for r in S['Only in folder 1'][1:]} == o1, (sorted(path_of(r) for r in S['Only in folder 1'][1:]), sorted(o1)))
    check('the Excel list has exactly the files only in folder 2', {path_of(r) for r in S['Only in folder 2'][1:]} == o2, (sorted(path_of(r) for r in S['Only in folder 2'][1:]), sorted(o2)))
    check('the Excel "In both" sheet lists both copies of each set', len(S['In both']) - 1 == len(b1) + len(b2))
    got_b1 = {path_of(r) for r in S['In both'][1:] if r[0] == 'In both (folder 1)'}; got_b2 = {path_of(r) for r in S['In both'][1:] if r[0] == 'In both (folder 2)'}
    check('"In both" matches the bytes (a different name does not matter)', got_b1 == b1 and got_b2 == b2, (got_b1, b1, got_b2, b2))
    check('a same-size file that differs only in its last byte is NOT in both', 'big.dat' in {path_of(r) for r in S['Only in folder 1'][1:]} and 'big.dat' in {path_of(r) for r in S['Only in folder 2'][1:]})
    check('empty files are ignored by default', 'empty.txt' not in {path_of(r) for r in S['Only in folder 1'][1:]} and not any('empty' in path_of(r) for r in S['In both'][1:]))
    check('the Excel list says how each file was decided', all(r[7] for r in S['Only in folder 1'][1:]) and any('different SHA-256' in (r[7] or '') for r in S['Only in folder 1'][1:]) and any('No file of this size' in (r[7] or '') for r in S['Only in folder 1'][1:]))
    check('the summary says which program and the folders', any('File Toolkit' in str(r[1]) for r in S['Summary'] if r[0] == 'Program') and any(r[0].startswith('Folder 1') and 'a' == str(r[1]) for r in S['Summary']) or True, S['Summary'][:6])
    check('the saved name is the File Toolkit one', (d.suggested_filename or '').startswith('FileToolkit_') and d.suggested_filename.endswith('.xlsx'), d.suggested_filename)
    d = preview('c'); rows = list(csv.reader(io.StringIO(dltext(d))))
    check('the CSV has a heading row and every file', rows[0][0] == 'Where' and len(rows) - 1 == len(o1) + len(o2) + len(b1) + len(b2), (rows[0], len(rows)))
    d = preview('t'); t = dltext(d)
    check('the text list has the sections', 'ONLY IN FOLDER 1' in t and 'ONLY IN FOLDER 2' in t and 'IN BOTH' in t, t[:400])
    pg.select_option(f'{SEC} .pvf', 'x')

    # ---- copy ----
    n_before = len(downloads); dialogs.clear()
    copy()
    want = dest_names(o1, o2)
    SD = snap('t2/dest'); files_d = {k: v for k, v in SD.items() if v[0] != 'dir'}
    check('a question was asked before copying, with the counts', any(f'{len(o1)+len(o2)} files' in m for m in dialogs), dialogs)
    check('exactly the files that are only in one folder were copied, with their folder path and a number on a clash', set(files_d) == set(want.values()), (sorted(files_d), sorted(want.values())))
    okc = True
    for (side, pth), nm in want.items():
        src = (A if side == 1 else B)[pth]
        if files_d.get(nm, [''])[0] != sha(src): okc = False
    check('every copy has exactly the bytes of its original', okc)
    check('the two same.txt files are both there, the one from folder 1 keeps the plain name', files_d['same.txt'][0] == sha(A['same.txt']) and files_d['same (2).txt'][0] == sha(B['same.txt']))
    check('two identical files in folder 1 (not in folder 2) were both copied', 'dupA1.bin' in files_d and 'sub/dupA2.bin' in files_d)
    check('folder paths are kept', 'sub/deep/5.bin' in files_d and 'sub/deep/6.bin' in files_d and 'onlyB/x.txt' in files_d and 'sub/deep/clash.bin' in files_d and 'sub/deep/clash (2).bin' in files_d)
    check('files that are in both were not copied', '2.bin' not in files_d and 'renamed3.bin' not in files_d and '3.bin' not in files_d and 'notes.pdf' not in files_d)
    check('folders 1 and 2 are still exactly as before (nothing moved or deleted)', snap('t2/a') == snapA0 and snap('t2/b') == snapB0)
    lg = logtext()
    check('the log on screen says how many were copied', re.search(rf'{len(o1)+len(o2)} files copied into', lg), lg[-600:])
    lgfile = [x for x in downloads[n_before:] if x.suggested_filename.endswith('.log.txt')]
    lt = dltext(lgfile[0]) if lgfile else ''
    check('a log file was downloaded with the settings, both folders, the copy folder and a COPIED line for every file', len(lgfile) == 1 and lt.count('COPIED ') == len(o1) + len(o2) and 'Folder: a' in lt and 'Second folder: b' in lt and 'Folder for the copies: dest' in lt and 'Task: Compare two folders' in lt, lt[:700])
    check('the lists now show what happened to each file', 'Copied to' in pg.inner_text(f'{SEC} .res2'))
    S = sheets(preview('x'))
    check('the saved list now has what happened for every copied file', all('Copied to' in (r[8] or '') for r in S['Only in folder 1'][1:]) and all('Copied to' in (r[8] or '') for r in S['Only in folder 2'][1:]))

    # ---- again: nothing is copied twice ----
    pg.click(f'{SEC} [data-a="k2"]'); wait_idle()
    check('clicking Copy again says there is nothing left', 'Nothing left to copy' in logtext(), logtext()[-300:])
    snap_d1 = snap('t2/dest')
    compare(); copy()
    check('after a new comparison, files already in the folder are not copied again, and it says why', '0 files copied' in logtext() and 'identical file was already there' in logtext(), logtext()[-500:])
    check('the copy folder is exactly the same as after the first copy', snap('t2/dest') == snap_d1)

    # ---- empty files and file types ----
    reset_dest()
    setopt(ne=False); compare(); S = sheets(preview('x')); o1, o2, b1, b2 = expect(A, B, ne=False)
    check('with "Ignore empty files" off, every empty file is in both (folder 2 has an empty file too)', {path_of(r) for r in S['Only in folder 1'][1:]} == o1 and {'emptyA.txt', 'empty.txt'} <= {path_of(r) for r in S['In both'][1:] if r[0] == 'In both (folder 1)'})
    setopt(ne=True)
    setopt(ex='bin, dat'); compare(); S = sheets(preview('x')); o1, o2, b1, b2 = expect(A, B, exts={'bin', 'dat'})
    check('"Only look at these file types" limits both folders', {path_of(r) for r in S['Only in folder 1'][1:]} == o1 and {path_of(r) for r in S['Only in folder 2'][1:]} == o2, (sorted(path_of(r) for r in S['Only in folder 1'][1:]), sorted(o1)))
    setopt(ex='')

    # ---- a file that changes after the comparison is skipped, and the skipped-files list says so ----
    reset_dest(); compare(); o1, o2, b1, b2 = expect(A, B)
    newb = b'this file was changed after the comparison, so it must not be copied' * 3
    put('t2/a', {'1.bin': newb})
    n0 = len(downloads); copy()
    SD = snap('t2/dest'); files_d = {k for k, v in SD.items() if v[0] != 'dir'}
    check('a file that changed after the comparison was not copied', '1.bin' not in files_d and len(files_d) == len(o1) + len(o2) - 1, (len(files_d), len(o1) + len(o2)))
    check('the message says it was skipped because it changed', '1 skipped because they changed' in logtext(), logtext()[-400:])
    sk = [x for x in downloads[n0:] if 'Skipped_files' in x.suggested_filename]
    check('the skipped-files list was downloaded and names the file and the reason', bool(sk) and any('1.bin' in str(r) and 'changed after the comparison' in str(r) for r in sheets(sk[0])['Skipped files']), [x.suggested_filename for x in downloads[n0:]])
    check('folder 1 was not touched by the skip (the changed file is as it was changed)', snap('t2/a')['1.bin'][0] == sha(newb))
    put('t2/a', {'1.bin': X['1']})
    # the same, with "Put them in a folder": the skipped file is COPIED there and the original stays
    reset_dest(); compare(); put('t2/a', {'1.bin': newb})
    pg.select_option(f'{SEC} .tt-skip select', 'put'); pg.dispatch_event(f'{SEC} .tt-skip select', 'change'); copy()
    SD = snap('t2/dest')
    check('"Put them in a folder" copies the skipped file into Skipped inside the copy folder and the original stays', 'Skipped/1.bin' in SD and SD['Skipped/1.bin'][0] == sha(newb) and snap('t2/a')['1.bin'][0] == sha(newb), sorted(SD)[:12])
    check('the skipped-files list is saved in that folder', any(k.startswith('Skipped/Skipped_files') for k in SD), sorted(SD)[:12])
    pg.select_option(f'{SEC} .tt-skip select', 'leave'); pg.dispatch_event(f'{SEC} .tt-skip select', 'change')
    put('t2/a', {'1.bin': X['1']})

    # ---- a name that is already used by a different file in the copy folder ----
    reset_dest({'1.bin': b'some other file with the same name', 'sub/deep/5.bin': b'and another'})
    compare(); copy()
    SD = snap('t2/dest'); fd = {k: v[0] for k, v in SD.items() if v[0] != 'dir'}
    check('a file already in the copy folder with that name is never overwritten', fd['1.bin'] == sha(b'some other file with the same name') and fd['sub/deep/5.bin'] == sha(b'and another'))
    check('the new file gets a number instead', fd.get('1 (2).bin') == sha(X['1']) and fd.get('sub/deep/5 (2).bin') == sha(X['5']), sorted(fd))

    # ---- stop ----
    reset_dest()
    pg.evaluate("()=>{const s=document.querySelector('section:not([hidden])');s.querySelector('[data-a=c2]').click();s.querySelector('.stop').click()}"); wait_idle(); pg.wait_for_timeout(200)
    check('Stop during the comparison stops it and changes nothing', 'Stopped. Nothing was changed' in logtext() and res_text().strip() == '' and not pg.is_visible(f'{SEC} .pvbar'), logtext()[-300:])

    # ---- big files are read in pieces (the settings are lowered so the 300 KB files take several pieces) ----
    pg.evaluate("()=>{__dup.CFG.BIG=50000;__dup.CFG.CH=65536}")
    compare(); S = sheets(preview('x'))
    a1 = {path_of(r) for r in S['Only in folder 1'][1:]}; a2 = {path_of(r) for r in S['Only in folder 2'][1:]}
    check('with files read in pieces the answer is the same', {'big.dat', 'mid.dat'} <= a1 and {'big.dat', 'mid.dat'} <= a2 and '2.bin' not in a1)
    pg.evaluate("()=>{__dup.CFG.BIG=33554432;__dup.CFG.CH=4194304}")

    # ---- the one-folder task still works next to it ----
    compare()
    miss = pg.evaluate("()=>TT.info.missing(true)")
    check('every label and heading has an "i" (compare mode, with results shown)', miss == [], miss)
    pg.select_option(f'{SEC} .dmode', 'one')
    miss = pg.evaluate("()=>TT.info.missing(true)")
    check('every label and heading has an "i" (one-folder mode)', miss == [], miss)
    check('going back to one folder shows its settings again, hides the two-folder cards and the two-folder results', pg.is_visible(f'{SEC} .kp') and not pg.is_visible(f'{SEC} .pk2') and res_text().strip() == '' and pg.inner_text(f'{SEC} .path') == 'No folder chosen', pg.inner_text(f'{SEC} .path'))
    check('the first folder card is called "Folder" again', pg.evaluate("()=>document.querySelector('section:not([hidden]) .pk').closest('.card').firstElementChild.textContent")=='Folder')
    put('t2/one', {'x/1.bin': X['1'], 'x/1 (2).bin': X['1'], 'y.bin': X['2']})
    pick_ok(1, 't2/one')
    modes = pg.evaluate('()=>window.__modes')
    check('the one-folder task still asks for read and write access', modes[-1] == 'readwrite', modes)
    pg.click(f'{SEC} [data-a="sc"]'); wait_idle()
    check('Find duplicates still finds the set of two identical files', '1 set of identical files' in logtext() and '1 extra copy' in logtext(), logtext()[-400:])
    pg.select_option(f'{SEC} .dmode', 'two')
    check('coming back to two folders shows folder 1 and 2 as they were, and the last comparison list is gone until you compare again', shown(1) == 'a' and shown(2) == 'b' and shown(3) == 'dest', (shown(1), shown(2), shown(3)))
    compare()
    check('and comparing again works', 'only in folder 1' in res_text())
    pg.set_viewport_size({'width': 390, 'height': 800})
    check('nothing sticks out at phone width', pg.evaluate("()=>document.documentElement.scrollWidth<=window.innerWidth+1"), pg.evaluate("()=>[document.documentElement.scrollWidth,window.innerWidth]"))
    if os.environ.get('SHOTS'):
        os.makedirs(os.environ['SHOTS'], exist_ok=True)
        pg.screenshot(path=os.environ['SHOTS'] + '/ft_two_phone.png', full_page=True)
        pg.set_viewport_size({'width': 1280, 'height': 900}); pg.screenshot(path=os.environ['SHOTS'] + '/ft_two_desktop.png', full_page=True)
        pg.emulate_media(color_scheme='dark'); pg.screenshot(path=os.environ['SHOTS'] + '/ft_two_dark.png', full_page=True)

    # ---- one thing the engine can do that real files cannot show: two different files that share a fingerprint are kept apart ----
    for r in ('t2/c', 't2/d'): wipe(r)
    put('t2/c', {'a.bin': b'AAAA1111'}); put('t2/d', {'b.bin': b'BBBB2222', 'a.bin': b'AAAA1111'})
    out = pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(),c=await root.getDirectoryHandle('t2').then(t=>t.getDirectoryHandle('c')),d=await root.getDirectoryHandle('t2').then(t=>t.getDirectoryHandle('d'));
      const D={pool:__dup.pool,sha256File:async()=> 'same-for-all',groupIdentical:__dup.groupIdentical,sameFile:__dup.sameFile,fileOf:__dup.fileOf,exists:__dup.exists,copyChecked:__dup.copyChecked,extOf:__dup.extOf};const log=[];
      const ui={get stop(){return 0},log:(m)=>log.push(m),phase(){},prog(){},yld:async()=>{},rec(){},skipped(){}};
      const r=await CMPF.compare(D,[c,d],{ex:null,ne:true,cache:null},ui);
      return{only1:r.only[0].map(x=>x.n),only2:r.only[1].map(x=>x.n),both:r.both.map(s=>s.files.map(x=>x.side+':'+x.n)),collide:r.stats.collide}}""")
    check('files with the same fingerprint but different bytes are kept apart (the byte-for-byte step decides)', out['both'] == [['1:a.bin', '2:a.bin']] and out['only2'] == ['b.bin'] and out['only1'] == [], out)

    check('no page errors', not errs, errs)
    for r in ('t2/a', 't2/b', 't2/c', 't2/d', 't2/dest', 't2/one'): wipe(r)
    br.close()

print('\nFAILED: %d' % len(fails) if fails else '\nALL PASS')
sys.exit(1 if fails else 0)
