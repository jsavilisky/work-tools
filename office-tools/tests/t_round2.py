"""Round 2 (office programs): the Look button, file-name boxes, the Columns box and dropping a folder.  All data is made up.
Runs the real programs in headless Chrome.  A real folder dragged from Windows cannot be made here, so a folder in the browser's private file
system (OPFS) is dropped with a synthetic drop event - the same code path the browser's own drop uses (getAsFileSystemHandle)."""
import datetime as dt, functools, http.server, os, re, sys, threading, time
import openpyxl
from pw import *

fails = []
def check(name, cond, info=''):
    print(('PASS  ' if cond else 'FAIL  ') + name + (('   [' + str(info) + ']') if (info != '' and not cond) else ''))
    if not cond: fails.append(name)

D = 'data'; os.makedirs(D, exist_ok=True)
today = dt.date.today().isoformat()
# made-up lists for Compare Two Lists

def run_lc(pg):
    pg.locator('#srcA textarea').first.fill('K-100\nK-101\nK-102\nK-103'); pg.locator('#srcB textarea').first.fill('K-101\nK-103\nK-104')
    pg.click('#run'); pg.wait_for_timeout(600)
    pg.locator('#rtabs button', has_text='Only in A').click(); pg.wait_for_timeout(200)

with sync_playwright() as p:
    b = launch(p)
    ctx = b.new_context(accept_downloads=True, viewport={'width': 1300, 'height': 900}); pg = ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: d.accept())

    # ================= Look button =================
    pg.goto(url('List_Compare_v2.5.html')); pg.wait_for_timeout(400)
    th = pg.locator('header .tt-theme')
    check('Look button is in the header, once', th.count() == 1)
    check('Look starts on Auto, the page follows the computer', 'Auto' in th.inner_text() and pg.evaluate("document.documentElement.dataset.theme") is None, th.inner_text())
    bg_light = pg.evaluate("getComputedStyle(document.body).backgroundColor")
    th.click(); check('Look: first click = Light', pg.evaluate("document.documentElement.dataset.theme") == 'light')
    th.click(); check('Look: second click = Dark', pg.evaluate("document.documentElement.dataset.theme") == 'dark')
    bg_dark = pg.evaluate("getComputedStyle(document.body).backgroundColor")
    check('Dark changes the page colours', bg_dark != bg_light and bg_dark != 'rgb(255, 255, 255)', (bg_light, bg_dark))
    pg.reload(); pg.wait_for_timeout(300)
    check('Dark is remembered after reopening, and applied before the page shows', pg.evaluate("document.documentElement.dataset.theme") == 'dark')
    pg.locator('header .tt-theme').click()
    check('Look: third click = back to Auto', pg.evaluate("document.documentElement.dataset.theme") is None)
    # the computer's own dark setting is followed while on Auto
    pg2 = ctx.new_page(); pg2.emulate_media(color_scheme='dark'); pg2.goto(url('List_Compare_v2.5.html')); pg2.wait_for_timeout(300)
    check('On Auto the computer\'s dark setting is followed', pg2.evaluate("getComputedStyle(document.body).backgroundColor") == bg_dark, pg2.evaluate("getComputedStyle(document.body).backgroundColor"))
    pg2.close()

    # ================= Compare Two Lists: name box + Columns on the saved table =================
    pg.goto(url('List_Compare_v2.5.html')); pg.wait_for_timeout(300)
    run_lc(pg)
    bar = pg.locator('#resTable .savebar').first
    check('the saved-table bar has Download, Columns and a name box', bar.locator('button', has_text='Download').count() == 1 and bar.locator('button', has_text='Columns').count() == 1 and bar.locator('.tt-name input').count() == 1)
    first_btn = bar.locator('button:not(.tt-i)').first.inner_text()
    check('Download is still the first button in the bar', first_btn.strip() == 'Download', first_btn)
    nm = bar.locator('.tt-name input'); std = nm.input_value()
    check('the standard name has the program, the table and a {stamp}', 'List_Compare' in std and '{stamp}' in std, std)
    with pg.expect_download() as d: bar.locator('button', has_text='Download').click()
    fn0 = d.value.suggested_filename
    check('standard download name = program + table + date and time', re.fullmatch(r'List_Compare_.*_\d{8}_\d{6}\.xlsx', fn0) is not None, fn0)
    d.value.save_as(D + '/r2_std.xlsx')
    wb0 = openpyxl.load_workbook(D + '/r2_std.xlsx'); H0 = [c.value for c in wb0.worksheets[0][1]]
    nm.fill('Smith Rd lists')
    with pg.expect_download() as d: bar.locator('button', has_text='Download').click()
    check('typed name is used', d.value.suggested_filename == 'Smith Rd lists.xlsx', d.value.suggested_filename)
    bar.locator('select').select_option('csv')
    check('the name box follows the file type (.csv)', 'Smith Rd lists.csv' in bar.inner_text(), bar.inner_text()[:200])
    with pg.expect_download() as d: bar.locator('button', has_text='Download').click()
    check('CSV download uses the typed name', d.value.suggested_filename == 'Smith Rd lists.csv', d.value.suggested_filename)
    d.value.save_as(D + '/r2_std.csv'); csv0 = open(D + '/r2_std.csv', encoding='utf-8-sig').read().splitlines()[0]
    # Columns: move the last column to the top
    bar.locator('button', has_text='Columns').click(); pg.wait_for_timeout(200)
    dlg = pg.locator('.tt-colbox'); rows = dlg.locator('.tt-colrow')
    check('the Columns box lists every column of the table', rows.count() == len(H0), (rows.count(), H0))
    last = rows.nth(rows.count() - 1); names = [rows.nth(i).locator('.nm').inner_text() for i in range(rows.count())]
    for _ in range(rows.count() - 1): rows.nth(rows.count() - 1 - _).locator('button', has_text='▲').first.click() if rows.nth(rows.count() - 1 - _).locator('button', has_text='▲').count() else None
    names2 = [dlg.locator('.tt-colrow').nth(i).locator('.nm').inner_text() for i in range(dlg.locator('.tt-colrow').count())]
    check('the up arrow moved the last column to the top', names2[0] == names[-1] and names2[1:] == names[:-1], (names, names2))
    dlg.get_by_role('button', name='Done').click(); pg.wait_for_timeout(200)
    bar.locator('select').select_option('xlsx')
    with pg.expect_download() as d: bar.locator('button', has_text='Download').click()
    d.value.save_as(D + '/r2_ord.xlsx')
    wb1 = openpyxl.load_workbook(D + '/r2_ord.xlsx'); H1 = [c.value for c in wb1.worksheets[0][1]]
    check('Excel download has the new column order', H1 == [H0[-1]] + H0[:-1], (H0, H1))
    check('the data moved with its column (same rows)', wb1.worksheets[0].max_row == wb0.worksheets[0].max_row)
    bar.locator('select').select_option('csv')
    with pg.expect_download() as d: bar.locator('button', has_text='Download').click()
    d.value.save_as(D + '/r2_ord.csv'); csv1 = open(D + '/r2_ord.csv', encoding='utf-8-sig').read().splitlines()[0]
    check('CSV download has the new column order', csv1 != csv0 and csv1.split(',')[0].strip('"') == H0[-1], (csv0, csv1))
    # remembered after closing and reopening
    pg.reload(); pg.wait_for_timeout(300)
    run_lc(pg)
    bar = pg.locator('#resTable .savebar').first
    check('the typed name is remembered after reopening', bar.locator('.tt-name input').input_value() == 'Smith Rd lists', bar.locator('.tt-name input').input_value())
    with pg.expect_download() as d: bar.locator('button', has_text='Download').click()
    d.value.save_as(D + '/r2_ord2.xlsx')
    check('the column order is remembered after reopening', [c.value for c in openpyxl.load_workbook(D + '/r2_ord2.xlsx').worksheets[0][1]] == H1)
    # Standard order + Use the standard name put things back
    bar.locator('button', has_text='Columns').click(); pg.locator('.tt-colbox').get_by_role('button', name=re.compile('Standard columns')).click(); pg.wait_for_timeout(100)
    pg.locator('.tt-colbox').get_by_role('button', name='Done').click(); pg.wait_for_timeout(100)
    bar.locator('.tt-rs').click(); pg.wait_for_timeout(100)
    with pg.expect_download() as d: bar.locator('button', has_text='Download').click()
    d.value.save_as(D + '/r2_back.xlsx')
    check('Standard order puts the columns back', [c.value for c in openpyxl.load_workbook(D + '/r2_back.xlsx').worksheets[0][1]] == H0)
    check('Use the standard name puts the name back', re.fullmatch(r'List_Compare_.*_\d{8}_\d{6}\.xlsx', d.value.suggested_filename) is not None, d.value.suggested_filename)

    # ================= Excel Cleanup: name box =================
    pg.goto(url('Excel_Cleanup_v1.5.html')); pg.wait_for_timeout(300)
    check('Excel Cleanup: the name box starts as {file}_cleaned', pg.locator('#outName').input_value() == '{file}_cleaned', pg.locator('#outName').input_value())
    pg.locator('input[type=file]').first.set_input_files(D + '/clean.xlsx'); pg.wait_for_timeout(700)
    check('Excel Cleanup: the line under the box says what the file will be called', re.search(r'Saves as clean_cleaned\.(xlsx|csv)', pg.inner_text('body')) is not None)
    pg.locator('#outName').fill('Cleaned {date}'); pg.wait_for_timeout(100)
    check('Excel Cleanup: {date} is shown filled in', ('Cleaned ' + today) in pg.inner_text('body'))
    pg.reload(); pg.wait_for_timeout(300)
    check('Excel Cleanup: the name is remembered', pg.locator('#outName').input_value() == 'Cleaned {date}')
    pg.locator('#outName').fill('{file}_cleaned')

    # ================= dropping a folder (OPFS folder + synthetic drop) =================
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *x: None}), directory=PROGRAMS))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    pg.goto('http://127.0.0.1:%d/%s' % (srv.server_address[1], os.path.basename(url('List_Compare_v2.5.html')))); pg.wait_for_timeout(300)
    pg.get_by_role('button', name='Check a folder against a list (Expected vs Actual)').click()
    made = pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory();try{await r.removeEntry('r2drop',{recursive:true})}catch(e){}
      const d=await r.getDirectoryHandle('r2drop',{create:true});const s=await d.getDirectoryHandle('inner',{create:true});
      for(const [dir,n] of [[d,'K-100.pdf'],[d,'K-101.pdf'],[s,'K-102.pdf']]){const fh=await dir.getFileHandle(n,{create:true});const w=await fh.createWritable();await w.write('x');await w.close()}
      window.__dropDir=d;return true}""")
    pg.evaluate("""()=>{const z=document.querySelector('#folderSlot .drop');const dt={files:[],types:['Files'],items:[{kind:'file',getAsFileSystemHandle:()=>Promise.resolve(window.__dropDir)}],dropEffect:'copy'};
      const e=new Event('drop',{bubbles:true,cancelable:true});e.dataTransfer=dt;z.dispatchEvent(e)}""")
    pg.wait_for_timeout(1200)
    info = pg.inner_text('#folderInfo')
    check('dropping a folder reads it, including the folder inside it (3 files, 2 folders)', 'r2drop' in info and '3 files' in info and '2 folders' in info, info)
    # a dropped single file in a folder-only box gives a plain message, nothing breaks
    pg.evaluate("""()=>{const z=document.querySelector('#folderSlot .drop');const f=new File(['x'],'a.txt');const dt=new DataTransfer();dt.items.add(f);
      const e=new DragEvent('drop',{bubbles:true,cancelable:true,dataTransfer:dt});z.dispatchEvent(e)}""")
    pg.wait_for_timeout(500)
    check('no page errors', not errs, errs[:3])
    b.close()
print('\n%d FAILED: %s' % (len(fails), '; '.join(fails)) if fails else '\nALL PASS')
sys.exit(1 if fails else 0)
