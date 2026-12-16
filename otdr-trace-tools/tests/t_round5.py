"""OTDR Trace Tools 2.5, Round 5: the Sort by ID report has two tabs, and the Columns box can leave columns out.
Run:  python3 otdr-trace-tools/tests/t_round5.py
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
    check('no page errors yet', not errs, errs)
    panel().locator('.pv').click(); pg.wait_for_function("()=>document.querySelector('main > div:not([hidden]) .rep').innerText.includes('No usable ID')")
    tabs = pg.eval_on_selector_all('main > div:not([hidden]) .rep .tt-tab', 'a=>a.map(x=>x.textContent.trim())')
    check('the Sort by ID report has two tabs: what it would do, and the things to check', len(tabs) == 2 and tabs[0] == 'What it would do' and tabs[1].startswith('Things to check ('), tabs)
    rep = panel().locator('.rep')
    check('What it would do is open first and shows the folders it would make and the files with no usable ID', 'Folders it would make' in rep.locator('.tt-pane:not([hidden])').inner_text() and 'No usable ID' in rep.locator('.tt-pane:not([hidden])').inner_text())
    check('the report is not a scroll box inside a scroll box (the tabs stay put)', pg.evaluate("()=>getComputedStyle(document.querySelector('main > div:not([hidden]) .rep')).overflowY") == 'visible')
    rep.locator('.tt-tab').nth(1).click(); pg.wait_for_timeout(150)
    txt = rep.locator('.tt-pane:not([hidden])').inner_text()
    check('Things to check lists the files whose serial number came from the file name', 'Other things to know' in txt and 'Folders it would make' not in txt, txt[:300])
    check('the Things to check count matches', tabs[1] == 'Things to check (2)', tabs)
    pg.keyboard.press('ArrowLeft'); check('the arrow keys switch tabs', 'Folders it would make' in rep.locator('.tt-pane:not([hidden])').inner_text())
    # ---- the Columns box on the plan
    cb = panel().locator('.tt-cols').first
    check('the Columns button is there and says nothing is left out', cb.inner_text() == 'Columns…', cb.inner_text())
    cb.click(); pg.wait_for_timeout(200)
    names = pg.eval_on_selector_all('.tt-colbox .tt-colrow .nm', 'a=>a.map(x=>x.textContent)')
    check('the Columns box has a tick box on every plan column', len(names) == 14 and pg.locator('.tt-colbox input.on:checked').count() == 14, names)
    pg.uncheck('.tt-colbox input[aria-label="Save the column Notes"]'); pg.uncheck('.tt-colbox input[aria-label="Save the column Size (bytes)"]'); pg.click('.tt-colbox .ok'); pg.wait_for_timeout(200)
    check('the button now says two are left out', cb.inner_text() == 'Columns… (2 left out)', cb.inner_text())
    with pg.expect_download() as d: panel().locator('.pc').click()
    path = saved(d.value); first = open(path, encoding='utf-8-sig').read().splitlines()[0]
    check('the saved plan leaves them out and keeps the rest', 'Notes' not in first and 'Size (bytes)' not in first and first.startswith('What happens,Goes to folder,File name'), first)
    cb.click(); pg.wait_for_timeout(200); pg.click('.tt-colbox .rs'); pg.click('.tt-colbox .ok'); pg.wait_for_timeout(200)
    check('Standard columns brings them back', cb.inner_text() == 'Columns…')
    with pg.expect_download() as d: panel().locator('.pc').click()
    first = open(saved(d.value), encoding='utf-8-sig').read().splitlines()[0]
    check('and the saved plan has every column again', 'Notes' in first and 'Size (bytes)' in first, first)
    check('no page errors', not errs, errs)
    b.close()
print('\nFAILED %d' % fails if fails else '\nALL PASS'); sys.exit(1 if fails else 0)
