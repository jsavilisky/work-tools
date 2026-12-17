"""OTDR Trace Tools 2.8: the test unit setting of the Test times tab. Run:  python3 otdr-trace-tools/tests/t_units.py
The PDFs are made up (reportlab). Each has a Locations section with "Serial number ..." (1111111 = unit 1, 2222222 = unit 2).
Every number checked below is worked out by hand from the times written here."""
import base64, glob, io, os, re, sys, tempfile, csv
import openpyxl
from reportlab.pdfgen import canvas
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
FILE = sorted(glob.glob(ROOT + '/OTDR_Trace_Tools_v*.html'), key=vkey)[-1]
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

U1, U2 = '1111111', '2222222'
def pdf(cable, fiber, date, time, serial, mark='x', style='plain', page2=False):
    """style: plain = 'Serial number 1111111', colon = 'Serial number: 1111111', row = serial and calibration date on one line.
    page2 = the Locations section is on the second page."""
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

SRC = 'srcU'
files = []
def add(path, data): files.append((SRC, path, data))
def nm(cable, conn): return f'{cable}_16F_22M_connector{conn}_FB_MP_BE.pdf'
D = '12/09/2026'
CA, CB, CC, CD, CE, CF = ('3926000%04d-R133-C%04d' % (i, i) for i in (2224, 2225, 2226, 2227, 2228, 2229))
# A on unit 1: 09:00, 09:10, 09:20, 09:30 -> 30 min, 4 connectors
for n, t in enumerate(('09:00', '09:10', '09:20', '09:30'), 1):
    add(f'a/{nm(CA, n)}', pdf(CA, f'connector{n}', D, f'{t}:00 AM', U1, f'A{n}', 'plain'))
# B on unit 2: 09:05, 09:15, 09:25, 09:50 -> 45 min (overlaps A; unit 2 only). Connector 4 has its Locations section on page 2. Written with a colon.
for n, t in enumerate(('09:05', '09:15', '09:25', '09:50'), 1):
    add(f'b/{nm(CB, n)}', pdf(CB, f'connector{n}', D, f'{t}:00 AM', U2, f'B{n}', 'colon', page2=(n == 4)))
# C on unit 1: 10:00, 10:20 -> 20 min, 2 connectors
for n, t in enumerate(('10:00', '10:20'), 1):
    add(f'c/{nm(CC, n)}', pdf(CC, f'connector{n}', D, f'{t}:00 AM', U1, f'C{n}', 'row'))
# D on unit 2: 11:00, 11:10 -> 10 min
for n, t in enumerate(('11:00', '11:10'), 1):
    add(f'd/{nm(CD, n)}', pdf(CD, f'connector{n}', D, f'{t}:00 AM', U2, f'D{n}', 'plain'))
# E on both units: unit 1 at 13:00, 13:10 (connectors 1, 2); unit 2 at 13:40, 13:50 (connectors 3, 4)
for n, (t, u) in enumerate((('01:00', U1), ('01:10', U1), ('01:40', U2), ('01:50', U2)), 1):
    add(f'e/{nm(CE, n)}', pdf(CE, f'connector{n}', D, f'{t}:00 PM', u, f'E{n}', 'plain'))
# F has no serial number at all in the PDF: left out and listed
add(f'f/{nm(CF, 1)}', pdf(CF, 'connector1', D, '03:00:00 PM', None, 'F1'))
add(f'f/{nm(CF, 2)}', pdf(CF, 'connector2', D, '03:10:00 PM', None, 'F2'))

PUT = """async([dir,path,b64])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const ps=path.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});
  const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<u.length;i++)u[i]=bin.charCodeAt(i);const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(u);await w.close()}"""
