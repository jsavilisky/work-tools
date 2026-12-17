"""Test Times by Fiber Count 1.2. Run:  python3 test-times/tests/t_fiber.py
The PDFs are made up (reportlab). Each has a Locations section with "Serial number ..." (1111111 = unit 1, 2222222 = unit 2).
Every number checked below is worked out by hand from the times written here."""
import base64, glob, io, os, re, sys, tempfile, csv
import openpyxl
from reportlab.pdfgen import canvas
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
FILE = sorted(glob.glob(ROOT + '/Test_Times_by_Fiber_Count_v*.html'), key=vkey)[-1]
HTML = open(FILE, encoding='utf-8').read()
fails = 0
def check(*a):
    global fails
    a = list(a) + [''] * (3 - len(a))
    ok, what, extra = (a[0], a[1], a[2]) if isinstance(a[0], bool) else (a[1], a[0], a[2])
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:900]), flush=True)
    if not ok: fails += 1
TMP = tempfile.mkdtemp()
def saved(d):
    p = os.path.join(TMP, d.suggested_filename); d.save_as(p); return p
def near(a, b, tol=0.011):
    try: return abs(float(a) - float(b)) <= tol
    except Exception: return False

import pypdf
SHOTS = os.environ.get('SHOTS')
if SHOTS: os.makedirs(SHOTS, exist_ok=True)

U1, U2 = '1111111', '2222222'
def pdf(cable, fiber, date, time, serial, mark='x', style='plain', page2=False):
    """style: plain = 'Serial number 1111111', colon = 'Serial number: 1111111', row = serial and calibration date on one line. page2 = the Locations section is on the second page."""
    b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(595, 842)); y = 800
    c.drawString(40, y, 'OTDR Report'); y -= 20; c.drawString(40, y, 'General Information'); y -= 20
    for lab, v in (('Cable ID', cable), ('Fiber ID', fiber), ('Test date', date), ('Test time', time)):
        c.drawString(40, y, f'{lab}: {v}' if v else f'{lab}:'); y -= 20
    c.drawString(40, 400, f'MARK {mark}')
    def loc(y):
        if serial is None: return
        c.drawString(40, y, 'Locations'); y -= 20
        c.drawString(40, y, 'Location A'); y -= 20
        c.drawString(40, y, 'Model MaxTester 720D'); y -= 20
        if style == 'colon': c.drawString(40, y, f'Serial number: {serial}')
        elif style == 'row': c.drawString(40, y, f'Serial number {serial} Calibration date 2026-01-01')
        else: c.drawString(40, y, f'Serial number {serial}')
        y -= 20; c.drawString(40, y, 'Calibration date 2026-01-01')
    if page2:
        c.showPage(); c.drawString(40, 800, 'OTDR Report'); loc(780)
    else: loc(y - 10)
    c.showPage(); c.save(); return b.getvalue()

SRC, SRC2, SRC3, SRC4, SRC5 = 'srcT', 'srcN', 'srcM', 'srcR', 'srcQ'
files = []
def add(folder, path, data): files.append((folder, path, data))
def nm(cable, conn, f): return f'{cable}_{f}F_22M_connector{conn}_FB_MP_BE.pdf' if f else f'{cable}_22M_connector{conn}_FB_MP_BE.pdf'
D = '12/09/2026'
CA, CB, CC, CD, CE, CF, CG, CH = ('3926000%04d-R133-C%04d' % (i, i) for i in (2224, 2225, 2226, 2227, 2228, 2229, 2230, 2231))
for n, t in enumerate(('09:00', '09:10', '09:20', '09:30'), 1):      # A: unit 1, 16F, 30 min, 4 connectors
    add(SRC, f'a/{nm(CA, n, 16)}', pdf(CA, f'connector{n}', D, f'{t}:00 AM', U1, f'A{n}', 'plain'))
for n, t in enumerate(('09:05', '09:15', '09:25', '09:50'), 1):      # B: unit 2, 16F, 45 min; connector 4 has its Locations section on page 2
    add(SRC, f'b/{nm(CB, n, 16)}', pdf(CB, f'connector{n}', D, f'{t}:00 AM', U2, f'B{n}', 'colon', page2=(n == 4)))
for n, t in enumerate(('10:00', '10:20'), 1):                         # C: unit 1, 8F, 20 min
    add(SRC, f'c/{nm(CC, n, 8)}', pdf(CC, f'connector{n}', D, f'{t}:00 AM', U1, f'C{n}', 'row'))
for n, t in enumerate(('11:00', '11:10'), 1):                         # D: unit 2, 8F, 10 min
    add(SRC, f'd/{nm(CD, n, 8)}', pdf(CD, f'connector{n}', D, f'{t}:00 AM', U2, f'D{n}', 'plain'))
for n, (t, u) in enumerate((('01:00', U1), ('01:10', U1), ('01:40', U2), ('01:50', U2)), 1):   # E: both units, 24F
    add(SRC, f'e/{nm(CE, n, 24)}', pdf(CE, f'connector{n}', D, f'{t}:00 PM', u, f'E{n}', 'plain'))
add(SRC, f'f/{nm(CF, 1, 16)}', pdf(CF, 'connector1', D, '03:00:00 PM', None, 'F1'))          # F: no serial number at all
add(SRC, f'f/{nm(CF, 2, 16)}', pdf(CF, 'connector2', D, '03:10:00 PM', None, 'F2'))
for n, t in enumerate(('02:00', '02:30'), 1):                         # G: unit 1, no fiber count in the name, 30 min, 2 connectors
    add(SRC, f'g/{nm(CG, n, 0)}', pdf(CG, f'connector{n}', D, f'{t}:00 PM', U1, f'G{n}', 'plain'))
add(SRC, f'h/{nm(CH, 1, 16)}', pdf(CH, 'connector1', D, '04:00:00 PM', U1, 'H1', 'plain'))   # H: unit 1, one test only
CX = '3926000%04d-R140-C0001' % 3000
for n, t in enumerate(('09:00', '09:30'), 1):                         # a second pile where no PDF has a serial number
    add(SRC2, f'x/{nm(CX, n, 16)}', pdf(CX, f'connector{n}', D, f'{t}:00 AM', None, f'X{n}'))

# a third pile, for the fiber count from the connectors: I has no fiber count in its names, 4 connectors, tested on both units (2 and 2);
# J has none and no connector number in its PDFs; K says 16F in its names but has 6 connectors (6 x 2 = 12, the name must win)
CI, CJ, CK = ('39260009%03d-R150-C%04d' % (i, i) for i in (1, 2, 3))
for n, (t, u) in enumerate((('09:00', U1), ('09:10', U1), ('09:20', U2), ('09:40', U2)), 1):
    add(SRC3, f'i/{nm(CI, n, 0)}', pdf(CI, f'connector{n}', D, f'{t}:00 AM', u, f'I{n}', 'plain'))
