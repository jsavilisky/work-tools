"""Round 3 for Date Folder Creator 2.4 and Duplicate Finder 2.4: what happens to skipped files, and the Excel log that says why.
Run:  python3 folder-tools/tests/t_round3.py     All data is made up (a stand-in folder in the browser's private file store)."""
import glob, io, os, re, sys, tempfile
import openpyxl
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def newest(pat):
    f = glob.glob(ROOT + '/' + pat); key = lambda p: tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.')); return sorted(f, key=key)[-1]
DFC = open(newest('programs/Date_Folder_Creator_v*.html'), encoding='utf-8').read()
DUP = open(newest('programs/Duplicate_Finder_v*.html'), encoding='utf-8').read()
fails = 0
def check(*a):
    global fails
    a = list(a) + [''] * (3 - len(a))
    ok, what, extra = (a[0], a[1], a[2]) if isinstance(a[0], bool) else (a[1], a[0], a[2])
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:700]), flush=True)
    if not ok: fails += 1
TMP = tempfile.mkdtemp()
def saved(d):
    p = os.path.join(TMP, d.suggested_filename); d.save_as(p); return p
STUB = "window.showDirectoryPicker=async()=>{let d=await navigator.storage.getDirectory();return d.getDirectoryHandle(window.__pick||'r3',{create:true})}"
MAKE = """async([name,files])=>{const r=await navigator.storage.getDirectory();try{await r.removeEntry(name,{recursive:true})}catch(e){}const d=await r.getDirectoryHandle(name,{create:true});
  for(const[p,t]of Object.entries(files)){const ps=p.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(t);await w.close()}}"""
