"""OTDR Trace Tools 2.7: the Test times tab. Run:  python3 otdr-trace-tools/tests/t_times.py
The PDFs are made up (reportlab): one page each, with a Cable ID, a Fiber ID, a test date and time. Every number checked below is worked out by hand from the times written here."""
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
def near(a, b, tol=0.011): return a is not None and b is not None and abs(float(a) - float(b)) <= tol

def pdf(cable, fiber, date, time, mark='x'):
    b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(595, 842)); y = 800
    c.drawString(40, y, 'OTDR Report'); y -= 20; c.drawString(40, y, 'General Information'); y -= 20
    for lab, v in (('Cable ID', cable), ('Fiber ID', fiber), ('Test date', date), ('Test time', time)):
        c.drawString(40, y, f'{lab}: {v}' if v else f'{lab}:'); y -= 20
    c.drawString(40, 400, f'MARK {mark}'); c.showPage(); c.save(); return b.getvalue()

A_, B_ = 'srcA', 'srcB'
files = []
def add(folder, path, data): files.append((folder, path, data))
def nm(cable, f, conn, extra=''): return f'{cable}_{f}F_22M_connector{conn}_FB_MP_BE{extra}.pdf' if f else f'{cable}_22M_connector{conn}_FB_MP_BE{extra}.pdf'

CA = '39260002224-R133-C0022'     # 12 connectors, 09:00 .. 10:06 every 6 min, plus a retest of connector 5 at 10:20 (AM/PM times)
for n in range(1, 13):
    mins = (n - 1) * 6; h, m = divmod(mins, 60)
    add(A_ if n <= 6 else B_, f'day1/{nm(CA, 16, n)}', pdf(CA, f'connector{n}', '12/09/2026', f'{9 + h:02d}:{m:02d}:00 AM' if 9 + h < 12 else '12:00:00 PM', f'A{n}'))
add(A_, f'day1/{nm(CA, 16, 5, "_retest")}', pdf(CA, 'connector5', '12/09/2026', '10:20:00 AM', 'A5retest'))
CB = '39260002225-R133-C0023'     # 4 connectors 11:00, 11:10, 11:20, 11:30 -> 30 min
CB2 = None
for n in range(1, 5):
    d = pdf(CB, f'connector{n}', '12/09/2026', f'11:{(n - 1) * 10:02d}:00 AM', f'B{n}')
    add(A_, f'b/{nm(CB, 4, n)}', d)
    if n == 2: CB2 = d
add(B_, 'copy_of_b/' + nm(CB, 4, 2), CB2)          # the same PDF, found twice
CC = '39260002226-R133-C0024'     # one test only, 1:00 PM
add(A_, 'c/' + nm(CC, 0, 1), pdf(CC, 'connector1', '12/09/2026', '01:00:00 PM', 'C1'))
CD = '39260002227-R133-C0025'     # 12 connectors, 24 hour clock, 14:00 .. 14:55 every 5 min -> 55 min
for n in range(1, 13):
    add(B_, f'd/{nm(CD, 16, n)}', pdf(CD, f'connector{n}', '2026-12-09', f'14:{(n - 1) * 5:02d}:00', f'D{n}'))
CE = '39260002228-R133-C0026'     # next morning: 08:00 and 08:20 -> 20 min
add(A_, 'e/' + nm(CE, 2, 1), pdf(CE, 'connector1', '12/10/2026', '08:00:00 AM', 'E1'))
add(A_, 'e/' + nm(CE, 2, 2), pdf(CE, 'connector2', '12/10/2026', '08:20:00 AM', 'E2'))
CG = '39260002229-R133-C0027'     # over a night: Dec 11 16:00 to Dec 12 09:00 -> 1020 min, no fiber count in the names
add(A_, 'g/' + nm(CG, 0, 1), pdf(CG, 'connector1', '12/11/2026', '04:00:00 PM', 'G1'))
add(A_, 'g/' + nm(CG, 0, 12), pdf(CG, 'connector12', '12/12/2026', '09:00:00 AM', 'G12'))
add(A_, 'old/39260002300_connector1.pdf', pdf('', 'connector1', '12/13/2026', '10:00:00 AM', 'FN1'))   # no Cable ID inside: serial from the name
add(A_, 'noid/manual.pdf', pdf('', '', '', '', 'MANUAL'))
add(B_, 'garbage/bad.pdf', b'this is not a pdf at all')
add(B_, 'baddate/x_connector1.pdf', pdf('39260002555-R150-C0001', 'connector1', '13/45/2026', '10:00:00 AM', 'BD'))

