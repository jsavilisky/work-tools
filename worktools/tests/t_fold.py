"""Tests for the fold-away sections in Work Tools 1.4.  Run:  python3 worktools/tests/t_fold.py   (made-up data only; needs Playwright)
The page puts a fold-away title on every titled section of every tool (the programs inside are not changed). Checked here: which tools have them,
fold / open by mouse and keyboard, the one-line summary, Collapse all / Expand all (the Run and progress sections stay open), the "i" button on a title does not fold,
the old Rename tab is not folded twice, everything starts open after a reload, and a folded section hides what is in it."""
import functools, glob, http.server, os, re, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); PROG = ROOT + '/hubs/programs'
SHOTS = os.environ.get('SHOTS')
fails = []
def check(ok, what, extra=''):
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:700]), flush=True)
    if not ok: fails.append(what)
def newest():
    found = glob.glob(PROG + '/Work_Tools_v*.html')
    return max(found, key=lambda p: tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.')))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=PROG)); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/%s' % (srv.server_address[1], os.path.basename(newest()))

with sync_playwright() as p:
    kw = {'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
    br = p.chromium.launch(args=['--no-sandbox'], **kw)
    ctx = br.new_context(viewport={'width': 1366, 'height': 900}); pg = ctx.new_page(); pg.set_default_timeout(30000)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' and 'ERR_' not in m.text and '403' not in m.text else None)
    pg.on('dialog', lambda d: d.accept())
    pg.goto(URL); pg.wait_for_timeout(600)
    def frame():
        for _ in range(100):
            for el in pg.query_selector_all('iframe'):
                if 'on' in (el.get_attribute('class') or ''):
                    f = el.content_frame()
                    if f: return f
            pg.wait_for_timeout(100)
        raise Exception('no frame')
    def open_tool(tid):
        if not pg.query_selector('#list button.tb[data-id=%s]' % tid): pg.click('#openall')
        pg.click('#list button.tb[data-id=%s]' % tid); pg.wait_for_timeout(900)
        f = frame(); f.wait_for_function("()=>!!document.querySelector('.card')"); f.wait_for_timeout(450); return f
    def titles(f): return f.eval_on_selector_all('.wt-ft', "els=>els.filter(e=>e.offsetParent).map(e=>e.textContent.trim().replace(/\\s+/g,' ').slice(0,36))")
    def closed(f): return f.eval_on_selector_all('.wt-closed', "els=>els.filter(e=>e.offsetParent!==null||true).map(e=>e.__wtT.textContent.trim().replace(/\\s+/g,' ').slice(0,30))")
    def vis(f, sel): return f.evaluate("(s)=>{const e=document.querySelector(s);return !!e&&e.offsetParent!==null&&e.getBoundingClientRect().height>0}", sel)
    check(not errs, 'page loads without errors', errs)

    # ---- which tools have fold-away titles
    EXPECT = {'sort': 3, 'join': 3, 'read': 3, 'tpdf': 6, 'joblists': 6, 'columns': 3, 'audit': 3, 'organizer': 2, 'gather': 2, 'copycmp': 3, 'bulkrename': 2, 'split': 2, 'report': 2, 'check': 2,
              'dupes': 2, 'dates': 5, 'xlmatch': 4, 'lists': 3, 'cleanup': 4, 'wbook': 2, 'pdf': 2, 'labels': 4}
    for tid, n in EXPECT.items():
        f = open_tool(tid); t = titles(f)
        check(len(t) >= n, '%s: %d or more titled sections can be folded (found %d)' % (tid, n, len(t)), t)
    f = open_tool('rename')
    check(len(titles(f)) == 0 and f.locator('.cz-bar').count() == 1 and f.locator('.wt-bar:visible').count() == 0, 'Rename keeps its own fold-away sections and gets no second set', [titles(f), f.locator('.cz-bar').count()])

    # ---- Sort by ID: fold, summary, Collapse all, Expand all
    f = open_tool('sort')
    check(f.locator('.wt-bar:visible').count() == 1 and f.locator('.wt-bar:visible button').all_inner_texts() == ['Collapse all sections', 'Expand all sections'], 'Sort by ID has Collapse all / Expand all at the top', f.locator('.wt-bar').count())
    check(closed(f) == [], 'everything starts open')
    check(vis(f, '.pkSrc'), 'the folder button is showing')
    f.click('.wt-ft >> text=1. Where are your tests?'); f.wait_for_timeout(150)
    check(closed(f) == ['1. Where are your tests?'] and not vis(f, '.pkSrc'), 'pressing a title folds the section and hides what is in it', closed(f))
    f.click('.wt-ft >> text=1. Where are your tests?'); f.wait_for_timeout(150)
    check(closed(f) == [] and vis(f, '.pkSrc'), 'pressing it again opens it')
    f.focus('.wt-ft >> text=3. Settings'); pg.keyboard.press('Enter'); f.wait_for_timeout(150)
    check(closed(f) == ['3. Settings'], 'Enter on a title folds it', closed(f))
    sm = f.inner_text('.wt-closed > .wt-fs')
    check('Copy' in sm, 'the folded line shows a summary of what is set', sm)
    f.focus('.wt-ft >> text=3. Settings'); pg.keyboard.press('Space'); f.wait_for_timeout(150)
    check(closed(f) == [], 'Space opens it again', closed(f))
    f.select_option('select.mode', 'move'); f.focus('.wt-ft >> text=3. Settings'); pg.keyboard.press('Enter'); f.wait_for_timeout(250)
    check('Move' in f.inner_text('.wt-closed > .wt-fs'), 'a folded line shows the new setting', f.inner_text('.wt-closed > .wt-fs'))
    f.evaluate("()=>{const s=document.querySelector('select.mode');s.value='copy';s.dispatchEvent(new Event('change',{bubbles:true}))}"); f.wait_for_timeout(300)
    check('Copy' in f.inner_text('.wt-closed > .wt-fs'), 'and the summary follows a change made while it is folded', f.inner_text('.wt-closed > .wt-fs'))
    f.focus('.wt-ft >> text=3. Settings'); pg.keyboard.press('Enter'); f.wait_for_timeout(150)
    f.click('.wt-bar button:has-text("Collapse all")'); f.wait_for_timeout(200)
    check(len(closed(f)) == 3 and vis(f, 'button.pv') and vis(f, 'button.stop'), 'Collapse all folds the three sections; Preview and Stop (which are not in a section) stay on the screen', closed(f))
    if SHOTS: pg.screenshot(path=SHOTS + '/fold_sort_closed.png')
    f.click('.wt-bar button:has-text("Expand all")'); f.wait_for_timeout(200)
    check(closed(f) == [] and vis(f, '.pkSrc'), 'Expand all opens them again')

    # ---- the "i" button on a title does not fold
    f = open_tool('organizer')
    f.click('.wt-ft:has-text("Settings") .tt-i') if f.locator('.wt-ft:has-text("Settings") .tt-i').count() else None
    f.wait_for_timeout(200); check(closed(f) == [], 'pressing the "i" on a title does not fold the section', closed(f))
    pg.keyboard.press('Escape')
    f.click('.wt-ft >> text=Settings'); f.wait_for_timeout(150)
    check(closed(f) == ['Settings'] and vis(f, 'button[data-a=go]') and vis(f, '.jrow'), 'Organizer: with Settings folded the Organize now button and the undo tick are still on the screen', closed(f))

    # ---- Date Folder Creator: the section with Create folders / progress is left open by Collapse all
    f = open_tool('dates')
    f.click('.wt-bar button:has-text("Collapse all")'); f.wait_for_timeout(200)
    c = closed(f)
    check(len(c) == 4 and not any(x.startswith('5.') for x in c) and vis(f, '#go'), 'Date Folder Creator: Collapse all leaves "5. Preview and create" open, so Create folders stays on the screen', c)
    f.click('.wt-ft >> text=5. Preview and create'); f.wait_for_timeout(150)
    check(any(x.startswith('5.') for x in closed(f)) and not vis(f, '#go'), 'it can still be folded by hand')
    if SHOTS: pg.screenshot(path=SHOTS + '/fold_dates_closed.png')
    f.click('.wt-bar button:has-text("Expand all")'); f.wait_for_timeout(150)
    check(closed(f) == [] and vis(f, '#go'), 'Expand all opens every section')

    # ---- Excel Cleanup (office tool with h2 titles) and Trace to PDF (chead titles)
    f = open_tool('cleanup'); f.click('.wt-bar button:has-text("Collapse all")'); f.wait_for_timeout(200)
    check(len(closed(f)) == 3 and not any('Run' in x for x in closed(f)), 'Excel Cleanup: three sections fold, "4 · Run" with the Clean it button stays open', closed(f))
    f = open_tool('tpdf'); f.click('.wt-bar button:has-text("Collapse all")'); f.wait_for_timeout(200)
    check(len(closed(f)) >= 5, 'Trace to PDF: the sections fold', closed(f))
    if SHOTS: pg.screenshot(path=SHOTS + '/fold_tpdf_closed.png')

    # ---- starts open again after a reload; nothing is remembered
    pg.reload(); pg.wait_for_timeout(700)
    f = open_tool('sort'); check(closed(f) == [], 'after reloading the page everything starts open')

    # ---- a tab opened later (inside the same program) is folded too
    f = open_tool('join'); check(len(titles(f)) >= 3 and f.locator('.wt-bar:visible').count() == 1, 'Join PDFs by cable (another tab of the same program) has the titles and the bar', titles(f))
    check(not errs, 'no errors on the way', errs)

print('\nALL PASS' if not fails else '\nFAILED: %s' % fails)
sys.exit(1 if fails else 0)
