"""EXFO Exchange Job Builder: version, the Refresh buttons, and that saved work is never lost.  Run:  python3 exfo-tools/tests/t_exfo.py
Refresh clears the boxes that were typed into but not added (the cable-name boxes, the new-person box) and draws the tab
again from what is saved.  Saved jobs, lists and columns (browser storage 'exfoJobs') must come through unchanged."""
import glob, os, re, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
FILE = sorted(glob.glob(ROOT + '/programs/EXFO_Exchange_Job_Builder_v*.html'), key=vkey)[-1]
VER = re.search(r'_v([\d.]+)\.html$', FILE).group(1)
fails = 0
def check(ok, what, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:300]))
    if not ok: fails += 1

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 1366, 'height': 900}, accept_downloads=True)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
    pg.goto('file://' + FILE)
    check(pg.title().endswith('v' + VER) or ('v' + VER) in pg.inner_text('header'), 'version v%s is shown (file name, header)' % VER, pg.title())
    check(('v' + VER) in pg.inner_text('header'), 'the header shows v' + VER, pg.inner_text('header')[:80])
    saved = lambda: pg.evaluate("localStorage.getItem('exfoJobs')")
    names = [t.strip() for t in pg.locator('#nav button').all_inner_texts()]
    check(names == ['Jobs', 'Lists', 'Columns', 'How to'], 'four tabs', names)
    for n in names:
        pg.locator('#nav button', has_text=n).click()
        check(pg.locator('main .tt-panelhead .tt-refresh').count() == 1 and pg.locator('main .tt-panelhead h2').first.inner_text() == n, n + ': has its name and one Refresh button in the panel head')
    # ---- Jobs: type a job name (saved as you type) and cable names (typed, not added yet)
    pg.locator('#nav button', has_text='Jobs').click()
    pg.locator('main input').first.fill('Job One')     # the job name is saved as you type
    ta = pg.locator('main textarea').first
    ta.fill('CBL-A\nCBL-B'); pg.locator('main textarea').nth(1).fill('ID-1\nID-2')
    before = saved()
    check(before is not None and 'Job One' in before, 'the job name is saved as you type')
    pg.locator('main .tt-refresh').click(); pg.wait_for_timeout(200)
    check(pg.locator('main textarea').first.input_value() == '' and pg.locator('main textarea').nth(1).input_value() == '', 'Jobs: the typed-but-not-added cable names and IDs are cleared')
    check(saved() == before and 'Job One' in saved(), 'Jobs: the job name, saved jobs, lists and columns are exactly as before')
    # add cables for real, then Refresh: they are saved data and must stay
    pg.locator('main textarea').first.fill('CBL-A\nCBL-B')
    pg.get_by_role('button', name=re.compile('Create cables')).click(); pg.wait_for_timeout(200)
    after_add = saved()
    check('CBL-A' in after_add and 'CBL-B' in after_add, 'two cables were added to the job')
    pg.locator('main .tt-refresh').click(); pg.wait_for_timeout(200)
    check(saved() == after_add and pg.locator('main table input').count() > 0, 'Jobs: added cables stay after Refresh')
    # ---- Lists: an unsaved new-person name is cleared; the people list is untouched
    pg.locator('#nav button', has_text='Lists').click()
    box = pg.locator('main input[placeholder="John Smith"]'); box.fill('Typed Only')
    lst = saved()
    pg.locator('main .tt-refresh').click(); pg.wait_for_timeout(200)
    check(pg.locator('main input[placeholder="John Smith"]').input_value() == '' and saved() == lst, 'Lists: the unsaved name is cleared, nothing saved changed')
    # ---- the saved work survives a reload; the tabs and exports still work
    pg.reload()
    check(saved() == lst and 'CBL-A' in saved(), 'saved work is still there after closing and reopening')
    pg.locator('#nav button', has_text='Jobs').click()
    with pg.expect_download() as d:
        pg.get_by_role('button', name='Export CSV').click()
    path = d.value.path(); txt = open(path, encoding='utf-8-sig').read()
    check(d.value.suggested_filename.endswith('.csv') and txt.startswith('name,assignees'), 'Export CSV gives the Exchange columns', txt[:60])
    with pg.expect_download() as d:
        pg.get_by_role('button', name='Export Excel').click()
    check(d.value.suggested_filename.endswith('.xlsx') and os.path.getsize(d.value.path()) > 1000, 'Export Excel gives an .xlsx')
    check(not errs, 'no page errors', errs)
    b.close()
print('\nFAILED: %d' % fails if fails else '\nALL PASS'); sys.exit(1 if fails else 0)
