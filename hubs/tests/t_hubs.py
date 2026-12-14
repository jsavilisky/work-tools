"""Tests for the three combined pages (EXFO Tools, Folder Tools, File Tools).
Run from anywhere:  python3 hubs/tests/t_hubs.py        (uses made-up data in a temp folder; needs Playwright and openpyxl)

What it proves, on file:// and on http://:
  - the pages are up to date with the programs inside them (build_hubs.py --check)
  - every tab opens the right program and the right inner tab; the program's own title bar and tab row are hidden
  - the work in a tab is still there after visiting another tab (typed text, scroll position)
  - Refresh inside a tab starts only that tab over; a one-screen program reloads inside its frame
  - the folder picker is reachable inside a frame (no SecurityError), downloads work inside a frame
  - the address (#tab) opens that tab, and the About tab lists the tabs and the programs' versions
  - one small job in each page really runs
"""
import glob, http.server, json, os, re, subprocess, sys, tempfile, threading, functools
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PROG = ROOT + '/hubs/programs'
MAN = json.load(open(ROOT + '/hubs/hubs.json', encoding='utf-8'))

fails = 0
def check(ok, what, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:400]))
    if not ok: fails += 1

def newest(stem):
    found = glob.glob('%s/%s_v*.html' % (PROG, stem))
    key = lambda p: tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
    return max(found, key=key)

def launch(p):
    path = os.environ.get('CHROME_PATH') or ('/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
    kw = {'args': ['--no-sandbox']}
    if path: kw['executable_path'] = path
    return p.chromium.launch(**kw)

# 0. the pages are current
r = subprocess.run([sys.executable, ROOT + '/hubs/build_hubs.py', '--check'], capture_output=True, text=True)
check(r.returncode == 0, 'build_hubs.py --check: the pages match the programs inside them', r.stdout + r.stderr)

# a small web server so each page is also tried over http://
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=PROG))
threading.Thread(target=srv.serve_forever, daemon=True).start()
PORT = srv.server_address[1]

def addr(hub, how):
    f = os.path.basename(newest(MAN[hub]['file']))
    return ('file://' + PROG + '/' + f) if how == 'file' else 'http://127.0.0.1:%d/%s' % (PORT, f)

def frame_of(pg, part):
    return pg.frame_locator('iframe[data-part=%s]' % part)

def wait_inner(pg, part, tab, secs=12):
    """true once the inner tab the hub tab points at is the selected one"""
    pk = tab.get('pick')
    if not pk: return True
    js = '''(p)=>{const l=[...document.querySelectorAll(p.sel)].filter(b=>!p.text||b.textContent.trim()===p.text);return l.length>0&&l[0].classList.contains('on')}'''
    for _ in range(int(secs * 10)):
        try:
            f = inner_frame(pg, part)
            if f and f.evaluate(js, pk): return True
        except Exception:
            pass
        pg.wait_for_timeout(100)
    return False

def inner_frame(pg, part):
    for f in pg.frames:
        if f != pg.main_frame and f.frame_element().get_attribute('data-part') == part: return f
    return None

def poke(fr):
    """a visible text-like box in the frame's current tab; returns the locator"""
    loc = fr.locator('input:visible:not([type=file]):not([type=checkbox]):not([type=radio]):not([type=date]):not([type=button]), textarea:visible')
    return loc.first if loc.count() else None

tmp = tempfile.mkdtemp()
import openpyxl
xl = os.path.join(tmp, 'codes.xlsx')
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Data'
ws.append(['Code', 'Note'])
for r_ in [('AB-12-34', 'Sch visit'), ('X-Y', 'N/A'), ('NODASH', 'sch again'), ('A-B-C-D', 'ok')]: ws.append(list(r_))
wb.save(xl)

