"""Checks for the "better progress bar" and "save the table" features (List Compare, Excel Cleanup,
Workbook Merge and Split, PDF Merge and Split; always the newest build).  Unlike the older smoke tests, this one asserts.
Run:  python3 t_progress_save.py   (after gen_data.py has made data/)"""
import csv, io, re, sys, zipfile, openpyxl
from pw import *
fails = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + ((' | ' + str(extra)[:500]) if (extra and not ok) else ''))
    if not ok: fails.append(name)
def rd(d): return open(d.path(), 'rb').read()
def save(pg, root, fmt):
    """pick a format in the save bar above a table and click Download; returns (file name, bytes)"""
    pg.select_option(root + ' .savebar select', fmt)
    with pg.expect_download() as d: pg.click(root + ' .savebar button:not(.tt-i)')
    return d.value.suggested_filename, rd(d.value)
def text_rows(raw):
    L = raw.decode('utf-8-sig').split('\r\n'); return L, [l for l in L[6:] if l.strip()]

# a big ID list for the progress/Stop test
wb = openpyxl.Workbook(write_only=True); ws = wb.create_sheet('Data'); ws.append(['ID', 'Note'])
for i in range(1, 150001): ws.append([f'CBL-{i:06d}', ''])
wb.save('data/ids_big.xlsx')

