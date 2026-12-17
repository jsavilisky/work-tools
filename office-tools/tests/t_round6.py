"""Round 6: choose the columns of the merged file, the split files and the cleaned file before downloading (Workbook Merge and Split, Excel Cleanup).  All data is made up."""
import csv, io, os, sys, zipfile
import openpyxl
from pw import *

fails = []
def check(name, cond, info=''):
    print(('PASS  ' if cond else 'FAIL  ') + name + (('   [' + str(info) + ']') if (info != '' and not cond) else ''))
    if not cond: fails.append(name)

D = 'data'; os.makedirs(D, exist_ok=True)
MA, MB, SI, CL = D + '/r6_a.csv', D + '/r6_b.csv', D + '/r6_split.csv', D + '/r6_clean.xlsx'
with open(MA, 'w', newline='', encoding='utf-8') as f: csv.writer(f).writerows([['Cable', 'Tech', 'Note'], ['C1', 'Al', 'x'], ['C2', 'Bo', 'y']])
with open(MB, 'w', newline='', encoding='utf-8') as f: csv.writer(f).writerows([['Cable', 'Note', 'Extra'], ['C3', 'z', 'e1']])
with open(SI, 'w', newline='', encoding='utf-8') as f: csv.writer(f).writerows([['Region', 'Cable', 'Tech', 'Note'], ['N', 'C1', 'Al', 'a'], ['N', 'C2', 'Bo', 'b'], ['S', 'C3', 'Cy', 'c'], ['S', 'C4', 'Di', 'd']])
wb = openpyxl.Workbook(); w1 = wb.active; w1.title = 'One'
for r in [['Cable', 'Tech', 'Note'], ['  c1 ', 'Al', 'x'], ['C2', ' Bo', 'y'], ['c3', 'Cy', 'z']]: w1.append(r)
w2 = wb.create_sheet('Two')
for r in [['Cable', 'Qty'], ['  q1', 5], ['Q2 ', 6]]: w2.append(r)
wb.save(CL)

def items(pg, root): return pg.eval_on_selector_all(root + ' .pk-item', 'a => a.map(x => x.textContent.replace(/\\s+/g, " ").trim())')
def heads(pg, root): return pg.eval_on_selector_all(root + ' table.t th', 'a => a.map(x => x.textContent)')
def untick(pg, root, name): pg.locator(root + ' .pk-item', has_text=name).locator('input').uncheck()
def tick(pg, root, name): pg.locator(root + ' .pk-item', has_text=name).locator('input').check()