with sync_playwright() as p:
    b = launch(p)
    for how in ('file', 'http'):
        for hub, H in MAN.items():
            tag = '[%s %s] ' % (H['title'], how)
            ctx = b.new_context(accept_downloads=True, viewport={'width': 1366, 'height': 800})
            pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            pg.goto(addr(hub, how)); pg.wait_for_timeout(500)
            tabs = [t for g in H['groups'] for t in g['tabs']]

            # every tab opens its program and its inner tab; the program's own title bar and tab row are hidden
            ids = pg.locator('#tabs button').evaluate_all('l=>l.map(b=>b.dataset.id)')
            check(ids == [t['id'] for t in tabs], tag + 'the tab row has exactly the tabs in hubs.json', ids)
            check(pg.locator('header .ab').count() == 1, tag + 'About button in the header')
            for t in tabs:
                pg.click('#tabs button[data-id=%s]' % t['id'])
                ok = wait_inner(pg, t['part'], t)
                on = pg.locator('iframe[data-part=%s].on' % t['part']).count() == 1 and pg.locator('iframe.on').count() == 1
                check(ok and on, tag + 'tab "%s" shows %s' % (t['label'], H['parts'][t['part']]['name']))
                f = inner_frame(pg, t['part'])
                hidden = f.evaluate('''()=>{const h=document.querySelector('header.tt-head'),n=document.querySelector('#tabs, #mtabs .tabs, #nav');
                    const vis=e=>!!e&&getComputedStyle(e).display!=='none';
                    return {head:vis(h),tabs:vis(n),logo:vis(document.querySelector('header.tt-head .tt-logo')),h1:vis(document.querySelector('header.tt-head h1'))}}''')
                if t['part'] == 'job':
                    check(not hidden['logo'] and not hidden['h1'] and not hidden['tabs'], tag + 'job builder: logo, title and its own tab row hidden, toolbar kept', hidden)
                else:
                    check(not hidden['head'] and not hidden['tabs'], tag + '"%s": the program\'s own title bar and tab row are hidden' % t['label'], hidden)
                pg.wait_for_timeout(50)
            check(not errs, tag + 'no page or console errors while opening every tab', errs[:3])

            # About lists the tabs and the versions of the programs
            pg.click('header .ab'); pg.wait_for_timeout(150)
            txt = pg.locator('#about').inner_text()
            check(pg.locator('#about:visible').count() == 1 and pg.locator('iframe.on').count() == 0, tag + 'About is shown and every frame is hidden')
            check(all(t['label'] in txt for t in tabs), tag + 'About names every tab')
            vers_ok = True
            vers = pg.evaluate('()=>TTHUB.cfg.parts')
            for key, spec in H['parts'].items():
                files = sorted(glob.glob(ROOT + '/' + spec['glob']), key=lambda q: tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', q).group(1).split('.')))
                want = re.search(r'_v([\d.]+)\.html$', files[-1]).group(1)
                if vers[key]['version'] != want or ('%s %s' % (spec['name'], want)) not in txt: vers_ok = False
            check(vers_ok, tag + 'About shows the newest version of every program inside')
            pg.locator('#about button', has_text=tabs[-1]['label']).first.click(); pg.wait_for_timeout(300)
            check(pg.locator('#about:visible').count() == 0 and pg.locator('#tabs button.on').get_attribute('data-id') == tabs[-1]['id'], tag + 'a button in About opens that tab')

            # the address remembers the tab
            first, last = tabs[0], tabs[-1]
            pg.goto(addr(hub, how) + '#' + last['id']); pg.wait_for_timeout(700)
            check(pg.locator('#tabs button.on').get_attribute('data-id') == last['id'], tag + '#%s in the address opens that tab' % last['id'])
            pg.click('#tabs button[data-id=%s]' % first['id']); pg.wait_for_timeout(300)
            check(pg.evaluate('location.hash') == '#' + first['id'], tag + 'clicking a tab puts it in the address')
            pg.evaluate("location.hash='#%s'" % last['id']); pg.wait_for_timeout(500)
            check(pg.locator('#tabs button.on').get_attribute('data-id') == last['id'], tag + 'changing the address changes the tab')
            ctx.close()

    # ---- behaviour that does not depend on file:// or http:// : run on http (a hub's frames are same-origin srcdoc) ----
    def fresh(hub, how='file'):
        ctx = b.new_context(accept_downloads=True, viewport={'width': 1366, 'height': 800})
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.goto(addr(hub, how)); pg.wait_for_timeout(500)
        return ctx, pg, errs

    # ---- Folder Tools: work stays in a tab; Refresh touches only its own tab ----
    ctx, pg, errs = fresh('folder')
    pg.click('button[data-id=organizer]'); wait_inner(pg, 'ft', {'pick': {'sel': '#tabs button[data-t=organizer]'}})
    fr = inner_frame(pg, 'ft')
    n = fr.locator('#main section:visible input').first
    org_default = n.input_value() if fr.locator('#main section:visible input').count() else None
    inputs = fr.locator('#main section:visible input:not([type=file]):not([type=checkbox])')
    box1 = inputs.nth(0) if inputs.count() else None
    check(box1 is not None, 'Folder Tools: Organizer has a box to type in')
    before1 = box1.input_value()
    box1.fill('12')
    pg.click('button[data-id=gather]'); wait_inner(pg, 'ft', {'pick': {'sel': '#tabs button[data-t=gather]'}})
    g_box = poke(fr)
    g_val = None
    if g_box is not None: g_box.fill('zzz-keep'); g_val = 'zzz-keep'
    pg.click('button[data-id=organizer]'); wait_inner(pg, 'ft', {'pick': {'sel': '#tabs button[data-t=organizer]'}})
    check(fr.locator('#main section:visible input:not([type=file]):not([type=checkbox])').nth(0).input_value() == '12', 'Folder Tools: what you typed in Organizer is still there after visiting Gather Files')
    fr.locator('.tt-panelhead:visible .tt-refresh').click(); pg.wait_for_timeout(400)
    check(fr.locator('#main section:visible input:not([type=file]):not([type=checkbox])').nth(0).input_value() == before1, 'Folder Tools: Refresh puts the Organizer back to how it opened')
    pg.click('button[data-id=gather]'); wait_inner(pg, 'ft', {'pick': {'sel': '#tabs button[data-t=gather]'}})
    if g_val is not None:
        check(poke(fr).input_value() == g_val, 'Folder Tools: refreshing Organizer left Gather Files alone')
    pg.click('button[data-id=dupes]'); wait_inner(pg, 'ft', {'pick': {'sel': '#tabs button[data-t=dupes]'}})
    check('byte for byte' in fr.locator('#help').inner_text(), 'Folder Tools: the Duplicate Finder tab is the byte-for-byte one (its help says so)')
    # Date Folder Creator: its own frame; Preview works; the folder picker call is not blocked by the frame
    pg.click('button[data-id=dates]'); pg.wait_for_timeout(600)
    dfc = inner_frame(pg, 'dfc')
    dfc.evaluate("""()=>{window.__pe=[];const o=window.showDirectoryPicker;window.showDirectoryPicker=async function(...a){try{return await o.apply(this,a)}catch(e){window.__pe.push(e.name);throw e}}}""")
    dfc.click('#pick'); pg.wait_for_timeout(600)
    pe = dfc.evaluate('()=>window.__pe')
    check(len(pe) >= 1 and 'SecurityError' not in pe, 'Folder Tools: the folder picker can be opened from inside the page (%s)' % pe, pe)
    dfc.click('#pv'); pg.wait_for_timeout(700)
    check(len(dfc.locator('#tree').inner_text()) > 0 or len(dfc.locator('#sum').inner_text()) > 0, 'Folder Tools: Date Folder Creator Preview lists folders')
    # Date Folder Creator keeps its frame when Refresh reloads it
    dfc.locator('#ttHead .tt-refresh').click(); pg.wait_for_timeout(700)
    check(pg.locator('iframe[data-part=dfc].on').count() == 1 and inner_frame(pg, 'dfc').locator('#pv').count() == 1, 'Folder Tools: Refresh on a one-screen program reloads it inside its frame')
    check(not errs, 'Folder Tools: no errors in this run', errs[:3]); ctx.close()

    # ---- File Tools: scroll and typed text are kept; Excel Cleanup runs, downloads inside a frame; Compare Two Lists runs ----
    ctx, pg, errs = fresh('file')
    pg.click('button[data-id=cleanup]'); pg.wait_for_timeout(700)
    cl = inner_frame(pg, 'cln')
    cl.locator('#loadSlot input[type=file]').set_input_files(xl); pg.wait_for_timeout(500)
    cl.evaluate('window.scrollTo(0,300)'); y0 = cl.evaluate('window.scrollY')
    pg.click('button[data-id=pdf]'); pg.wait_for_timeout(900)
    pg.click('button[data-id=cleanup]'); pg.wait_for_timeout(300)
    y1 = cl.evaluate('window.scrollY')
    check(y0 > 100 and abs(y1 - y0) <= 2, 'File Tools: Excel Cleanup is still scrolled where you left it (%s -> %s)' % (y0, y1), (y0, y1))
    cl.check('#opSplit'); cl.fill('#splitCol', 'A'); cl.select_option('#splitDelim', '-'); cl.select_option('#splitWhich', 'first')
    cl.click('#run'); pg.wait_for_timeout(700)
    with pg.expect_download() as d: cl.click('#dlBtn')
    out = os.path.join(tmp, 'out.xlsx'); d.value.save_as(out)
    rows = [list(r_) for r_ in openpyxl.load_workbook(out)['Data'].iter_rows(values_only=True)]
    check(rows[1][:2] == ['AB', '12-34'] and rows[4][:2] == ['A', 'B-C-D'], 'File Tools: Excel Cleanup splits at the first "-" and the file downloads from inside the page', rows)
    cl.locator('#ttHead .tt-refresh').click(); pg.wait_for_timeout(700)
    cl = inner_frame(pg, 'cln')
    check(cl.locator('#splitCol').input_value() == '' and cl.locator('#ttHead').count() == 1, 'File Tools: Refresh starts Excel Cleanup over')
    # Compare Two Lists: paste two lists
    pg.click('button[data-id=lists]'); pg.wait_for_timeout(700)
    lc = inner_frame(pg, 'lc')
    lc.locator('#srcA textarea').fill('a1\na2\na3'); lc.locator('#srcB textarea').fill('a2\na3\na4')
    lc.click('#run'); pg.wait_for_timeout(600)
    st = lc.locator('#stats').inner_text().replace('\n', ' ')
    check(lc.locator('#resCard:visible').count() == 1 and '1 only in A 1 only in B 2 in both' in st, 'File Tools: Compare Two Lists compares two pasted lists (1 only in A, 1 only in B, 2 in both)', st)
    # Excel Match tab shows the Excel Match panel only
    pg.click('button[data-id=xlmatch]'); wait_inner(pg, 'ft', {'pick': {'sel': '#tabs button[data-t=xlmatch]'}})
    ft = inner_frame(pg, 'ft')
    check(ft.locator('.tt-panelhead:visible h2').inner_text() == 'Excel Match', 'File Tools: the Excel Match tab shows Excel Match')
    # PDF Merge and Split: two made-up PDFs (2 and 3 pages) are combined and the result downloads
    import pypdf
    pdfs = []
    for name, n_pages in (('a.pdf', 2), ('b.pdf', 3)):
        w_ = pypdf.PdfWriter()
        for _ in range(n_pages): w_.add_blank_page(width=200, height=200)
        fp = os.path.join(tmp, name); w_.write(fp); pdfs.append(fp)
    pg.click('button[data-id=pdf]'); pg.wait_for_timeout(900)
    pf = inner_frame(pg, 'pdf')
    pf.locator('#mDropFiles input[type=file]').set_input_files(pdfs); pg.wait_for_timeout(1000)
    pf.click('#mRun'); pg.wait_for_timeout(1500)
    with pg.expect_download() as d: pf.click('#mDl')
    outp = os.path.join(tmp, 'merged.pdf'); d.value.save_as(outp)
    check(len(pypdf.PdfReader(outp).pages) == 5, 'File Tools: PDF Merge and Split combines two PDFs (2 + 3 pages = 5) inside the page')
    # Test Time Averages: a small made-up CSV (cable K1 tested at 9:00, 9:10, 9:30; cable K2 at 9:40) -> K1 takes 30 min (first test to last test), 10 min between cables
    csvp = os.path.join(tmp, 'times.csv')
    open(csvp, 'w', encoding='utf-8').write('Date,Time,Cable ID\n12/14/2026,9:00 AM,K1\n12/14/2026,9:10 AM,K1\n12/14/2026,9:30 AM,K1\n12/14/2026,9:40 AM,K2\n')
    pg.click('button[data-id=timeavg]'); pg.wait_for_timeout(900)
    ta = inner_frame(pg, 'tta')
    check(pg.locator('iframe[data-part=tta].on').count() == 1 and ta.locator('header.tt-head:visible').count() == 0, 'File Tools: the Test Time Averages tab opens with the program title bar hidden')
    ta.locator('#tsSlot input[type=file]').set_input_files(csvp); pg.wait_for_timeout(900)
    st = ta.locator('#stats').inner_text().replace('\n', ' ')
    check('4 tests used' in st and '30 min to do one cable' in st and '10 min between one cable and the next' in st, 'File Tools: Test Time Averages works out 30 min to do a cable and 10 min between cables from a CSV', st)
    ta.locator('#ttHead .tt-refresh').click(); pg.wait_for_timeout(700)
    ta = inner_frame(pg, 'tta')
    check(ta.locator('#resCard:visible').count() == 0 and ta.locator('#ttHead').count() == 1, 'File Tools: Refresh starts Test Time Averages over')
    # Label Maker 1.2 is inside: the plain-paper sheet is offered
    pg.click('button[data-id=labels]'); pg.wait_for_timeout(900)
    lm = inner_frame(pg, 'lbl')
    check(any(o.startswith('Plain paper') for o in lm.locator('#preset option').all_inner_texts()), 'File Tools: Label Maker has the Plain paper sheet')
    check(not errs, 'File Tools: no errors in this run', errs[:3]); ctx.close()

    # ---- EXFO Tools: the job builder builds cables; the List Compare tab shows only the folder check; OTDR tabs switch ----
    ctx, pg, errs = fresh('exfo')
    pg.click('button[data-id=jobs]'); pg.wait_for_timeout(700)
    jb = inner_frame(pg, 'job')
    jb.locator('main textarea').first.fill('CBL-A\nCBL-B')
    jb.get_by_role('button', name=re.compile('Create cables')).click(); pg.wait_for_timeout(300)
    check('CBL-A' in jb.locator('main').inner_text(), 'EXFO Tools: Jobs makes cables from pasted names')
    pg.click('button[data-id=lists]'); wait_inner(pg, 'job', {'pick': {'sel': '#nav button', 'text': 'Lists'}})
    pg.click('button[data-id=jobs]'); wait_inner(pg, 'job', {'pick': {'sel': '#nav button', 'text': 'Jobs'}})
    check('CBL-A' in jb.locator('main').inner_text(), 'EXFO Tools: the cables are still there after Lists and back')
    pg.click('button[data-id=audit]'); wait_inner(pg, 'lc', MAN['exfo']['groups'][2]['tabs'][0])
    lc = inner_frame(pg, 'lc')
    check(lc.locator('#tabAudit:visible').count() == 1 and lc.locator('#tabLists:visible').count() == 0, 'EXFO Tools: the folder check tab shows the folder check, not the two-list compare')
    pg.click('button[data-id=read]'); wait_inner(pg, 'otdr', MAN['exfo']['groups'][0]['tabs'][1])
    ot = inner_frame(pg, 'otdr')
    check(ot.locator('.tt-panelhead:visible h2').inner_text() == 'Read fields to Excel / CSV', 'EXFO Tools: OTDR "Read fields" tab opens')
    wk = ot.evaluate("""()=>{try{const u=URL.createObjectURL(new Blob(['postMessage(1)'],{type:'text/javascript'}));const w=new Worker(u);w.terminate();return 'ok'}catch(e){return e.name}}""")
    check(wk == 'ok', 'EXFO Tools: a background worker (what the PDF reader uses) can start inside the page', wk)
    check(not errs, 'EXFO Tools: no errors in this run', errs[:3]); ctx.close()

    # ---- dark mode: the page and its frames follow the computer's setting ----
    ctx = b.new_context(color_scheme='dark', viewport={'width': 1280, 'height': 800}); pg = ctx.new_page()
    pg.goto(addr('file', 'file')); pg.wait_for_timeout(600)
    bg = pg.evaluate("getComputedStyle(document.body).backgroundColor")
    check(bg != 'rgb(243, 241, 238)', 'dark mode: the page background changes (%s)' % bg, bg); ctx.close()

    # ---- Round 2: one Look button next to About switches every tab; name boxes, Columns and drop areas are inside the frames ----
    for hub, tag in (('file', 'File Tools'), ('folder', 'Folder Tools'), ('exfo', 'EXFO Tools')):
        ctx, pg, errs = fresh(hub, 'http')
        th = pg.locator('header .tt-theme')
        check(th.count() == 1 and pg.locator('header .ab + .tt-theme').count() == 1, tag + ': one Look button, right next to About')
        ids = [x.get_attribute('data-id') for x in pg.locator('#tabs button[data-id]').all()]
        for i in ids:
            pg.click('#tabs button[data-id=%s]' % i); pg.wait_for_timeout(500)
        frs = [f for f in pg.frames if f != pg.main_frame]
        check(len(frs) >= 1, tag + ': the tabs are loaded (%d frames)' % len(frs))
        label = lambda: th.inner_text().strip()
        check('Auto' in label(), tag + ': Look starts on Auto (%s)' % label(), label())
        th.click(); pg.wait_for_timeout(250)
        check(pg.evaluate("document.documentElement.dataset.theme") == 'light' and all(f.evaluate("document.documentElement.dataset.theme") == 'light' for f in frs), tag + ': one click on Look sets the page and every tab to Light')
        th.click(); pg.wait_for_timeout(250)
        check(pg.evaluate("document.documentElement.dataset.theme") == 'dark' and all(f.evaluate("document.documentElement.dataset.theme") == 'dark' for f in frs), tag + ': a second click sets the page and every tab to Dark')
        bgs = [f.evaluate("getComputedStyle(document.body).backgroundColor") for f in frs if f.evaluate("document.body.offsetHeight") > 0]
        check(bgs and all(c != 'rgb(243, 241, 238)' and c != 'rgb(255, 255, 255)' for c in bgs), tag + ': in Dark the tabs have a dark background', bgs)
        pg.reload(); pg.wait_for_timeout(700)
        check(pg.evaluate("document.documentElement.dataset.theme") == 'dark', tag + ': Dark is remembered after reopening')
        pg.click('#tabs button[data-id=%s]' % ids[-1]); pg.wait_for_timeout(700)
        fr = [f for f in pg.frames if f != pg.main_frame]
        check(fr and all(f.evaluate("document.documentElement.dataset.theme") == 'dark' for f in fr), tag + ': a tab opened after the switch starts in Dark')
        th = pg.locator('header .tt-theme'); th.click(); pg.wait_for_timeout(250)
        check(pg.evaluate("document.documentElement.dataset.theme") is None and all(f.evaluate("document.documentElement.dataset.theme") is None for f in [f for f in pg.frames if f != pg.main_frame]), tag + ': the third click goes back to Auto in the page and every tab')
        if hub == 'file':
            pg.click('#tabs button[data-id=cleanup]'); pg.wait_for_timeout(500)
            fr = inner_frame(pg, 'cln')
            check(fr.locator('#outName').input_value() == '{file}_cleaned' and fr.locator('.tt-theme:visible').count() == 0, tag + ': Excel Cleanup has its file-name box and no second Look button')
        if hub == 'folder':
            pg.click('button[data-id=report]'); wait_inner(pg, 'ft', {'pick': {'sel': '#tabs button[data-t=report]'}})
            fr = inner_frame(pg, 'ft')
            check(fr.locator('.nmrow .tt-name').count() >= 1 and fr.locator('.tt-zone').count() >= 1, tag + ': Folder Report has file-name boxes and a drop area')
        if hub == 'exfo':
            pg.click('button[data-id=jobs]'); pg.wait_for_timeout(600)
            fr = inner_frame(pg, 'job')
            check(fr.locator('#nmbar .tt-name:visible').count() == 2 and fr.locator('.tt-theme:visible').count() == 0, tag + ': the job builder has its two file-name boxes and no second Look button')
        check(not errs, tag + ': no errors in the Round 2 checks', errs[:3]); ctx.close()
    b.close()

print('\nALL PASS' if not fails else '\n%d FAILED' % fails)
sys.exit(1 if fails else 0)
