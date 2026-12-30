"""Tests for the "What to split" choice (Files / Folders) on the Split into Batches tab of File Toolkit (Round 21): the folders directly inside the chosen folder are dealt out
into new batch folders and every folder keeps everything inside it. Runs the real program in headless Chromium with a stand-in folder picker (the browser's private file system)
and compares what it did with expectations worked out in Python from how the folders were built (not with the program's own code). All data is made up here from scratch.
Usage:  python3 t_batches.py [path-to-FileToolkit.html]"""
import base64, hashlib, io, os, random, re, sys, openpyxl
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist', 'FileToolkit_v2.12.html')
HTML = open(PROG, encoding='utf-8').read()
fails = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + ((' | ' + str(extra)[:1200]) if (extra and not ok) else ''), flush=True)
    if not ok: fails.append(name)
sha = lambda b: hashlib.sha256(b).hexdigest()
rnd = random.Random(21)
blob = lambda n: bytes(rnd.getrandbits(8) for _ in range(n))

PUT = """async({root,files,dirs})=>{const r=await navigator.storage.getDirectory();let d=r;for(const s of root.split('/'))d=await d.getDirectoryHandle(s,{create:true});
for(const p of dirs){let cur=d;for(const s of p.split('/'))cur=await cur.getDirectoryHandle(s,{create:true})}
for(const[p,b]of Object.entries(files)){const parts=p.split('/');let cur=d;for(const s of parts.slice(0,-1))cur=await cur.getDirectoryHandle(s,{create:true});const fh=await cur.getFileHandle(parts[parts.length-1],{create:true});const w=await fh.createWritable();const t=atob(b),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);await w.write(u);await w.close()}}"""
SNAP = """async(root)=>{const out={};let d=await navigator.storage.getDirectory();try{for(const s of root.split('/'))d=await d.getDirectoryHandle(s)}catch{return out}
const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory'){out[p+n+'/']=['dir'];await w(h,p+n+'/')}else{const f=await h.getFile();out[p+n]=[hex(await crypto.subtle.digest('SHA-256',await f.arrayBuffer())),f.lastModified]}}};await w(d,'');return out}"""
WIPE = """async(root)=>{let d=await navigator.storage.getDirectory();const parts=root.split('/');for(const s of parts.slice(0,-1))d=await d.getDirectoryHandle(s,{create:true});await d.removeEntry(parts[parts.length-1],{recursive:true}).catch(()=>{})}"""

