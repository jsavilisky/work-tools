"""OTDR Trace Tools 2.3, Round 2: file-name boxes, the Columns order, dropping a folder and the Look button.  Run:  python3 otdr-trace-tools/tests/t_round2.py
The files are made up (a few empty-ish .sor and .trc files named like real ones, so they land in the plan as files whose IDs come from the name).
A folder dragged from Windows cannot be made here, so a folder in the browser's private file store is dropped with a synthetic drop event."""
import csv, datetime as dt, glob, io, os, re, sys, tempfile
import openpyxl
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
FILE = sorted(glob.glob(ROOT + '/OTDR_Trace_Tools_v*.html'), key=vkey)[-1]
HTML = open(FILE, encoding='utf-8').read()
fails = 0
def check(ok, what, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:400]), flush=True)
    if not ok: fails += 1
TMP = tempfile.mkdtemp(); today = dt.date.today().isoformat()
def saved(d):
    p = os.path.join(TMP, d.suggested_filename); d.save_as(p); return p

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 900}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: d.accept())
    pg.route('http://localhost/otdr.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.showDirectoryPicker=async()=>{let d=await navigator.storage.getDirectory();return d.getDirectoryHandle('otdr1',{create:true})}")
    pg.goto('http://localhost/otdr.html'); pg.wait_for_timeout(500)
    pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory();try{await r.removeEntry('otdr1',{recursive:true})}catch(e){}const d=await r.getDirectoryHandle('otdr1',{create:true});const a=await d.getDirectoryHandle('a',{create:true});
      for(const n of ['39260002224-R133-C0022_1.sor','39260002224-R133-C0022_2.trc','39260002225-R133-C0023_1.sor']){const f=await a.getFileHandle(n,{create:true});const w=await f.createWritable();await w.write('not a real trace');await w.close()}}""")
    tabs = pg.locator('#tabs button')
    def tab(i): tabs.nth(i).click(); pg.wait_for_timeout(150)
    def panel(): return pg.locator('main > div:visible section').first
    # ---- Look
    th = pg.locator('header .tt-theme'); th.click(); th.click()
    check(pg.evaluate("document.documentElement.dataset.theme") == 'dark', 'Look button: Dark after two clicks')
    th.click(); check(pg.evaluate("document.documentElement.dataset.theme") is None, 'Look button: Auto after three clicks')
    # ---- every tab has its name boxes and a Columns button
    for i in range(4):
        tab(i)
        check(panel().locator('.nmrow .tt-name').count() == 2 and panel().locator('button.tt-cols').count() == 1, 'tab %d has a log-name box, a table-name box and a Columns button' % (i + 1))
    tab(0)
    inp = panel().locator('.nmrow .tt-name input[type=text]')
    check(inp.nth(0).input_value().startswith('OTDRTraceTools_SortbyID_') and inp.nth(1).input_value() == 'OTDR_{kind}_{datetime}', 'standard names on the Sort tab', [inp.nth(0).input_value(), inp.nth(1).input_value()])
    # ---- drop a folder on the Source card
    pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle('otdr1');
      const z=document.querySelector('main > div:not([hidden]) .pkSrc').closest('.card');const e=new Event('drop',{bubbles:true,cancelable:true});
      e.dataTransfer={files:[],types:['Files'],items:[{kind:'file',getAsFileSystemHandle:()=>Promise.resolve(d)}]};z.dispatchEvent(e)}""")
    pg.wait_for_function("()=>document.querySelector('main > div:not([hidden]) .srcName').textContent==='otdr1'")
    check(True, 'dropping a folder on the source box chooses it')
    panel().locator('.same').click(); pg.wait_for_timeout(150)
    def dl(sel):
        try:
            with pg.expect_download(timeout=20000) as d: panel().locator(sel).click()
        except Exception:
            print('LOG:', panel().locator('.log').inner_text()[-600:]); raise
        return d.value
    d = dl('.px'); fn = d.suggested_filename
    check(re.fullmatch(r'OTDR_SortPlan_\d{4}-\d\d-\d\d_\d{6}\.xlsx', fn) is not None, 'standard Excel plan name', fn)
    wb = openpyxl.load_workbook(saved(d)); rows0 = [list(r) for r in wb.worksheets[0].iter_rows(values_only=True)]; H0 = rows0[0]
    check(len(rows0) >= 4 and H0[0] == 'What happens', 'the plan has a header and one row per file', rows0[:2])
    inp.nth(1).fill('Plan {date}')
    d = dl('.pc'); check(d.suggested_filename == 'Plan ' + today + '.csv', 'typed name with {date} is used for CSV', d.suggested_filename)
    csv0 = list(csv.reader(io.StringIO(open(saved(d), 'rb').read().decode('utf-8-sig'))))
    d = dl('.pt'); check(d.suggested_filename == 'Plan ' + today + '.txt', 'and for text', d.suggested_filename)
    # ---- Columns
    panel().locator('button.tt-cols').click(); pg.wait_for_selector('.tt-colbox')
    n = pg.locator('.tt-colbox .tt-colrow').count()
    check(n == len(H0), 'the Columns box lists all %d columns' % len(H0), n)
    for i in range(n - 1, 0, -1): pg.locator('.tt-colbox .tt-colrow').nth(i).locator('button').first.click()
    pg.get_by_role('button', name='Done').click(); pg.wait_for_timeout(150)
    d = dl('.px'); wb = openpyxl.load_workbook(saved(d)); rows1 = [list(r) for r in wb.worksheets[0].iter_rows(values_only=True)]
    check(rows1[0] == [H0[-1]] + H0[:-1], 'Excel plan has the new column order', rows1[0])
    check(len(rows1) == len(rows0) and [r[-1] for r in rows0[1:]] == [r[0] for r in rows1[1:]], 'the data moved with its columns')
    d = dl('.pc'); c1 = list(csv.reader(io.StringIO(open(saved(d), 'rb').read().decode('utf-8-sig'))))
    check(c1[0] == [csv0[0][-1]] + csv0[0][:-1], 'CSV plan has the new column order', c1[0])
    # other tabs are not affected, and everything is remembered after a reload
    tab(3); inp2 = panel().locator('.nmrow .tt-name input[type=text]')
    check(inp2.nth(0).input_value().startswith('OTDRTraceTools_Rename_'), 'the Rename tab keeps its own standard log name', inp2.nth(0).input_value())
    pg.reload(); pg.wait_for_timeout(500); tab(0)
    check(panel().locator('.nmrow .tt-name input[type=text]').nth(1).input_value() == 'Plan {date}', 'the typed name is remembered after reopening')
    panel().locator('button.tt-cols').click(); pg.wait_for_selector('.tt-colbox')
    first = pg.locator('.tt-colbox .tt-colrow').first.locator('.nm').inner_text()
    check(first == H0[-1], 'the column order is remembered after reopening', first)
    pg.get_by_role('button', name=re.compile('Standard columns')).click(); pg.get_by_role('button', name='Done').click()
    check(not errs, 'no page errors', errs[:3])
    b.close()
print('\nALL PASS' if not fails else '\nFAILED: %d' % fails); sys.exit(1 if fails else 0)
