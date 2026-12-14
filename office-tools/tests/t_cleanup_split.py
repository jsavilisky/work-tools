"""Excel Cleanup 1.3: the instructions above Find and replace, and the "Split at" dropdown (every / first / last / 2nd / 3rd).
Run from this folder:  python3 t_cleanup_split.py   (uses made-up data in a temp folder)"""
import os, sys, tempfile, openpyxl
from pw import *

fails = 0
def check(ok, what, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:300]))
    if not ok: fails += 1

tmp = tempfile.mkdtemp()
src = os.path.join(tmp, 'codes.xlsx')
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Data'
ws.append(['Code', 'Note'])
rows = [('AB-12-34', 'Sch visit'), ('X-Y', 'N/A'), ('NODASH', 'sch again'), ('A-B-C-D', 'ok')]
for r in rows: ws.append(list(r))
wb.save(src)

def run_split(pg, which, keep=False):
    pg.locator('#loadSlot input[type=file]').set_input_files(src); pg.wait_for_timeout(500)
    pg.check('#opSplit'); pg.fill('#splitCol', 'A'); pg.select_option('#splitDelim', '-'); pg.select_option('#splitWhich', which)
    if keep: pg.check('#splitKeep')
    pg.click('#run'); pg.wait_for_timeout(700)
    with pg.expect_download() as d: pg.click('#dlBtn')
    out = os.path.join(tmp, 'out_%s.xlsx' % which); d.value.save_as(out)
    ws2 = openpyxl.load_workbook(out)['Data']
    return [[c for c in row] for row in ws2.iter_rows(values_only=True)]

with sync_playwright() as p:
    b = launch(p); errs = []
    for which, expect in [
        ('every', None),   # filled in below: 4 pieces wide because the last row has 4
        ('first', [['AB', '12-34'], ['X', 'Y'], ['NODASH', None], ['A', 'B-C-D']]),
        ('last',  [['AB-12', '34'], ['X', 'Y'], ['NODASH', None], ['A-B-C', 'D']]),
        ('2',     [['AB-12', '34'], ['X-Y', None], ['NODASH', None], ['A-B', 'C-D']]),
        ('3',     [['AB-12-34', None], ['X-Y', None], ['NODASH', None], ['A-B-C', 'D']]),
    ]:
        ctx = b.new_context(accept_downloads=True); pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url('Excel_Cleanup_v1.3.html'))
        got = run_split(pg, which)
        if which == 'every':
            expect = [['AB', '12', '34', None], ['X', 'Y', None, None], ['NODASH', None, None, None], ['A', 'B', 'C', 'D']]
        got_rows = [r[:len(expect[0])] for r in got[1:]]
        check(got_rows == expect, 'split at "%s" gives the right pieces' % which, got_rows)
        ctx.close()
    # header names, and keeping the original column
    ctx = b.new_context(accept_downloads=True); pg = ctx.new_page(); pg.goto(url('Excel_Cleanup_v1.3.html'))
    got = run_split(pg, 'first', keep=True)
    check(got[1][:3] == ['AB-12-34', 'AB', '12-34'], 'keep the original column: original, then the 2 pieces', got[1])
    ctx.close()
    # the instructions sit above the box where the rules are typed, and the split help above the split fields
    ctx = b.new_context(); pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url('Excel_Cleanup_v1.3.html'))
    check(not pg.locator('#findHelp').is_visible(), 'the Find and replace help is hidden until Find and replace is ticked')
    pg.check('#opFind')
    check(pg.locator('#findHelp').is_visible(), 'ticking Find and replace shows the instructions')
    hb = pg.locator('#findHelp').bounding_box(); tb = pg.locator('#findTxt').bounding_box()
    check(hb['y'] + hb['height'] <= tb['y'] + 1, 'the instructions are above the box where the rules are typed', (hb, tb))
    txt = pg.inner_text('#findHelp')
    check('one rule per line' in txt.lower() and '=>' in txt and 'Sch => School' in txt and 'leave the right side empty' in txt.lower(), 'the instructions explain the rule, give an example, and say how to delete text', txt[:200])
    check(not pg.get_attribute('#findTxt', 'placeholder') or len(pg.get_attribute('#findTxt', 'placeholder')) < 40, 'the box no longer depends on a placeholder for its instructions')
    pg.check('#opSplit')
    sh = pg.locator('#splitHelp').bounding_box(); sw = pg.locator('#splitWhich').bounding_box()
    check(sh['y'] + sh['height'] <= sw['y'] + 1, 'the split help is above the split fields')
    opts = pg.eval_on_selector_all('#splitWhich option', 'els => els.map(e => e.textContent)')
    check(opts[:3] == ['every one', 'the first one only', 'the last one only'], 'the Split at dropdown: every / first / last first', opts)
    check(pg.locator('#splitMaxWrap').is_visible(), '"Most pieces" shows for every one')
    pg.select_option('#splitWhich', 'last')
    check(not pg.locator('#splitMaxWrap').is_visible(), '"Most pieces" is hidden for the other choices')
    # find and replace still works
    pg.locator('#loadSlot input[type=file]').set_input_files(src); pg.wait_for_timeout(500)
    pg.uncheck('#opSplit'); pg.fill('#findTxt', 'Sch => School\nN/A =>'); pg.click('#run'); pg.wait_for_timeout(700)
    with pg.expect_download() as d: pg.click('#dlBtn')
    out = os.path.join(tmp, 'fr.xlsx'); d.value.save_as(out)
    notes = [r[1] for r in openpyxl.load_workbook(out)['Data'].iter_rows(min_row=2, values_only=True)]
    check(notes == ['School visit', None, 'School again', 'ok'], 'find and replace still works (case-insensitive, empty right side deletes)', notes)
    check(not errs, 'no page errors', errs)
    b.close()
print('\nFAILED: %d' % fails if fails else '\nALL PASS'); sys.exit(1 if fails else 0)
