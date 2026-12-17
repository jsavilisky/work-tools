"""Round 5: leave out columns you do not need (the tick boxes in the Columns box), and the result tabs (Excel Cleanup, Test Time Averages).  All data is made up."""
import csv, os, sys
from pw import *

fails = []
def check(name, cond, info=''):
    print(('PASS  ' if cond else 'FAIL  ') + name + (('   [' + str(info) + ']') if (info != '' and not cond) else ''))
    if not cond: fails.append(name)

D = 'data'; os.makedirs(D, exist_ok=True)
SRC = D + '/r5_in.csv'
with open(SRC, 'w', newline='', encoding='utf-8') as f:
    csv.writer(f).writerows([['Cable', 'Note', 'Tech'], ['  r101  ', 'one', 'Al'], ['R102', ' two  words', 'Bo'], ['r103', 'three', 'Cy'], ['R104', 'ok', 'Dee']])
TT1 = D + '/r5_tta1.csv'; TT2 = D + '/r5_tta2.csv'
rows = [['Test Date', 'Test Time', 'Cable ID', 'Connector', 'Unit S/N'],
        ['2026-12-07', '15:00', 'C-001', 'LC-1', 'UNIT-A'], ['2026-12-07', '15:10', 'C-001', 'LC-2', 'UNIT-A'], ['2026-12-07', '15:40', 'C-002', 'LC-1', 'UNIT-A'], ['2026-12-07', '15:55', 'C-002', 'LC-2', 'UNIT-A']]
with open(TT1, 'w', newline='', encoding='utf-8') as f: csv.writer(f).writerows(rows)
with open(TT2, 'w', newline='', encoding='utf-8') as f: csv.writer(f).writerows(rows + [['2026-12-07', '09:00', 'C-101', 'LC-1', 'UNIT-B'], ['2026-12-07', '09:30', 'C-101', 'LC-2', 'UNIT-B']])

def tabs(pg, root):
    return pg.evaluate("r => [...document.querySelectorAll(r + ' .tt-tab')].filter(b => !b.hidden).map(b => b.textContent.trim())", root)

