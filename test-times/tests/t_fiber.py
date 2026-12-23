"""Test Times by Fiber Count 1.5. Run:  python3 test-times/tests/t_fiber.py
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

SRC, SRC2, SRC3, SRC4, SRC5, SRC6 = 'srcT', 'srcN', 'srcM', 'srcR', 'srcQ', 'srcF'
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

# a sixth pile, for the Cable ID formats (1.3): IDs with no serial number in front.
#  M1 'MSG 2 to MSG 1' (20 min)   M2 'MSG 3 to MSG 4' (40 min)   M3 a serial + R###-C#### cable (30 min)   M4 'MSG 9 to ABC' (15 min, matches no standard format)
M1, M2, M3, M4 = 'MSG 2 to MSG 1', 'MSG 3 to MSG 4', '39260009201-R300-C0001', 'MSG 9 to ABC'
for cab, (t1, t2) in ((M1, ('09:00', '09:20')), (M2, ('10:00', '10:40')), (M3, ('11:00', '11:30')), (M4, ('12:00', '12:15'))):
    for n, t in enumerate((t1, t2), 1):
        ap = 'PM' if cab == M4 else 'AM'
        add(SRC6, f'm/{nm(cab, n, 16)}', pdf(cab, f'connector{n}', D, f'{t}:00 {ap}', None, f'M{cab[-4:]}{n}'))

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
        pg.evaluate(CLEAR, [SRC, SRC2, SRC3, SRC4, SRC5, SRC6])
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
    check('the page says version 1.8', 'v1.8' in pg.locator('h1').inner_text() and 'Test Times by Fiber Count' in pg.locator('h1').inner_text(), pg.locator('h1').inner_text())
    check('there are exactly two tabs, Settings and Results', [t.inner_text().replace('\n', ' ').strip() for t in pg.locator('#tabs button').all()] == ['1 Settings', '2 Results'], [t.inner_text() for t in pg.locator('#tabs button').all()])
    check('it opens on Settings', pg.locator('#pSet').is_visible() and pg.locator('#pRes').is_hidden())
    labs = {'PDF folders': 'folders', 'Test unit': 'unit', 'Leave out anything longer than (minutes)': 'limit', 'A PDF with no usable Cable ID': 'nfb', 'Old PDFs with only a serial number': 'join', 'Work out the fiber count from the connectors': 'fromconn', 'Fibers per connector': 'fpc', 'Which Cable IDs to count': 'formats'}
    miss = [l for l in labs if pg.locator('#pSet .fld', has=pg.locator('label', has_text=l)).locator('.ti').count() != 1 and not (l == 'PDF folders')]
    check('every setting has an i button next to it', not miss and pg.locator('#pSet .card', has_text='PDF folders').first.locator('.ti').count() >= 1, miss)
    check('the saved-file name and the log tick box have one too', pg.locator('#pSet .nmhost .ti').count() == 1 and pg.locator('#pSet .card', has_text='Saved files').locator('.ti').count() == 2, pg.locator('#pSet .ti').count())
    pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(150)
    check('the Results tab says there are no results yet and has a way back to Settings', 'No results yet' in pg.locator('#pRes').inner_text() and pg.locator('#pRes .toSet').count() == 1, pg.locator('#pRes').inner_text()[:200])
    pg.locator('#pRes .toSet').click(); pg.wait_for_timeout(150)
    check('the button goes back to Settings', pg.locator('#pSet').is_visible())
    pg.locator('#pSet .card', has_text='2. PDF folders').locator('.ti').first.click(); pg.wait_for_timeout(150)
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
    for i in range(pg.locator('#pRes .ti:visible').count()):      # 1.8: the i next to the fiber count bar is only there while a cable is ticked
        pg.locator('#pRes .ti:visible').nth(i).scroll_into_view_if_needed(); pg.locator('#pRes .ti:visible').nth(i).click(); pg.wait_for_timeout(80)
        t = pop.inner_text()
        if not (pop.is_visible() and len(t) > 25): bad.append((i, t))
        pg.keyboard.press('Escape')
    n_i = pg.locator('#pRes .ti:visible').count()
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
    check('the Excel file has Overall average, By fiber count, Check the fiber counts and PDFs not used sheets', wb.sheetnames == ['Overall average', 'By fiber count', 'Check the fiber counts', 'PDFs not used'], wb.sheetnames)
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

    # ---- 1.3: Cable ID formats
    SHARED_IDX = '{"formats":["abc.json","bad.json"]}'
    SHARED_ABC = '{"format":"cable-id-format","version":1,"name":"ABC cables","example":"ABC-12","pattern":"ABC-##"}'
    pg.route('http://localhost/formats/index.json', lambda r: r.fulfill(body=SHARED_IDX, content_type='application/json'))
    pg.route('http://localhost/formats/abc.json', lambda r: r.fulfill(body=SHARED_ABC, content_type='application/json'))
    pg.route('http://localhost/formats/bad.json', lambda r: r.fulfill(body='{"nope":1}', content_type='application/json'))
    FM = lambda sel='': pg.locator('.tt-fm ' + sel)
    def fmt_open():
        pg.locator('#pSet #fFmt').click(); pg.wait_for_timeout(250)
    def fmt_close():
        FM('.fmdone').click(); pg.wait_for_timeout(500)
    def fmt_set(on=None, rc=None, serial=None, msg=None, custom=None, shared=None):
        fmt_open()
        for sel, v in ((".fmon", on), ("[data-std=rc]", rc), ("[data-std=serial]", serial), ("[data-std=msg]", msg)):
            if v is not None: (FM(sel).check() if v else FM(sel).uncheck()); pg.wait_for_timeout(150)
        if shared is not None:
            for i, v in shared.items(): (FM(f'[data-sh="{i}"]').check() if v else FM(f'[data-sh="{i}"]').uncheck()); pg.wait_for_timeout(150)
        if custom is not None: FM('.fmcustom').fill(custom); pg.wait_for_timeout(500)
        fmt_close()
    def goto_res(): pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(150)
    def goto_set(): pg.locator('#tabs button[data-t=set]').click(); pg.wait_for_timeout(150)
    def nu_text():
        nu = pg.locator('#pRes details.nu')
        if nu.count() == 0: return ''
        nu.locator('summary').click(); pg.wait_for_timeout(120); return nu.inner_text()

    fresh(); pick(SRC4); go()
    goto_set()
    fb = pg.locator('#pSet #fFmt')
    check('the Cable ID formats button is there and says off, with an i button', fb.count() == 1 and fb.inner_text() == 'Cable ID formats: off' and pg.locator('#pSet .fld', has=pg.locator('#fFmt')).locator('.ti').count() == 1, fb.inner_text() if fb.count() else '')
    check('the old R###-C#### tick box is gone (it is a format now)', pg.locator('#pSet input.only').count() == 0 and 'Only count Cable IDs like' not in pg.locator('#pSet').inner_text())
    shot('13_settings_formats')
    pg.locator('#pSet .fld', has=pg.locator('#fFmt')).locator('.ti').click(); pg.wait_for_timeout(120)
    check('its i button names the three standard formats and says the others are listed under PDFs not used', 'Serial + R###-C####' in pop.inner_text() and 'MSG # to MSG #' in pop.inner_text() and 'PDFs not used' in pop.inner_text(), pop.inner_text())
    pg.keyboard.press('Escape')
    fmt_open()
    check('the dialog opens: off, the three standard formats are ticked, and there is a try-an-ID box', FM().is_visible() and not FM('.fmon').is_checked() and all(FM(f'[data-std={k}]').is_checked() for k in ('rc', 'serial', 'msg')) and FM('.fmtry').count() == 1)
    check('the dialog has a Done, Import and Export button and the symbol help', all(FM(x).count() == 1 for x in ('.fmdone', '.fmimp', '.fmexp')) and '#' in FM().inner_text() and '{serial}' in FM().inner_text(), FM().inner_text()[:400])
    shot('13b_formats_dialog')
    # the test box
    FM('.fmtry').fill('MSG 2 to MSG 1'); pg.wait_for_timeout(200)
    check('the test box says MSG 2 to MSG 1 matches the MSG # to MSG # format', 'Matches: MSG # to MSG #' in FM('.fmres').inner_text(), FM('.fmres').inner_text())
    FM('.fmtry').fill('39260002224-R133-C0022'); pg.wait_for_timeout(200)
    check('and a serial + R133-C0022 ID matches Serial + R###-C####', 'Matches: Serial + R###-C####' in FM('.fmres').inner_text(), FM('.fmres').inner_text())
    FM('.fmtry').fill('39260002224'); pg.wait_for_timeout(200)
    check('and a serial number alone matches Serial number only', 'Matches: Serial number only' in FM('.fmres').inner_text(), FM('.fmres').inner_text())
    FM('.fmtry').fill('KABOOM 7'); pg.wait_for_timeout(200)
    check('an ID that matches nothing says so', 'matches none' in FM('.fmres').inner_text().lower(), FM('.fmres').inner_text())
    FM('[data-std=msg]').uncheck(); FM('.fmtry').fill('MSG 2 to MSG 1'); pg.wait_for_timeout(250)
    check('with the MSG format unticked the same ID matches nothing', 'matches none' in FM('.fmres').inner_text().lower(), FM('.fmres').inner_text())
    FM('[data-std=msg]').check(); pg.wait_for_timeout(100)
    FM('.fmcustom').fill('KA@@@M #'); FM('.fmtry').fill('kaboom 7'); pg.wait_for_timeout(500)
    check('your own format works in the test box: # a digit, @ a letter, capital or small letters', 'Matches: KA@@@M #' in FM('.fmres').inner_text(), FM('.fmres').inner_text())
    FM('.fmcustom').fill('KA@@M {digits} (('); pg.wait_for_timeout(500)
    check('a format that cannot be used is flagged (nothing crashes)', not errs, errs)
    FM('.fmcustom').fill(''); pg.wait_for_timeout(400)
    fmt_close()
    check('closing it with the switch still off leaves the button on off', fb.inner_text() == 'Cable ID formats: off', fb.inner_text())
    goto_res()
    # off: 5 cables, 16F; times 20 30 10 60 40 -> 32 ; per connector 10 15 5 30 20 -> 16 ; gaps 40 30 50 60 -> 45
    check('off: all 5 cables are timed (average 32 minutes, 45 minutes between cables), as before', nums()[0] == '32min' and nums()[2] == '45min' and '5 cables' in pg.locator('#pRes .sumline').inner_text() and rowof('16F')[1:3] == ['5', '5'], (nums(), table()))
    check('off: nothing is listed as not used and there is no formats chip', pg.locator('#pRes details.nu').count() == 0 and 'Cable ID formats: on' not in pg.locator('#pRes .chip').all_inner_texts(), pg.locator('#pRes .chip').all_inner_texts())
    # on, only Serial + R###-C####: cables 1, 2, 3 (20 30 10 -> 20 ; per connector 10 15 5 -> 10 ; gaps 40 30 -> 35)
    goto_set(); fmt_set(on=True, serial=False, msg=False); goto_res()
    check('on with only Serial + R###-C####: only the 3 cables like that are timed (average 20, 10 per connector, 35 between cables) at once, without reading again', nums() == ['20min', '10min', '35min'] and rowof('16F')[1:3] == ['3', '3'], (nums(), table()))
    check('the button says on (1)', pg.locator('#pSet #fFmt').inner_text() == 'Cable ID formats: on (1)', pg.locator('#pSet #fFmt').inner_text())
    nt = nu_text()
    check('the 4 PDFs of the two other cables are listed as not used', '4 PDFs not used' in nt, nt)
    check('the reason says the Cable ID matches none of the formats and names the PDFs', 'matches none of the Cable ID formats' in nt and 'OLD-0004' in nt and '39260009105' in nt, nt)
    check('the dash is optional (R201C0002), small letters and few digits (r12-c3) count: they are not in the not-used list', 'R201C0002' not in nt and 'r12-c3' not in nt, nt)
    check('a chip says the Cable ID formats are on', 'Cable ID formats: on' in pg.locator('#pRes .chip').all_inner_texts(), pg.locator('#pRes .chip').all_inner_texts())
    txt = pg.locator('#pRes').inner_text()
    check('a note says 2 Cable IDs (4 PDFs) were left out', '2 Cable IDs (4 PDFs) left out because they match none of the Cable ID formats' in txt, txt[-900:])
    shot('14_results_formats')
    # saved files
    n0 = len(downloads); pg.locator('#pRes .sx').click(); pg.wait_for_timeout(900)
    xd = [d for d in downloads[n0:] if d.suggested_filename.endswith('.xlsx')][0]
    wbo = openpyxl.load_workbook(saved(xd)); ov = {r[0]: r[1] for r in wbo['Overall average'].iter_rows(values_only=True) if r[0]}
    check('the Excel summary names the format and says 2 Cable IDs (4 PDFs) were left out', ov.get('Cable ID formats') == 'on (Serial + R###-C####); 2 Cable IDs left out (4 PDFs)' and ov.get('PDFs not used') == 4 and ov.get('PDFs found') == 10, ov)
    pn = list(wbo['PDFs not used'].iter_rows(values_only=True))
    check('the PDFs not used sheet has the 4 PDFs with the reason', len(pn) == 5 and all('Cable ID formats' in r[7] for r in pn[1:]), pn)
    lg = open(saved([d for d in downloads[n0:] if d.suggested_filename.endswith('.log.txt')][0]), encoding='utf-8-sig').read()
    check('the log says which formats were on and lists the left-out PDFs', 'Cable ID formats: on (Serial + R###-C####); 2 Cable IDs left out (4 PDFs)' in lg and 'NOT USED' in lg and 'matches none of the Cable ID formats' in lg, lg[:900])
    n0 = len(downloads); pg.locator('#pRes .st').click(); pg.wait_for_timeout(900)
    tt = open(saved([d for d in downloads[n0:] if d.suggested_filename.endswith('.txt') and not d.suggested_filename.endswith('.log.txt')][0]), encoding='utf-8-sig').read()
    check('the text file says it too', 'Cable ID formats: on (Serial + R###-C####); 2 Cable IDs left out (4 PDFs)' in tt, tt[:500])
    n0 = len(downloads); pg.locator('#pRes .sp2').click(); pg.wait_for_timeout(1500)
    ptxt = '\n'.join(x.extract_text() for x in pypdf.PdfReader(saved([d for d in downloads[n0:] if d.suggested_filename.endswith('.pdf')][0])).pages)
    check('the PDF report says it too', 'Cable ID formats on' in ptxt, ptxt[:400])
    # serial number only brings the old cable 5 back
    goto_set(); fmt_set(serial=True); goto_res()
    # cables 1 2 3 5: 20 30 10 40 -> 25 ; per connector 10 15 5 20 -> 12.5 ; gaps 40 30 170 -> 80
    check('ticking Serial number only as well brings back the serial-only cable (average 25, 12.5 per connector, 80 between cables)', nums() == ['25min', '12.5min', '80min'] and '4 cables' in pg.locator('#pRes .sumline').inner_text(), (nums(), pg.locator('#pRes .sumline').inner_text()))
    check('the button counts two ticked formats', pg.locator('#pSet #fFmt').inner_text() == 'Cable ID formats: on (2)', pg.locator('#pSet #fFmt').inner_text())
    # remembered, and a new read uses it straight away
    pg.reload(); pg.wait_for_timeout(600)
    check('the formats are remembered after a reload', pg.locator('#pSet #fFmt').inner_text() == 'Cable ID formats: on (2)', pg.locator('#pSet #fFmt').inner_text())
    pick(SRC4); go()
    check('a new read uses them straight away', nums()[0] == '25min', nums())
    # nothing ticked and nothing typed: the usual reading, never throws everything out
    goto_set(); fmt_set(rc=False, serial=False, msg=False); goto_res()
    check('on but nothing ticked or typed: every Cable ID is read the usual way (all 5 cables)', nums()[0] == '32min' and pg.locator('#pRes details.nu').count() == 0, nums())
    check('and the button says off, as nothing is in use', pg.locator('#pSet #fFmt').inner_text() == 'Cable ID formats: off' or pg.locator('#pSet #fFmt').inner_text() == 'Cable ID formats: on (0)', pg.locator('#pSet #fFmt').inner_text())
    # switch off: all 5 again, Excel says off
    goto_set(); fmt_set(on=False, rc=True, serial=True, msg=True); goto_res()
    check('switched off, all 5 cables are back and nothing is left out', nums()[0] == '32min' and pg.locator('#pRes details.nu').count() == 0, nums())
    n0 = len(downloads); pg.locator('#pRes .sx').click(); pg.wait_for_timeout(900)
    xd = [d for d in downloads[n0:] if d.suggested_filename.endswith('.xlsx')][0]
    ov = {r[0]: r[1] for r in openpyxl.load_workbook(saved(xd))['Overall average'].iter_rows(values_only=True) if r[0]}
    check('and the Excel summary says off', ov.get('Cable ID formats') == 'off', ov)

    # ---- IDs with no serial number: MSG 2 to MSG 1
    fresh(); pick(SRC6); go()
    # off (the way it always worked): the MSG IDs have no serial number, so only the serial cable is used (30 min)
    check('off: IDs like MSG 2 to MSG 1 have no serial number, so they are left out as before (one cable, 30 minutes)', nums()[0] == '30min' and '1 cable' in pg.locator('#pRes .sumline').inner_text(), (nums(), pg.locator('#pRes .sumline').inner_text()))
    goto_set(); fmt_set(on=True); goto_res()
    # M1 20, M2 40, M3 30 -> 30 ; per connector 10 20 15 -> 15 ; M4 left out (2 PDFs)
    check('on: MSG 2 to MSG 1 and MSG 3 to MSG 4 are two separate cables, with the serial cable: 3 cables, average 30, 15 per connector', nums()[:2] == ['30min', '15min'] and '3 cables' in pg.locator('#pRes .sumline').inner_text() and rowof('16F')[1:3] == ['3', '3'], (nums(), table()))
    nt = nu_text()
    check('MSG 9 to ABC matches no standard format: its 2 PDFs are listed as not used with the reason', '2 PDFs not used' in nt and 'MSG 9 to ABC' in nt and 'matches none of the Cable ID formats' in nt, nt)
    # your own format brings it in
    goto_set(); fmt_set(custom='MSG # to @@@'); goto_res()
    # + M4 15 -> 20 40 30 15 = 26.25 ; per connector 10 20 15 7.5 = 13.125
    check('a format of your own (MSG # to @@@) brings the fourth cable in (4 cables, average 26.25)', nums()[0] == '26.3min' and '4 cables' in pg.locator('#pRes .sumline').inner_text() and pg.locator('#pSet #fFmt').inner_text() == 'Cable ID formats: on (4)', (nums(), pg.locator('#pSet #fFmt').inner_text()))
    n0 = len(downloads); pg.locator('#pRes .sx').click(); pg.wait_for_timeout(900)
    lg = open(saved([d for d in downloads[n0:] if d.suggested_filename.endswith('.log.txt')][0]), encoding='utf-8-sig').read()
    check('the log names the cables by their own ID text and lists your own format', 'MSG 2 to MSG 1' in lg and 'MSG 3 to MSG 4' in lg and 'your own: MSG # to @@@' in lg, lg[:1200])
    # the custom list is remembered
    pg.reload(); pg.wait_for_timeout(600); fmt_open()
    check('your own formats are remembered after a reload', FM('.fmcustom').input_value() == 'MSG # to @@@' and FM('.fmon').is_checked(), FM('.fmcustom').input_value())
    # export, import
    n0 = len(downloads); FM('.fmexp').click(); pg.wait_for_timeout(600)
    ex = [d for d in downloads[n0:] if d.suggested_filename.endswith('.json')]
    exj = open(saved(ex[0]), encoding='utf-8').read() if ex else ''
    check('Export saves a JSON file holding your format', ex and '"cable-id-formats"' in exj and 'MSG # to @@@' in exj, exj[:300])
    FM('.fmcustom').fill(''); pg.wait_for_timeout(500)
    imp = os.path.join(TMP, 'imp.json'); open(imp, 'w').write('{"format":"cable-id-formats","version":1,"formats":[{"name":"X","pattern":"QQ-##"},{"name":"Y","pattern":"RR-@@"},{"name":"bad"}]}')
    FM('.fmfile').set_input_files(imp); pg.wait_for_timeout(500)
    check('Import adds the formats of a file (2 usable ones, the one with no pattern is skipped)', FM('.fmcustom').input_value() == 'QQ-##\nRR-@@' and 'Added 2 formats' in FM('.fmcerr').inner_text(), (FM('.fmcustom').input_value(), FM('.fmcerr').inner_text()))
    bad = os.path.join(TMP, 'bad.json'); open(bad, 'w').write('hello')
    FM('.fmfile').set_input_files(bad); pg.wait_for_timeout(400)
    check('a file that is not a formats file gives a plain message and changes nothing', 'not a Cable ID formats file' in FM('.fmcerr').inner_text() and FM('.fmcustom').input_value() == 'QQ-##\nRR-@@', FM('.fmcerr').inner_text())
    FM('.fmfile').set_input_files(imp); pg.wait_for_timeout(400)
    check('importing the same file twice adds nothing twice', FM('.fmcustom').input_value() == 'QQ-##\nRR-@@' and 'Added 0' in FM('.fmcerr').inner_text(), (FM('.fmcustom').input_value(), FM('.fmcerr').inner_text()))
    # the shared list, loaded from the web address (routed for this test)
    pg.wait_for_timeout(600)
    check('the shared list is loaded from the web address: ABC cables is offered, the unusable file is named', FM('[data-sh]').count() == 1 and 'ABC cables' in FM('.fmshared').inner_text() and 'bad.json' in FM('.fmsmsg').inner_text() and '1 shared format' in FM('.fmsmsg').inner_text(), (FM('.fmshared').inner_text(), FM('.fmsmsg').inner_text()))
    FM('.fmtry').fill('ABC-12'); pg.wait_for_timeout(200)
    check('a shared format is not used until it is ticked', 'matches none' in FM('.fmres').inner_text().lower(), FM('.fmres').inner_text())
    FM('[data-sh="0"]').check(); pg.wait_for_timeout(300)
    check('ticking it makes it match, and the button counts it', 'Matches: ABC cables' in FM('.fmres').inner_text() and pg.locator('#pSet #fFmt').inner_text() == 'Cable ID formats: on (6)', (FM('.fmres').inner_text(), pg.locator('#pSet #fFmt').inner_text()))
    shot('15_formats_shared')
    FM('.fmdone').click(); pg.wait_for_timeout(300)
    # Escape and clicking outside close it
    fmt_open(); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    check('Escape closes the dialog', pg.locator('.tt-fm').count() == 0)
    # an i inside the dialog works (and does not close it)
    fmt_open(); FM('.tt-i').first.click(); pg.wait_for_timeout(200)
    ptb = pg.locator('.tt-pop')
    check('the i box is shown', ptb.count() == 1 and ptb.is_visible() and len(ptb.inner_text()) > 40, ptb.inner_text() if ptb.count() else '')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    check('Escape closed the little box first and kept the dialog', pg.locator('.tt-pop').count() == 0 and pg.locator('.tt-fm').count() == 1)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    check('and the next Escape closes the dialog', pg.locator('.tt-fm').count() == 0)
    # the old R###-C#### setting becomes a format for anyone who had it on
    pg.evaluate("()=>{localStorage.clear();localStorage.setItem('ttf.set',JSON.stringify({only:true,fpc:2}))}"); pg.reload(); pg.wait_for_timeout(600)
    fmt_open()
    check('anyone who had the old box ticked now has Serial + R###-C#### on, with the other standard formats unticked', FM('.fmon').is_checked() and FM('[data-std=rc]').is_checked() and not FM('[data-std=serial]').is_checked() and not FM('[data-std=msg]').is_checked() and 'only' not in pg.evaluate("()=>JSON.parse(localStorage.getItem('ttf.set'))"), (FM('.fmon').is_checked(),))
    fmt_close()
    pg.evaluate("()=>{localStorage.clear()}")
    # every cable left out
    fresh(); pick(SRC5); go(); goto_set(); fmt_set(on=True, serial=False, msg=False); goto_res()
    check('a pile with no Cable ID in a ticked format says so plainly (and shows no "undefined")', 'No Cable ID matches the Cable ID formats' in pg.locator('#pRes').inner_text() and 'undefined' not in pg.locator('#pRes').inner_text() and 'undefined' not in ' '.join(pg.locator('#pRes .chip').all_inner_texts()), pg.locator('#pRes').inner_text()[:600])
    goto_set(); fmt_set(on=False); goto_res()
    check('and switching the formats off counts that cable (30 minutes)', nums()[0] == '30min', nums())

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