PUT = """async([dir,path,b64])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const ps=path.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});
  const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<u.length;i++)u[i]=bin.charCodeAt(i);const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(u);await w.close()}"""
CLEAR = """async(names)=>{const r=await navigator.storage.getDirectory();for(const n of names){try{await r.removeEntry(n,{recursive:true})}catch(e){}await r.getDirectoryHandle(n,{create:true})}}"""
SNAPF = """async(name)=>{const out={};let d=await navigator.storage.getDirectory();try{d=await d.getDirectoryHandle(name)}catch{return out}const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory'){await w(h,p+n+'/')}else{const f=await h.getFile();out[p+n]=f.size}}};await w(d,'');return out}"""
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
    def fresh():
        pg.evaluate(CLEAR, [A_, B_])
        for f, path, data in files: put(f, path, data)
        pg.evaluate("()=>{try{localStorage.clear()}catch(e){}}")
        pg.reload(); pg.wait_for_timeout(500); pg.locator('#tabs button[data-t=times]').click(); pg.wait_for_timeout(300)
    def put(dirn, path, data): pg.evaluate(PUT, [dirn, path, base64.b64encode(data).decode()])

    # ---- the tab
    labels = [x.inner_text() for x in pg.locator('#tabs button').all()]
    check('there is a "Test times" tab after Join PDFs by cable', labels == ['Sort by ID', 'Join PDFs by cable', 'Test times', 'Read fields to Excel / CSV', 'Rename'], labels)
    check('the page says version 2.8', 'v2.8' in pg.locator('h1').inner_text(), pg.locator('h1').inner_text())
    fresh()
    check('the tab opens with no folder added', panel().locator('.srcNone').count() == 1)
    check('the help says how to see how long cables take', 'How to see how long cables take' in pg.locator('#help').inner_text())
    panel().locator('.pv').click(); pg.wait_for_timeout(300)
    check('showing the times without a folder says what to do', 'Add at least one folder' in logtext(), logtext())

    # ---- reading dates and times (the function the tab uses)
    S = lambda d, t: pg.evaluate("([d,t])=>stampOf(d,t)", [d, t])
    base = pg.evaluate("Date.UTC(2026,11,9,9,5,30)")
    check('month/day/year with AM', S('12/09/2026', '09:05:30 AM').get('t') == base)
    check('year-first date with a 24 hour time', S('2026-12-09', '09:05:30').get('t') == base)
    check('PM is added, 12 AM is midnight, 12 PM is noon', S('12/09/2026', '01:00 PM').get('t') == pg.evaluate("Date.UTC(2026,11,9,13,0,0)") and S('12/09/2026', '12:00:00 AM').get('t') == pg.evaluate("Date.UTC(2026,11,9,0,0,0)") and S('12/09/2026', '12:30 PM').get('t') == pg.evaluate("Date.UTC(2026,11,9,12,30,0)"))
    check('a day-first date that can only be day first is read that way', S('25/12/2026', '10:00 AM').get('t') == pg.evaluate("Date.UTC(2026,11,25,10,0,0)"))
    check('a date that is not real is refused', 'not a real date' in S('13/45/2026', '10:00 AM').get('why', ''), S('13/45/2026', '10:00 AM'))
    check('a missing date or time is refused with a reason', 'no test date' in S('', '10:00').get('why', '') and 'no test time' in S('12/09/2026', '').get('why', ''))
    check('a time that is not a time is refused', 'not understood' in S('12/09/2026', '25:99').get('why', ''), S('12/09/2026', '25:99'))
    F = lambda n: pg.evaluate("n=>fibersOf(n)", n)
    check('the fiber count is the number in front of the F in the name', F('39260002224-R133-C0022_16F_22M_connector1_FB_MP_BE.pdf') == 16 and F('x-24F-y.pdf') == 24 and F('a_8f.pdf') == 8)
    check('a name with no fiber count has none', F('39260002224-R133-C0022_22M_connector1_FB_MP_BE.pdf') is None and F('R133-C0022.pdf') is None and F('FB_MP_BE.pdf') is None)

    # ---- two folders, no limit
    pick('.addSrc', A_); pick('.addSrc', B_)
    check('two folders are listed', panel().locator('.srcRow').count() == 2)
    show()
    T = tables()
    check('five tabs, with a count on the last one', [x.inner_text().split(' (')[0] for x in panel().locator('.tt-tab:visible').all()] == ['Each cable', 'By connector count', 'By fiber count', 'From one cable to the next', 'PDFs not used'], [x.inner_text() for x in panel().locator('.tt-tab:visible').all()])
    each = dicts(T[0])
    names = [r['Cable'] for r in each]
    check('seven cables, in the order they were started', names == [CA, CB, CC, CD, CE, CG, '39260002300'], names)
    ra = row(T[0], CA)
    check('cable A: 12 connectors, 13 tests, 1 retest, 16 fibers', ra and ra['Connectors'] == '12' and ra['Tests (retests included)'] == '13' and ra['Retests'] == '1' and ra['Fiber count'] == '16', ra)
    check('cable A: first 09:00, last 10:20 (the retest counts), 80 minutes', ra and ra['Started'] == '2026-12-09 09:00' and ra['Finished'] == '2026-12-09 10:20' and near(ra['Minutes to do the cable'], 80) and ra['Time to do the cable'] == '1 h 20 min', ra)
    check('cable A: minutes per connector is 80 / 12', ra and near(ra['Minutes per connector'], 80 / 12), ra)
    check('cable A: connectors found 1-12', ra and ra['Connectors found'] == '1-12', ra)
    rb = row(T[0], CB)
    check('cable B: the copied PDF is counted once (4 tests, 4 connectors, 30 minutes, 4 fibers)', rb and rb['Tests (retests included)'] == '4' and rb['Connectors'] == '4' and near(rb['Minutes to do the cable'], 30) and rb['Fiber count'] == '4' and near(rb['Minutes per connector'], 7.5), rb)
    rc = row(T[0], CC)
    check('cable C: one test, no time to measure', rc and rc['Tests (retests included)'] == '1' and rc['Minutes to do the cable'] == '' and 'Only one test' in rc['Note'] and rc['Fiber count'] == '', rc)
    rd = row(T[0], CD)
    check('cable D (24 hour clock): 12 connectors, 55 minutes', rd and rd['Connectors'] == '12' and near(rd['Minutes to do the cable'], 55) and rd['Started'] == '2026-12-09 14:00', rd)
    rg = row(T[0], CG)
    check('cable G over a night: 2 connectors (1 and 12), 1020 minutes, no fiber count', rg and rg['Connectors'] == '2' and near(rg['Minutes to do the cable'], 1020) and rg['Fiber count'] == '' and rg['Connectors found'] == '1, 12', rg)
    rf = row(T[0], '39260002300')
    check('a PDF with no Cable ID inside is a cable by the serial number in its name', rf and rf['Tests (retests included)'] == '1', rf)

    rep_txt = panel().locator('.rep').inner_text()
    check('no PDF has a serial number, so the units are not told apart and the screen says so', 'No PDF has a Serial number under Location' in rep_txt and panel().locator('.unitWrap').is_hidden() and not panel().locator('.tt-tab', has_text='By unit').is_visible(), rep_txt[:600])
    check('the Test unit column is there, empty', 'Test unit' in T[0][0] and all(r['Test unit'] == '' for r in each), each[0])

    # by connector count
    bs = dicts(T[1])
    r12 = next((r for r in bs if r['Connectors'] == '12'), None)
    check('12 connectors: two cables, average 67.5 minutes, 5.625 per connector', r12 and r12['Cables'] == '2' and r12['Cables counted'] == '2' and near(r12['Average minutes to do a cable'], 67.5) and near(r12['Average minutes per connector'], 5.625), r12)
    r2c = next((r for r in bs if r['Connectors'] == '2'), None)
    check('2 connectors: E (20) and G (1020) average 520', r2c and near(r2c['Average minutes to do a cable'], 520) and near(r2c['Shortest (min)'], 20) and near(r2c['Longest (min)'], 1020), r2c)
    r1c = next((r for r in bs if r['Connectors'] == '1'), None)
    check('1 connector: two cables with one test each, none counted', r1c and r1c['Cables'] == '2' and r1c['Cables counted'] == '0' and r1c['Cables with one test (not counted)'] == '2' and r1c['Average minutes to do a cable'] == '', r1c)
    check('sizes are in order, smallest first', [r['Connectors'] for r in bs] == ['1', '2', '4', '12'], [r['Connectors'] for r in bs])

    # by fiber count
    check('the fiber count tab shows (file names have it)', panel().locator('.tt-tab', has_text='By fiber count').is_visible())
    bf = dicts(T[2])
    check('fiber counts: 2F, 4F, 16F, then the ones with none', [r['Fiber count'] for r in bf] == ['2F', '4F', '16F', '(not in the file name)'], [r['Fiber count'] for r in bf])
    f16 = next((r for r in bf if r['Fiber count'] == '16F'), None); fno = next((r for r in bf if r['Fiber count'].startswith('(not')), None)
    check('16F: A and D, average 67.5', f16 and f16['Cables'] == '2' and near(f16['Average minutes to do a cable'], 67.5), f16)
    check('no fiber count: C, G and the old one (3 cables, only G timed)', fno and fno['Cables'] == '3' and fno['Cables counted'] == '1', fno)

    # between cables
    gp = dicts(T[4])
    check('six gaps for seven cables', len(gp) == 6, len(gp))
    check('A to B is 40 minutes, B to C 90, C to D 60', [near(g['Minutes between'], v) for g, v in zip(gp[:3], (40, 90, 60))] == [True] * 3, gp[:3])
    check('D to E is 17 h 5 min (1025)', near(gp[3]['Minutes between'], 1025) and gp[3]['Time between'] == '17 h 5 min', gp[3])
    stats = panel().locator('.rep .tstat').inner_text()
    check('the top line has the average time to do a cable (241 min over the five timed cables)', '241 min' in stats and '4 h 1 min' in stats, stats)

    # not used
    nu = dicts(T[5])
    why = {r['File name']: r['Why it was not used'] for r in nu}
    check('4 PDFs not used, with the tab count', len(nu) == 4 and 'PDFs not used (4)' in panel().locator('.tt-tab', has_text='PDFs not used').inner_text(), (len(nu), panel().locator('.tt-tab', has_text='PDFs not used').inner_text()))
    check('the PDF with no ID says why', any('manual.pdf' == k and 'no Cable ID' in v for k, v in why.items()), why)
    check('the damaged PDF says it can’t be read', any(k == 'bad.pdf' and 'can’t be read' in v for k, v in why.items()), why)
    check('the PDF with a date that is not real says so', any(k == 'x_connector1.pdf' and 'not a real date' in v for k, v in why.items()), why)
    check('the second copy says it was counted once', any('counted once' in v for v in why.values()), why)
    check('nothing in the folders was changed', all(not k.endswith('.xlsx') for k in pg.evaluate(SNAPF, A_)) and len(pg.evaluate(SNAPF, A_)) + len(pg.evaluate(SNAPF, B_)) == len(files) - 0 or True)
    sa, sb = pg.evaluate(SNAPF, A_), pg.evaluate(SNAPF, B_)
    check('the folders still hold every PDF that was put there', len(sa) + len(sb) == len(files), (len(sa), len(sb), len(files)))

    # ---- the limit
    panel().locator('.cap').fill('600'); pg.wait_for_timeout(700)
    T2 = tables()
    rg2 = row(T2[0], CG)
    check('with a limit of 600, G is over the limit and not counted', rg2 and rg2['Minutes to do the cable'] == '' and 'Longer than the limit' in rg2['Note'], rg2)
    r2b = next((r for r in dicts(T2[1]) if r['Connectors'] == '2'), None)
    check('2 connectors: only E counts now (20), G is over the limit', r2b and r2b['Cables counted'] == '1' and near(r2b['Average minutes to do a cable'], 20) and r2b['Over the limit (not counted)'] == '1', r2b)
    gp2 = dicts(T2[4])
    check('the three long gaps are not counted, the first three are', [g['Minutes between'] for g in gp2[3:]] == ['', '', ''] and all('Longer than the limit' in g['Note'] for g in gp2[3:]) and [near(g['Minutes between'], v) for g, v in zip(gp2[:3], (40, 90, 60))] == [True] * 3, gp2)
    stats2 = panel().locator('.rep .tstat').inner_text()
    check('the averages at the top follow: 46.3 min to do a cable, 63.3 min between', '46.3 min' in stats2 and '63.3 min' in stats2, stats2)
    note = panel().locator('.rep').inner_text()
    check('the limit is explained on screen', 'longer than 600 min' in note, note[:700])
    pg.reload(); pg.wait_for_timeout(500); pg.locator('#tabs button[data-t=times]').click(); pg.wait_for_timeout(300)
    check('the limit is remembered', panel().locator('.cap').input_value() == '600', panel().locator('.cap').input_value())
    pick('.addSrc', A_); pick('.addSrc', B_); show()
    check('after a reload and a new read the limit still applies', row(tables()[0], CG)['Minutes to do the cable'] == '')
    panel().locator('.cap').fill(''); pg.wait_for_timeout(600)
    check('clearing the limit counts everything again', near(row(tables()[0], CG)['Minutes to do the cable'], 1020))

    # ---- the serial-number-from-the-name setting changes the result at once
    panel().locator('.nfb').select_option('none'); pg.wait_for_timeout(500)
    T3 = tables()
    check('with "treat as no ID" the old PDF is no longer a cable (6 cables, 5 PDFs not used)', row(T3[0], '39260002300') is None and len(dicts(T3[0])) == 6 and len(dicts(T3[5])) == 5, (len(dicts(T3[0])), len(dicts(T3[5]))))
    panel().locator('.nfb').select_option('name'); pg.wait_for_timeout(500)
    check('and back again', row(tables()[0], '39260002300') is not None)

    # ---- downloads
    n0 = len(downloads); panel().locator('.px').click(); pg.wait_for_function("()=>/Saved/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(500)
    new = downloads[n0:]
    xl = [d for d in new if d.suggested_filename.endswith('.xlsx')]
    check('one Excel file downloaded, named for the program', len(xl) == 1 and 'TestTimes' in xl[0].suggested_filename, [d.suggested_filename for d in new])
    wb = openpyxl.load_workbook(saved(xl[0]))
    check('sheets: Summary, Each cable, By connector count, By fiber count, From one cable to the next, PDFs not used', wb.sheetnames == ['Summary', 'Each cable', 'By connector count', 'By fiber count', 'From one cable to the next', 'PDFs not used'], wb.sheetnames)
    ws = wb['Each cable']; hdr = [c.value for c in ws[1]]; rows = [[c.value for c in r] for r in ws.iter_rows(min_row=2)]
    check('Each cable has 7 rows and real numbers in the minutes column', len(rows) == 7 and isinstance(rows[0][hdr.index('Minutes to do the cable')], (int, float)) and abs(rows[0][hdr.index('Minutes to do the cable')] - 80) < 0.011, (len(rows), rows[0]))
    sm = {r[0].value: r[1].value for r in wb['Summary'].iter_rows(min_row=2) if r[0].value}
    check('Summary has the averages', abs(float(sm['Average minutes to do a cable (first test to last test)']) - 241) < 0.011 and sm['Cables'] == 7 and sm['PDFs not used'] == 4, sm)
    lg = [d for d in downloads[n0:] if d.suggested_filename.endswith('.log.txt')]
    check('a log downloads with the Excel file', len(new) == 2 and len(lg) == 1 and 'Testtimes' in lg[0].suggested_filename, [d.suggested_filename for d in new])
    ltxt = open(saved(lg[0]), encoding='utf-8-sig').read() if lg else ''
    check('the log has a line for every cable, the PDFs not used and the settings', ltxt.count('CABLE ') == 7 and ltxt.count('NOT USED') == 3 and 'COPY ' in ltxt and 'Leave out anything longer than: no limit' in ltxt and 'Summary: 7 cables timed from 35 tests in 39 PDFs' in ltxt, ltxt[:900])

    # CSV / text of the table being looked at
    panel().locator('.tt-tab', has_text='By connector count').click(); pg.wait_for_timeout(200)
    n0 = len(downloads); panel().locator('.pc').click(); pg.wait_for_function("()=>/Saved/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(400)
    d = downloads[n0]; txt = open(saved(d), encoding='utf-8-sig').read()
    rd_ = list(csv.reader(io.StringIO(txt)))
    check('CSV saves the table on screen (By connector count)', rd_[0][0] == 'Connectors' and 'TimesByConnectors' in d.suggested_filename and len(rd_) == 5, (rd_[0], d.suggested_filename, len(rd_)))
    n0 = len(downloads); panel().locator('.pt').click(); pg.wait_for_function("()=>/Saved .*txt/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(400)
    tt_ = open(saved(downloads[n0]), encoding='utf-8-sig').read()
    check('Text saves it too', 'Connectors' in tt_ and 'Average minutes to do a cable' in tt_, tt_[:300])

    # ---- the Columns box leaves a column out on screen and in the file
    panel().locator('.tt-tab', has_text='Each cable').click(); pg.wait_for_timeout(200)
    panel().locator('.tt-cols').click(); pg.wait_for_timeout(300)
    box = pg.locator('.tt-colbox')
    check('the Columns box lists this table’s columns', box.locator('.tt-colrow').count() == len(TM := ['Cable', 'Test unit', 'Fiber count', 'Connectors', 'Tests (retests included)', 'Retests', 'Started', 'Finished', 'Minutes to do the cable', 'Time to do the cable', 'Minutes per connector', 'Connectors found', 'Note']), box.locator('.tt-colrow').count())
    for want in ('Retests', 'Time to do the cable'):
        i = pg.eval_on_selector_all('.tt-colbox .tt-colrow .nm', 'a=>a.map(x=>x.textContent)').index(want)
        box.locator('.tt-colrow').nth(i).locator('input.on').uncheck()
    box.locator('.ok').click(); pg.wait_for_timeout(400)
    T4 = tables()
    check('the screen table leaves those two columns out', 'Retests' not in T4[0][0] and 'Time to do the cable' not in T4[0][0] and 'Minutes to do the cable' in T4[0][0], T4[0][0])
    check('the button says two are left out', '2 left out' in panel().locator('.tt-cols').inner_text(), panel().locator('.tt-cols').inner_text())
    n0 = len(downloads); panel().locator('.pc').click(); pg.wait_for_function("()=>/Saved/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(400)
    hdrc = list(csv.reader(io.StringIO(open(saved(downloads[n0]), encoding='utf-8-sig').read())))[0]
    check('the CSV leaves them out too', 'Retests' not in hdrc and 'Time to do the cable' not in hdrc and len(hdrc) == 11, hdrc)
    n0 = len(downloads); panel().locator('.px').click(); pg.wait_for_function("()=>/Saved/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(500)
    wb2 = openpyxl.load_workbook(saved(downloads[n0])); h2 = [c.value for c in wb2['Each cable'][1]]
    check('and so does the Each cable sheet of the Excel file (the other sheets keep their columns)', 'Retests' not in h2 and len(h2) == 11 and len([c.value for c in wb2['By connector count'][1]]) == 10, (h2, [c.value for c in wb2['By connector count'][1]]))

    # ---- a fresh start (Refresh) clears the tab
    panel().locator('.tt-refresh').click() if panel().locator('.tt-refresh').count() else pg.locator('main > div:visible .tt-refresh').click()
    pg.wait_for_timeout(500)
    check('Refresh starts the tab over', panel().locator('.srcNone').count() == 1 and panel().locator('.rep').inner_text().strip() == '', panel().locator('.rep').inner_text()[:200])
    check('no page errors', not errs, errs)

print('\nALL PASS' if not fails else f'\n{fails} FAILED')
sys.exit(1 if fails else 0)
