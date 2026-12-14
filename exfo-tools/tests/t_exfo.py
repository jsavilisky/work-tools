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
    # ---- Round 2: file-name boxes, drag-and-drop, theme button. The job file itself must be unchanged.
    import datetime as _dt
    today = _dt.date.today().isoformat()
    check(pg.locator('#nmbar .tt-name').count() == 2, 'two file-name boxes are on the page')
    bx = pg.locator('#nmbar input')
    check(bx.nth(0).input_value() == 'exchange-jobs-{date}' and bx.nth(1).input_value() == 'exfo-jobs-project-{date}', 'name boxes start with the standard names', [bx.nth(0).input_value(), bx.nth(1).input_value()])
    with pg.expect_download() as d:
        pg.get_by_role('button', name='Export CSV').click()
    check(d.value.suggested_filename == 'exchange-jobs-' + today + '.csv', 'standard CSV name is kept', d.value.suggested_filename)
    std_csv = open(d.value.path(), encoding='utf-8-sig').read()
    bx.nth(0).fill('Smith Rd cables')
    with pg.expect_download() as d:
        pg.get_by_role('button', name='Export CSV').click()
    check(d.value.suggested_filename == 'Smith Rd cables.csv', 'typed name is used for CSV', d.value.suggested_filename)
    check(open(d.value.path(), encoding='utf-8-sig').read() == std_csv, 'CSV contents and column order do not change with the name')
    with pg.expect_download() as d:
        pg.get_by_role('button', name='Export Excel').click()
    check(d.value.suggested_filename == 'Smith Rd cables.xlsx', 'same name box gives the Excel name', d.value.suggested_filename)
    bx.nth(1).fill('Smith project {date}')
    with pg.expect_download() as d:
        pg.get_by_role('button', name='Save project').click()
    check(d.value.suggested_filename == 'Smith project ' + today + '.json', 'project name with {date}', d.value.suggested_filename)
    proj_json = open(d.value.path(), encoding='utf-8').read()
    pg.reload(); pg.wait_for_timeout(300)
    bx = pg.locator('#nmbar input')
    check(bx.nth(0).input_value() == 'Smith Rd cables' and bx.nth(1).input_value() == 'Smith project {date}', 'names are remembered after reopening')
    pg.locator('#nmbar .tt-rs').first.click()
    check(pg.locator('#nmbar input').nth(0).input_value() == 'exchange-jobs-{date}', 'Use the standard name puts it back')
    # drop a saved project and an Exchange CSV on the page (made-up data)
    def drop(name, text, mime):
        pg.evaluate("""([n,t,m])=>{const dt=new DataTransfer();dt.items.add(new File([t],n,{type:m}));
          const e=new DragEvent('drop',{dataTransfer:dt,bubbles:true,cancelable:true});document.documentElement.dispatchEvent(e)}""", [name, text, mime])
        pg.wait_for_timeout(500)
    csv_text = 'name,assignees,company,customer,dueDate,testPointName,testConfigurations\r\nDrop Test Job,,Acme,Zeta,2026-12-20,TP-1,\r\n'
    drop('jobs.csv', csv_text, 'text/csv')
    check('Drop Test Job' in saved(), 'dropping an Exchange CSV imports it', saved()[:200])
    drop('proj.json', proj_json, 'application/json')
    check('Drop Test Job' not in saved() and 'CBL-A' in saved(), 'dropping a saved project opens it', saved()[:200])
    # a wrong file type is refused, nothing changes
    before = saved(); drop('notes.txt', 'hello', 'text/plain')
    check(saved() == before, 'dropping another file type changes nothing')
    # theme button next to the other header buttons, cycles and is remembered
    th = pg.locator('header .tt-theme')
    check(th.count() == 1, 'Look button is in the header')
    th.click(); th.click()
    check(pg.evaluate("document.documentElement.dataset.theme") == 'dark', 'Look button: Dark after two clicks', pg.evaluate("document.documentElement.dataset.theme"))
    pg.reload(); pg.wait_for_timeout(300)
    check(pg.evaluate("document.documentElement.dataset.theme") == 'dark', 'dark look is remembered')
    pg.evaluate("localStorage.removeItem('tt.theme')")
    check(not errs, 'no page errors', errs)
    b.close()
print('\nFAILED: %d' % fails if fails else '\nALL PASS'); sys.exit(1 if fails else 0)