SNAP = """async(name)=>{const out={};let d=await navigator.storage.getDirectory();try{d=await d.getDirectoryHandle(name)}catch{return out}const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory'){out[p+n+'/']=0;await w(h,p+n+'/')}else out[p+n]=(await h.getFile()).size}};await w(d,'');return out}"""
GETB = """async([name,path])=>{let d=await navigator.storage.getDirectory();d=await d.getDirectoryHandle(name);const ps=path.split('/');for(const s of ps.slice(0,-1))d=await d.getDirectoryHandle(s);return Array.from(new Uint8Array(await(await(await d.getFileHandle(ps[ps.length-1])).getFile()).arrayBuffer()))}"""

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 900})
    def page(html, url):
        pg = ctx.new_page(); errs = []; dls = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('dialog', lambda d: d.accept()); pg.on('download', lambda d: dls.append(d))
        pg.route(url, lambda r: r.fulfill(body=html, content_type='text/html')); pg.add_init_script(STUB); pg.goto(url); pg.wait_for_timeout(400)
        return pg, errs, dls

    # =================== Date Folder Creator: folders that could not be made are listed in an Excel log
    pg, errs, dls = page(DFC, 'http://localhost/dfc.html')
    pg.evaluate(MAKE, ['dfc3', {'2026': 'I am a file, not a folder'}]); pg.evaluate("window.__pick='dfc3'")
    check(pg.locator('#nm .tt-skip').count() == 1 and pg.locator('#nm .tt-skip select').is_hidden(), 'Date Folder Creator: a log-only skipped box (no folder choice, nothing to move)')
    pg.click('#pick'); pg.wait_for_function("()=>document.querySelector('#path').textContent.includes('dfc3')")
    pg.evaluate("""()=>{const f=(id,v)=>{const e=document.getElementById(id);if(e.type=='checkbox')e.checked=v;else e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))};for(const k of 'ymwd')f('lv-'+k,k=='y'||k=='m'||k=='d');f('d1','2026-11-29');f('d2','2026-12-02')}""")
    n0 = len(dls); pg.click('#go'); pg.wait_for_function("()=>/Finished/.test(document.querySelector('#sum').textContent)", timeout=30000); pg.wait_for_timeout(600)
    new = dls[n0:]; logs = [d for d in new if d.suggested_filename.startswith('Skipped_files_')]
    check(len(logs) == 1 and logs[0].suggested_filename.endswith('.xlsx'), 'Date Folder Creator: the skipped-folders log downloads (the usual .log.txt too)', [d.suggested_filename for d in new])
    ws = openpyxl.load_workbook(saved(logs[0]))['Skipped files']; rows = [list(r) for r in ws.iter_rows(values_only=True)]
    check(rows[0] == ['Folder', 'Inside', 'Why it was skipped', 'What was done', 'Now in'], 'Date Folder Creator: its own headings', rows[0])
    check(len(rows) == 2 and rows[1][0] == '2026' and rows[1][1] == 'dfc3' and rows[1][2].startswith('a file with this name is already there; the ') and 'inside it were skipped too' in rows[1][2] and rows[1][3] == 'Not made', 'Date Folder Creator: the folder that could not be made, with the reason', rows)
    check('1 folder skipped' in pg.inner_text('#log'), 'Date Folder Creator: the message says folder, not file', pg.inner_text('#log')[-300:])
    s = pg.evaluate(SNAP, 'dfc3'); check(list(s) == ['2026'], 'Date Folder Creator: the file that was in the way is untouched', s)
    # nothing skipped: no skipped log
    pg.evaluate(MAKE, ['dfc3', {}]); pg.click('#pick'); pg.wait_for_timeout(200); n0 = len(dls); pg.click('#go'); pg.wait_for_function("()=>/Finished/.test(document.querySelector('#sum').textContent)", timeout=30000); pg.wait_for_timeout(500)
    check(not [d for d in dls[n0:] if d.suggested_filename.startswith('Skipped_files_')], 'Date Folder Creator: when nothing is skipped, there is no skipped log', [d.suggested_filename for d in dls[n0:]])
    check(not errs, 'Date Folder Creator: no page errors', errs[:3])
    pg.close()

    # =================== Duplicate Finder
    pg, errs, dls = page(DUP, 'http://localhost/dup.html')
    R = lambda sel: pg.locator(sel)
    FILES = {'a/one.bin': 'S' * 3000, 'b/one.bin': 'S' * 3000, 'c/two.bin': 'T' * 3000, 'd/two.bin': 'T' * 3000, 'e/solo.bin': 'unique'}
    idle = lambda: pg.wait_for_function("()=>[...document.querySelectorAll('button[data-act]')].every(b=>!b.disabled)", timeout=60000)
    def start(mode, folder=None):
        pg.evaluate(MAKE, ['dup3', FILES]); pg.reload(); pg.wait_for_timeout(500); pg.evaluate("window.__pick='dup3'")
        R('.pick').click(); pg.wait_for_function("()=>document.querySelector('.dirName').textContent==='dup3'")
        R('.tt-skip select').select_option(mode)
        if folder is not None: R('.tt-skip input[aria-label="Name of the folder for skipped files"]').fill(folder)
        R('.go').click(); pg.wait_for_timeout(150); idle(); pg.wait_for_timeout(300)
    def change_then_move():
        pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory();let d=await r.getDirectoryHandle('dup3');d=await d.getDirectoryHandle('d');const w=await(await d.getFileHandle('two.bin')).createWritable();await w.write('X'.repeat(3500));await w.close()}""")
        n0 = len(dls); R('.mv').click(); pg.wait_for_timeout(150); idle(); pg.wait_for_timeout(500); return dls[n0:]
    start('put')
    check(R('.tt-skip').count() == 1 and R('.tt-skip select').input_value() == 'put', 'Duplicate Finder: the skipped-files box is there')
    new = change_then_move(); s = pg.evaluate(SNAP, 'dup3')
    names = [k for k in s if k.startswith('Skipped/') and k.endswith('.xlsx')]
    check('Skipped/d/two.bin' in s and 'd/two.bin' not in s and any('/one.bin' in k and k.startswith('Duplicates/') for k in s) and 'c/two.bin' in s and 'e/solo.bin' in s, 'Duplicate Finder: the file that changed after the comparison is moved into Skipped (keeping its folder); the real duplicate goes to Duplicates', sorted(s))
    check(len(names) == 1 and not [d for d in new if d.suggested_filename.startswith('Skipped_files_')], 'Duplicate Finder: the log is saved in the Skipped folder (no separate download)', (names, [d.suggested_filename for d in new]))
    path = os.path.join(TMP, 'dup_in.xlsx'); open(path, 'wb').write(bytes(pg.evaluate(GETB, ['dup3', names[0]]))); wb = openpyxl.load_workbook(path); rows = [list(r) for r in wb['Skipped files'].iter_rows(values_only=True)]
    check(rows[1] == ['two.bin', 'dup3/d', 'the file changed after the comparison, so it was not moved as a duplicate', 'Moved', 'Skipped/d/two.bin'], 'Duplicate Finder: log row', rows)
    check('1 file skipped. 1 moved into “Skipped”' in R('.log').inner_text(), 'Duplicate Finder: message', R('.log').inner_text()[-400:])
    check(any('SKIPPED FILES LOG' in open(saved(d), encoding='utf-8-sig').read() for d in new if d.suggested_filename.endswith('.log.txt')), 'Duplicate Finder: the usual log points to the skipped-files log')
    # the Skipped folder is not searched on the next Find
    R('.go').click(); pg.wait_for_timeout(150); idle(); pg.wait_for_timeout(300)
    check('Skipped/d/two.bin' in pg.evaluate(SNAP, 'dup3'), 'Duplicate Finder: a new search leaves the Skipped folder alone')
    # leave: the log downloads and the file stays
    start('leave'); new = change_then_move(); s = pg.evaluate(SNAP, 'dup3'); logs = [d for d in new if d.suggested_filename.startswith('Skipped_files_')]
    check('d/two.bin' in s and not any(k.startswith('Skipped') for k in s) and len(logs) == 1, 'Duplicate Finder (leave): the changed file stays, no Skipped folder, the log downloads', (sorted(s), [d.suggested_filename for d in new]))
    rows = [list(r) for r in openpyxl.load_workbook(saved(logs[0]))['Skipped files'].iter_rows(values_only=True)]
    check(rows[1][3] == 'Left where it is' and rows[1][0] == 'two.bin', 'Duplicate Finder (leave): log row says Left where it is', rows)
    # custom folder name
    start('put', 'Not moved'); new = change_then_move(); s = pg.evaluate(SNAP, 'dup3')
    check('Not moved/d/two.bin' in s, 'Duplicate Finder: a custom folder name is used', sorted(s))
    check(not errs, 'Duplicate Finder: no page errors', errs[:3])
    b.close()
print('\nALL PASS' if not fails else '\nFAILED: %d' % fails); sys.exit(1 if fails else 0)
