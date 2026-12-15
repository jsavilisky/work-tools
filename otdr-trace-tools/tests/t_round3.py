"""OTDR Trace Tools 2.4, Round 3: what happens to files with no usable ID (leave them, or put them in a Skipped folder) and the Excel log that says why.
Run:  python3 otdr-trace-tools/tests/t_round3.py
The files are made up: .sor and .trc files that are not real traces. Names that hold a serial number are sorted by name; the others have no usable ID."""
import glob, io, os, re, sys, tempfile
import openpyxl
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
FILE = sorted(glob.glob(ROOT + '/OTDR_Trace_Tools_v*.html'), key=vkey)[-1]
HTML = open(FILE, encoding='utf-8').read()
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

MAKE = """async(name)=>{const r=await navigator.storage.getDirectory();try{await r.removeEntry(name,{recursive:true})}catch(e){}const d=await r.getDirectoryHandle(name,{create:true});
  const put=async(p,t)=>{const ps=p.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(t);await w.close()};
  await put('a/39260002224-R133-C0022_1.sor','not a real trace 1');await put('a/39260002224-R133-C0022_2.trc','not a real trace 2');await put('a/junk.sor','junk');await put('b/notes.trc','notes');await put('b/deep/memo.sor','memo')}"""
SNAP = """async(name)=>{const out={};let d=await navigator.storage.getDirectory();try{d=await d.getDirectoryHandle(name)}catch{return out}const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory'){out[p+n+'/']=0;await w(h,p+n+'/')}else out[p+n]=(await h.getFile()).size}};await w(d,'');return out}"""
GETB = """async([name,path])=>{let d=await navigator.storage.getDirectory();d=await d.getDirectoryHandle(name);const ps=path.split('/');for(const s of ps.slice(0,-1))d=await d.getDirectoryHandle(s);return Array.from(new Uint8Array(await(await(await d.getFileHandle(ps[ps.length-1])).getFile()).arrayBuffer()))}"""

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 900}); pg = ctx.new_page(); errs = []; downloads = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: d.accept()); pg.on('download', lambda d: downloads.append(d))
    pg.route('http://localhost/otdr.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.showDirectoryPicker=async()=>{let d=await navigator.storage.getDirectory();return d.getDirectoryHandle('otdr3',{create:true})}")
    pg.goto('http://localhost/otdr.html'); pg.wait_for_timeout(500)
    def panel(): return pg.locator('main > div:visible section').first
    def start(mode='copy', skip=None, folder=None):
        pg.evaluate(MAKE, 'otdr3'); pg.reload(); pg.wait_for_timeout(500)
        panel().locator('.pkSrc').click(); pg.wait_for_function("()=>document.querySelector('main > div:not([hidden]) .srcName').textContent==='otdr3'")
        panel().locator('.same').click(); pg.wait_for_timeout(100)
        panel().locator('.mode').select_option(mode)
        if skip: panel().locator('.tt-skip select').select_option(skip)
        if folder is not None: panel().locator('.tt-skip input[aria-label="Name of the folder for skipped files"]').fill(folder)
    def go():
        n0 = len(downloads); panel().locator('.go').click()
        pg.wait_for_function("()=>/Finished:/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(300); return downloads[n0:]
    def inlog():
        s = pg.evaluate(SNAP, 'otdr3'); names = [k for k in s if k.startswith('Skipped/') and k.endswith('.xlsx')]
        if not names: return None, None
        path = os.path.join(TMP, 'in_%d.xlsx' % len(os.listdir(TMP))); open(path, 'wb').write(bytes(pg.evaluate(GETB, ['otdr3', names[0]])))
        wb = openpyxl.load_workbook(path); return [list(r) for r in wb['Skipped files'].iter_rows(values_only=True)], {r[0]: r[1] for r in wb['About this run'].iter_rows(min_row=2, values_only=True)}

    start()
    check(panel().locator('.tt-skip').count() == 1 and panel().locator('select.uns').count() == 0, 'Sort by ID: the skipped-files box replaces the old Unsorted choice')
    check(panel().locator('.tt-skip select').input_value() == 'put' and panel().locator('.tt-skip input[aria-label="Name of the folder for skipped files"]').input_value() == 'Skipped', 'it starts as "put them in a folder" called Skipped (as before, with Unsorted)')
    # preview words
    panel().locator('.pv').click(); pg.wait_for_function("()=>document.querySelector('main > div:not([hidden]) .rep').innerText.includes('No usable ID')"); rep = panel().locator('.rep').inner_text()
    check('the preview says where the files with no usable ID would go', 'No usable ID (would go to “Skipped”)' in rep and '→ Skipped/a' in rep and '→ Skipped/b' in rep and '→ Skipped/deep' in rep, rep[-700:])
    # ---- copy mode, put in Skipped
    new = go(); s = pg.evaluate(SNAP, 'otdr3'); rows, about = inlog()
    check('copy mode: files with no ID are COPIED into Skipped/<their folder>, originals stay', all(k in s for k in ['a/junk.sor', 'b/notes.trc', 'b/deep/memo.sor', 'Skipped/a/junk.sor', 'Skipped/b/notes.trc', 'Skipped/deep/memo.sor']), sorted(s))
    check('the files with a serial number are sorted into the ID folder', '39260002224-R133-C0022/39260002224-R133-C0022_1.sor' in s and '39260002224-R133-C0022/39260002224-R133-C0022_2.trc' in s, sorted(s))
    check('no separate Skipped_files download when the log is saved in the folder', not [d for d in new if d.suggested_filename.startswith('Skipped_files_')], [d.suggested_filename for d in new])
    byn = {r[0]: r for r in rows[1:]}
    check('log: one row per file with no usable ID, with the specific reason', set(byn) == {'junk.sor', 'notes.trc', 'memo.sor'} and 'can’t be read' in byn['junk.sor'][2] and 'no serial number' in byn['junk.sor'][2], rows)
    check('log: says Copied (the original stays) and where the copy is', byn['junk.sor'][3] == 'Copied (the original stays)' and byn['junk.sor'][4] == 'Skipped/a/junk.sor' and byn['junk.sor'][1] == 'otdr3/a' and byn['memo.sor'][1] == 'otdr3/b/deep' and byn['memo.sor'][4] == 'Skipped/deep/memo.sor', byn['junk.sor'])
    check('log: About sheet counts', about['Files skipped'] == 3 and about['Moved or copied into the folder'] == 3 and about['Tool'] == 'Sort by ID', about)
    check('on-screen message', '3 files skipped. 3 copied into “Skipped”' in panel().locator('.log').inner_text(), panel().locator('.log').inner_text()[-400:])
    check('the program log file says where the skipped files log is', any('SKIPPED FILES LOG' in open(saved(d), encoding='utf-8-sig').read() for d in new if d.suggested_filename.endswith('.log.txt')))
    # a second run does not re-read the Skipped folder
    panel().locator('.pv').click(); pg.wait_for_function("()=>document.querySelector('main > div:not([hidden]) .rep').innerText.includes('No usable ID')"); rep2 = panel().locator('.rep').inner_text()
    check('a new preview does not look inside the Skipped folder', rep2.count('junk.sor') == 1, rep2[-500:])

    # ---- move mode, custom name
    start('move', 'put', 'Not sorted'); new = go(); s = pg.evaluate(SNAP, 'otdr3')
    check('move mode: originals are removed after the copy is checked, files are in the custom folder', 'a/junk.sor' not in s and 'Not sorted/a/junk.sor' in s and 'Not sorted/b/notes.trc' in s and 'Not sorted/deep/memo.sor' in s and 'b/deep/memo.sor' not in s, sorted(s))
    names = [k for k in s if k.startswith('Not sorted/') and k.endswith('.xlsx')]
    check('the log is saved in the custom folder', len(names) == 1, sorted(s))
    path = os.path.join(TMP, 'mv.xlsx'); open(path, 'wb').write(bytes(pg.evaluate(GETB, ['otdr3', names[0]]))); rows = [list(r) for r in openpyxl.load_workbook(path)['Skipped files'].iter_rows(values_only=True)]
    check('log says Moved', all(r[3] == 'Moved' for r in rows[1:]) and len(rows) == 4, rows)

    # ---- leave them: nothing is added to the folder, the log downloads
    start('copy', 'leave'); new = go(); s = pg.evaluate(SNAP, 'otdr3')
    logs = [d for d in new if d.suggested_filename.startswith('Skipped_files_')]
    check('leave: no Skipped folder, the files stay where they are', not any(k.startswith('Skipped') for k in s) and 'a/junk.sor' in s, sorted(s))
    check('leave: the log downloads as an Excel file', len(logs) == 1 and logs[0].suggested_filename.endswith('.xlsx'), [d.suggested_filename for d in new])
    wb = openpyxl.load_workbook(saved(logs[0])); rows = [list(r) for r in wb['Skipped files'].iter_rows(values_only=True)]
    check('leave: rows say "Left where it is"', len(rows) == 4 and all(r[3] == 'Left where it is' for r in rows[1:]), rows)
    panel().locator('.pv').click()
    try: pg.wait_for_function("()=>document.querySelector('main > div:not([hidden]) .rep').innerText.includes('would be left where they are')", timeout=8000)
    except Exception: pass
    check('leave: the preview says they would be left where they are', 'would be left where they are' in panel().locator('.rep').inner_text())

    check('no page errors', not errs, errs[:3])
    b.close()
print('\nALL PASS' if not fails else '\nFAILED: %d' % fails); sys.exit(1 if fails else 0)
