"""Browser test for the "i" buttons (Round 13).  Run from anywhere:  python3 tools/t_info.py

Opens the newest built version of every program that has them (everything except the two Cable Scan Logs) and checks, at desktop width
in the light look and at phone width in the dark look:
  - no page errors
  - on every tab (and in every page of a hub), every setting and heading outside the how-to panel has an "i" (TT.info.missing(true) is empty)
  - an "i" opens a box with a heading and a paragraph that is not the heading again; the box stays on the screen; Esc, a tap outside and a second tap close it
  - no "i" is put inside the how-to panel, and the "i" adds no text to a heading (so copied or read-out headings stay clean)
Also checks that the two Cable Scan Logs do not carry the helper at all.  The results tables, totals and states that need real files are checked by
the program's own tests (office-tools/tests, file-toolkit/tests ... run them with TT_MISS=<file> to list anything still without an "i").
Usage:  python3 tools/t_info.py [part of a program's file name ...]   (no names = every program)
Needs Python Playwright with Chromium."""
import glob, os, re, sys
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails, passes = [], 0


def check(ok, what):
    global passes
    if ok: passes += 1
    else:
        fails.append(what); print('FAIL:', what, flush=True)


def newest(pattern):
    found = glob.glob(os.path.join(REPO, pattern))
    key = lambda p: tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
    return max(found, key=key) if found else None


PROGRAMS = [
    'otdr-trace-tools/OTDR_Trace_Tools_v*.html', 'test-times/Test_Times_by_Fiber_Count_v*.html', 'trace-pdf/Trace_to_PDF_v*.html', 'file-toolkit/dist/FileToolkit_v*.html',
    'folder-tools/programs/Duplicate_Finder_v*.html', 'folder-tools/programs/Date_Folder_Creator_v*.html', 'exfo-tools/programs/EXFO_Exchange_Job_Builder_v*.html',
    'office-tools/programs/List_Compare_v*.html', 'office-tools/programs/Excel_Cleanup_v*.html', 'office-tools/programs/Workbook_Merge_and_Split_v*.html',
    'office-tools/programs/PDF_Merge_and_Split_v*.html', 'office-tools/programs/Label_Maker_v*.html', 'office-tools/programs/Test_Time_Averages_v*.html',
    'hubs/programs/EXFO_Tools_v*.html', 'hubs/programs/File_Tools_v*.html', 'hubs/programs/Folder_Tools_v*.html', 'hubs/programs/Work_Tools_v*.html', 'hubs/programs/Work_Tools_Fast_v*.html',
]
TABS = '#tabs button, [role=tab], nav.tabs button, .tt-tabs button, .tt-tab, #bars nav button, #nav button, nav button, #list button.tb'


def frames_with_info(pg):
    out = []
    for f in pg.frames:
        try:
            if f.evaluate("typeof TT!=='undefined'&&!!TT.info"): out.append(f)
        except Exception: pass
    return out


def missing_everywhere(pg):
    bad = []
    for f in frames_with_info(pg):
        try: bad += f.evaluate("TT.info.missing(true)")
        except Exception: pass
    return bad