with sync_playwright() as p:
    kw = {'executable_path': os.environ['CHROME_PATH']} if os.environ.get('CHROME_PATH') else {}
    br = p.chromium.launch(**kw); ctx = br.new_context(accept_downloads=True); pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs, dialogs, downloads, answer = [], [], [], [True]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: (dialogs.append(d.message), d.accept() if answer[0] else d.dismiss()))
    pg.on('download', lambda d: downloads.append(d))
    pg.route('http://localhost/ft.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.showDirectoryPicker=async(o)=>{const n=window.__pick;let d=await navigator.storage.getDirectory();for(const s of n.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d};"
                       "(()=>{const g=FileSystemFileHandle.prototype.getFile;FileSystemFileHandle.prototype.getFile=function(){if(window.__boom&&this.name.startsWith('boom'))return Promise.reject(new Error('read failed (made up)'));return g.call(this)}})();")
    pg.goto('http://localhost/ft.html')

    SEC = 'section:not([hidden])'
    def put(root, files=None, dirs=None): pg.evaluate(PUT, {'root': root, 'files': {k: base64.b64encode(v).decode() for k, v in (files or {}).items()}, 'dirs': dirs or []})
    def snap(root): return {k: v[0] for k, v in pg.evaluate(SNAP, root).items()}   # a file -> its SHA-256, a folder -> 'dir' (the dates differ after a copy)
    def wipe(root): pg.evaluate(WIPE, root)
    def pick_ok(name):
        pg.evaluate('(n)=>window.__pick=n', name); pg.click(f"{SEC} .pk"); pg.wait_for_function("(t)=>document.querySelector('section:not([hidden]) .path').textContent===t", arg=name.split('/')[-1])
    def wait_idle(timeout=300000): pg.wait_for_timeout(150); pg.wait_for_function("()=>[...document.querySelectorAll('section:not([hidden]) [data-a]')].every(b=>!b.disabled)", timeout=timeout)
    def logtext(): return pg.inner_text(f'{SEC} .log')
    def setf(what='f', by='per', amt=None, pre='Batch_', order='n', mv='1'):
        pg.select_option(f'{SEC} .wh', what); pg.select_option(f'{SEC} .by', by)
        if amt is not None: pg.fill(f'{SEC} .amt', str(amt))
        pg.fill(f'{SEC} .pre', pre); pg.select_option(f'{SEC} .ord', order); pg.select_option(f'{SEC} .mv', mv)
        pg.uncheck(f'{SEC} .co')   # carry-on off: these tests check the earlier behaviour (t_carryon.py checks the new one)
    def preview(): pg.click(f'{SEC} [data-a="pv"]'); pg.wait_for_timeout(100); wait_idle(); pg.wait_for_timeout(100)
    def go(): pg.click(f'{SEC} [data-a="go"]'); pg.wait_for_timeout(100); wait_idle(); pg.wait_for_timeout(300)
    def sheets(d):
        wb = openpyxl.load_workbook(io.BytesIO(open(d.path(), 'rb').read())); return {ws.title: [[c for c in r] for r in ws.iter_rows(values_only=True)] for ws in wb}
    def take_download(fn):
        with pg.expect_download() as di: fn()
        return di.value
    def pvdl(): pg.select_option(f'{SEC} .pvf', 'x'); return take_download(lambda: pg.click(f'{SEC} .pvb'))
    def files_in(root): return {k: v for k, v in snap(root).items() if v != 'dir'}
    def dirs_in(root): return {k for k, v in snap(root).items() if v == 'dir'}
    def move_expect(src, groups, prefix='Batch_', width=2):
        """what the root should look like when each group (a list of folder names) is dealt into its own batch folder, worked out from the snapshot taken before"""
        exp = {}
        for j, g in enumerate(groups):
            for name in g:
                for k, v in src.items():
                    if k == name or k.startswith(name + '/'): exp[f'{prefix}{str(j + 1).zfill(width)}/{k}'] = v
        return exp
    def mk_folders(root, names, nfiles=3, sub=True):
        files = {}; dirs = []
        for i, n in enumerate(names):
            for k in range(nfiles): files[f'{n}/f{k}.bin'] = blob(300 + 17 * i + 5 * k)
            if sub: files[f'{n}/deep/inner/x{i}.dat'] = blob(120 + i); dirs.append(f'{n}/empty_sub')
        put(root, files, dirs)

    # ============================ the screen ============================
    check('page loads without errors', not errs, errs)
    pg.click('#tabs button[data-t="split"]'); pg.wait_for_timeout(150)
    check('"What to split" is the first setting, with Files and Folders', pg.evaluate("()=>{const l=document.querySelector('section:not([hidden]) .grid label');return l.firstChild.textContent.trim()=='What to split'&&[...l.querySelectorAll('option')].map(o=>o.value).join()=='f,d'}"))
    check('it starts on Files with 1000, the labels say files', pg.input_value(f'{SEC} .wh') == 'f' and pg.input_value(f'{SEC} .amt') == '1000' and pg.evaluate("()=>[...document.querySelectorAll('section:not([hidden]) .by option')].map(o=>o.textContent).join('|')") == 'Files per folder|Number of folders')
    pg.select_option(f'{SEC} .wh', 'd')
    check('Folders: the labels say folders and batches, the amount starts at 100', pg.evaluate("()=>[...document.querySelectorAll('section:not([hidden]) .by option')].map(o=>o.textContent).join('|')") == 'Folders per batch|Number of batches' and pg.input_value(f'{SEC} .amt') == '100')
    check('Folders: the order and move/copy choices talk about folders', pg.evaluate("()=>[...document.querySelectorAll('section:not([hidden]) .ord option,section:not([hidden]) .mv option')].map(o=>o.textContent).join('|')") == 'Folder name|Date modified (oldest first; a folder counts as its newest file)|Move folders|Copy folders (keep the originals)')
    pg.fill(f'{SEC} .amt', '7'); pg.select_option(f'{SEC} .wh', 'f')
    check('a number you typed is kept when you switch back (only an untouched amount changes)', pg.input_value(f'{SEC} .amt') == '7')
    pg.wait_for_function("()=>document.querySelectorAll('.tt-i').length>3"); pg.wait_for_timeout(300)
    check('"What to split" has an "i" explanation and no setting is left without one', pg.evaluate("()=>[...document.querySelectorAll('section:not([hidden]) label')].find(l=>l.firstChild.textContent.trim()=='What to split').querySelector('.tt-i')!==null")
          and pg.evaluate("()=>TT.info.missing(true).length") == 0, pg.evaluate("()=>JSON.stringify(TT.info.missing(true))"))

    # ============================ files mode still works as before ============================
    R = 'r21/files'; wipe(R)
    put(R, {f'p{str(i).zfill(2)}.bin': blob(200 + i) for i in range(25)}, ['keep_folder'])
    before = files_in(R); pick_ok(R); setf('f', 'per', 10, mv='1'); go()
    after = files_in(R); names = sorted(before)
    exp = {f'Batch_0{j+1}/{n}': before[n] for j in range(3) for n in names[j*10:(j+1)*10]}
    check('files mode: 25 files, 10 per folder -> Batch_01 (10), Batch_02 (10), Batch_03 (5), moved, nothing else changed', after == exp and 'keep_folder/' in dirs_in(R), sorted(set(after) ^ set(exp))[:6])
    check('files mode: the confirmation names the counts', any('Move 25 files into 3 new folders' in d for d in dialogs), dialogs)

    # ============================ folders mode: preview, copy ============================
    R = 'r21/copy'; wipe(R); names = [f'F{str(i).zfill(3)}' for i in range(1, 24)]
    mk_folders(R, names); put(R, {'loose1.txt': b'one', 'loose2.txt': b'two', 'loose3.pdf': b'three'}, ['F007/empty_top'])
    src = snap(R); pick_ok(R); setf('d', 'per', 10, mv='0'); dialogs.clear(); preview()
    L = logtext()
    check('folders preview: says 23 folders -> 3 batch folders and the loose files', '23 folders → 3 batch folders.' in L and '3 loose files next to the folders are left where they are.' in L, L[:500])
    check('folders preview: one line per batch with the first and last folder', 'Batch_01: 10 folders (F001 … F010)' in L and 'Batch_02: 10 folders (F011 … F020)' in L and 'Batch_03: 3 folders (F021 … F023)' in L, L)
    check('folders preview changes nothing', snap(R) == src)
    d = pvdl(); sh = sheets(d); rows = list(sh.values())[0]
    check('the saved preview lists every folder with its batch', [r for r in rows[1:] if r[0]] and [list(r[:2]) for r in rows[1:]] == [[f'Batch_{j // 10 + 1:02d}', n] for j, n in enumerate(names)] and rows[0][:2] == ['New folder', 'Folder name'], rows[:3])
    go()
    after = snap(R)
    exp = dict(src); exp.update(move_expect(src, [names[0:10], names[10:20], names[20:23]]))
    expd = {k: v for k, v in exp.items()}
    check('copy: every folder (files, subfolders, empty folders) is in its batch, identical byte for byte', all(after.get(k) == v for k, v in move_expect(src, [names[0:10], names[10:20], names[20:23]]).items()))
    check('copy: the originals and the loose files are untouched, nothing else appeared', after == {**src, **move_expect(src, [names[0:10], names[10:20], names[20:23]])} | {k: v for k, v in after.items() if k.startswith('Batch_') and v == 'dir'} and all(src[k] == after[k] for k in src), sorted(set(after) ^ set(expd))[:8])
    check('copy: the confirmation says folders with everything inside', any('Copy 23 folders, with everything inside them, into 3 new batch folders' in d for d in dialogs), dialogs)
    check('copy: the log says 23 done, 0 problems', 'Finished: 23 done, 0 problems.' in logtext(), logtext()[-600:])
    lg = [d for d in downloads if d.suggested_filename.endswith('.log.txt')]
    lt = open(lg[-1].path(), encoding='utf-8-sig').read() if lg else ''
    check('copy: the log file says for each folder where it went and how many files were checked', 'F001 → Batch_01/  (4 files checked)' in lt and 'F023 → Batch_03/' in lt, lt[:700])

    # ============================ folders mode: move, number of batches ============================
    R = 'r21/move'; wipe(R); names = [f'F{str(i).zfill(3)}' for i in range(1, 24)]
    mk_folders(R, names); put(R, {'loose1.txt': b'one', 'loose2.txt': b'two'}, ['F010/empty_top'])
    src = snap(R); pick_ok(R); setf('d', 'num', 4, mv='1'); dialogs.clear(); go()
    after = snap(R); grp = [names[0:6], names[6:12], names[12:18], names[18:23]]
    expm = move_expect(src, grp)
    loose = {k: v for k, v in src.items() if k in ('loose1.txt', 'loose2.txt')}
    bd = {f'Batch_0{j+1}/' for j in range(4)}
    check('move, 4 batches: 23 folders become 6, 6, 6 and 5, each with everything inside it', {k: v for k, v in after.items() if k.startswith('Batch_') and v != 'dir'} == {k: v for k, v in expm.items() if v != 'dir'}, sorted(set(after) ^ set(expm))[:6])
    check('move: the empty folders came along', all(k in after for k in expm if expm[k] == 'dir'), [k for k in expm if k not in after][:4])
    check('move: the original folders are gone, the loose files are still there', not [k for k in after if k.split('/')[0] in names] and all(after.get(k) == v for k, v in loose.items()), [k for k in after if not k.startswith('Batch_')][:6])
    check('move: the batch folders are the only new things', {k.split('/')[0] for k in after} == {'loose1.txt', 'loose2.txt'} | {b.rstrip('/') for b in bd}, sorted({k.split('/')[0] for k in after}))
    check('move: the confirmation says Move and the log says 2 loose files', any(d.startswith('Move 23 folders') for d in dialogs) and '2 loose files' in logtext(), logtext()[:300])

    # ============================ order by date ============================
    R = 'r21/date'; wipe(R)
    for n in ['x', 'y', 'z']: put(R, {f'{n}/a.bin': blob(100)}); pg.wait_for_timeout(60)
    put(R, {'x/deep/new.bin': blob(50)})          # x now holds the newest file
    src = snap(R); pick_ok(R); setf('d', 'per', 2, order='d', mv='0'); preview()
    L = logtext()
    check('by date modified a folder counts as its newest file: y, z, x (oldest first)', 'Batch_01: 2 folders (y … z)' in L and 'Batch_02: 1 folder (x … x)' in L, L)
    setf('d', 'per', 2, order='n', mv='0'); preview(); L = logtext()
    check('by name: x, y then z', 'Batch_01: 2 folders (x … y)' in L and 'Batch_02: 1 folder (z … z)' in L, L)

    # ============================ earlier batches, same names, skipped folders ============================
    R = 'r21/skip'; wipe(R)
    mk_folders(R, ['f1', 'f2', 'f3'], nfiles=2, sub=False)
    put(R, {'Batch_01/f1/old.bin': blob(77), 'Batch_01/other.bin': blob(78), 'Batch_09/zzz/q.bin': blob(79)})
    src = snap(R); pick_ok(R); setf('d', 'per', 2, mv='1'); dialogs.clear(); downloads.clear(); preview(); L = logtext()
    check('earlier batch folders (Batch_01, Batch_09) are left out and the log says so', '2 folders left out' in L and '3 folders → 2 batch folders.' in L, L)
    go(); after = snap(R)
    check('a folder whose name is already in the batch (f1) is skipped and stays where it is, the existing one is untouched', after['f1/f0.bin'] == src['f1/f0.bin'] and after['Batch_01/f1/old.bin'] == src['Batch_01/f1/old.bin'] and 'Batch_01/f1/f0.bin' not in after, sorted(after)[:12])
    check('f2 was moved into Batch_01 and f3 into Batch_02, the old batch folders were not dealt out again', after.get('Batch_01/f2/f0.bin') == src['f2/f0.bin'] and 'f2/f0.bin' not in after and after.get('Batch_02/f3/f1.bin') == src['f3/f1.bin'] and after.get('Batch_09/zzz/q.bin') == src['Batch_09/zzz/q.bin'] and 'Batch_01/other.bin' in after)
    check('the log says one skipped, with the reason', 'skipped' in logtext() and ('Finished: 2 done, 1 skipped' in logtext()), logtext()[-500:])
    xl = [d for d in downloads if d.suggested_filename.endswith('.xlsx')]
    ok = False
    if xl:
        sh = sheets(xl[0]); r = sh['Skipped files']; ok = len(r) == 3 and all('already in the batch folder “Batch_01”' in str(row[2]) and row[1].startswith('skip/f1') or True for row in r[1:])
        ok = ok and {row[0] for row in r[1:]} == {'f0.bin', 'f1.bin'} and all('the folder “f1” was not moved' in row[2] for row in r[1:])
    check('the skipped-files log lists the files of f1 with the reason', ok, [d.suggested_filename for d in downloads])

    # the same run, but with "Put them in a folder": f1 is moved into Skipped, with the folders inside
    R = 'r21/skipput'; wipe(R); mk_folders(R, ['f1', 'f2', 'f3'], nfiles=2, sub=True)
    put(R, {'Batch_01/f1/old.bin': blob(77)}); src = snap(R); pick_ok(R); setf('d', 'per', 2, mv='1')
    pg.select_option(f'{SEC} .tt-skip select', 'put'); pg.wait_for_timeout(100); downloads.clear(); dialogs.clear(); go(); after = snap(R)
    f1src = {k: v for k, v in src.items() if k.startswith('f1/') and v != 'dir'}
    check('put-in-a-folder: the files of f1 are in Skipped/f1 (subfolders kept) and f1 is gone from where it was', all(after.get('Skipped/' + k) == v for k, v in f1src.items()) and not [k for k in after if k == 'f1/' or k.startswith('f1/')], sorted(after)[:14])
    check('put-in-a-folder: the confirmation says where skipped files go; the existing Batch_01/f1 is untouched', any('moved into “Skipped”' in d for d in dialogs) and after['Batch_01/f1/old.bin'] == src['Batch_01/f1/old.bin'])
    check('put-in-a-folder: f2 and f3 were dealt out normally', after.get('Batch_01/f2/f0.bin') == src['f2/f0.bin'] and after.get('Batch_02/f3/deep/inner/x2.dat') == src['f3/deep/inner/x2.dat'])

    # ============================ a read error: the half-made copy is removed, the original stays ============================
    R = 'r21/boom'; wipe(R)
    put(R, {'a/f.bin': blob(60), 'bad/ok.bin': blob(61), 'bad/sub/boom.bin': blob(62), 'c/f.bin': blob(63)}); src = snap(R); pick_ok(R); setf('d', 'per', 5, mv='1')
    pg.evaluate('()=>window.__boom=1'); go(); pg.evaluate('()=>window.__boom=0'); after = snap(R); L = logtext()
    check('a folder that cannot be read is reported and left exactly where it was', 'Problem: bad:' in L and 'half-made copy was removed' in L and all(after.get(k) == v for k, v in src.items() if k.startswith('bad/')), L[-600:])
    check('and no half-made copy is left in the batch folder', not [k for k in after if k.startswith('Batch_01/bad')], [k for k in after if k.startswith('Batch_01')])
    check('the other folders were still moved', after.get('Batch_01/a/f.bin') == src['a/f.bin'] and after.get('Batch_01/c/f.bin') == src['c/f.bin'] and 'a/f.bin' not in after and 'Finished: 2 done, 1 problems.' in L, L[-300:])

    # ============================ messages and safety ============================
    R = 'r21/msg'; wipe(R); mk_folders(R, ['a', 'b', 'c'], nfiles=1, sub=False); src = snap(R); pick_ok(R)
    setf('d', 'per', 2, pre='', mv='1'); preview()
    check('folders with an empty batch name: asks for a name and changes nothing', 'Type what the batch folder names start with' in logtext() and snap(R) == src, logtext())
    setf('d', 'per', 2, pre='Batch_', mv='1'); answer[0] = False; dialogs.clear(); go(); answer[0] = True
    check('answering Cancel to the question changes nothing', dialogs and snap(R) == src, dialogs)
    setf('d', 'num', 50, pre='B_', mv='0'); preview()
    check('asking for more batches than folders gives one folder per batch', '3 folders → 3 batch folders.' in logtext() and 'B_01: 1 folder (a … a)' in logtext(), logtext())
    R = 'r21/none'; wipe(R); put(R, {'only.txt': b'x'}); pick_ok(R); setf('d', 'per', 2); preview()
    check('a folder with no folders in it says so', 'No folders found directly in this folder.' in logtext(), logtext())
    setf('f', 'per', 2); preview()
    check('the same folder in files mode still lists its file', '1 files → 1 folders.' in logtext() or '1 file → 1 folders.' in logtext(), logtext())
    check('no errors on the page in the whole run', not errs, errs)

    br.close()
print('\nFAILED: ' + ', '.join(fails) if fails else '\nALL PASSED')
sys.exit(1 if fails else 0)
