"""Tests for "Carry on an earlier run" on the Split into Batches tab of Work Tools' File Toolkit (2.13): a stopped run carries on where it left off.
Runs the real program in headless Chromium with a stand-in folder picker (the browser's private file system) and compares what it did with expectations worked out in
Python from how the folders were built (not with the program's own code). All data is made up here from scratch.
Usage:  python3 t_carryon.py [path-to-FileToolkit.html]
"""
import base64, hashlib, io, os, random, re, sys, openpyxl
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist', 'FileToolkit_v2.15.html')
HTML = open(PROG, encoding='utf-8').read()
fails = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + ((' | ' + str(extra)[:1200]) if (extra and not ok) else ''), flush=True)
    if not ok: fails.append(name)
sha = lambda b: hashlib.sha256(b).hexdigest()
rnd = random.Random(2113)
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
    pg.add_init_script("(()=>{const r=FileSystemDirectoryHandle.prototype.removeEntry;let c=0;FileSystemDirectoryHandle.prototype.removeEntry=async function(...a){const x=await r.apply(this,a);if(window.__stopAfter&&++c>=window.__stopAfter){window.__stopAfter=0;c=0;document.querySelector('section:not([hidden]) .stop').click()}return x}})();")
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
    check('the tick "Carry on an earlier run" is there and starts ticked', pg.evaluate("()=>{const l=[...document.querySelectorAll('section:not([hidden]) label')].find(l=>l.textContent.trim().startsWith('Carry on an earlier run'));return !!l&&l.querySelector('input').checked}"))
    pg.wait_for_function("()=>document.querySelectorAll('.tt-i').length>3"); pg.wait_for_timeout(300)
    check('the tick has an "i" explanation and no setting is left without one', pg.evaluate("()=>[...document.querySelectorAll('section:not([hidden]) label')].find(l=>l.textContent.trim().startsWith('Carry on an earlier run')).querySelector('.tt-i')!==null")
          and pg.evaluate("()=>TT.info.missing(true).length") == 0, pg.evaluate("()=>JSON.stringify(TT.info.missing(true))"))

    C = {}   # name -> {relative path: bytes}: the folders used below (made once, so a copy in a batch folder can be made byte for byte equal)
    def content(names, nfiles=2):
        for i, n in enumerate(names):
            C[n] = {f'f{k}.bin': blob(200 + 13 * i + 7 * k) for k in range(nfiles)}
            C[n]['sub/deep.dat'] = blob(90 + i)
    def put_folder(root, name, rels=None, where=''):
        put(root, {f'{where}{name}/{r}': C[name][r] for r in (rels or C[name])})
    def groups_expect(root_src, groups, width=2, prefix='Batch_'):
        exp = move_expect(root_src, groups, prefix, width)
        for b in {k.split('/')[0] for k in exp}: exp[b + '/'] = 'dir'      # the batch folders themselves
        return exp
    def batch_sets(root):
        """{batch folder: sorted list of the folders (or files) directly in it}"""
        out = {}
        for k in snap(root):
            parts = k.rstrip('/').split('/')
            if parts[0].startswith('Batch_'):
                out.setdefault(parts[0], set())
                if len(parts) > 1: out[parts[0]].add(parts[1])
        return {b: sorted(v) for b, v in sorted(out.items())}
    FOLDER_STOP = "()=>{const r=FileSystemDirectoryHandle.prototype.removeEntry;let c=0;FileSystemDirectoryHandle.prototype.removeEntry=async function(...a){const x=await r.apply(this,a);if(window.__stopAfter&&++c>=window.__stopAfter){window.__stopAfter=0;c=0;document.querySelector('section:not([hidden]) .stop').click()}return x}}"
    def stop_after_removals(n): pg.evaluate('(n)=>{window.__stopAfter=n}', n)
    def stop_after_creates(n, rx):
        pg.evaluate('([n,rx])=>{window.__ccount=0;const g=FileSystemDirectoryHandle.prototype.getDirectoryHandle;if(!window.__gdh){window.__gdh=1;FileSystemDirectoryHandle.prototype.getDirectoryHandle=async function(name,o){const x=await g.call(this,name,o);if(window.__cstop&&o&&o.create&&new RegExp(window.__cstop[1]).test(name)&&++window.__ccount>=window.__cstop[0]){window.__cstop=null;document.querySelector("section:not([hidden]) .stop").click()}return x}}window.__cstop=[n,rx]}', [n, rx])

    # ============================ folders, Move: stop part way, then carry on ============================
    R = 'r33/move'; wipe(R); names = [f'F{i:03d}' for i in range(1, 41)]
    content(names); [put_folder(R, n) for n in names]; put(R, {'loose.txt': b'keep me'})
    src = snap(R); pick_ok(R); setf('d', 'per', 10, mv='1')
    pg.evaluate(FOLDER_STOP) if False else None
    stop_after_removals(17); dialogs.clear(); go()
    L = logtext(); st = batch_sets(R)
    check('move: pressing Stop after 17 folders leaves Batch_01 full and Batch_02 with 7', st == {'Batch_01': names[0:10], 'Batch_02': names[10:17]} and len([k for k in snap(R) if re.fullmatch(r'F\d{3}/', k)]) == 23, st)
    check('move: the log says plainly how far it got and what to do', 'Stopped: 17 of 40 done. Run it again with the same settings to carry on.' in L, L[-500:])
    preview(); L = logtext()
    check('move: the preview says 17 are done, 23 left, and which batch is part filled', 'Carrying on an earlier run: 17 folders already done, in 2 batch folders (Batch_01 to Batch_02; Batch_02 has 7 of 10). 23 left.' in L, L[:700])
    check('move: the preview tops up Batch_02 first and carries on with Batch_03 and Batch_04', 'Batch_02: 3 more folders (7 → 10; F018 … F020)' in L and 'Batch_03: 10 folders (F021 … F030)' in L and 'Batch_04: 10 folders (F031 … F040)' in L and '23 folders → 3 batch folders.' in L, L)
    d = pvdl(); rows = list(sheets(d).values())[0]
    check('move: the saved preview lists only what is left, with the batch each goes in', [list(r[:2]) for r in rows[1:]] == [['Batch_02', n] for n in names[17:20]] + [['Batch_03', n] for n in names[20:30]] + [['Batch_04', n] for n in names[30:40]], rows[:4])
    dialogs.clear(); go()
    after = snap(R); full = groups_expect(src, [names[0:10], names[10:20], names[20:30], names[30:40]])
    check('move: after carrying on, the result is the same as one run without a stop (4 batches of 10, byte for byte)', {k: v for k, v in after.items() if k.startswith('Batch_')} == full, sorted(set({k: v for k, v in after.items() if k.startswith('Batch_')}) ^ set(full))[:6])
    check('move: nothing is left behind except the loose file; no batch is bigger than 10', sorted({k.split('/')[0] for k in after if not k.startswith('Batch_')}) == ['loose.txt'] and all(len(v) == 10 for v in batch_sets(R).values()), batch_sets(R).keys())
    check('move: the question counts only what was left and names the batch that is topped up', any('Move 23 folders, with everything inside them, into 3 batch folders (Batch_02 is topped up, the others are new)?' in d for d in dialogs), dialogs)
    check('move: the log ends with 23 done, 0 problems', 'Finished: 23 done, 0 problems.' in logtext(), logtext()[-300:])
    preview(); L = logtext()
    check('move: running it a third time says there is nothing left and changes nothing', 'Nothing left to do: all 40 folders are already in batch folders.' in L and snap(R) == after, L[:300])

    # ============================ folders, Copy: stop part way (half-made copy removed), then carry on ============================
    R = 'r33/copy'; wipe(R); names = [f'F{i:03d}' for i in range(1, 26)]
    content(names); [put_folder(R, n) for n in names]
    src = snap(R); pick_ok(R); setf('d', 'per', 10, mv='0')
    stop_after_creates(12, r'^F\d{3}$'); go()
    L = logtext(); st = batch_sets(R)
    check('copy: Stop in the middle of the 12th folder leaves 11 complete copies and removes the half-made one', st == {'Batch_01': names[0:10], 'Batch_02': [names[10]]}, st)
    check('copy: the originals are all still there and untouched', all(snap(R).get(k) == v for k, v in src.items()))
    check('copy: the log says 11 of 25 done', 'Stopped: 11 of 25 done. Run it again with the same settings to carry on.' in L, L[-400:])
    preview(); L = logtext()
    check('copy: the preview counts the 11 as done, skips them, and tops up Batch_02', 'Carrying on an earlier run: 11 folders already done, in 2 batch folders (Batch_01 to Batch_02; Batch_02 has 1 of 10). 14 left.' in L and 'Batch_02: 9 more folders (1 → 10; F012 … F020)' in L and 'Batch_03: 5 folders (F021 … F025)' in L, L[:700])
    go(); after = snap(R)
    check('copy: after carrying on the batches are F001-F010, F011-F020, F021-F025, identical to the originals', batch_sets(R) == {'Batch_01': names[0:10], 'Batch_02': names[10:20], 'Batch_03': names[20:25]} and {k: v for k, v in after.items() if k.startswith('Batch_')} == groups_expect(src, [names[0:10], names[10:20], names[20:25]]))
    check('copy: the originals are still all there', all(after.get(k) == v for k, v in src.items()))
    preview(); check('copy: a run after that finds nothing left', 'Nothing left to do: all 25 folders are already in batch folders.' in logtext(), logtext()[:300])

    # ============================ files, Move: carry on from a state a stopped run leaves, changed amount ============================
    R = 'r33/files'; wipe(R); fn = [f'p{i:03d}.bin' for i in range(100)]; fc = {n: blob(60 + i) for i, n in enumerate(fn)}
    put(R, {**{f'Batch_01/{n}': fc[n] for n in fn[0:30]}, **{f'Batch_02/{n}': fc[n] for n in fn[30:60]}, **{f'Batch_03/{n}': fc[n] for n in fn[60:72]}, **{n: fc[n] for n in fn[72:100]}}, ['keep_folder'])
    src = snap(R); pick_ok(R); setf('f', 'per', 30, mv='1'); preview(); L = logtext()
    check('files: the preview says 72 done in 3 batch folders, 28 left, Batch_03 has 12 of 30', 'Carrying on an earlier run: 72 files already done, in 3 batch folders (Batch_01 to Batch_03; Batch_03 has 12 of 30). 28 left.' in L, L[:500])
    check('files: it tops up Batch_03 with 18 and starts Batch_04 with 10', 'Batch_03: 18 more files (12 → 30; p072.bin … p089.bin)' in L and 'Batch_04: 10 files (p090.bin … p099.bin)' in L, L)
    go(); st = batch_sets(R)
    check('files: the result is Batch_01..03 with 30 and Batch_04 with 10, in name order, nothing lost or changed', st == {'Batch_01': fn[0:30], 'Batch_02': fn[30:60], 'Batch_03': fn[60:90], 'Batch_04': fn[90:100]} and files_in(R) == {f'Batch_0{j+1}/{n}': hex_ for j, g in enumerate([fn[0:30], fn[30:60], fn[60:90], fn[90:100]]) for n in g for hex_ in [sha(fc[n])]}, st)
    check('files: the empty folder that was there is still there', 'keep_folder/' in dirs_in(R))
    # a changed amount: the finished batches keep their size, the new amount applies to what is left
    wipe(R); put(R, {**{f'Batch_01/{n}': fc[n] for n in fn[0:30]}, **{f'Batch_02/{n}': fc[n] for n in fn[30:42]}, **{n: fc[n] for n in fn[42:100]}})
    pick_ok(R); setf('f', 'per', 20, mv='1'); preview(); L = logtext()
    check('files, changed amount: the log says the finished batches keep their size and 20 applies to what is left', 'The finished batch folders keep the size they have (Batch_01 has 30); the amount 20 applies to what is left.' in L, L[:600])
    check('files, changed amount: Batch_02 is topped up to 20, then Batch_03 and Batch_04 get 20 and 18 (wait: 58 left)', 'Batch_02: 8 more files (12 → 20; p042.bin … p049.bin)' in L and 'Batch_03: 20 files' in L and 'Batch_04: 20 files' in L and 'Batch_05: 10 files' in L, L)
    go(); st = batch_sets(R)
    check('files, changed amount: Batch_01 stays at 30, the rest come out at 20 and the last at 10', [len(v) for v in st.values()] == [30, 20, 20, 20, 10] and st['Batch_01'] == fn[0:30] and st['Batch_02'] == fn[30:50], {k: len(v) for k, v in st.items()})

    # ============================ Number of batches: planned from everything ============================
    R = 'r33/num'; wipe(R); fn = [f'q{i:03d}.bin' for i in range(50)]; fc = {n: blob(40 + i) for i, n in enumerate(fn)}
    put(R, {**{f'Batch_01/{n}': fc[n] for n in fn[0:13]}, **{f'Batch_02/{n}': fc[n] for n in fn[13:20]}, **{n: fc[n] for n in fn[20:50]}})
    pick_ok(R); setf('f', 'num', 4, mv='1'); preview(); L = logtext()
    check('number of folders: the plan comes from all 50 (13, 13, 12, 12), so Batch_02 has 7 of 13', 'Carrying on an earlier run: 20 files already done, in 2 batch folders (Batch_01 to Batch_02; Batch_02 has 7 of 13). 30 left.' in L and 'Batch_02: 6 more files (7 → 13;' in L and 'Batch_03: 12 files' in L and 'Batch_04: 12 files' in L, L[:700])
    go(); check('number of folders: the four batches come out 13, 13, 12, 12', [len(v) for v in batch_sets(R).values()] == [13, 13, 12, 12], {k: len(v) for k, v in batch_sets(R).items()})

    # ============================ a copy that was cut off, and a move that was not finished ============================
    R = 'r33/cut'; wipe(R); names = [f'F{i:03d}' for i in range(1, 6)]; content(names)
    [put_folder(R, n) for n in names]; put_folder(R, 'F001', where='Batch_01/'); put_folder(R, 'F002', where='Batch_01/'); put_folder(R, 'F003', rels=['f0.bin'], where='Batch_01/')
    src = snap(R); pick_ok(R); setf('d', 'per', 10, mv='0'); preview(); L = logtext()
    check('cut-off copy: the preview says F003 in Batch_01 looks cut off and will be copied again', '1 folder in Batch_01 looks cut off' in L and 'copied again' in L, L[:600])
    check('cut-off copy: the preview counts it as left, so Batch_01 is topped up with F003, F004 and F005', 'Carrying on an earlier run: 2 folders already done' in L and 'Batch_01: 3 more folders (2 → 5; F003 … F005)' in L, L)
    check('cut-off copy: the preview changed nothing', snap(R) == src)
    go(); after = snap(R)
    check('cut-off copy: afterwards Batch_01 holds F001 to F005, every one identical to its original', {k: v for k, v in after.items() if k.startswith('Batch_')} == groups_expect(src, [names]), sorted(set({k: v for k, v in after.items() if k.startswith('Batch_')}) ^ set(groups_expect(src, [names])))[:6])
    check('cut-off copy: the originals are untouched', all(after.get(k) == v for k, v in src.items() if not k.startswith('Batch_')))

    R = 'r33/fin'; wipe(R); names = [f'F{i:03d}' for i in range(1, 5)]; content(names)
    [put_folder(R, n) for n in names]; put_folder(R, 'F001', where='Batch_01/'); put_folder(R, 'F002', where='Batch_01/')
    src = snap(R); pick_ok(R); setf('d', 'per', 10, mv='1'); preview(); L = logtext()
    check('unfinished move: the preview says two originals are still here and will be checked and removed', '2 folders were already copied, but the original is still here. They are checked against the copy and then removed.' in L and 'Batch_01: 2 more folders (2 → 4; F003 … F004)' in L, L[:700])
    dialogs.clear(); go(); after = snap(R)
    check('unfinished move: F001 and F002 are removed from the folder, F003 and F004 are moved, Batch_01 holds all four', batch_sets(R) == {'Batch_01': names} and not [k for k in after if re.match(r'F\d{3}/?', k)] and {k: v for k, v in after.items() if k.startswith('Batch_')} == groups_expect(src, [names]), batch_sets(R))
    # a copy that has the same files and sizes but different bytes: the original is NOT removed
    R = 'r33/fin2'; wipe(R); names = ['F001', 'F002']; content(names)
    [put_folder(R, n) for n in names]; put_folder(R, 'F001', where='Batch_01/')
    bad = dict(C['F001']); bad['f0.bin'] = bytes((b + 1) % 256 for b in bad['f0.bin']); put(R, {f'Batch_01/F001/f0.bin': bad['f0.bin']})
    src = snap(R); pick_ok(R); setf('d', 'per', 10, mv='1'); go(); L = logtext(); after = snap(R)
    check('unfinished move, copy differs by a byte: the original is left where it is and the log says so', 'Problem: F001 is in Batch_01 but does not match the original, so the original was left where it is.' in L and after.get('F001/f0.bin') == src['F001/f0.bin'], L[:500])
    check('unfinished move, copy differs by a byte: F002 is still moved', 'Batch_01/F002/f0.bin' in after and 'F002/f0.bin' not in after)

    # ============================ a different folder with the same name in the last batch is never deleted ============================
    R = 'r33/conf'; wipe(R); names = ['F001', 'F002']; content(names)
    [put_folder(R, n) for n in names]; put(R, {'Batch_01/F001/old.bin': blob(77)})
    src = snap(R); pick_ok(R); setf('d', 'per', 10, mv='1'); preview(); L = logtext()
    check('same name, not a copy: the preview says so and does not call it cut off', '1 folder has a different folder with the same name already in Batch_01, not a copy of it.' in L and 'cut off' not in L, L[:500])
    go(); after = snap(R)
    check('same name, not a copy: the other folder in the batch is untouched, the original stays where it is, F002 is moved', after.get('Batch_01/F001/old.bin') == src['Batch_01/F001/old.bin'] and after.get('F001/f0.bin') == src['F001/f0.bin'] and after.get('Batch_01/F002/f0.bin') == src['F002/f0.bin'] and 'F002/f0.bin' not in after, sorted(after)[:12])

    # ============================ untick = start over as before; digits; no earlier run ============================
    R = 'r33/off'; wipe(R); names = [f'F{i:03d}' for i in range(1, 8)]; content(names)
    [put_folder(R, n) for n in names[2:]]; [put_folder(R, n, where='Batch_01/') for n in names[:2]]
    pick_ok(R); setf('d', 'per', 10, mv='1'); pg.uncheck(f'{SEC} .co'); preview(); L = logtext()
    check('untick: no "Carrying on" line, and the numbering starts again at 01 as it did before', 'Carrying on' not in L and 'Batch_01: 5 folders (F003 … F007)' in L, L[:500])
    pg.check(f'{SEC} .co')
    R = 'r33/digits'; wipe(R); names = [f'F{i:03d}' for i in range(1, 8)]; content(names)
    [put_folder(R, n) for n in names[4:]]; [put_folder(R, n, where='Batch_1/') for n in names[:2]]; [put_folder(R, n, where='Batch_2/') for n in names[2:4]]
    pick_ok(R); setf('d', 'per', 2, mv='1'); preview(); L = logtext()
    check('digits: the folders keep the digits that are there (Batch_1, Batch_2 -> Batch_3), never Batch_03', 'Batch_3: 2 folders (F005 … F006)' in L and 'Batch_4: 1 folder (F007 … F007)' in L and 'Batch_03' not in L, L[:600])
    R = 'r33/fresh'; wipe(R); names = [f'F{i:03d}' for i in range(1, 8)]; content(names); [put_folder(R, n) for n in names]
    pick_ok(R); setf('d', 'per', 3, mv='1'); preview(); L = logtext()
    check('no earlier run: nothing about carrying on is shown, the preview is as before', 'Carrying on' not in L and '7 folders → 3 batch folders.' in L and 'Batch_01: 3 folders (F001 … F003)' in L, L[:400])
    R = 'r33/empty'; wipe(R); put(R, {}, []); pick_ok(R); setf('f', 'per', 3); preview()
    check('an empty folder still says no files found', 'No files found directly in this folder.' in logtext(), logtext())

    check('no page errors in the whole run', not errs, errs[:3])
    br.close()
print('\n%s' % ('ALL PASS' if not fails else '%d FAILED: %s' % (len(fails), '; '.join(fails)[:600]))); sys.exit(1 if fails else 0)
