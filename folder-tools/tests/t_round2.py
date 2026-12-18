"""Round 2 for Date Folder Creator 2.3 and Duplicate Finder 2.3: file-name boxes, the Columns order, dropping a folder, the Look button.
Run:  python3 folder-tools/tests/t_round2.py     All data is made up.  A folder dragged from Windows cannot be made in the test browser,
so a folder in the browser's private file store is dropped with a synthetic drop event (the same code path as a real drop)."""
import csv, datetime as dt, glob, io, os, re, sys, tempfile
import openpyxl
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def newest(pat):
    f = glob.glob(ROOT + '/' + pat); key = lambda p: tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.')); return sorted(f, key=key)[-1]
DFC = open(newest('programs/Date_Folder_Creator_v*.html'), encoding='utf-8').read()
DUP = open(newest('programs/Duplicate_Finder_v*.html'), encoding='utf-8').read()
fails = 0
def check(ok, what, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:400]), flush=True)
    if not ok: fails += 1
TMP = tempfile.mkdtemp(); today = dt.date.today().isoformat()
def saved(d):
    p = os.path.join(TMP, d.suggested_filename); d.save_as(p); return p
STUB = "window.showDirectoryPicker=async()=>{let d=await navigator.storage.getDirectory();return d.getDirectoryHandle(window.__pick||'r2',{create:true})}"

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 900})
    def page(html, url):
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('dialog', lambda d: d.accept())
        pg.route(url, lambda r: r.fulfill(body=html, content_type='text/html')); pg.add_init_script(STUB); pg.goto(url); pg.wait_for_timeout(400)
        return pg, errs
    def look(pg, tag):
        th = pg.locator('header .tt-theme'); check(th.count() == 1, tag + ': Look button in the header once')
        th.click(); th.click(); check(pg.evaluate("document.documentElement.dataset.theme") == 'dark', tag + ': Look = Dark after two clicks')
        th.click(); check(pg.evaluate("document.documentElement.dataset.theme") is None, tag + ': Look = Auto after three clicks')

    # =================== Date Folder Creator ===================
    pg, errs = page(DFC, 'http://localhost/dfc.html')
    look(pg, 'Date Folder Creator')
    pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory();try{await r.removeEntry('dfc1',{recursive:true})}catch(e){}await r.getDirectoryHandle('dfc1',{create:true})}""")
    pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle('dfc1');const z=document.querySelector('#pick').closest('.card');
      const e=new Event('drop',{bubbles:true,cancelable:true});e.dataTransfer={files:[],types:['Files'],items:[{kind:'file',getAsFileSystemHandle:()=>Promise.resolve(d)}]};z.dispatchEvent(e)}""")
    pg.wait_for_function("()=>document.querySelector('#path').textContent.includes('dfc1')")
    check(True, 'Date Folder Creator: dropping a folder chooses it')
    pg.click('#pv'); pg.wait_for_selector('#svbar:not([hidden])'); pg.wait_for_timeout(300)
    check(pg.locator('#svbar .tt-name').count() == 1 and pg.locator('#nm .tt-name').count() == 2 and pg.locator('#svbar .tt-cols').count() == 1, 'Date Folder Creator: name boxes for the preview and the log (plus the skipped-folders log), and a Columns button')
    std = pg.input_value('#svbar .tt-name input[type=text]'); stdl = pg.input_value('#nm .tt-name input[type=text]')
    check(std.startswith('DateFolderCreator_v') and '{datetime}' in std and stdl == 'DateFolderCreator_{datetime}', 'Date Folder Creator: standard names', (std, stdl))
    with pg.expect_download() as d: pg.click('#svb')
    check(re.fullmatch(r'DateFolderCreator_v[\d.]+_preview_\d{4}-\d\d-\d\d_\d{6}\.xlsx', d.value.suggested_filename) is not None, 'Date Folder Creator: standard preview name is unchanged', d.value.suggested_filename)
    wb = openpyxl.load_workbook(saved(d.value)); rows0 = [list(r) for r in wb['Preview'].iter_rows(values_only=True)]; H0 = rows0[0]
    pg.fill('#svbar .tt-name input[type=text]', 'Dates {date}'); pg.select_option('#sf', 'c')
    with pg.expect_download() as d: pg.click('#svb')
    check(d.value.suggested_filename == 'Dates ' + today + '.csv', 'Date Folder Creator: typed name and the file type make the file name', d.value.suggested_filename)
    csv0 = list(csv.reader(io.StringIO(open(saved(d.value), 'rb').read().decode('utf-8-sig'))))
    pg.click('#svbar .tt-cols'); pg.wait_for_selector('.tt-colbox'); n = pg.locator('.tt-colbox .tt-colrow').count()
    check(n == len(H0), 'Date Folder Creator: the Columns box lists every column', (n, H0))
    for i in range(n - 1, 0, -1): pg.locator('.tt-colbox .tt-colrow').nth(i).locator('button').first.click()
    pg.get_by_role('button', name='Done').click(); pg.wait_for_timeout(150)
    pg.select_option('#sf', 'x')
    with pg.expect_download() as d: pg.click('#svb')
    wb = openpyxl.load_workbook(saved(d.value)); rows1 = [list(r) for r in wb['Preview'].iter_rows(values_only=True)]
    check(rows1[0] == [H0[-1]] + H0[:-1] and len(rows1) == len(rows0), 'Date Folder Creator: Excel preview has the new column order', rows1[0])
    check('Summary' in wb.sheetnames, 'Date Folder Creator: the Summary sheet is still there')
    pg.select_option('#sf', 'c')
    with pg.expect_download() as d: pg.click('#svb')
    c1 = list(csv.reader(io.StringIO(open(saved(d.value), 'rb').read().decode('utf-8-sig'))))
    check(c1[0] == [csv0[0][-1]] + csv0[0][:-1], 'Date Folder Creator: CSV preview has the new column order', c1[0])
    pg.reload(); pg.wait_for_timeout(400)
    check(pg.input_value('#svbar .tt-name input[type=text]') == 'Dates {date}', 'Date Folder Creator: the typed name is remembered after reopening')
    pg.fill('#nm .tt-name input[type=text]', 'Made folders {date}')
    pg.evaluate("window.__pick='dfc1'"); pg.click('#pick'); pg.wait_for_function("()=>document.querySelector('#path').textContent.includes('dfc1')")
    names = []; pg.on('download', lambda d: names.append(d.suggested_filename)); pg.click('#go'); pg.wait_for_timeout(3000)
    for _ in range(20):
        if any(n.endswith('.log.txt') for n in names): break
        pg.wait_for_timeout(500)
    check('Made folders ' + today + '.log.txt' in names, 'Date Folder Creator: the log file uses the typed name', names)
    check(not errs, 'Date Folder Creator: no page errors', errs[:3]); pg.close()

    # =================== Duplicate Finder ===================
    pg, errs = page(DUP, 'http://localhost/dup.html')
    look(pg, 'Duplicate Finder')
    pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory();try{await r.removeEntry('dup1',{recursive:true})}catch(e){}const d=await r.getDirectoryHandle('dup1',{create:true});
      for(const [n,t] of [['a.txt','same content'],['b.txt','same content'],['c.txt','different'],['d/e.txt','same content']]){let cur=d;const parts=n.split('/');for(const s of parts.slice(0,-1))cur=await cur.getDirectoryHandle(s,{create:true});
        const f=await cur.getFileHandle(parts[parts.length-1],{create:true});const w=await f.createWritable();await w.write(t);await w.close()}}""")
    pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle('dup1');const z=document.querySelector('.pick').closest('.card');
      const e=new Event('drop',{bubbles:true,cancelable:true});e.dataTransfer={files:[],types:['Files'],items:[{kind:'file',getAsFileSystemHandle:()=>Promise.resolve(d)}]};z.dispatchEvent(e)}""")
    pg.wait_for_function("()=>document.querySelector('.dirName').textContent==='dup1'")
    check(True, 'Duplicate Finder: dropping a folder chooses it')
    pg.click('.go'); pg.wait_for_timeout(500)
    pg.wait_for_function("()=>[...document.querySelectorAll('button[data-act]')].every(b=>!b.disabled)", timeout=60000)
    check(pg.locator('.nmrow .tt-name').count() == 2 and pg.locator('button.tt-cols').count() == 1, 'Duplicate Finder: name boxes for the list and the log, and a Columns button')
    nl = pg.locator('.nmrow .tt-name input[type=text]')
    check(nl.nth(0).input_value().startswith('DuplicateFinder_v') and '{datetime}' in nl.nth(0).input_value(), 'Duplicate Finder: standard name', nl.nth(0).input_value())
    with pg.expect_download() as d: pg.click('.dx')
    check(re.fullmatch(r'DuplicateFinder_v[\d.]+_\d{4}-\d\d-\d\d_\d{6}\.xlsx', d.value.suggested_filename) is not None, 'Duplicate Finder: standard list name unchanged', d.value.suggested_filename)
    wb = openpyxl.load_workbook(saved(d.value)); rows0 = [list(r) for r in wb['Duplicates'].iter_rows(values_only=True)]; H0 = rows0[0]
    check(len(rows0) >= 4, 'Duplicate Finder: three copies listed', len(rows0))
    nl.nth(0).fill('Dupes {date}'); pg.select_option('.sf', 'c')
    with pg.expect_download() as d: pg.click('.dx')
    check(d.value.suggested_filename == 'Dupes ' + today + '.csv', 'Duplicate Finder: typed name and type make the file name', d.value.suggested_filename)
    csv0 = list(csv.reader(io.StringIO(open(saved(d.value), 'rb').read().decode('utf-8-sig'))))
    pg.click('button.tt-cols'); pg.wait_for_selector('.tt-colbox'); n = pg.locator('.tt-colbox .tt-colrow').count()
    for i in range(n - 1, 0, -1): pg.locator('.tt-colbox .tt-colrow').nth(i).locator('button').first.click()
    pg.get_by_role('button', name='Done').click(); pg.wait_for_timeout(150)
    pg.select_option('.sf', 'x')
    with pg.expect_download() as d: pg.click('.dx')
    wb = openpyxl.load_workbook(saved(d.value)); rows1 = [list(r) for r in wb['Duplicates'].iter_rows(values_only=True)]
    check(rows1[0] == [H0[-1]] + H0[:-1] and len(rows1) == len(rows0), 'Duplicate Finder: Excel list has the new column order', rows1[0])
    pg.select_option('.sf', 'c')
    with pg.expect_download() as d: pg.click('.dx')
    c1 = list(csv.reader(io.StringIO(open(saved(d.value), 'rb').read().decode('utf-8-sig'))))
    check(c1[0] == [csv0[0][-1]] + csv0[0][:-1], 'Duplicate Finder: CSV has the new column order', c1[0])
    check(not errs, 'Duplicate Finder: no page errors', errs[:3]); pg.close()
    b.close()
print('\nALL PASS' if not fails else '\nFAILED: %d' % fails); sys.exit(1 if fails else 0)