with sync_playwright() as p:
    b = launch(p); ctx = b.new_context(accept_downloads=True, viewport={'width': 1300, 'height': 900}); pg = ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and '404' not in m.text else None)
    pg.on('dialog', lambda d: d.accept())

    # ---------------- Excel Cleanup: the result has two tabs
    pg.goto(url('Excel_Cleanup_v1.8.html')); pg.wait_for_timeout(300)
    pg.locator('#loadSlot input[type=file]').set_input_files(SRC); pg.wait_for_timeout(500)
    pg.click('#run'); pg.wait_for_timeout(700)
    check('the result card shows after a run', pg.locator('#resCard').is_visible())
    t = tabs(pg, '#resCard'); check('the result has two tabs: What changed and Preview and columns', len(t) == 2 and t[0].startswith('What changed') and t[1] == 'Preview and columns', t)
    check('the tab label counts the changed cells', 'cell' in t[0], t)
    check('What changed is open first, Preview is hidden', pg.locator('#chgBox').is_visible() and pg.locator('#prevBox').is_hidden())
    check('the totals stay above the tabs (not inside them)', pg.evaluate("!document.querySelector('#resCard .tt-tabs').contains(document.querySelector('#stats'))") and pg.locator('#stats').is_visible())
    pg.click('#resCard .tt-tab:has-text("Preview")'); check('clicking Preview shows the preview and hides the changes', pg.locator('#prevBox').is_visible() and pg.locator('#chgBox').is_hidden() and pg.locator('#preview table').count() == 1)
    check('the selected tab says so for a screen reader', pg.get_attribute('#resCard .tt-tab.on', 'aria-selected') == 'true' and pg.get_attribute('#resCard .tt-tab.on', 'role') == 'tab')
    pg.keyboard.press('ArrowLeft'); check('the arrow keys move between the tabs', pg.locator('#chgBox').is_visible() and pg.locator('#prevBox').is_hidden())
    pg.click('#resCard .tt-tab:has-text("Preview")'); pg.click('#run'); pg.wait_for_timeout(700)
    check('a new run opens What changed again', pg.locator('#chgBox').is_visible())

    # ---------------- the Columns box: tick boxes
    heads = lambda: pg.eval_on_selector_all('#chgTable table.t th', 'a => a.map(x => x.textContent)')
    check('the What changed table starts with every column', heads() == ['Sheet', 'Cell', 'Before', 'After', 'What was done'], heads())
    check('the Columns button says nothing is left out to start with', pg.inner_text('#chgTable .tt-cols') == 'Columns…', pg.inner_text('#chgTable .tt-cols'))
    pg.click('#chgTable .tt-cols'); pg.wait_for_timeout(200)
    check('the Columns box opens with a tick box on every column, all ticked', pg.locator('.tt-colbox .tt-colrow input.on').count() == 5 and pg.locator('.tt-colbox .tt-colrow input.on:checked').count() == 5)
    check('the box says how many columns will be saved', 'All 5 columns will be saved' in pg.inner_text('.tt-colnote'), pg.inner_text('.tt-colnote'))
    pg.uncheck('.tt-colbox input[aria-label="Save the column Sheet"]')
    check('unticking a column says it is left out', '4 of 5 columns will be saved' in pg.inner_text('.tt-colnote') and pg.locator('.tt-colrow.off').count() == 1, pg.inner_text('.tt-colnote'))
    for l in ('Cell', 'Before', 'After', 'What was done'): pg.uncheck(f'.tt-colbox input[aria-label="Save the column {l}"]')
    check('you cannot leave out every column: Done is off and it says why', pg.is_disabled('.tt-colbox .ok') and 'at least one' in pg.inner_text('.tt-colnote'), pg.inner_text('.tt-colnote'))
    for l in ('Cell', 'Before', 'After', 'What was done'): pg.check(f'.tt-colbox input[aria-label="Save the column {l}"]')
    pg.click('.tt-colbox .ok'); pg.wait_for_timeout(300)
    check('the column that was left out is gone from the table on the screen', heads() == ['Cell', 'Before', 'After', 'What was done'], heads())
    check('the button says how many are left out', pg.inner_text('#chgTable .tt-cols') == 'Columns… (1 left out)', pg.inner_text('#chgTable .tt-cols'))
    pg.select_option('#chgTable select', 'csv')
    with pg.expect_download() as d: pg.click('#chgTable button:has-text("Download")')
    path = D + '/r5_chg.csv'; d.value.save_as(path); rows_ = list(csv.reader(open(path, encoding='utf-8-sig', newline='')))
    check('the saved CSV has no Sheet column', rows_[0] == ['Cell', 'Before', 'After', 'What was done'] and len(rows_) > 1, rows_[:2])
    # order and leaving out work together: move What was done to the top, then keep it left out
    pg.click('#chgTable .tt-cols'); pg.wait_for_timeout(200)
    for k in (4, 3, 2, 1): pg.locator('.tt-colbox .tt-colrow').nth(k).locator('button', has_text='▲').click()   # "What was done" goes to the top, one step at a time
    pg.click('.tt-colbox .ok'); pg.wait_for_timeout(300); pg.select_option('#chgTable select', 'csv')
    with pg.expect_download() as d: pg.click('#chgTable button:has-text("Download")')
    d.value.save_as(path); rows_ = list(csv.reader(open(path, encoding='utf-8-sig', newline='')))
    check('the saved file follows the new order and still leaves out Sheet', rows_[0][0] == 'What was done' and 'Sheet' not in rows_[0], rows_[0])
    # remembered after reopening the page
    pg.reload(); pg.wait_for_timeout(300); pg.locator('#loadSlot input[type=file]').set_input_files(SRC); pg.wait_for_timeout(500); pg.click('#run'); pg.wait_for_timeout(700)
    check('the choice is remembered after the page is opened again', 'Sheet' not in heads() and pg.inner_text('#chgTable .tt-cols') == 'Columns… (1 left out)', heads())
    pg.click('#chgTable .tt-cols'); pg.wait_for_timeout(200); pg.click('.tt-colbox .rs'); pg.click('.tt-colbox .ok'); pg.wait_for_timeout(300)
    check('Standard columns puts every column back, in the first order', heads() == ['Sheet', 'Cell', 'Before', 'After', 'What was done'] and pg.inner_text('#chgTable .tt-cols') == 'Columns…', heads())

    # ---------------- Test Time Averages: the results have tabs
    pg.goto(url('Test_Time_Averages_v1.3.html')); pg.wait_for_timeout(500)
    pg.locator('#tsSlot input[type=file]').set_input_files(TT1); pg.wait_for_timeout(1000)
    t = tabs(pg, '#resCard'); check('one test unit: two tabs, time per cable and time between cables', len(t) == 2 and 'each cable' in t[0] and 'next' in t[1], t)
    check('the first tab is open and the totals sit above the tabs', pg.locator('#cableBox').is_visible() and pg.locator('#betweenBox').is_hidden() and pg.evaluate("!document.querySelector('#resCard .tt-tabs').contains(document.querySelector('#stats'))"))
    pg.click('#resCard .tt-tab >> nth=1'); check('the second tab shows the time between cables', pg.locator('#betweenTbl table').count() == 1 and pg.locator('#betweenBox').is_visible() and pg.locator('#cableBox').is_hidden())
    pg.reload(); pg.wait_for_timeout(500); pg.locator('#tsSlot input[type=file]').set_input_files(TT2); pg.wait_for_timeout(1000)
    t = tabs(pg, '#resCard'); check('two test units: a third tab, all test units', len(t) == 3 and t[2] == 'All test units', t)
    pg.click('#resCard .tt-tab >> nth=2'); check('the third tab shows the units side by side', pg.locator('#unitTbl table').count() == 1 and pg.locator('#unitBlock').is_visible())
    # the columns box also leaves columns out of the Excel download of everything
    pg.click('#resCard .tt-tab >> nth=0'); heads2 = lambda: pg.eval_on_selector_all('#cableTbl table.t th', 'a => a.map(x => x.textContent)')
    h0 = heads2(); pg.click('#cableTbl .tt-cols'); pg.wait_for_timeout(200); first = pg.locator('.tt-colbox .tt-colrow .nm').nth(1).inner_text()
    pg.locator('.tt-colbox .tt-colrow input.on').nth(1).uncheck(); pg.click('.tt-colbox .ok'); pg.wait_for_timeout(300)
    check('Test Time Averages: a column left out is gone from the table on the screen', heads2() == [h for i, h in enumerate(h0) if i != 1] and first == h0[1], (h0, heads2()))
    import openpyxl
    with pg.expect_download() as d: pg.click('#dlAll')
    xp = D + '/r5_tta.xlsx'; d.value.save_as(xp); wb = openpyxl.load_workbook(xp); hdr = [c.value for c in next(wb['By cable'].iter_rows(max_row=1))]
    check('Test Time Averages: the Excel file of everything leaves it out too', first not in hdr and len(hdr) == len(h0) - 1, (first, hdr))

    check('no page errors', not errs, errs[:3])
    b.close()
print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails)); sys.exit(1 if fails else 0)
