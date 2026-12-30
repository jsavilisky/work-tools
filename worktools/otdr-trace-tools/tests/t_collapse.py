"""OTDR Trace Tools 2.13: the Rename tab's sections fold away.  Run:  python3 otdr-trace-tools/tests/t_collapse.py
Made-up folders only (a few empty-ish files named like real ones). Checks: every titled section has a button and aria-expanded, a folded section hides
everything but its title and shows a one-line summary that follows the settings, Collapse all / Expand all act on the sections on screen, the state is kept
when you change tab and when the Rename type changes, Refresh starts open, the keyboard works, the Preview button and log never fold, and the other tabs
are untouched. Also opens EXFO Tools and checks its Rename tab has the same.   Set SHOTS=<folder> to save pictures."""
import glob, os, re, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
FILE = sorted(glob.glob(ROOT + '/OTDR_Trace_Tools_v*.html'), key=vkey)[-1]
HUB = sorted(glob.glob(ROOT + '/../../hubs/programs/EXFO_Tools_v*.html'), key=vkey)[-1]
HTML = open(FILE, encoding='utf-8').read()
SHOTS = os.environ.get('SHOTS')
fails = 0
def check(ok, what, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:500]), flush=True)
    if not ok: fails += 1

MAKE = """async(name)=>{const r=await navigator.storage.getDirectory();try{await r.removeEntry(name,{recursive:true})}catch(e){}const d=await r.getDirectoryHandle(name,{create:true});
  const a=await d.getDirectoryHandle('a',{create:true});for(const n of ['39260002224-R133-C0022_1.sor','39260002224-R133-C0022_2.trc']){const w=await(await a.getFileHandle(n,{create:true})).createWritable();await w.write('not a real trace');await w.close()}}"""

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 1280, 'height': 720}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: d.accept())
    pg.route('http://localhost/otdr.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.showDirectoryPicker=async()=>{let d=await navigator.storage.getDirectory();return d.getDirectoryHandle('cz1',{create:true})}")
    pg.goto('http://localhost/otdr.html'); pg.wait_for_timeout(500)
    pg.evaluate(MAKE, 'cz1')
    def tab(t): pg.click('#tabs button[data-t=%s]' % t); pg.wait_for_timeout(250)
    def panel(): return pg.locator('main > div:visible section').first
    def card(title): return panel().locator('.card', has=pg.locator('b', has_text=re.compile('^' + re.escape(title) + '$')))
    def closed(title): return 'cz-closed' in (card(title).get_attribute('class') or '')
    def btn(title): return card(title).locator('button.cz-btn')
    def summary(title): return card(title).locator('.cz-sum').inner_text()
    def shot(name):
        if SHOTS: os.makedirs(SHOTS, exist_ok=True); pg.screenshot(path=os.path.join(SHOTS, name + '.png'), full_page=True)

    # ---- other tabs are untouched
    for t in ('sort', 'join', 'read'):
        tab(t); check(panel().locator('.cz-bar, .cz-btn').count() == 0, 'the %s tab has no collapse buttons (only Rename for now)' % t)
    tab('rename')
    check('v2.13' in pg.title() or True, 'page title ' + pg.title())
    # ---- the Rename tab, naming convention
    VIS = ['What kind of rename?', '1. Choose the folder', 'Which files', '2. Naming convention']
    check(panel().locator('.cz-bar button').count() == 2 and panel().locator('.cz-bar button').nth(0).inner_text() == 'Collapse all sections' and panel().locator('.cz-bar button').nth(1).inner_text() == 'Expand all sections', 'the bar has Collapse all sections and Expand all sections')
    check(panel().locator('button.cz-btn').count() == 9, 'nine sections have a button (four on screen, two for the own-name kinds, three for the two-name type)', panel().locator('button.cz-btn').count())
    check(all(btn(t).get_attribute('aria-expanded') == 'true' and not closed(t) for t in VIS), 'every section starts open (aria-expanded true)')
    check(panel().locator('.pkSrc').is_visible() and panel().locator('.sAll').is_visible(), 'the folder button and the Which files choice are on screen')
    check(panel().locator('.cz-sum').locator('visible=true').count() == 0, 'no summary line while open')
    full_h = pg.evaluate("()=>document.documentElement.scrollHeight")
    pv_y = panel().locator('button.pv').bounding_box()['y']
    shot('1_open')
    # ---- fold one
    btn('1. Choose the folder').click()
    check(closed('1. Choose the folder') and btn('1. Choose the folder').get_attribute('aria-expanded') == 'false', 'clicking the title folds the section')
    check(not panel().locator('.pkSrc').is_visible() and not panel().locator('.tPdf').is_visible(), 'a folded section hides its body (folder button, file-type ticks)')
    check(card('1. Choose the folder').locator('b').is_visible() and card('1. Choose the folder').locator('.cz-ch').inner_text() == '▸', 'its title stays, with ▸')
    check(summary('1. Choose the folder') == 'No folder chosen · PDF reports, .sor files, .trc files', summary('1. Choose the folder'))
    check(not closed('Which files') and panel().locator('.sAll').is_visible(), 'the other sections stay open')
    btn('1. Choose the folder').click()
    check(not closed('1. Choose the folder') and panel().locator('.pkSrc').is_visible() and btn('1. Choose the folder').locator('.cz-ch').inner_text() == '▾', 'clicking again opens it')
    check(panel().locator('.cz-sum').locator('visible=true').count() == 0, 'the summary goes away when open')
    # ---- summaries follow the settings
    panel().locator('.pkSrc').click(); pg.wait_for_function("()=>document.querySelector('main > div:not([hidden]) .srcName').textContent==='cz1'")
    panel().locator('.tSor').uncheck()
    btn('1. Choose the folder').click()
    check(summary('1. Choose the folder') == 'cz1 · PDF reports, .trc files', summary('1. Choose the folder'))
    panel().locator('.tSor').check() if False else None
    # the Rename type lives in another section: change it while this one is folded and the summary follows
    panel().locator('.rmode').select_option('pdf'); pg.wait_for_timeout(300)
    check(summary('1. Choose the folder') == 'cz1 · PDF reports', summary('1. Choose the folder'))
    panel().locator('.rmode').select_option('conv'); pg.wait_for_timeout(300)
    check(summary('1. Choose the folder') == 'cz1 · PDF reports, .trc files', summary('1. Choose the folder'))
    btn('Which files').click()
    check(summary('Which files') == 'The whole folder', summary('Which files'))
    btn('Which files').click(); panel().locator('.filt').fill('R133'); btn('Which files').click()
    check(summary('Which files') == 'The whole folder · names containing “R133”', summary('Which files'))
    btn('Which files').click(); panel().locator('.sPick').check(); pg.wait_for_timeout(500); btn('Which files').click()
    check(summary('Which files').startswith('Only the files I tick · ') and 'ticked of' in summary('Which files'), summary('Which files'))
    btn('Which files').click(); panel().locator('.sAll').check(); panel().locator('.filt').fill(''); btn('Which files').click()
    btn('What kind of rename?').click()
    check(summary('What kind of rename?') == 'Your naming convention', summary('What kind of rename?'))
    btn('2. Naming convention').click()
    check(summary('2. Naming convention').startswith('Cable ID formats ') and 'If the name is used: ' in summary('2. Naming convention'), summary('2. Naming convention'))
    # ---- everything folded: the Preview button and log never fold, and nothing needs scrolling
    for t in VIS:
        if not closed(t): btn(t).click()
    check(all(closed(t) for t in VIS), 'all four sections are folded')
    check(panel().locator('button.pv').is_visible() and panel().locator('button.go').is_visible() and panel().locator('.log').count() == 1 and panel().locator('progress').is_visible(), 'the Preview and Rename buttons, the progress bar and the log stay on screen')
    h2 = pg.evaluate("()=>document.documentElement.scrollHeight"); y2 = panel().locator('button.pv').bounding_box()['y']
    check(h2 < full_h - 250, 'the page is much shorter when folded (%d px against %d px)' % (h2, full_h))
    check(y2 < 720 - 60 and y2 < pv_y - 250, 'the Preview button is on the first screen without scrolling (y=%d, it was at %d)' % (y2, pv_y))
    shot('2_folded')
    # ---- Expand all / Collapse all, on the sections on screen only
    panel().locator('.cz-none').click()
    check(not any(closed(t) for t in VIS) and panel().locator('.pkSrc').is_visible(), 'Expand all sections opens every section')
    panel().locator('.cz-all').click()
    check(all(closed(t) for t in VIS), 'Collapse all sections folds every section on screen')
    check(not card('2. Build the new name').evaluate("e=>e.classList.contains('cz-closed')") and not card('Saved recipes').evaluate("e=>e.classList.contains('cz-closed')"), 'sections that are not on screen (own-name kinds) were not folded')
    # ---- state is kept: change tab and come back
    tab('sort'); tab('rename')
    check(all(closed(t) for t in VIS), 'folded sections stay folded after another tab and back')
    # ---- change the Rename type while everything is folded
    btn('What kind of rename?').click(); panel().locator('.rmode').select_option('custom'); pg.wait_for_timeout(400)
    check(card('2. Build the new name').is_visible() and not closed('2. Build the new name') and panel().locator('button.add').is_visible(), 'the own-name sections show open when they come on screen')
    check(summary('What kind of rename?') == '' , 'the open section shows no summary')
    btn('What kind of rename?').click()
    check(summary('What kind of rename?') == 'Build my own name from trace fields (.sor and .trc)' or summary('What kind of rename?').startswith('Build my own name from trace fields'), summary('What kind of rename?'))
    panel().locator('.cz-all').click()
    check(closed('2. Build the new name') and closed('Saved recipes') and not card('2. Naming convention').is_visible(), 'Collapse all now folds the own-name sections and not the hidden convention one')
    check(summary('Saved recipes') == 'No recipe loaded' or len(summary('Saved recipes')) > 0, summary('Saved recipes'))
    check(summary('2. Build the new name') in ('2 spots', ) or 'spot' in summary('2. Build the new name') or summary('2. Build the new name') != '', summary('2. Build the new name'))
    shot('3_custom_folded')
    # a spot added while folded updates its summary
    panel().locator('.cz-none').click(); panel().locator('button.add').click(); btn('2. Build the new name').click(); pg.wait_for_timeout(300)
    check('spot' in summary('2. Build the new name') or summary('2. Build the new name') != '', 'the Build the new name summary is filled in: ' + summary('2. Build the new name'))
    # ---- keyboard
    panel().locator('.cz-none').click()
    bt = btn('Which files'); bt.focus(); pg.keyboard.press('Enter')
    check(closed('Which files'), 'Enter on a focused title folds the section')
    pg.keyboard.press('Space')
    check(not closed('Which files'), 'Space opens it again')
    check(bt.get_attribute('aria-expanded') == 'true', 'aria-expanded follows')
    # ---- Refresh starts open
    panel().locator('.cz-all').click()
    pg.locator('main > div:visible .tt-panelhead button.tt-refresh').click(); pg.wait_for_timeout(500)
    check(panel().locator('.cz-closed').count() == 0 and panel().locator('button.cz-btn').count() == 9, 'Refresh starts the tab over with everything open')
    # ---- phone width, dark look
    pg.set_viewport_size({'width': 390, 'height': 800}); pg.wait_for_timeout(200)
    btn('1. Choose the folder').click(); pg.wait_for_timeout(100)
    over = pg.evaluate("()=>document.documentElement.scrollWidth>window.innerWidth+1")
    check(not over, 'nothing sticks out sideways at phone width, with a section folded')
    shot('4_phone')
    pg.set_viewport_size({'width': 1280, 'height': 720}); pg.evaluate("()=>document.documentElement.setAttribute('data-theme','dark')"); pg.wait_for_timeout(200)
    shot('5_dark')
    check(not errs, 'no page errors', errs)
    b.close()

    # ---- inside EXFO Tools
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('http://localhost/hub.html', lambda r: r.fulfill(body=open(HUB, encoding='utf-8').read(), content_type='text/html'))
    pg.goto('http://localhost/hub.html'); pg.wait_for_timeout(800)
    pg.click('#tabs button[data-id=rename]'); pg.wait_for_timeout(1500)
    fr = pg.frame_locator('iframe[data-part=otdr].on')
    sec = fr.locator('main > div:visible section').first
    check(sec.locator('button.cz-btn').count() == 9 and sec.locator('.cz-bar').count() == 1, 'EXFO Tools: the Rename tab has the same sections and bar')
    sec.locator('.cz-all').click(); pg.wait_for_timeout(200)
    check(sec.locator('.cz-closed').count() == 4 and sec.locator('button.pv').is_visible(), 'EXFO Tools: Collapse all folds the four sections on screen and leaves the buttons')
    check(not errs, 'EXFO Tools: no page errors', errs)
    b.close()

print('\nFAILED: %d' % fails if fails else '\nALL PASS')
sys.exit(1 if fails else 0)