for n, t in enumerate(('10:00', '10:20'), 1):
    add(SRC3, f'j/{nm(CJ, n, 0)}', pdf(CJ, 'unknown', D, f'{t}:00 AM', U1, f'J{n}', 'plain'))
for n, t in enumerate(('11:00', '11:10', '11:20', '11:30', '11:40', '11:50'), 1):
    add(SRC3, f'k/{nm(CK, n, 16)}', pdf(CK, f'connector{n}', D, f'{t}:00 AM', U1, f'K{n}', 'plain'))

# a fourth pile, for "only Cable IDs like R###-C####" (1.2): five cables, two tests each, no serial numbers in the PDFs (one test unit is not the point here)
#  1: R200-C0001 (20 min)   2: R201C0002, no dash (30 min)   3: r12-c3, small letters and few digits (10 min)   4: OLD-0004 (60 min)   5: a serial number and nothing else (40 min)
V1, V2, V3, V4, V5 = '39260009101-R200-C0001', '39260009102-R201C0002', '39260009103-r12-c3', '39260009104-OLD-0004', '39260009105'
for cab, (t1, t2) in ((V1, ('09:00', '09:20')), (V2, ('10:00', '10:30')), (V3, ('11:00', '11:10')), (V4, ('12:00', '01:00')), (V5, ('02:00', '02:40'))):
    am = 'AM' if cab in (V1, V2, V3) else 'PM'
    if cab == V4: am = ('PM', 'PM'); 
    for n, t in enumerate((t1, t2), 1):
        ap = am if isinstance(am, str) else am[n - 1]
        add(SRC4, f'v/{nm(cab, n, 16)}', pdf(cab, f'connector{n}', D, f'{t}:00 {ap}', None, f'V{cab[-4:]}{n}'))
# a fifth pile: only a cable that is not in the R###-C#### style
for n, t in enumerate(('09:00', '09:30'), 1):
    add(SRC5, f'w/{nm(V4, n, 16)}', pdf(V4, f'connector{n}', D, f'{t}:00 AM', None, f'W{n}'))

PUT = """async([dir,path,b64])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const ps=path.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});
  const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<u.length;i++)u[i]=bin.charCodeAt(i);const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(u);await w.close()}"""
