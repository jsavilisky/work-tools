"""OTDR Trace Tools: the Refresh buttons.  Run:  python3 otdr-trace-tools/tests/t_refresh.py
Checks, in a real browser, that every tab has its own Refresh button, that Refresh starts only that tab over,
and that a tab that is busy asks first, and stops its job when told to.  (The folder picker needs a real folder,
so a "job" is pretended by setting the tab's own busy flag, the same one the real jobs set.)"""
import glob, os, re, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
PAGE = 'file://' + sorted(glob.glob(ROOT + '/OTDR_Trace_Tools_v*.html'), key=vkey)[-1]
fails = 0
def check(ok, what, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:300]))
    if not ok: fails += 1

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1280, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(PAGE)
    tabs = pg.locator('#tabs button')
    check(tabs.count() == 3, 'three tabs')
    names = [t.strip() for t in tabs.all_inner_texts()]
    check(pg.locator('main .tt-refresh').count() == 3, 'each of the 3 tabs has its own Refresh button', pg.locator('main .tt-refresh').count())
    def sec(i): return pg.locator('main > div').nth(i).locator('section')
    def mark(i, text):  # write a line into that tab's own log (what a finished job leaves behind)
        pg.evaluate('([i,t]) => document.querySelectorAll("main > div")[i].querySelector("section")._p.log(t)', [i, text])
    def logtext(i): return sec(i).locator('.log').inner_text()
    def click_tab(i): tabs.nth(i).click(); pg.wait_for_timeout(100)
    for i in range(3):
        click_tab(i); mark(i, 'left over from tab %d' % i)
    check(all('left over' in logtext(i) for i in range(3)), 'each tab holds its own leftovers')
    click_tab(1)
    pg.locator('main > div').nth(1).locator('.tt-refresh').click(); pg.wait_for_timeout(200)
    check(logtext(1) == '', 'Refresh on tab 2 empties tab 2 ("%s")' % names[1], logtext(1))
    check('left over from tab 0' in logtext(0) and 'left over from tab 2' in logtext(2), 'tabs 1 and 3 are not touched')
    check(pg.locator('#tabs button.on').inner_text().strip() == names[1], 'you stay on the same tab')
    # a busy tab asks first
    click_tab(0)
    pg.evaluate('() => { const P = document.querySelectorAll("main > div")[0].querySelector("section")._p; P.busy = 1; window.__t = setInterval(() => { if (P.stop) { P.busy = 0; clearInterval(window.__t) } }, 80) }')
    pg.locator('main > div').nth(0).locator('.tt-refresh').click(); pg.wait_for_selector('.tt-ask')
    check('Stop' in pg.locator('.tt-ask').inner_text(), 'a busy tab asks before it stops', pg.locator('.tt-ask').inner_text())
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    check(pg.locator('.tt-ask').count() == 0 and 'left over from tab 0' in logtext(0), 'Esc closes the question and changes nothing')
    pg.locator('main > div').nth(0).locator('.tt-refresh').click(); pg.wait_for_selector('.tt-ask')
    pg.locator('.tt-ask button', has_text='Cancel').click(); pg.wait_for_timeout(150)
    check('left over from tab 0' in logtext(0), 'Cancel changes nothing')
    pg.locator('main > div').nth(0).locator('.tt-refresh').click(); pg.wait_for_selector('.tt-ask')
    pg.locator('.tt-ask button', has_text='Stop and refresh').click(); pg.wait_for_timeout(700)
    check(logtext(0) == '' and pg.evaluate('() => !document.querySelectorAll("main > div")[0].querySelector("section")._p.busy'), 'Stop and refresh stops the job and starts the tab over', logtext(0))
    check('left over from tab 2' in logtext(2), 'the third tab is still untouched')
    check(not errs, 'no page errors', errs)
    b.close()
print('\nFAILED: %d' % fails if fails else '\nALL PASS'); sys.exit(1 if fails else 0)