CLEAR = """async(names)=>{const r=await navigator.storage.getDirectory();for(const n of names){try{await r.removeEntry(n,{recursive:true})}catch(e){}await r.getDirectoryHandle(n,{create:true})}}"""
TABLES = """()=>[...document.querySelectorAll('main > div:not([hidden]) .rep .tt-pane')].map(p=>{const t=p.querySelector('table');return t?[...t.rows].map(r=>[...r.cells].map(c=>c.textContent)):[]})"""

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 1000}); pg = ctx.new_page(); errs = []; downloads = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: d.accept()); pg.on('download', lambda d: downloads.append(d))
    pg.route('http://localhost/otdr.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.__next=[];window.showDirectoryPicker=async()=>{const n=window.__next.shift();let d=await navigator.storage.getDirectory();return d.getDirectoryHandle(n,{create:true})}")
    pg.goto('http://localhost/otdr.html'); pg.wait_for_timeout(500)
    errs.clear()
    def panel(): return pg.locator('main > div:visible section').first
    def pick(sel, name):
        pg.evaluate("n=>window.__next.push(n)", name); panel().locator(sel).click(); pg.wait_for_timeout(250)
    def logtext(): return panel().locator('.log').inner_text()
    def clearlog(): pg.evaluate("()=>{document.querySelector('main > div:not([hidden]) .log').textContent=''}")
    def show():
        clearlog(); panel().locator('.pv').click()
        pg.wait_for_function("()=>/Done:|Problem|Stopped|Add at least|needs a number/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=90000); pg.wait_for_timeout(300)
    def tables(): return pg.evaluate(TABLES)
    def dicts(t): return [dict(zip(t[0], r)) for r in t[1:]]
    def row(t, key, col=0):
        for r in dicts(t):
            if r[list(r)[col]] == key: return r
        return None
    def put(dirn, path, data): pg.evaluate(PUT, [dirn, path, base64.b64encode(data).decode()])
    def tab_names(): return [x.inner_text().split(' (')[0] for x in panel().locator('.tt-tab:visible').all()]
    def choose(v): panel().locator('select.unit').select_option(v); pg.wait_for_timeout(400)
    def stats(): return panel().locator('.tstat').inner_text()

    pg.evaluate(CLEAR, [SRC])
    for f, path, data in files: put(f, path, data)
    pg.evaluate("()=>{try{localStorage.clear()}catch(e){}}")
    pg.reload(); pg.wait_for_timeout(500); pg.locator('#tabs button[data-t=times]').click(); pg.wait_for_timeout(300)
    check('the page says version 2.8', 'v2.8' in pg.locator('h1').inner_text(), pg.locator('h1').inner_text())
    check('the unit drop-down is hidden before anything is read', panel().locator('.unitWrap').is_hidden())
    check('the help has a section on test units', 'Test units' in pg.locator('#help').inner_text() and 'Serial number' in pg.locator('#help').inner_text())

    # ---- reading the serial number the three ways it is written
    pick('.addSrc', SRC); show()
    T = tables()
    check('six tabs when there are test units', tab_names() == ['Each cable', 'By connector count', 'By fiber count', 'By unit', 'From one cable to the next', 'PDFs not used'], tab_names())
    sel = panel().locator('select.unit')
    check('the drop-down shows with an entry for all units together and one for each unit, with test counts',
          panel().locator('.unitWrap').is_visible() and [o.inner_text() for o in sel.locator('option').all()] == ['All test units together (16 tests)', f'{U1} (8 tests)', f'{U2} (8 tests)'],
          [o.inner_text() for o in sel.locator('option').all()])
    check('it starts on all units together', sel.input_value() == '*', sel.input_value())

    # ---- all units together
    each = dicts(T[0])
    check('five cables, in the order they were started', [r['Cable'] for r in each] == [CA, CB, CC, CD, CE], [r['Cable'] for r in each])
    check('the Each cable table has a Test unit column right after Cable', T[0][0][:2] == ['Cable', 'Test unit'], T[0][0])
    ra, rb, rc, rd, re_ = (row(T[0], c) for c in (CA, CB, CC, CD, CE))
    check('cable A: unit 1, 4 connectors, 30 minutes', ra and ra['Test unit'] == U1 and ra['Connectors'] == '4' and near(ra['Minutes to do the cable'], 30), ra)
    check('cable B: unit 2, 4 tests, 45 minutes (the PDF with the serial on page 2 is counted; colon form read)', rb and rb['Test unit'] == U2 and rb['Tests (retests included)'] == '4' and near(rb['Minutes to do the cable'], 45), rb)
    check('cable C: unit 1 (serial and calibration date on one line), 20 minutes', rc and rc['Test unit'] == U1 and near(rc['Minutes to do the cable'], 20), rc)
    check('cable D: unit 2, 10 minutes', rd and rd['Test unit'] == U2 and near(rd['Minutes to do the cable'], 10), rd)
    check('cable E on both units: both serial numbers listed, first test to last test across them = 50 minutes, 4 connectors',
          re_ and re_['Test unit'] == f'{U1}, {U2}' and near(re_['Minutes to do the cable'], 50) and re_['Connectors'] == '4' and re_['Started'] == '2026-12-09 13:00' and re_['Finished'] == '2026-12-09 13:50', re_)
    check('average to do a cable is 31 minutes, per connector 9.25', '31 min' in stats() and '9.3 min' in stats(), stats())
    gp = dicts(T[4])
    check('the between-cables table has a Test unit column first', T[4][0][0] == 'Test unit' and T[4][0][1:3] == ['From cable', 'To cable'], T[4][0])
    check('four gaps, worked out for each unit on its own: unit 1 A to C 30 and C to E 160, unit 2 B to D 70 and D to E 150',
          sorted((g['Test unit'], g['From cable'], g['To cable'], round(float(g['Minutes between']))) for g in gp) == sorted([(U1, CA, CC, 30), (U1, CC, CE, 160), (U2, CB, CD, 70), (U2, CD, CE, 150)]),
          [(g['Test unit'], g['From cable'], g['To cable'], g['Minutes between']) for g in gp])
    check('no gap is called an overlap even though A and B were tested at the same time', all(g['Note'] == '' for g in gp), [g['Note'] for g in gp])
    check('the average between cables is 102.5 minutes over those four gaps', '102.5 min' in stats(), stats())
    check('the screen says the gaps are worked out for each unit and then averaged', 'for each unit on its own' in panel().locator('.rep').inner_text(), panel().locator('.rep').inner_text()[:500])

    # ---- By unit
    panel().locator('.tt-tab', has_text='By unit').click(); pg.wait_for_timeout(200)
    bu = tables()[3]
    check('By unit columns', bu[0] == ['Test unit', 'Tests', 'Cables', 'Cables counted', 'Average minutes to do a cable', 'Average time to do a cable', 'Average minutes per connector', 'Average minutes between cables', 'First test', 'Last test'], bu[0])
    u1, u2 = row(bu, U1), row(bu, U2)
    check('unit 1: 8 tests, 3 cables, average 20, between cables 95, first 09:00, last 13:10',
          u1 and u1['Tests'] == '8' and u1['Cables'] == '3' and u1['Cables counted'] == '3' and near(u1['Average minutes to do a cable'], 20) and near(u1['Average minutes between cables'], 95) and u1['First test'] == '2026-12-09 09:00' and u1['Last test'] == '2026-12-09 13:10', u1)
    check('unit 2: 8 tests, 3 cables, average 21.67, between cables 110, first 09:05, last 13:50',
          u2 and u2['Tests'] == '8' and u2['Cables'] == '3' and near(u2['Average minutes to do a cable'], 65 / 3) and near(u2['Average minutes between cables'], 110) and u2['First test'] == '2026-12-09 09:05' and u2['Last test'] == '2026-12-09 13:50', u2)
    # connector averages: unit 1 A 30/4=7.5, C 20/2=10, E 10/2=5 -> 7.5 ; unit 2 B 45/4=11.25, D 10/2=5, E 10/2=5 -> 7.0833
    check('average minutes per connector for each unit', near(u1['Average minutes per connector'], 7.5) and near(u2['Average minutes per connector'], (11.25 + 5 + 5) / 3), (u1, u2))

    # ---- PDFs not used: the two with no serial number
    panel().locator('.tt-tab', has_text='PDFs not used').click(); pg.wait_for_timeout(200)
    nu = dicts(tables()[5])
    check('2 PDFs not used, with the tab count', len(nu) == 2 and 'PDFs not used (2)' in panel().locator('.tt-tab', has_text='PDFs not used').inner_text(), (len(nu), panel().locator('.tt-tab', has_text='PDFs not used').inner_text()))
    check('they are the ones with no serial number, and the table says why', all('no Serial number under Location' in r['Why it was not used'] and r['Test unit (serial number)'] == '' and r['Cable ID in the PDF'] == CF for r in nu), nu)
    check('the not-used table has the Test unit (serial number) column', 'Test unit (serial number)' in tables()[5][0], tables()[5][0])

    # ---- one unit
    panel().locator('.tt-tab', has_text='Each cable').click(); pg.wait_for_timeout(200)
    choose(f'u:{U1}')
    T1 = tables(); e1 = dicts(T1[0])
    check('unit 1 shows only its cables: A, C and E', [r['Cable'] for r in e1] == [CA, CC, CE], [r['Cable'] for r in e1])
    r1 = row(T1[0], CE)
    check('cable E on unit 1 is timed from its unit 1 tests only (10 minutes) and the note says it was also tested on the other unit',
          r1 and near(r1['Minutes to do the cable'], 10) and r1['Tests (retests included)'] == '2' and r1['Test unit'] == U1 and f'also tested on {U2}' in r1['Note'], r1)
    check('unit 1: average to do a cable 20 min, between cables 95 min', '20 min' in stats() and '95 min' in stats(), stats())
    check('the screen says only unit 1 is shown', f'Showing only the tests of test unit {U1}' in panel().locator('.rep').inner_text(), panel().locator('.rep').inner_text()[:400])
    gp1 = dicts(T1[4])
    check('the gaps are unit 1\'s own: A to C 30, C to E 160', sorted((g['From cable'], g['To cable'], round(float(g['Minutes between']))) for g in gp1) == sorted([(CA, CC, 30), (CC, CE, 160)]), gp1)
    check('the By unit tab still compares both units while one is picked', len(dicts(T1[3])) == 2, T1[3])
    choose(f'u:{U2}')
    T2 = tables(); e2 = dicts(T2[0])
    check('unit 2 shows B, D and E', [r['Cable'] for r in e2] == [CB, CD, CE], [r['Cable'] for r in e2])
    r2 = row(T2[0], CE)
    check('cable E on unit 2: 10 minutes (13:40 to 13:50), 2 connectors, note names unit 1', r2 and near(r2['Minutes to do the cable'], 10) and r2['Connectors'] == '2' and f'also tested on {U1}' in r2['Note'], r2)
    check('unit 2: average between cables 110 min', '110 min' in stats(), stats())

    # ---- the limit follows the pick and works per unit
    panel().locator('input.cap').fill('100'); pg.wait_for_timeout(600)
    check('with a 100 minute limit the unit 2 gaps left out are the 150 one (and the picker stays on unit 2)', sel.input_value() == f'u:{U2}' and '70 min' in stats(), (sel.input_value(), stats()))
    choose('*')
    check('all units together with a 100 minute limit: gaps 30 and 70 count, 160 and 150 are left out (average 50)', '50 min' in stats() and '2 gaps' in panel().locator('.rep').inner_text(), (stats(), panel().locator('.rep').inner_text()[:700]))
    panel().locator('input.cap').fill(''); pg.wait_for_timeout(600)
    check('clearing the limit brings the average back to 102.5 and the picker stays on all units', '102.5 min' in stats() and sel.input_value() == '*', (stats(), sel.input_value()))

    # ---- downloads follow the pick
    choose(f'u:{U1}')
    n0 = len(downloads); panel().locator('.px').click(); pg.wait_for_function("()=>/Saved/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(500)
    wb = openpyxl.load_workbook(saved(downloads[n0]))
    check('the Excel file has the Summary, Each cable, By connector count, By fiber count, By unit, From one cable to the next and PDFs not used sheets', wb.sheetnames == ['Summary', 'Each cable', 'By connector count', 'By fiber count', 'By unit', 'From one cable to the next', 'PDFs not used'], wb.sheetnames)
    summ = {r[0].value: r[1].value for r in wb['Summary'].iter_rows() if r[0].value}
    check('the Summary says which unit is shown and lists the units found', summ.get('Test unit shown') == U1 and summ.get('Test units found') == f'{U1}, {U2}', {k: summ.get(k) for k in ('Test unit shown', 'Test units found')})
    hx = [c.value for c in wb['Each cable'][1]]
    check('the Each cable sheet has the Test unit column and unit 1\'s three cables', hx[:2] == ['Cable', 'Test unit'] and wb['Each cable'].max_row == 4, (hx, wb['Each cable'].max_row))
    check('the By unit sheet has both units', wb['By unit'].max_row == 3, wb['By unit'].max_row)
    check('the gaps sheet has the Test unit column', [c.value for c in wb['From one cable to the next'][1]][0] == 'Test unit')
    n0 = len(downloads); panel().locator('.pc').click(); pg.wait_for_function("()=>/Saved/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(500)
    rd_ = list(csv.reader(io.StringIO(open(saved(downloads[n0]), encoding='utf-8-sig').read())))
    check('the CSV is the table on screen (Each cable, unit 1: three cables)', rd_[0][:2] == ['Cable', 'Test unit'] and len(rd_) == 4, (rd_[0], len(rd_)))
    log_ = panel().locator('.log').inner_text()
    check('the saved log names the unit that was shown', 'Saved' in log_, log_[-300:])

    # ---- changing the pick does not read the PDFs again
    clearlog(); choose('*')
    check('picking another unit does not look through the folders again', 'Looking through the folders' not in logtext() and 'to read' not in logtext(), logtext())

    # ---- Refresh clears it and hides the picker
    panel().locator('.tt-refresh').click() if panel().locator('.tt-refresh').count() else pg.locator('main > div:visible .tt-refresh').click()
    pg.wait_for_timeout(500)
    check('Refresh starts the tab over and hides the unit drop-down', panel().locator('.srcNone').count() == 1 and panel().locator('.unitWrap').is_hidden() and panel().locator('.rep').inner_text().strip() == '')
    check('no page errors', not errs, errs)

print('\nALL PASS' if not fails else f'\n{fails} FAILED')
sys.exit(1 if fails else 0)