def run(browser, path, phone):
    name = os.path.basename(path)
    ctx = browser.new_context(viewport={'width': 390, 'height': 800} if phone else {'width': 1300, 'height': 900}, color_scheme='dark' if phone else 'light')
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('http://localhost/formats/**', lambda r: r.fulfill(body='{"formats":[]}', content_type='application/json'))
    pg.route('http://localhost/x.html', lambda r: r.fulfill(body=open(path, encoding='utf-8').read(), content_type='text/html'))
    pg.goto('http://localhost/x.html'); pg.wait_for_timeout(1500)
    tag = f'{name} ({"phone, dark" if phone else "desktop, light"})'
    if name.startswith('Test_Times'):   # this program has its own "i" buttons (its INFO map); its own test (test-times/tests/t_fiber.py) checks every one
        n_i = pg.locator('.ti').count()
        tabs = pg.locator(TABS)
        for k in range(tabs.count()):
            try: tabs.nth(k).click(timeout=2000); pg.wait_for_timeout(500); n_i = max(n_i, pg.locator('.ti').count())
            except Exception: pass
        check(n_i >= 8, f'{tag}: has its own "i" buttons ({n_i})')
        check(not errs, f'{tag}: no page errors' + (' ' + str(errs[:2]) if errs else ''))
        ctx.close(); return
    check(len(frames_with_info(pg)) > 0, f'{tag}: the "i" helper is in the page')
    pg.wait_for_timeout(500)
    # every tab
    seen = set(); bad = set(missing_everywhere(pg)); most = sum(f.locator('.tt-i').count() for f in frames_with_info(pg))
    n = pg.locator(TABS).count()
    if pg.locator('#openall').count():   # Work Tools: every heading open, so every tool is in the list
        if phone and not pg.evaluate("document.body.classList.contains('menu-open')"): pg.click('#menu'); pg.wait_for_timeout(300)
        pg.click('#openall'); pg.wait_for_timeout(150); n = pg.locator(TABS).count()
    for k in range(n):
        b = pg.locator(TABS).nth(k)
        try:
            if phone and pg.locator('#menu').count() and not pg.evaluate("document.body.classList.contains('menu-open')"): pg.click('#menu'); pg.wait_for_timeout(300)
            if not b.is_visible(): continue
            t = b.inner_text().strip()
            if t in seen: continue
            seen.add(t); b.click(timeout=2000); pg.wait_for_timeout(700)
        except Exception: continue
        bad |= set(missing_everywhere(pg)); most = max(most, sum(f.locator('.tt-i').count() for f in frames_with_info(pg)))
    check(not bad, f'{tag}: every setting and heading has an "i" ({len(seen)} tabs looked at)' + (' - missing: ' + '; '.join(sorted(bad))[:600] if bad else ''))
    # the boxes
    total = max(most, sum(f.locator('.tt-i').count() for f in frames_with_info(pg)))
    check(total >= 3, f'{tag}: has "i" buttons ({total})')
    inside_aside = sum(f.evaluate("document.querySelectorAll('aside .tt-i,.tt-panelhead .tt-i').length") for f in frames_with_info(pg))
    check(inside_aside == 0, f'{tag}: no "i" in the how-to panel')
    # first visible "i" in the page: open it
    for f in frames_with_info(pg):
        btns = f.locator('.tt-i')
        for j in range(min(btns.count(), 6)):
            b = btns.nth(j)
            if not b.is_visible(): continue
            txt = f.evaluate("e=>e.textContent", b.element_handle())
            check(txt == '', f'{tag}: the "i" adds no text to its heading (found "{txt}")')
            try: b.scroll_into_view_if_needed(timeout=1500); b.click(timeout=2000)
            except Exception: continue
            pg.wait_for_timeout(200)
            pop = f.locator('.tt-pop')
            check(pop.count() == 1, f'{tag}: clicking an "i" opens one box')
            if pop.count() == 1:
                info = f.evaluate("""()=>{const p=document.querySelector('.tt-pop'),r=p.getBoundingClientRect(),t=p.querySelector('.tt-pt'),q=p.querySelector('p');
                  return {l:r.left,t:r.top,r:r.right,b:r.bottom,W:innerWidth,H:innerHeight,title:t&&t.textContent,para:q&&q.textContent}}""")
                check(info['l'] >= 0 and info['r'] <= info['W'] + 1 and info['t'] >= 0 and info['b'] <= info['H'] + 1, f'{tag}: the box stays on the screen {info}')
                check(bool(info['title']) and bool(info['para']) and info['title'].strip() != info['para'].strip(), f'{tag}: the box has a heading and a different paragraph ({info["title"]!r})')
                pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
                check(f.locator('.tt-pop').count() == 0, f'{tag}: Esc closes the box')
                b.click(); pg.wait_for_timeout(150); b.click(); pg.wait_for_timeout(150)
                check(f.locator('.tt-pop').count() == 0, f'{tag}: a second tap closes the box')
                b.click(); pg.wait_for_timeout(150)
                pg.mouse.click(2, 2); pg.wait_for_timeout(150)
                check(f.locator('.tt-pop').count() == 0, f'{tag}: a tap outside closes the box')
            break
        break
    check(not errs, f'{tag}: no page errors' + (' ' + str(errs[:2]) if errs else ''))
    ctx.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        only = sys.argv[1:]
        for pat in PROGRAMS:
            if only and not any(o.lower() in pat.lower() for o in only): continue
            path = newest(pat)
            if not path: check(False, f'{pat}: found'); continue
            for phone in (False, True):
                run(browser, path, phone)
        # the Cable Scan Logs must not carry the helper
        for f in glob.glob(os.path.join(REPO, 'cable-scan-log', '**', '*.html'), recursive=True):
            s = open(f, encoding='utf-8', errors='replace').read()
            check('TT.info' not in s, f'{os.path.relpath(f, REPO)}: carries no "i" helper')
        browser.close()
    print(f'\n{passes} passed, {len(fails)} failed')
    sys.exit(1 if fails else 0)


main()