with sync_playwright() as p:
    b = launch(p); ctx = b.new_context(accept_downloads=True); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)

    # ================= List Compare: save the whole table ==============
    pg.goto(url('List_Compare_v2.1.html'))
    V = lambda n: re.search(r'_v([\d.]+)\.html$', url(n)).group(1)
    check('List Compare title has its version', pg.title() == 'List Compare v' + V('List_Compare'), pg.title())
    A = [f'A-{i:04d}' for i in range(1, 3001)] + ['both-1', 'both-2']; B = ['both-1', 'both-2', 'only-b']
    pg.locator('#srcA textarea').fill('\n'.join(A)); pg.locator('#srcB textarea').fill('\n'.join(B)); pg.click('#run'); pg.wait_for_timeout(800)
    pg.locator('#rtabs button', has_text='Only in A').click()
    check('screen shows only the first 2,000 rows (with the note)', pg.locator('#resTable tbody tr').count() == 2000 and 'first 2,000 of 3,000' in pg.inner_text('#resTable'))
    check('save bar is above the table with Excel, CSV and Text', pg.eval_on_selector_all('#resTable .savebar option', "o=>o.map(x=>x.value+':'+x.textContent)") == ['xlsx:Excel (.xlsx)', 'csv:CSV (.csv)', 'txt:Text (.txt)'])
    fn, raw = save(pg, '#resTable', 'xlsx'); wb2 = openpyxl.load_workbook(io.BytesIO(raw)); w = wb2.active
    check('xlsx: all 3,000 rows (not 2,000), header bold + frozen, name has program and tab', re.fullmatch(r'List_Compare_Only_in_A_\d{8}_\d{6}\.xlsx', fn) is not None and w.max_row == 3001 and w['A1'].font.b and w.freeze_panes == 'A2' and [c.value for c in w[1]][:2] == ['Item (from A)', 'Where in A'], (fn, w.max_row))
    fn, raw = save(pg, '#resTable', 'csv'); cs = list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))
    check('csv: BOM, CRLF, all 3,000 rows', raw.startswith(b'\xef\xbb\xbf') and b'\r\n' in raw and len(cs) == 3001 and cs[1][0] == 'A-0001' and cs[-1][0] == 'A-3000', (len(cs), fn))
    fn, raw = save(pg, '#resTable', 'txt'); L, body = text_rows(raw)
    check('text: title with version, row count, aligned header, all 3,000 rows', fn.endswith('.txt') and L[0] == 'List Compare v' + V('List_Compare') + ' - Only in A' and L[2] == '3000 rows.' and len(body) == 3000 and body[0].startswith('A-0001'), (L[:4], len(body)))
    check('text: columns line up under the header', all(l.index('line ') == L[4].index('Where in A') for l in body[:50]) , (L[4], body[0]))
    check('save note says nothing was changed', 'Nothing was changed' in pg.inner_text('#resTable .savebar'))
    pg.locator('#rtabs button', has_text='In both').click(); fn, raw = save(pg, '#resTable', 'csv')
    check('another tab saves that tab (In both: 2 rows)', 'In_both' in fn and len(list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))) == 3, fn)

    # ================= Audit: percent, time left, Stop =================
    pg.get_by_role('button', name='Check a folder against a list (Expected vs Actual)').click()
    pg.locator('#srcList input[type=file]').set_input_files('data/ids_big.xlsx'); pg.wait_for_timeout(2500)
    pg.locator('#folderSlot input[type=file]').set_input_files('data/folder'); pg.wait_for_timeout(300)
    pg.select_option('#matchType', 'contains')
    pg.click('#aRun')
    seen = []
    for _ in range(300):
        pg.wait_for_timeout(100)
        t = pg.evaluate("()=>{const p=document.querySelector('#prog .pg');return p&&!p.hidden?p.querySelector('.pg-text').textContent:null}")
        if t and t not in seen: seen.append(t)
        if t and re.search(r'\d+%', t) and re.search(r'left$', t): break
        if t is None and seen: break
    print('  progress texts seen:', seen[-3:])
    check('progress shows "x of y", percent, and time left', any(re.fullmatch(r'Checking ID [\d,]+ of 150,000 · \d+% · about \d+ (s|min) left', x) for x in seen), seen[-3:])
    check('a Stop button is there and the bar has a width', pg.locator('#prog .pg-stop').is_visible() and pg.evaluate("()=>document.querySelector('#prog .bar i').style.width") not in ('', '0%'), pg.evaluate("()=>document.querySelector('#prog .bar i').style.width"))
    n0 = pg.evaluate("()=>document.querySelector('#aResCard').hidden")
    pg.click('#prog .pg-stop'); pg.wait_for_timeout(1500)
    eb = pg.inner_text('#errbar')
    check('Stop: a calm "Stopped. Nothing was saved or changed." note, not an error', 'Stopped. Nothing was saved or changed.' in eb and pg.get_attribute('#errbar', 'class') == 'errbar note' and not pg.get_attribute('#errbar', 'hidden'), (eb, pg.get_attribute('#errbar', 'class')))
    check('Stop: progress bar is hidden and no results were shown', pg.evaluate("()=>document.querySelector('#prog .pg').hidden") and pg.evaluate("()=>document.querySelector('#aResCard').hidden") == n0)
    # run again and let it finish
    pg.click('#aRun'); pg.wait_for_function("()=>!document.querySelector('#aResCard').hidden", timeout=180000); pg.wait_for_timeout(300)
    check('second run finishes, results shown, bar hidden again', pg.evaluate("()=>document.querySelector('#prog .pg').hidden") and '150,000\nIDs checked' in pg.inner_text('#aStats'), pg.inner_text('#aStats')[:80])
    pg.locator('#aRtabs button', has_text='Unmatched').click()
    check('Audit results table has a save bar too', pg.locator('#aResTable .savebar').count() == 1)
    fn, raw = save(pg, '#aResTable', 'csv'); check('audit: Unmatched files table saved (name carries the tab)', 'Unmatched_files' in fn and len(list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))) >= 2, fn)
    pg.locator('#aRtabs button', has_text='All IDs').click(); fn, raw = save(pg, '#aResTable', 'csv')
    n = len(list(csv.reader(io.StringIO(raw.decode('utf-8-sig')))))
    check('audit: All IDs table saved with every one of the 150,000 rows (screen shows 1,500)', n == 150001 and pg.locator('#aResTable tbody tr').count() == 1500, n)

    # ================= Excel Cleanup ===================================
    pg2 = ctx.new_page(); pg2.on('pageerror', lambda e: errs.append(str(e))); pg2.goto(url('Excel_Cleanup_v1.1.html'))
    wbc = openpyxl.Workbook(); wsc = wbc.active; wsc.title = 'Big'; wsc.append(['Name', 'Code'])
    for i in range(1, 301): wsc.append([f'  JOHN SMITH {i}  ', str(i)])
    wbc.save('data/clean_300.xlsx')
    pg2.locator('#loadSlot input[type=file]').set_input_files('data/clean_300.xlsx'); pg2.wait_for_timeout(600)
    pg2.select_option('#opCase', 'title'); pg2.check('#opNum'); pg2.check('#opBlankRows'); pg2.click('#run'); pg2.wait_for_timeout(800)
    check('Cleanup: both tables have a save bar', pg2.locator('#chgTable .savebar').count() == 1 and pg2.locator('#preview .savebar').count() == 1)
    fn, raw = save(pg2, '#chgTable', 'csv'); cs = list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))
    check('Cleanup: the changes list is saved with its 5 columns', cs[0] == ['Sheet', 'Cell', 'Before', 'After', 'What was done'] and len(cs) > 1 and 'Changes' in fn, (cs[:2], fn))
    nchg = pg2.locator('#chgTable tbody tr').count()
    pg2.get_by_role('tab', name='Preview').click(); fn, raw = save(pg2, '#preview', 'csv'); cs = list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))
    check('Cleanup: the cleaned-sheet preview saves the WHOLE cleaned sheet (header + 300 rows, cleaned), not only the 15 shown', pg2.locator('#preview tbody tr').count() <= 15 and len(cs) == 301 and cs[0] == ['Name', 'Code'] and cs[1][0] == 'John Smith 1' and cs[300][0] == 'John Smith 300', (len(cs), cs[:2]))
    pg2.close()

    # ================= Workbook Merge and Split ========================
    pg3 = ctx.new_page(); pg3.on('pageerror', lambda e: errs.append(str(e))); pg3.goto(url('Workbook_Merge_and_Split_v1.1.html'))
    pg3.locator('#mDropFiles input[type=file]').set_input_files(['data/m1.xlsx', 'data/m2.xlsx', 'data/m3.xlsx', 'data/m4.csv', 'data/bad.xlsx']); pg3.wait_for_timeout(300)
    pg3.click('#mRun'); pg3.wait_for_timeout(900)
    pg3.click('#mRes .tt-tab:has-text("Merge report")')   # v1.6: the report is on its own tab next to Preview and columns
    fn, raw = save(pg3, '#mTable', 'xlsx'); w = openpyxl.load_workbook(io.BytesIO(raw)).active
    check('Merge: report saved as Excel; one row per file/sheet plus header', [c.value for c in w[1]] == ['File', 'Sheet', 'Rows added', 'Notes'] and w.max_row - 1 == pg3.locator('#mTable tbody tr').count(), (w.max_row, pg3.locator('#mTable tbody tr').count()))
    fn, raw = save(pg3, '#mTable', 'txt'); L, body = text_rows(raw); check('Merge: report saved as text with the bad file listed', any('bad.xlsx' in l for l in body) and L[0].startswith('Workbook Merge and Split v' + V('Workbook_Merge_and_Split') + ' - Merge report'), L[:3])
    pg3.close()

    # ================= PDF Merge and Split =============================
    pg4 = ctx.new_page(); pg4.on('pageerror', lambda e: errs.append(str(e))); pg4.goto(url('PDF_Merge_and_Split_v1.1.html'))
    pg4.locator('#mDropFolder input[type=file]').set_input_files('data/pdfs'); pg4.wait_for_timeout(1500); pg4.click('#mRun'); pg4.wait_for_timeout(1500)
    fn, raw = save(pg4, '#mTable', 'csv'); cs = list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))
    check('PDF merge: outputs table saved as CSV', cs[0] == ['Output file', 'PDFs', 'Pages', 'Size'] and len(cs) >= 2, cs[:2])
    pg4.get_by_role('button', name='Split a PDF').click(); pg4.locator('#sDrop input[type=file]').set_input_files('data/ten.pdf'); pg4.wait_for_timeout(500)
    pg4.check('#sPer'); pg4.click('#sRun'); pg4.wait_for_timeout(1500)
    fn, raw = save(pg4, '#sTable', 'txt'); L, body = text_rows(raw)
    check('PDF split: every page-file listed in the saved text (10 PDFs)', len(body) == 10 and L[0].startswith('PDF Merge and Split v' + V('PDF_Merge_and_Split') + ' - Split outputs'), (L[:3], len(body)))
    check('no script errors in the whole run', not errs, errs)
    b.close()
print('\nFAILED: ' + ', '.join(fails) if fails else '\nALL PASSED'); sys.exit(1 if fails else 0)