with sync_playwright() as p:
    b = launch(p); ctx = b.new_context(accept_downloads=True, viewport={'width': 1300, 'height': 900}); pg = ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and '404' not in m.text else None)
    pg.on('dialog', lambda d: d.accept())
    got = []; pg.on('download', lambda d: got.append(d))
    def save(click, name, wait=900):
        n = len(got); pg.click(click); pg.wait_for_timeout(wait)
        assert len(got) > n, 'no download for ' + click
        path = D + '/' + name; got[n].save_as(path); return path

    # ================= Workbook Merge and Split: merge =================
    pg.goto(url('Workbook_Merge_and_Split_v1.6.html')); pg.wait_for_timeout(300)
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(300)
    pg.locator('#mDropFiles input[type=file]').set_input_files([MA, MB]); pg.wait_for_timeout(400)
    pg.uncheck('#autoLog'); pg.click('#mRun'); pg.wait_for_timeout(900)
    check('the merge result has two tabs, the first is Preview and columns', pg.evaluate("[...document.querySelectorAll('#mRes .tt-tab')].map(b => b.textContent.trim())") == ['Preview and columns', 'Merge report'])
    check('the column list shows every merged column with its letter', items(pg, '#mPick') == ['A Source file', 'B Source sheet', 'C Cable', 'D Tech', 'E Note', 'F Extra'], items(pg, '#mPick'))
    check('every column starts ticked and the note says so', pg.locator('#mPick .pk-item input:checked').count() == 6 and 'All 6 columns' in pg.inner_text('#mPick .pk-note'), pg.inner_text('#mPick .pk-note'))
    check('the preview shows the first rows with every column', heads(pg, '#mPick') == ['Source file', 'Source sheet', 'Cable', 'Tech', 'Note', 'Extra'] and pg.locator('#mPick table.t tbody tr').count() == 3, heads(pg, '#mPick'))
    check('no warning above the tabs while nothing is left out', pg.inner_text('#mPickNote').strip() == '')
    untick(pg, '#mPick', 'Source file'); untick(pg, '#mPick', 'Source sheet')
    check('unticking says how many are left out', '4 of 6 columns' in pg.inner_text('#mPick .pk-note') and '2 left out' in pg.inner_text('#mPick .pk-note'), pg.inner_text('#mPick .pk-note'))
    check('the left-out columns are gone from the preview', heads(pg, '#mPick') == ['Cable', 'Tech', 'Note', 'Extra'], heads(pg, '#mPick'))
    check('a note above the tabs names the columns that will be left out', 'Source file, Source sheet' in pg.inner_text('#mPickNote'), pg.inner_text('#mPickNote'))
    check('the tab label counts them', pg.evaluate("document.querySelector('#mRes .tt-tab').textContent.trim()") == 'Preview and columns (2 left out)')
    path = save('#mDl', 'r6_merged.xlsx'); ws = openpyxl.load_workbook(path).active; rows = [[c.value for c in r] for r in ws.iter_rows()]
    check('the merged Excel file has no Source file or Source sheet column', rows[0] == ['Cable', 'Tech', 'Note', 'Extra'] and len(rows) == 4 and rows[1][0] == 'C1', rows[:2])
    pg.select_option('#mFmt', 'csv'); pg.click('#mRun'); pg.wait_for_timeout(900); path = save('#mDl2', 'r6_merged.csv')
    rows = list(csv.reader(open(path, encoding='utf-8-sig', newline='')))
    check('the second Download button inside the result gives the same file as CSV', rows[0] == ['Cable', 'Tech', 'Note', 'Extra'] and len(rows) == 4, rows[:2])
    # you cannot leave out every column
    for nme in ('Cable', 'Tech', 'Note'): untick(pg, '#mPick', nme)
    pg.locator('#mPick .pk-item', has_text='Extra').locator('input').click()
    check('the last column cannot be unticked, and it says why', pg.locator('#mPick .pk-item', has_text='Extra').locator('input').is_checked() and 'At least one' in pg.inner_text('#mPick .pk-note'), pg.inner_text('#mPick .pk-note'))
    check('the preview still has that one column', heads(pg, '#mPick') == ['Extra'], heads(pg, '#mPick'))
    for nme in ('Cable', 'Tech', 'Note'): tick(pg, '#mPick', nme)
    # the run log says what was left out
    pg.check('#autoLog'); n = len(got); pg.click('#mDl'); pg.wait_for_timeout(1500)
    logd = [d for d in got[n:] if d.suggested_filename.endswith('_log.txt')]
    txt = open(logd[0].path(), encoding='utf-8-sig').read() if logd else ''
    check('the downloaded log lists the columns that were left out', 'Columns left out of the combined file' in txt and '2 left out: Source file, Source sheet' in txt, txt[-300:])
    pg.uncheck('#autoLog')
    # remembered by column name: reload, merge again, the same two stay out
    pg.reload(); pg.wait_for_timeout(300); pg.locator('#mDropFiles input[type=file]').set_input_files([MB]); pg.wait_for_timeout(400); pg.click('#mRun'); pg.wait_for_timeout(900)
    check('the same columns are left out next time (remembered by name), even for different files', pg.locator('#mPick .pk-item input:checked').count() == 3 and heads(pg, '#mPick') == ['Cable', 'Note', 'Extra'], (items(pg, '#mPick'), heads(pg, '#mPick')))
    check('the warning above the tabs shows on its own', 'Source file, Source sheet' in pg.inner_text('#mPickNote'))
    pg.click('#mPick button:has-text("Tick all")')
    check('Tick all puts every column back', pg.locator('#mPick .pk-item input:checked').count() == 5 and pg.inner_text('#mPickNote').strip() == '', pg.inner_text('#mPick .pk-note'))
    pg.reload(); pg.wait_for_timeout(300); pg.locator('#mDropFiles input[type=file]').set_input_files([MB]); pg.wait_for_timeout(400); pg.click('#mRun'); pg.wait_for_timeout(900)
    check('after Tick all, the next run starts with everything ticked', pg.locator('#mPick .pk-item input:checked').count() == 5)
    # a merge with no header row: the columns have no names, so nothing is remembered
    pg.uncheck('#mHdr'); pg.click('#mRun'); pg.wait_for_timeout(900)
    check('with no header row the Source columns are still remembered by name', 'remembered by column name' in pg.inner_text('#mPick .muted'), pg.inner_text('#mPick .muted'))
    pg.uncheck('#mSrc'); pg.click('#mRun'); pg.wait_for_timeout(900)
    check('with no header row and no Source columns the list says it is not remembered', 'not remembered' in pg.inner_text('#mPick .muted') and items(pg, '#mPick')[0] == 'A Column A', (pg.inner_text('#mPick .muted'), items(pg, '#mPick')))
    untick(pg, '#mPick', 'Column C'); pg.reload(); pg.wait_for_timeout(300); pg.locator('#mDropFiles input[type=file]').set_input_files([MB]); pg.wait_for_timeout(400); pg.uncheck('#mHdr'); pg.uncheck('#mSrc'); pg.click('#mRun'); pg.wait_for_timeout(900)
    check('a choice made on a sheet with no header names is not carried over', pg.locator('#mPick .pk-item input:checked').count() == pg.locator('#mPick .pk-item').count(), items(pg, '#mPick'))
    pg.click('#mRes .tt-tab:has-text("Merge report")'); check('the Merge report is still there on its own tab', pg.locator('#mTable table.t').count() == 1 and pg.locator('#mPick').is_hidden())

    # ================= Workbook Merge and Split: split =================
    pg.goto(url('Workbook_Merge_and_Split_v1.6.html')); pg.wait_for_timeout(300)
    pg.get_by_role('button', name='Split a workbook').click()
    pg.locator('#sSrc input[type=file]').set_input_files(SI); pg.wait_for_timeout(500)
    pg.select_option('#sFmt', 'csv'); pg.uncheck('#autoLog'); pg.click('#sRun'); pg.wait_for_timeout(900)
    check('the split result has Preview and columns first, then Groups', pg.evaluate("[...document.querySelectorAll('#sRes .tt-tab')].map(b => b.textContent.trim())") == ['Preview and columns', 'Groups'])
    check('the column list shows the columns of the workbook being split', items(pg, '#sPick') == ['A Region', 'B Cable', 'C Tech', 'D Note'], items(pg, '#sPick'))
    check('the preview shows the first rows of the first group', pg.locator('#sPick table.t tbody tr').count() == 2 and heads(pg, '#sPick') == ['Region', 'Cable', 'Tech', 'Note'])
    untick(pg, '#sPick', 'Tech')
    check('the preview drops the column and the note names it', heads(pg, '#sPick') == ['Region', 'Cable', 'Note'] and 'Tech' in pg.inner_text('#sPickNote'), pg.inner_text('#sPickNote'))
    path = save('#sDl2', 'r6_split.zip'); z = zipfile.ZipFile(path); names = sorted(z.namelist())
    check('the zip holds one file per group plus the log', names == ['N.csv', 'S.csv', '_split_log.txt'], names)
    ok = True
    for nme, first in (('N.csv', 'C1'), ('S.csv', 'C3')):
        r = list(csv.reader(io.StringIO(z.read(nme).decode('utf-8-sig'))))
        ok = ok and r[0] == ['Region', 'Cable', 'Note'] and len(r) == 3 and r[1][1] == first
    check('every split file is missing the column that was left out', ok)
    lg = z.read('_split_log.txt').decode('utf-8-sig')
    check('the log inside the zip says which column was left out', 'Columns left out of the split files' in lg and '1 left out: Tech' in lg, lg[-300:])
    # one workbook, a sheet per group
    pg.select_option('#sOutMode', 'sheets'); pg.click('#sRun'); pg.wait_for_timeout(900)
    check('the choice is still in place on the next split', heads(pg, '#sPick') == ['Region', 'Cable', 'Note'])
    path = save('#sDl', 'r6_split.xlsx'); wbk = openpyxl.load_workbook(path)
    check('the one-workbook option leaves the column out of every sheet too', wbk.sheetnames == ['Index', 'N', 'S'] and [c.value for c in wbk['N'][1]] == ['Region', 'Cable', 'Note'] and [c.value for c in wbk['S'][1]] == ['Region', 'Cable', 'Note'], wbk.sheetnames)
    check('the Index sheet is untouched', [c.value for c in wbk['Index'][1]] == ['Sheet', 'Value', 'Rows'])
    # cut into pieces, with no column left out
    pg.click('#sPick button:has-text("Tick all")'); pg.check('#sByN'); pg.fill('#sN', '3'); pg.select_option('#sOutMode', 'zip'); pg.click('#sRun'); pg.wait_for_timeout(900)
    path = save('#sDl', 'r6_split_n.zip'); z = zipfile.ZipFile(path); r = list(csv.reader(io.StringIO(z.read([n for n in z.namelist() if n.endswith('.csv')][0]).decode('utf-8-sig'))))
    check('with nothing left out the split files have every column', r[0] == ['Region', 'Cable', 'Tech', 'Note'], r[:1])

    # ================= Excel Cleanup =================
    pg.goto(url('Excel_Cleanup_v1.8.html')); pg.wait_for_timeout(300)
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(300)
    pg.locator('#loadSlot input[type=file]').set_input_files(CL); pg.wait_for_timeout(600); pg.uncheck('#autoLog')
    pg.click('#run'); pg.wait_for_timeout(900)
    t = pg.evaluate("[...document.querySelectorAll('#resCard .tt-tab')].map(b => b.textContent.trim())")
    check('the cleanup result still has two tabs, the second is Preview and columns', len(t) == 2 and t[0].startswith('What changed') and t[1] == 'Preview and columns', t)
    pg.click('#resCard .tt-tab:has-text("Preview")')
    check('with two cleaned sheets there is a sheet choice', pg.locator('#pickSheetRow').is_visible() and pg.eval_on_selector_all('#pickSheet option', 'a => a.map(x => x.textContent)') == ['One', 'Two'])
    check('the column list shows the columns of the first sheet', items(pg, '#pick') == ['A Cable', 'B Tech', 'C Note'], items(pg, '#pick'))
    untick(pg, '#pick', 'Note')
    check('the preview below loses the column and the table is the cleaned sheet', pg.eval_on_selector_all('#preview table.t th', 'a => a.map(x => x.textContent)') == ['A', 'B'] and 'c1' in pg.inner_text('#preview tbody').lower(), pg.inner_text('#preview tbody')[:80])
    check('the note above the tabs names the sheet and the column', 'One: Note' in pg.inner_text('#pickNote'), pg.inner_text('#pickNote'))
    check('the tab label counts it', pg.evaluate("document.querySelectorAll('#resCard .tt-tab')[1].textContent.trim()") == 'Preview and columns (1 left out)')
    pg.select_option('#pickSheet', label='Two')
    check('the second sheet has its own columns, none left out', items(pg, '#pick') == ['A Cable', 'B Qty'] and pg.locator('#pick .pk-item input:checked').count() == 2, items(pg, '#pick'))
    check('the preview shows the second sheet', 'q1' in pg.inner_text('#preview tbody').lower())
    path = save('#dlBtn2', 'r6_clean_out.xlsx'); wbk = openpyxl.load_workbook(path)
    r1 = [[c.value for c in r] for r in wbk['One'].iter_rows()]; r2 = [[c.value for c in r] for r in wbk['Two'].iter_rows()]
    check('the cleaned Excel file is missing the left-out column on that sheet only', r1[0] == ['Cable', 'Tech'] and r1[1] == ['c1', 'Al'] and r2[0] == ['Cable', 'Qty'] and r2[1][0] == 'q1', (r1[:2], r2[:2]))
    check('the cleaning itself still happened (spaces trimmed)', r1[2][1] == 'Bo' and r2[2][0] == 'Q2', (r1, r2))
    # the saved copy of the preview follows the choice too
    pg.select_option('#pickSheet', label='One')
    # remembered by name: reload, run again
    pg.reload(); pg.wait_for_timeout(300); pg.locator('#loadSlot input[type=file]').set_input_files(CL); pg.wait_for_timeout(600); pg.uncheck('#autoLog'); pg.click('#run'); pg.wait_for_timeout(900)
    check('the column stays left out next time', 'One: Note' in pg.inner_text('#pickNote'), pg.inner_text('#pickNote'))
    pg.select_option('#outFmt', 'csv'); path = save('#dlBtn', 'r6_clean_out.csv'); rows = list(csv.reader(open(path, encoding='utf-8-sig', newline='')))
    check('the CSV download is missing it too', rows[0] == ['Cable', 'Tech'] and len(rows) == 4, rows[:2])
    pg.check('#autoLog'); n = len(got); pg.click('#dlBtn'); pg.wait_for_timeout(1500)
    logd = [d for d in got[n:] if d.suggested_filename.endswith('_log.txt')]; txt = open(logd[0].path(), encoding='utf-8-sig').read() if logd else ''
    check('the cleanup log lists the column that was left out', 'Columns left out of the cleaned file' in txt and 'Note' in txt.split('Columns left out of the cleaned file')[-1], txt[-200:])
    pg.uncheck('#autoLog')
    pg.click('#resCard .tt-tab:has-text("Preview")'); pg.click('#pick button:has-text("Tick all")')
    check('Tick all brings it back', pg.inner_text('#pickNote').strip() == '' and pg.eval_on_selector_all('#preview table.t th', 'a => a.length') == 3)
    # a sheet cleaned with no header row: letters, not remembered
    pg.uncheck('#hdr'); pg.click('#run'); pg.wait_for_timeout(900); pg.click('#resCard .tt-tab:has-text("Preview")')
    check('with no header row the columns are called Column A, B, ... and are not remembered', items(pg, '#pick')[0] == 'A Column A' and 'not remembered' in pg.inner_text('#pick .muted'), items(pg, '#pick'))

    check('no page errors in the whole run', not errs, errs[:3])
    b.close()
print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails)); sys.exit(1 if fails else 0)