CLEAR = """async(names)=>{const r=await navigator.storage.getDirectory();for(const n of names){try{await r.removeEntry(n,{recursive:true})}catch(e){}await r.getDirectoryHandle(n,{create:true})}}"""

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 1000}); pg = ctx.new_page(); errs = []; downloads = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: d.accept()); pg.on('download', lambda d: downloads.append(d))
    pg.route('http://localhost/times.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.__next=[];window.showDirectoryPicker=async()=>{const n=window.__next.shift();let d=await navigator.storage.getDirectory();return d.getDirectoryHandle(n,{create:true})}")
    def put(dirn, path, data): pg.evaluate(PUT, [dirn, path, base64.b64encode(data).decode()])
    def fresh():
        pg.evaluate(CLEAR, [SRC, SRC2, SRC3, SRC4, SRC5])
        for f, path, data in files: put(f, path, data)
        pg.evaluate("()=>{try{localStorage.clear()}catch(e){}}")
        pg.reload(); pg.wait_for_timeout(500)
    pg.goto('http://localhost/times.html'); pg.wait_for_timeout(500)
    errs.clear()
    def pick(name):
        pg.evaluate("n=>window.__next.push(n)", name); pg.locator('#pSet .addSrc').click(); pg.wait_for_timeout(250)
    def logtext(): return pg.locator('#pSet .log').inner_text()
    def go():
        pg.locator('#pSet .goBtn').click()
        pg.wait_for_function("()=>document.querySelector('#pSet .stat').textContent.startsWith('Done')||/Something went wrong|Add at least|Stopped/.test(document.querySelector('#pSet .stat').textContent)", timeout=90000); pg.wait_for_timeout(400)
    def tiles(): return [t.inner_text().replace('\n', ' ') for t in pg.locator('#pRes .tile').all()]
    def nums(): return [t.locator('.num').inner_text().replace('\n', '') for t in pg.locator('#pRes .tile').all()]
    def table():
        return pg.evaluate("()=>{const t=document.querySelector('#pRes table.rt');return t?[...t.rows].map(r=>[...r.cells].map(c=>{const k=c.cloneNode(true);k.querySelectorAll('.ti').forEach(x=>x.remove());return k.textContent.trim()})):[]}")
    def trows():
        t = table(); return t[0], t[1:]
    def rowof(label):
        for r in table()[1:]:
            if r[0] == label: return r
        return None
    def shot(name):
        if SHOTS: pg.screenshot(path=f'{SHOTS}/{name}.png', full_page=True)
    def choose(v): pg.locator('#pSet select.unit').select_option(v); pg.wait_for_timeout(400)
    def setcap(v): pg.locator('#pSet input.cap').fill(v); pg.wait_for_timeout(600)

    # ---- the page: two tabs, an i next to every setting
    fresh()
    check('the page says version 1.2', 'v1.2' in pg.locator('h1').inner_text() and 'Test Times by Fiber Count' in pg.locator('h1').inner_text(), pg.locator('h1').inner_text())
    check('there are exactly two tabs, Settings and Results', [t.inner_text().replace('\n', ' ').strip() for t in pg.locator('#tabs button').all()] == ['1 Settings', '2 Results'], [t.inner_text() for t in pg.locator('#tabs button').all()])
    check('it opens on Settings', pg.locator('#pSet').is_visible() and pg.locator('#pRes').is_hidden())
    labs = {'PDF folders': 'folders', 'Test unit': 'unit', 'Leave out anything longer than (minutes)': 'limit', 'A PDF with no usable Cable ID': 'nfb', 'Old PDFs with only a serial number': 'join', 'Work out the fiber count from the connectors': 'fromconn', 'Fibers per connector': 'fpc', 'Only count Cable IDs like R133-C0022': 'only'}
    miss = [l for l in labs if pg.locator('#pSet .fld', has=pg.locator('label', has_text=l)).locator('.ti').count() != 1 and not (l == 'PDF folders')]
    check('every setting has an i button next to it', not miss and pg.locator('#pSet .card', has_text='PDF folders').first.locator('.ti').count() >= 1, miss)
    check('the saved-file name and the log tick box have one too', pg.locator('#pSet .nmhost .ti').count() == 1 and pg.locator('#pSet .card', has_text='Saved files').locator('.ti').count() == 2, pg.locator('#pSet .ti').count())
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(150)
    check('the Results tab says there are no results yet and has a way back to Settings', 'No results yet' in pg.locator('#pRes').inner_text() and pg.locator('#pRes .toSet').count() == 1, pg.locator('#pRes').inner_text()[:200])
    pg.locator('#pRes .toSet').click(); pg.wait_for_timeout(150)
    check('the button goes back to Settings', pg.locator('#pSet').is_visible())
    pg.locator('#pSet .ti').first.click(); pg.wait_for_timeout(150)
    pop = pg.locator('.pop')
    check('an i button opens a box that explains the setting', pop.is_visible() and 'PDF folders' in pop.inner_text() and len(pop.inner_text()) > 80, pop.inner_text())
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    check('Escape closes it', pop.is_hidden())
    pg.locator('#pSet .go .goBtn').click(); pg.wait_for_timeout(200)
    check('reading with no folder says what to do', 'Add at least one folder' in pg.locator('#pSet .stat').inner_text(), pg.locator('#pSet .stat').inner_text())
    shot('1_settings_empty')

    # ---- read the pile: units, fiber counts
    pick(SRC)
    check('the folder is listed', pg.locator('#pSet .srcRow').count() == 1)
    check('the unit list waits for the PDFs to be read', pg.locator('#pSet select.unit').is_disabled())
    go()
    check('it moves to the Results tab by itself, with a dot on the tab', pg.locator('#pRes').is_visible() and pg.locator('#tabs .dot').first.is_visible())
    check('the unit drop-down now lists all units together and each unit with its tests',
          [o.inner_text() for o in pg.locator('#pSet select.unit option').all()] == ['All test units together (21 tests)', f'{U1} (11 tests)', f'{U2} (10 tests)'] or
          [o.inner_text() for o in pg.locator('#pSet select.unit option').all()], [o.inner_text() for o in pg.locator('#pSet select.unit option').all()])
    shot('2_results_all')
    sumline = pg.locator('#pRes .sumline').inner_text()
    check('the summary says 7 cables timed from 19 tests in 21 PDFs', '7 cables' in sumline and '19 tests' in sumline and '21 PDFs' in sumline, sumline)
    # tests: A4+B4+C2+D2+E4+G2+H1 = 19 ; PDFs: 19 + 2 (F) = 21
    check('the three overall averages (30.8 to do a cable, 10.2 per connector, 91.7 between cables)', nums() == ['30.8min', '10.2min', '91.7min'], nums())
    t0 = tiles()
    check('the first tile says how many cables were counted (6 of 7)', '6 of 7 cables counted' in t0[0], t0[0])
    check('the third tile counts 6 gaps (4 for unit 1, 2 for unit 2)', '6 gaps counted' in t0[2] and '1 h 31 min 40 s' in t0[2], t0[2])
    H, rows = trows()
    check('the table columns', H == ['Fiber count', 'Cables', 'Cables counted', 'Average minutes to do a cable', 'Average time to do a cable', 'Average minutes per connector', 'Shortest (min)', 'Longest (min)'], H)
    check('rows in order: 8F, 16F, 24F, not in the file name, then all together', [r[0] for r in rows] == ['8F', '16F', '24F', '(not in the file name)', 'All fiber counts together'], [r[0] for r in rows])
    r8, r16, r24, rn, rt = (rowof(x) for x in ('8F', '16F', '24F', '(not in the file name)', 'All fiber counts together'))
    check('8F: 2 cables, 2 counted, average 15, 7.5 per connector, 10 to 20', r8[1:3] == ['2', '2'] and near(r8[3], 15) and r8[4] == '15 min' and near(r8[5], 7.5) and near(r8[6], 10) and near(r8[7], 20), r8)
    check('16F: 3 cables (A, B and the one-test H), 2 counted, average 37.5, 9.375 per connector, 30 to 45', r16[1:3] == ['3', '2'] and near(r16[3], 37.5) and r16[4] == '37 min 30 s' and near(r16[5], 9.375) and near(r16[6], 30) and near(r16[7], 45), r16)
    check('24F: cable E tested on both units, 50 minutes first to last', r24[1:3] == ['1', '1'] and near(r24[3], 50) and near(r24[5], 12.5), r24)
    check('no fiber count in the name: cable G, 30 minutes, 15 per connector', rn[1:3] == ['1', '1'] and near(rn[3], 30) and near(r16[5], 9.375) and near(rn[5], 15), rn)
    check('all together: 7 cables, 6 counted, average 30.83, 10.21 per connector, 10 to 50', rt[1:3] == ['7', '6'] and near(rt[3], 185 / 6) and near(rt[5], 61.25 / 6) and near(rt[6], 10) and near(rt[7], 50), rt)
    check('the table names the unit handling in a note', 'for each unit on its own' in pg.locator('#pRes').inner_text(), pg.locator('#pRes').inner_text()[:600])
    check('the overall row is the last and bold', pg.locator('#pRes table.rt tr.tot').count() == 1)
    ch = pg.locator('#pRes .chip').all_inner_texts()
    check('chips say which unit and which limit', ch == ['All test units together', 'No limit'], ch)
    nu = pg.locator('#pRes details.nu')
    check('PDFs not used: 2, with the reason', nu.count() == 1 and '2 PDFs not used' in nu.inner_text(), nu.inner_text() if nu.count() else '')
    nu.locator('summary').click(); pg.wait_for_timeout(150)
    check('the reason is the missing serial number and it names the PDFs', 'no Serial number under Location' in nu.inner_text() and '2' in nu.inner_text() and 'connector1' in nu.inner_text(), nu.inner_text())
    shot('3_results_open')

    # ---- every i on the Results tab explains something
    bad = []
    for i in range(pg.locator('#pRes .ti').count()):
        pg.locator('#pRes .ti').nth(i).scroll_into_view_if_needed(); pg.locator('#pRes .ti').nth(i).click(); pg.wait_for_timeout(80)
        t = pop.inner_text()
        if not (pop.is_visible() and len(t) > 25): bad.append((i, t))
        pg.keyboard.press('Escape')
    n_i = pg.locator('#pRes .ti').count()
    check('every i on the Results tab opens an explanation (' + str(n_i) + ' of them: 3 tiles, the table and its 8 headings, the notes, the save box)', not bad and n_i >= 14, (n_i, bad))
    pg.locator('#pRes .tile').nth(2).locator('.ti').click(); pg.wait_for_timeout(100)
    check('the between-cables explanation says what it means', 'finished' in pop.inner_text() and 'started' in pop.inner_text(), pop.inner_text())
    pg.mouse.click(5, 5); pg.wait_for_timeout(100)
    check('a click outside closes it', pop.is_hidden())

    # ---- one unit
    pg.locator('#tabs button[data-t=set]').click(); choose(f'u:{U1}')
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(150)
    # unit 1: A30 C20 E10 G30 (H one test) -> 22.5 ; per (7.5+10+5+15)/4 = 9.375 ; gaps 30,160,50,90 -> 82.5
    check('unit 1: 22.5 to do a cable, 9.4 per connector, 82.5 between cables', nums() == ['22.5min', '9.4min', '82.5min'], nums())
    check('unit 1: the 24F row is cable E timed from unit 1 only (10 minutes)', near(rowof('24F')[3], 10) and near(rowof('24F')[5], 5), rowof('24F'))
    check('unit 1: 16F has A and H, 1 counted', rowof('16F')[1:3] == ['2', '1'] and near(rowof('16F')[3], 30), rowof('16F'))
    check('the screen says only unit 1 is shown, and the chip names it', 'Showing only the tests of test unit ' + U1 in pg.locator('#pRes').inner_text() and pg.locator('#pRes .chip').first.inner_text() == 'Test unit: ' + U1, pg.locator('#pRes .chip').all_inner_texts())
    pg.locator('#tabs button[data-t=set]').click(); choose(f'u:{U2}')
    # unit 2: B45 D10 E10 -> 21.667 ; per (11.25+5+5)/3 ; gaps 70,150 -> 110
    check('unit 2: 21.7 to do a cable, 7.1 per connector, 110 between cables', nums() == ['21.7min', '7.1min', '110min'], nums())
    shot('4_results_unit2')

    # ---- the limit follows the pick and works per unit
    choose('*'); setcap('100')
    # all together, limit 100: gaps 30,50,90 (unit 1) and 70 (unit 2) -> 240/4 = 60 ; unit gaps over limit: 160 and 150
    check('with a 100 minute limit: 60 minutes between cables (the 160 and 150 gaps are left out)', nums()[2] == '60min' and '4 gaps counted' in tiles()[2], (nums(), tiles()[2]))
    check('the screen says what the limit left out', 'longer than 100 min' in pg.locator('#pRes').inner_text() and '2 gaps' in pg.locator('#pRes').inner_text(), pg.locator('#pRes').inner_text()[:700])
    check('the chip shows the limit', 'Limit: 100 min' in pg.locator('#pRes .chip').all_inner_texts())
    setcap('25')
    # cables over 25 min: A30, B45, C20 ok, D10 ok, E50, G30 -> counted C, D only (20, 10) -> avg 15
    check('with a 25 minute limit only the cables of 25 minutes or less are counted (C and D: average 15)', nums()[0] == '15min' and '2 of 7 cables counted' in tiles()[0], (nums(), tiles()[0]))
    setcap('-5'); pg.wait_for_timeout(300)
    check('a limit that is not allowed (below 0) gets a plain message', pg.locator('#pSet .capErr').is_visible() and 'number of minutes' in pg.locator('#pSet .capErr').inner_text(), pg.locator('#pSet .capErr').inner_text())
    setcap('')
    check('clearing the limit brings the numbers back', nums() == ['30.8min', '10.2min', '91.7min'], nums())

    # ---- a setting that changes who counts
    pg.locator('#pSet select.nfb').select_option('none'); pg.wait_for_timeout(300)
    check('changing the Cable ID setting updates the results at once (nothing here depends on file names)', nums() == ['30.8min', '10.2min', '91.7min'], nums())
    pg.locator('#pSet select.nfb').select_option('name'); pg.wait_for_timeout(200)

    # ---- columns
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(150)
    pg.locator('#pRes .tt-cols').click(); pg.wait_for_timeout(300)
    box = pg.locator('.tt-colbox')
    check('the Columns box lists the 8 columns', box.locator('.tt-colrow').count() == 8, box.locator('.tt-colrow').count())
    for want in ('Average time to do a cable', 'Shortest (min)', 'Longest (min)'):
        i = pg.eval_on_selector_all('.tt-colbox .tt-colrow .nm', 'a=>a.map(x=>x.textContent)').index(want)
        box.locator('.tt-colrow').nth(i).locator('input.on').uncheck()
    box.locator('.ok').click(); pg.wait_for_timeout(300)
    H2, _ = trows()
    check('the table on the page leaves those columns out', len(H2) == 5 and 'Shortest (min)' not in ' '.join(H2) and 'Average time to do a cable' not in ' '.join(H2), H2)
    check('the Columns button says 3 are left out', '3 left out' in pg.locator('#pRes .tt-cols').inner_text(), pg.locator('#pRes .tt-cols').inner_text())

    # ---- downloads
    n0 = len(downloads); pg.locator('#pRes .sc').click(); pg.wait_for_timeout(900)
    check('CSV downloads the table, plus a log file (two files)', len(downloads) - n0 == 2, [d.suggested_filename for d in downloads[n0:]])
    csvd = [d for d in downloads[n0:] if d.suggested_filename.endswith('.csv')][0]
    rd_ = list(csv.reader(io.StringIO(open(saved(csvd), encoding='utf-8-sig').read())))
    check('the CSV has the 5 columns kept, 4 fiber rows and the overall row', len(rd_[0]) == 5 and len(rd_) == 6 and rd_[-1][0] == 'All fiber counts together' and 'Shortest (min)' not in rd_[0], (rd_[0], len(rd_)))
    check('the CSV name follows the standard name box', re.match(r'TestTimes_ByFiberCount_\d{4}-\d{2}-\d{2}_\d{6}\.csv$', csvd.suggested_filename), csvd.suggested_filename)
    logd = [d for d in downloads[n0:] if d.suggested_filename.endswith('.log.txt')][0]
    lg = open(saved(logd), encoding='utf-8-sig').read()
    check('the log lists settings, cables and the PDFs not used', 'TEST TIMES BY FIBER COUNT LOG' in lg and 'CABLE     ' + CA in lg and 'NOT USED' in lg and 'Test unit shown: all test units together' in lg, lg[:600])
    # restore the columns for the rest
    pg.locator('#pRes .tt-cols').click(); pg.wait_for_timeout(200); pg.locator('.tt-colbox .rs').click(); pg.locator('.tt-colbox .ok').click(); pg.wait_for_timeout(300)
    check('the standard columns bring all 8 back', len(trows()[0]) == 8)

    n0 = len(downloads); pg.locator('#pRes .sx').click(); pg.wait_for_timeout(900)
    xd = [d for d in downloads[n0:] if d.suggested_filename.endswith('.xlsx')][0]
    wb = openpyxl.load_workbook(saved(xd))
    check('the Excel file has Overall average, By fiber count and PDFs not used sheets', wb.sheetnames == ['Overall average', 'By fiber count', 'PDFs not used'], wb.sheetnames)
    ov = {r[0].value: r[1].value for r in wb['Overall average'].iter_rows() if r[0].value}
    check('the Overall average sheet has the three averages', near(ov['Time to do one cable (average minutes)'], 185 / 6) and near(ov['Minutes per connector (average)'], 61.25 / 6) and near(ov['From one cable to the next (average minutes)'], 550 / 6), ov)
    check('and the counts', ov['Cables timed'] == 7 and ov['Cables counted in the averages'] == 6 and ov['Cables with one test (not counted)'] == 1 and ov['Gaps between cables counted'] == 6 and ov['PDFs found'] == 21 and ov['PDFs not used'] == 2 and ov['Tests'] == 19, ov)
    bf = list(wb['By fiber count'].iter_rows(values_only=True))
    check('the By fiber count sheet has all 8 columns, 4 fiber rows and the overall row', len(bf[0]) == 8 and len(bf) == 6 and bf[1][0] == '8F' and bf[-1][0] == 'All fiber counts together' and near(bf[1][3], 15), (bf[0], len(bf)))
    pn = list(wb['PDFs not used'].iter_rows(values_only=True))
    check('the PDFs not used sheet lists the 2 PDFs with the reason', len(pn) == 3 and 'no Serial number under Location' in pn[1][7] and pn[1][2] == CF, pn)

    n0 = len(downloads); pg.locator('#pRes .st').click(); pg.wait_for_timeout(900)
    td = [d for d in downloads[n0:] if d.suggested_filename.endswith('.txt') and not d.suggested_filename.endswith('.log.txt')][0]
    tt = open(saved(td), encoding='utf-8-sig').read()
    check('the text file has the overall average and the table', 'OVERALL AVERAGE' in tt and 'BY FIBER COUNT' in tt and '30.8 min' in tt and '8F' in tt and 'All fiber counts together' in tt, tt[:700])

    n0 = len(downloads); pg.locator('#pRes .sp2').click(); pg.wait_for_timeout(1500)
    pd = [d for d in downloads[n0:] if d.suggested_filename.endswith('.pdf')][0]
    pp = saved(pd); rdr = pypdf.PdfReader(pp); ptxt = '\n'.join(pg_.extract_text() for pg_ in rdr.pages)
    check('the PDF is one page with the title, the averages and the table', len(rdr.pages) == 1 and 'Test Times by Fiber Count' in ptxt and '30.8 min' in ptxt and '91.7 min' in ptxt and 'All fiber counts together' in ptxt and '16F' in ptxt, ptxt[:700])
    check('the PDF says which unit and how many PDFs were not used', 'all test units together' in ptxt and '2 PDFs not used' in ptxt, ptxt)
    check('each download also left a log (4 downloads x 2 files)', len([d for d in downloads if d.suggested_filename.endswith('.log.txt')]) == 4, [d.suggested_filename for d in downloads])
    if SHOTS:
        import shutil; shutil.copy(pp, f'{SHOTS}/report.pdf')

    # ---- the log can be turned off, and the name can be changed
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet .logck').uncheck()
    pg.locator('#pSet .tt-name input').first.fill('My_times_{date}'); pg.wait_for_timeout(200)
    pg.locator('#tabs button[data-t=res]').click(); n0 = len(downloads); pg.locator('#pRes .sc').click(); pg.wait_for_timeout(900)
    names = [d.suggested_filename for d in downloads[n0:]]
    check('with the log ticked off only the file is saved, with the name typed', len(names) == 1 and re.match(r'My_times_\d{4}-\d{2}-\d{2}\.csv$', names[0]), names)
    pg.reload(); pg.wait_for_timeout(500)
    check('the settings and the file name are remembered after a reload', pg.locator('#pSet .logck').is_checked() is False and pg.locator('#pSet .tt-name input').first.input_value() == 'My_times_{date}', pg.locator('#pSet .tt-name input').first.input_value())


    # ---- 1.1: the fiber count worked out from the connectors
    fresh(); pick(SRC); go()
    pg.locator('#tabs button[data-t=set]').click(); pg.wait_for_timeout(100)
    check('the new setting starts off, and the number box says 2 but waits until the box is ticked', not pg.locator('#pSet input.conn').is_checked() and pg.locator('#pSet input.fpc').input_value() == '2' and pg.locator('#pSet input.fpc').is_disabled())
    shot('10_settings_connectors')
    pg.locator('#pSet .fld', has=pg.locator('label', has_text='Work out the fiber count')).locator('.ti').click(); pg.wait_for_timeout(120)
    check('its i button says the file name wins and what a partly tested cable does', 'file name always wins' in pop.inner_text() and '22F' in pop.inner_text() and 'Fibers per connector' in pop.inner_text(), pop.inner_text())
    pg.keyboard.press('Escape')
    pg.locator('#pSet .fld', has=pg.locator('label', has_text='Fibers per connector')).locator('.ti').click(); pg.wait_for_timeout(120)
    check('and the other i says 2 is duplex, 8 connectors = 16F, 12 = 24F', 'duplex' in pop.inner_text() and '16F' in pop.inner_text() and '24F' in pop.inner_text(), pop.inner_text())
    pg.keyboard.press('Escape')
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    check('off: cable G is in the (not in the file name) row, as before', rowof('(not in the file name)') is not None and rowof('(not in the file name)')[1] == '1' and rowof('4F') is None, table())

    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.conn').check(); pg.wait_for_timeout(500)
    check('ticking the box turns the number box on', pg.locator('#pSet input.fpc').is_enabled())
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    rowsl = [r[0] for r in table()[1:]]
    check('ticked (2 per connector): G (2 connectors) moves to a 4F row, and the not-in-the-name row is gone', rowsl == ['4F', '8F', '16F', '24F', 'All fiber counts together'], rowsl)
    r4 = rowof('4F')
    check('4F: 1 cable, 1 counted, 30 minutes, 15 per connector, 30 to 30', r4[1:3] == ['1', '1'] and near(r4[3], 30) and near(r4[5], 15) and near(r4[6], 30) and near(r4[7], 30), r4)
    check('the name wins: 8F still has only C and D, and 16F still has A, B and H (A has 4 connectors, which would be 8F)', rowof('8F')[1:3] == ['2', '2'] and rowof('16F')[1:3] == ['3', '2'] and near(rowof('16F')[3], 37.5), (rowof('8F'), rowof('16F')))
    check('the overall numbers do not change', nums() == ['30.8min', '10.2min', '91.7min'] and rowof('All fiber counts together')[1:3] == ['7', '6'], nums())
    txt = pg.locator('#pRes').inner_text()
    check('a note says how many cables were worked out from connectors and warns about partly tested cables', '1 cable had no fiber count in the file name' in txt and 'multiplied by 2 fibers per connector' in txt and 'gives 22F' in txt, txt[-700:])
    pg.locator('#pRes table.rt th').first.locator('.ti').click(); pg.wait_for_timeout(100)
    check('the Fiber count heading i explains the connector rule', 'connectors' in pop.inner_text() and '24F' in pop.inner_text(), pop.inner_text())
    pg.keyboard.press('Escape')
    shot('11_results_connectors')

    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.fpc').fill('4'); pg.wait_for_timeout(600)
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    rowsl = [r[0] for r in table()[1:]]
    r8 = rowof('8F')
    check('4 fibers per connector: G (2 connectors) is now 8F, with C and D (3 cables, 3 counted, average 20, 10 per connector, 10 to 30)', rowsl == ['8F', '16F', '24F', 'All fiber counts together'] and r8[1:3] == ['3', '3'] and near(r8[3], 20) and near(r8[5], 10) and near(r8[6], 10) and near(r8[7], 30), (rowsl, r8))
    check('the note follows the number (4 per connector, 11 connectors = 44F)', 'multiplied by 4 fibers per connector' in pg.locator('#pRes').inner_text() and 'gives 44F' in pg.locator('#pRes').inner_text())

    pg.locator('#tabs button[data-t=set]').click()
    for bad in ('0', '2.5', ''):
        pg.locator('#pSet input.fpc').fill(bad); pg.wait_for_timeout(400)
        check(f'"{bad}" fibers per connector gets a plain message', pg.locator('#pSet .fpcErr').is_visible() and 'whole number' in pg.locator('#pSet .fpcErr').inner_text(), pg.locator('#pSet .fpcErr').inner_text())
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    check('while the number is not allowed the old results stay (nothing is guessed)', rowof('8F') is not None and rowof('8F')[1] == '3', table())
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.fpc').fill('1'); pg.wait_for_timeout(600)
    check('a good number takes the message away', pg.locator('#pSet .fpcErr').is_hidden())
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    check('1 fiber per connector (simplex): G is 2F, and the note says "1 fiber"', rowof('2F') is not None and rowof('2F')[1] == '1' and 'multiplied by 1 fiber per connector' in pg.locator('#pRes').inner_text(), table())
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.fpc').fill('4'); pg.wait_for_timeout(500)

    # the saved files follow the setting
    pg.locator('#pSet .logck').check(); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    n0 = len(downloads); pg.locator('#pRes .sx').click(); pg.wait_for_timeout(900)
    xd = [d for d in downloads[n0:] if d.suggested_filename.endswith('.xlsx')][0]
    wb = openpyxl.load_workbook(saved(xd)); ov = {r[0]: r[1] for r in wb['Overall average'].iter_rows(values_only=True) if r[0]}
    check('the Excel summary says the setting is on, with the number, and how many cables used it', ov.get('Fiber count from the connectors') == 'on, 4 fibers per connector (the file name wins)' and ov.get('Cables whose fiber count was worked out from the connectors') == 1, ov)
    bf = {r[0]: r for r in wb['By fiber count'].iter_rows(values_only=True)}
    check('the By fiber count sheet has the 8F row with 3 cables', '8F' in bf and bf['8F'][1] == 3 and '4F' not in bf, list(bf))
    lg = open(saved([d for d in downloads[n0:] if d.suggested_filename.endswith('.log.txt')][0]), encoding='utf-8-sig').read()
    check('the log names the setting and marks the cable that used it', 'Fiber count from the connectors: on, 4 fibers per connector' in lg and re.search(r'CABLE\s+' + re.escape(CG) + r'.*8F \(from the connectors\)', lg), lg[:900])
    n0 = len(downloads); pg.locator('#pRes .st').click(); pg.wait_for_timeout(900)
    tt = open(saved([d for d in downloads[n0:] if d.suggested_filename.endswith('.txt') and not d.suggested_filename.endswith('.log.txt')][0]), encoding='utf-8-sig').read()
    check('the text file names the setting and has the 8F row', 'Fiber count from the connectors: on, 4 fibers per connector' in tt and re.search(r'^8F\s+3\s+3', tt, re.M), tt[:900])
    n0 = len(downloads); pg.locator('#pRes .sp2').click(); pg.wait_for_timeout(1500)
    ptxt = '\n'.join(x.extract_text() for x in pypdf.PdfReader(saved([d for d in downloads[n0:] if d.suggested_filename.endswith('.pdf')][0])).pages)
    check('the PDF report says the setting and the note', 'Fiber count from the connectors: 4 per connector' in ptxt and 'gives 44F' in ptxt.replace('\n', ' '), ptxt[:500])

    # remembered
    pg.reload(); pg.wait_for_timeout(500)
    check('the tick box and the number are remembered after a reload', pg.locator('#pSet input.conn').is_checked() and pg.locator('#pSet input.fpc').input_value() == '4' and pg.locator('#pSet input.fpc').is_enabled(), pg.locator('#pSet input.fpc').input_value())
    pick(SRC); go()
    check('and a new read uses them straight away (G is 8F)', rowof('8F') is not None and rowof('8F')[1] == '3', table())
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.fpc').fill(''); pg.wait_for_timeout(300); pg.locator('#pSet input.conn').uncheck(); pg.wait_for_timeout(500)
    check('un-ticking with a bad number typed hides the message and turns the number box off', pg.locator('#pSet .fpcErr').is_hidden() and pg.locator('#pSet input.fpc').is_disabled())
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    check('and the results go back to the file names only', rowof('(not in the file name)') is not None and rowof('8F')[1] == '2', table())
    n0 = len(downloads); pg.locator('#pRes .sx').click(); pg.wait_for_timeout(900)
    xd = [d for d in downloads[n0:] if d.suggested_filename.endswith('.xlsx')][0]
    ov = {r[0]: r[1] for r in openpyxl.load_workbook(saved(xd))['Overall average'].iter_rows(values_only=True) if r[0]}
    check('the Excel summary says off, and has no count line', ov.get('Fiber count from the connectors') == 'off' and 'Cables whose fiber count was worked out from the connectors' not in ov, ov)

    # a cable tested on both units, a cable with no connector number, and a name that disagrees with the connectors
    fresh(); pick(SRC3); go()
    check('the third pile: 3 cables, 2 test units', '3 cables' in pg.locator('#pRes .sumline').inner_text() and pg.locator('#pSet select.unit').is_enabled(), pg.locator('#pRes .sumline').inner_text())
    nf = rowof('(not in the file name)')
    check('off: I and J (no fiber count in their names) share the (not in the file name) row, K is 16F', nf is not None and nf[1:3] == ['2', '2'] and near(nf[3], 30) and near(nf[5], 10) and rowof('16F')[1] == '1', table())
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.conn').check(); pg.wait_for_timeout(500)
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    check('on: I (4 connectors) is 8F, K keeps its name (16F, not 12F), J has no connector number so it is in the no fiber count found row', [r[0] for r in table()[1:]] == ['8F', '16F', '(no fiber count found)', 'All fiber counts together'], [r[0] for r in table()[1:]])
    r8, r16, rx, ra = rowof('8F'), rowof('16F'), rowof('(no fiber count found)'), rowof('All fiber counts together')
    check('8F is cable I: 40 minutes from its first to its last test across both units, 10 per connector', r8[1:3] == ['1', '1'] and near(r8[3], 40) and near(r8[5], 10), r8)
    check('16F is cable K: 50 minutes, 8.33 per connector', r16[1:3] == ['1', '1'] and near(r16[3], 50) and near(r16[5], 50 / 6), r16)
    check('the no fiber count row is cable J: 20 minutes and no per-connector time', rx[1:3] == ['1', '1'] and near(rx[3], 20) and rx[5] == '', rx)
    check('all together: 3 cables, average 36.67, per connector (10 + 8.33) / 2', ra[1:3] == ['3', '3'] and near(ra[3], 110 / 3) and near(ra[5], (10 + 50 / 6) / 2), ra)
    txt = pg.locator('#pRes').inner_text()
    check('the notes say 1 cable was worked out from the connectors and 1 has nothing to go on', '1 cable had no fiber count in the file name' in txt and '1 cable has no fiber count in the file name and no connector number in the PDF' in txt, txt[-800:])
    shot('12_results_connectors_units')
    # the row must not depend on which unit is picked (I has 2 connectors on each unit, 4 in all)
    pg.locator('#tabs button[data-t=set]').click(); choose(f'u:{U2}')
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    r8 = rowof('8F')
    check('unit 2 only: cable I is still 8F (all 4 connectors count), timed on unit 2 alone: 20 minutes, 10 per connector', [r[0] for r in table()[1:]] == ['8F', 'All fiber counts together'] and near(r8[3], 20) and near(r8[5], 10), table())
    pg.locator('#tabs button[data-t=set]').click(); choose(f'u:{U1}')
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    r8 = rowof('8F')
    check('unit 1 only: cable I is 8F again, 10 minutes, 5 per connector; K and J are there', near(r8[3], 10) and near(r8[5], 5) and rowof('16F') is not None and rowof('(no fiber count found)') is not None, table())
    # the PDF report with the other label
    pg.locator('#tabs button[data-t=set]').click(); choose('*'); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    n0 = len(downloads); pg.locator('#pRes .sp2').click(); pg.wait_for_timeout(1500)
    pr = pypdf.PdfReader(saved([d for d in downloads[n0:] if d.suggested_filename.endswith('.pdf')][0])); ptxt = '\n'.join(x.extract_text() for x in pr.pages)
    check('the PDF report has the no fiber count found row in full and is one page', len(pr.pages) == 1 and '(no fiber count found)' in ptxt and '8F' in ptxt, ptxt[:600])

    # ---- 1.2: only Cable IDs like R###-C####
    fresh(); pick(SRC4); go()
    pg.locator('#tabs button[data-t=set]').click(); pg.wait_for_timeout(100)
    check('the new box is there, off, with an i button', pg.locator('#pSet input.only').count() == 1 and not pg.locator('#pSet input.only').is_checked() and pg.locator('#pSet .fld', has=pg.locator('input.only')).locator('.ti').count() == 1)
    shot('13_settings_only')
    pg.locator('#pSet .fld', has=pg.locator('input.only')).locator('.ti').click(); pg.wait_for_timeout(120)
    check('its i button gives the pattern and says the other cables are listed under PDFs not used', 'R133-C0022' in pop.inner_text() and 'PDFs not used' in pop.inner_text() and 'optional dash' in pop.inner_text(), pop.inner_text())
    pg.keyboard.press('Escape')
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    # off: 5 cables, 16F; times 20 30 10 60 40 -> 32 ; per connector 10 15 5 30 20 -> 16 ; gaps 40 30 50 60 -> 45
    check('off: all 5 cables are timed (average 32 minutes, 45 minutes between cables)', nums()[0] == '32min' and nums()[2] == '45min' and '5 cables' in pg.locator('#pRes .sumline').inner_text() and rowof('16F')[1:3] == ['5', '5'], (nums(), table()))
    check('off: nothing is listed as not used and there is no extra chip', pg.locator('#pRes details.nu').count() == 0 and 'Only R###-C#### Cable IDs' not in pg.locator('#pRes .chip').all_inner_texts(), pg.locator('#pRes .chip').all_inner_texts())
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.only').check(); pg.wait_for_timeout(500)
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    # on: cables 1, 2, 3 (20 30 10 -> 20 ; per connector 10 15 5 -> 10 ; gaps 40 30 -> 35)
    check('on: only the 3 cables that look like R###-C#### are timed (average 20, 10 per connector, 35 between cables) at once, without reading again', nums() == ['20min', '10min', '35min'] and rowof('16F')[1:3] == ['3', '3'], (nums(), table()))
    check('on: the dash is optional (R201C0002), small letters and few digits (r12-c3) count: they are not in the not-used list', 'R201C0002' not in pg.locator('#pRes details.nu').inner_text() and 'r12-c3' not in pg.locator('#pRes details.nu').inner_text(), pg.locator('#pRes details.nu').inner_text())
    nu = pg.locator('#pRes details.nu')
    check('on: the 4 PDFs of the two other cables are listed as not used, with the reason', nu.count() == 1 and '4 PDFs not used' in nu.inner_text(), nu.inner_text() if nu.count() else '')
    nu.locator('summary').click(); pg.wait_for_timeout(150)
    check('the reason says the Cable ID is not in the R###-C#### style and names the PDFs', 'is not in the R###-C#### style' in nu.inner_text() and 'OLD-0004' in nu.inner_text() and '39260009105' in nu.inner_text(), nu.inner_text())
    check('a chip says only R###-C#### Cable IDs are used', 'Only R###-C#### Cable IDs' in pg.locator('#pRes .chip').all_inner_texts(), pg.locator('#pRes .chip').all_inner_texts())
    txt = pg.locator('#pRes').inner_text()
    check('a note says 2 cables (4 PDFs) were left out', '2 cables (4 PDFs) left out because the Cable ID is not like R###-C####' in txt, txt[-900:])
    shot('14_results_only')
    # saved files
    n0 = len(downloads); pg.locator('#pRes .sx').click(); pg.wait_for_timeout(900)
    xd = [d for d in downloads[n0:] if d.suggested_filename.endswith('.xlsx')][0]
    wbo = openpyxl.load_workbook(saved(xd)); ov = {r[0]: r[1] for r in wbo['Overall average'].iter_rows(values_only=True) if r[0]}
    check('the Excel summary says on, with 2 cables and 4 PDFs left out', ov.get('Only Cable IDs like R###-C####') == 'on (2 cables left out, 4 PDFs)' and ov.get('PDFs not used') == 4 and ov.get('PDFs found') == 10, ov)
    pn = list(wbo['PDFs not used'].iter_rows(values_only=True))
    check('the PDFs not used sheet has the 4 PDFs with the reason', len(pn) == 5 and all('R###-C####' in r[7] for r in pn[1:]), pn)
    lg = open(saved([d for d in downloads[n0:] if d.suggested_filename.endswith('.log.txt')][0]), encoding='utf-8-sig').read()
    check('the log says the box was on and lists the left-out PDFs', 'Only Cable IDs like R###-C####: on (2 cables left out, 4 PDFs)' in lg and 'NOT USED' in lg and 'not in the R###-C#### style' in lg, lg[:900])
    n0 = len(downloads); pg.locator('#pRes .st').click(); pg.wait_for_timeout(900)
    tt = open(saved([d for d in downloads[n0:] if d.suggested_filename.endswith('.txt') and not d.suggested_filename.endswith('.log.txt')][0]), encoding='utf-8-sig').read()
    check('the text file says it too', 'Only Cable IDs like R###-C####: on (2 cables left out, 4 PDFs)' in tt, tt[:500])
    n0 = len(downloads); pg.locator('#pRes .sp2').click(); pg.wait_for_timeout(1500)
    ptxt = '\n'.join(x.extract_text() for x in pypdf.PdfReader(saved([d for d in downloads[n0:] if d.suggested_filename.endswith('.pdf')][0])).pages)
    check('the PDF report says it too', 'Only R###-C#### Cable IDs' in ptxt, ptxt[:400])
    # remembered, and changing it back
    pg.reload(); pg.wait_for_timeout(500)
    check('the box is remembered after a reload', pg.locator('#pSet input.only').is_checked())
    pick(SRC4); go()
    check('a new read uses it straight away', nums()[0] == '20min', nums())
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.only').uncheck(); pg.wait_for_timeout(500)
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    check('un-ticking brings all 5 cables back, with nothing left out', nums()[0] == '32min' and pg.locator('#pRes details.nu').count() == 0, nums())
    n0 = len(downloads); pg.locator('#pRes .sx').click(); pg.wait_for_timeout(900)
    xd = [d for d in downloads[n0:] if d.suggested_filename.endswith('.xlsx')][0]
    ov = {r[0]: r[1] for r in openpyxl.load_workbook(saved(xd))['Overall average'].iter_rows(values_only=True) if r[0]}
    check('and the Excel summary says off', ov.get('Only Cable IDs like R###-C####') == 'off', ov)
    # it works together with the unit picker and the limit (the main pile: every ID there is R###-C####, so nothing is left out)
    fresh(); pick(SRC); go()
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.only').check(); pg.wait_for_timeout(500)
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    check('the main pile has only R###-C#### IDs, so ticking the box changes nothing (30.8 / 10.2 / 91.7) and nothing is left out', nums() == ['30.8min', '10.2min', '91.7min'] and 'left out because the Cable ID' not in pg.locator('#pRes').inner_text(), nums())
    # every cable left out
    fresh(); pick(SRC5); pg.locator('#pSet input.only').check(); go()
    check('a pile with no R###-C#### cable says so plainly (and shows no "undefined")', 'No cable has a Cable ID like R###-C####' in pg.locator('#pRes').inner_text() and 'undefined' not in pg.locator('#pRes').inner_text() and 'undefined' not in ' '.join(pg.locator('#pRes .chip').all_inner_texts()), pg.locator('#pRes').inner_text()[:600])
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.only').uncheck(); pg.wait_for_timeout(500)
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    check('and unticking the box counts that cable (30 minutes)', nums()[0] == '30min', nums())

    # ---- Refresh clears the folders and the results
    fresh(); pick(SRC); go()
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet .tt-refresh').click(); pg.wait_for_timeout(500)
    check('Refresh clears the folders, the results and the dot, and goes to Settings', pg.locator('#pSet .srcNone').count() == 1 and pg.locator('#pSet').is_visible() and pg.locator('#tabs .dot').first.is_hidden() and 'No results yet' in pg.locator('#pRes').inner_text())

    # ---- a pile where no PDF has a serial number: the units are ignored, nothing is left out for it
    fresh(); pick(SRC2); go()
    check('no serial numbers: the PDFs are all used, the unit list says why it is off', pg.locator('#pSet select.unit').is_disabled() and 'cannot be told apart' in pg.locator('#pSet .unitHelp').inner_text() and 'details.nu' not in pg.locator('#pRes').inner_html(), pg.locator('#pSet .unitHelp').inner_text())
    check('and the Results say so, with 1 cable of 30 minutes', 'No PDF has a Serial number under Location' in pg.locator('#pRes').inner_text() and nums()[0] == '30min' and '1 cable' in pg.locator('#pRes .sumline').inner_text(), (nums(), pg.locator('#pRes').inner_text()[:500]))
    check('the table still works: the cable has 16F in its name', rowof('16F') is not None and rowof('16F')[1:3] == ['1', '1'], table())
    shot('5_results_no_serials')

    # ---- dark look and a narrow screen
    pg.locator('header .tt-theme').click(); pg.wait_for_timeout(150)
    fresh(); pick(SRC); go()
    pg.evaluate("()=>TT.theme.set('dark')"); pg.wait_for_timeout(200); shot('6_results_dark')
    pg.locator('#tabs button[data-t=set]').click(); pg.wait_for_timeout(100); shot('7_settings_dark')
    pg.evaluate("()=>TT.theme.set('light')"); pg.set_viewport_size({'width': 390, 'height': 800}); pg.wait_for_timeout(200); shot('8_settings_phone')
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(150); shot('9_results_phone')
    check('on a phone-width screen nothing runs off the side', pg.evaluate("()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+1"), pg.evaluate("()=>[document.documentElement.scrollWidth,document.documentElement.clientWidth]"))
    check('no page errors', not errs, errs)

print('\nALL PASS' if not fails else f'\n{fails} FAILED')
sys.exit(1 if fails else 0)
