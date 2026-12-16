"""Test Time Averages 1.0.  All data is made up (written here into data/, which is not committed).
Checks the date/time reader on many formats, the arithmetic against hand-worked answers, column/sheet guessing, the unit picker,
the gap limit, skipped rows, CSV and Excel input, and the Excel download (read back with openpyxl)."""
import csv, datetime as dt, os, sys, time
import openpyxl
from pw import *

fails = []
def check(name, cond, info=''):
    print(('PASS  ' if cond else 'FAIL  ') + name + (('   [' + str(info) + ']') if (info != '' and not cond) else ''))
    if not cond: fails.append(name)

D = 'data'; os.makedirs(D, exist_ok=True)
T = lambda h, m=0, s=0: dt.time(h, m, s)
d7, d8 = dt.date(2026, 12, 7), dt.date(2026, 12, 8)

# ---- main workbook: a junk first sheet, then "Data" (Excel dates and times). Hand-worked answers are in the comments.
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Notes'; ws.append(['Notes about this job']); ws.append(['not the data'])
wd = wb.create_sheet('Data'); wd.append(['Test Date', 'Test Time', 'Cable ID', 'Connector', 'Unit S/N'])
A = 'UNIT-A'; B = 'UNIT-B'
rows = [
    (d7, T(15, 0), 'C-001', 'LC-1', A), (d7, T(15, 10), 'C-001', 'LC-2', A), (d7, T(15, 30), 'C-001', 'LC-1', A),   # gaps 10, 20
    (d7, T(15, 40), 'C-002', 'SC-1', A), (d7, T(15, 55), 'C-002', 'SC-2', A),                                     # gap 15; from C-001 end 15:30 -> 10
    (d7, T(16, 20), 'C-003', 'LC-1', A),                                                                         # one test; from C-002 end 15:55 -> 25
    (d7, T(16, 30), 'C-004', 'LC-1', A), (d7, T(16, 40), 'C-004', 'LC-2', A),                                     # gap 10; from C-003 end 16:20 -> 10
    (d7, T(16, 35), 'C-005', 'LC-1', A), (d7, T(16, 45), 'C-005', 'LC-2', A),                                     # gap 10; starts before C-004 ended -> overlap
    (d8, T(8, 0), 'C-006', 'LC-1', A),                                                                           # next morning: from C-005 end 16:45 -> 915
    (d7, 'n/a', 'C-009', 'LC-1', A),                                                                             # skipped: time not understood
    (d7, T(9, 0), None, 'LC-1', A),                                                                              # skipped: cable blank
    (None, None, None, None, None),                                                                              # an empty line: ignored, not counted as skipped
    (d7, T(9, 0), 'C-101', 'LC-1', B), (d7, T(9, 30), 'C-101', 'LC-2', B), (d7, T(9, 45), 'C-102', 'LC-1', B), (d7, T(10, 15), 'C-102', 'LC-2', B),   # B: gaps 30, 30 ; cable to cable 15
]
for r in rows: wd.append(list(r))
for i in range(2, wd.max_row + 1):
    wd.cell(i, 1).number_format = 'yyyy-mm-dd'
    if isinstance(wd.cell(i, 2).value, dt.time): wd.cell(i, 2).number_format = 'h:mm AM/PM'
wb.save(f'{D}/tta_main.xlsx')
# unit A: 11 rows, 6 cables. Time to do a cable (first to last test): C-001 30, C-002 15, C-004 10, C-005 10 (C-003 and C-006 have one test) -> 65/4 = 16.25 ; cable to cable 10,25,10,(overlap),915 -> 960/4 = 240 ;
#         with a 60 minute limit: cables unchanged, cable to cable 45/3 = 15 and one gap left out
# unit B: 4 rows, 2 cables, each took 30 -> 30 ; cable to cable 15

# ---- CSV with text dates in many styles, one combined date+time, header names that must be guessed
with open(f'{D}/tta_text.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Date', 'Time', 'Fiber ID', 'Port', 'Serial'])
    for r in [['12/14/2026', '3:00 PM', 'F1', 'A', 'SN9'], ['12/14/2026', '3:10 PM', 'F1', 'B', 'SN9'], ['2026-12-14', '15:25', 'F1', 'A', 'SN9'], ['Dec 14, 2026', '3:45:30 PM', 'F1', 'B', 'SN9'],
              ['14-Dec-2026', '16:00', 'F1', 'A', 'SN9'], ['12/14/2026 4:30 PM', '', 'F2', 'A', 'SN9'], ['2026-12-14T16:50:00', '', 'F2', 'B', 'SN9']]: w.writerow(r)
# F1 15:00 to 16:00 = 60 ; F2 16:30 to 16:50 = 20 -> average 40 ; F1 ends 16:00, F2 starts 16:30 -> 30
with open(f'{D}/tta_nohdr.csv', 'w', newline='') as f:
    w = csv.writer(f)
    for r in [['12/14/2026', '3:00 PM', 'X1', 'A'], ['12/14/2026', '3:20 PM', 'X1', 'B'], ['12/14/2026', '3:30 PM', 'X2', 'A']]: w.writerow(r)       # X1 3:00 to 3:20 = 20 (X2 has one test) ; X1 end 3:20 -> X2 start 3:30 = 10
with open(f'{D}/tta_bad.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['a', 'b', 'c']); w.writerow(['x', 'y', 'z']); w.writerow(['p', 'q', 'r'])
with open(f'{D}/tta_once.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Date', 'Time', 'Cable']); w.writerow(['12/14/2026', '9:00', 'K1']); w.writerow(['12/14/2026', '9:10', 'K2'])
def serial(d): return (d - dt.datetime(1899, 12, 30)).total_seconds() / 86400

def stats(pg):
    out = {}
    for el in pg.locator('#stats .stat').all():
        out[el.locator('span').inner_text().split('\n')[0].strip()] = el.locator('b').inner_text().strip()
    return out
def load(pg, path):
    pg.locator('#tsSlot input[type=file]').set_input_files(path); pg.wait_for_timeout(900)
def colsel(pg): return {k: pg.locator('#tsSlot .colpick').nth(i).locator('select').input_value() for i, k in enumerate(['date', 'time', 'cable', 'conn', 'unit'])}

with sync_playwright() as p:
    b = launch(p); ctx = b.new_context(accept_downloads=True); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(url('Test_Time_Averages_v1.3.html')); pg.wait_for_timeout(700)
    check('program opens with its name and version', 'Test Time Averages' in pg.inner_text('header') and '1.3' in pg.inner_text('header'), pg.inner_text('header'))

    # ---- the date/time reader, many formats
    def rs(dv, tv='__none__'): return pg.evaluate("([d,t]) => readStamp(d, t === '__none__' ? undefined : t)", [dv, tv])
    U = lambda y, m, d, H=0, M=0, S=0: int(dt.datetime(y, m, d, H, M, S, tzinfo=dt.timezone.utc).timestamp() * 1000)
    check('12/14/2026 + 3:00 PM', rs('12/14/2026', '3:00 PM').get('t') == U(2026, 12, 14, 15, 0))
    check('2026-12-14 + 15:25', rs('2026-12-14', '15:25').get('t') == U(2026, 12, 14, 15, 25))
    check('Dec 14, 2026 + 3:45:30 PM', rs('Dec 14, 2026', '3:45:30 PM').get('t') == U(2026, 12, 14, 15, 45, 30))
    check('14-Dec-2026 + 16:00', rs('14-Dec-2026', '16:00').get('t') == U(2026, 12, 14, 16, 0))
    check('Mon, Dec 14, 2026 + 3pm', rs('Mon, Dec 14, 2026', '3pm').get('t') == U(2026, 12, 14, 15, 0))
    check('date and time in one cell, no time column', rs('12/14/2026 4:30 PM').get('t') == U(2026, 12, 14, 16, 30))
    check('ISO date-time with a T', rs('2026-12-14T16:50:00').get('t') == U(2026, 12, 14, 16, 50))
    check('3/4/2026 is March 4 (month first)', rs('3/4/2026', '9:05').get('t') == U(2026, 3, 4, 9, 5))
    check('25/12/2026 can only be day first', rs('25/12/2026', '9:05').get('t') == U(2026, 12, 25, 9, 5))
    check('two digit year 12/14/26', rs('12/14/26', '9:05').get('t') == U(2026, 12, 14, 9, 5))
    check('12:00 AM is midnight, 12:00 PM is noon', rs('12/14/2026', '12:00 AM').get('t') == U(2026, 12, 14, 0, 0) and rs('12/14/2026', '12:00 PM').get('t') == U(2026, 12, 14, 12, 0))
    ser = serial(dt.datetime(2026, 12, 14, 15, 5, 30))
    check('Excel serial number with a fraction as the date (time in it)', rs(ser).get('t') == U(2026, 12, 14, 15, 5, 30), rs(ser))
    check('Excel serial date + time as a fraction', rs(int(ser), 0.5).get('t') == U(2026, 12, 14, 12, 0), rs(int(ser), 0.5))
    check('date-only text with no time column says why', 'no time' in rs('12/14/2026').get('why', ''), rs('12/14/2026'))
    check('blank time cell with a time column says time is blank', 'time is blank' in rs('12/14/2026', '').get('why', ''), rs('12/14/2026', ''))
    check('bad date is refused', 'date not understood' in rs('abc', '1:00 PM').get('why', ''))
    check('impossible date (Feb 30) is refused', 'date not understood' in rs('2/30/2026', '1:00 PM').get('why', ''))
    check('impossible time (25:00) is refused', 'time not understood' in rs('12/14/2026', '25:00').get('why', ''))
    check('13:00 PM is refused', 'time not understood' in rs('12/14/2026', '13:00 PM').get('why', ''))
    check('a time sitting in the date column is refused', 'holds a time' in rs('3:00 PM', '3:00 PM').get('why', ''), rs('3:00 PM', '3:00 PM'))

    # ---- the arithmetic on its own
    w = pg.evaluate("""() => { const m = 60000; const r = (c, min) => ({cable: c, t: min * m, conn: '', unit: ''});
        const W = work([r('a', 0), r('a', 10), r('b', 12), r('b', 30), r('c', 14), r('c', 16), r('d', 100)], 0);
        return { cables: W.cables.map(c => c.id), avgCable: W.avgCable, between: W.between.map(x => [x.from, x.to, x.mins, x.note]), avgBetween: W.avgBetween }; }""")
    check('work(): cable order and the time to do a cable (a 10, b 18, c 2, d one test -> average 10)', w['cables'] == ['a', 'b', 'c', 'd'] and abs(w['avgCable'] - 10) < 1e-9, w)
    # a(0-10) b(12-30) c(14-16, inside b) d(100): a->b 2 ; b->c overlap ; c is inside b so b is still the last to finish -> d from b = 70
    check('work(): a cable tested inside another one does not hide the real gap (b to d is 70, not 100 - 16)', w['between'] == [['a', 'b', 2, ''], ['b', 'c', None, 'Overlaps - not counted'], ['b', 'd', 70, '']], w['between'])

    # ---- the main workbook
    load(pg, f'{D}/tta_main.xlsx')
    check('the sheet called Data is picked, not the first sheet', 'sheet "Data"' in pg.inner_text('#tsSlot'), pg.inner_text('#tsSlot')[:200])
    check('first row is seen as a header', pg.is_checked('#tsSlot input[type=checkbox]'))
    check('columns guessed from the titles: A, B, C, D, E', colsel(pg) == {'date': '0', 'time': '1', 'cable': '2', 'conn': '3', 'unit': '4'}, colsel(pg))
    check('two units found: the unit picker shows, unit A is chosen first', pg.is_visible('#unitSel') and 'UNIT-A' in pg.locator('#unitSel option:checked').inner_text(), pg.locator('#unitSel option').all_inner_texts())
    check('unit picker lists the test counts', 'UNIT-A (11 tests)' in pg.locator('#unitSel option').all_inner_texts()[0] and 'UNIT-B (4 tests)' in pg.locator('#unitSel option').all_inner_texts()[1], pg.locator('#unitSel option').all_inner_texts())
    s = stats(pg)
    check('unit A: 11 tests, 6 cables', s.get('tests used') == '11' and s.get('cables') == '6', s)
    check('unit A: 16.3 min to do a cable (16.25 = 16 min 15 s), 240 min between cables', s.get('to do one cable (average)') == '16.3 min' and s.get('between one cable and the next') == '240 min', s)
    check('...with the plain-words time under the number', '16 min 15 s' in pg.locator('#stats').inner_text(), pg.locator('#stats').inner_text())
    check('one-test cables are mentioned (C-003, C-006)', '2 cables had only one test' in pg.inner_text('#noGapNote'), pg.inner_text('#noGapNote'))
    read = pg.inner_text('#readInfo')
    check('2 rows skipped, with reasons (blank cable, time n/a); the empty line is not counted', '2 rows' in read and 'cable ID is blank' in read and 'time not understood ("n/a")' in read, read)
    check('overlap is reported', '1 cable started before' in pg.inner_text('#noGapNote'), pg.inner_text('#noGapNote'))
    tbl = pg.locator('#cableTbl table.t').first.inner_text()
    check('cable table shows C-001: 3 tests, 15:00 to 15:30, 30 minutes', 'C-001' in tbl and '\t3\t' in tbl and '2026-12-07 15:00' in tbl and '\t30\t' in tbl, tbl[:300])
    check('single-test cable is flagged (no time to measure)', 'Only one test - no time to measure' in tbl and 'C-003' in tbl)
    bt = pg.locator('#betweenTbl table.t').first.inner_text()
    check('between-cables table lists the overlap and the 915 minute gap', 'Overlaps - not counted' in bt and '915' in bt, bt[:400])
    pg.get_by_role('tab', name='All test units').click()
    check('per-unit table lists both units', pg.is_visible('#unitTbl') and 'UNIT-A' in pg.inner_text('#unitTbl') and 'UNIT-B' in pg.inner_text('#unitTbl'))

    pg.fill('#capMin', '60'); pg.wait_for_timeout(500); s = stats(pg)
    check('limit of 60 min: between cables becomes 15 min (the 915 gap is left out), time to do a cable unchanged', s.get('between one cable and the next') == '15 min' and s.get('to do one cable (average)') == '16.3 min', s)
    pg.fill('#capMin', '12'); pg.wait_for_timeout(400); s12 = stats(pg)
    check('limit of 12 min: only the 10 minute cables (C-004, C-005) are counted -> 10 min; 2 cables over the limit are left out', s12.get('to do one cable (average)') == '10 min' and '2 cables (time to do it)' in pg.inner_text('#noGapNote') and 'Longer than the limit' in pg.locator('#cableTbl table.t').first.inner_text(), (s12, pg.inner_text('#noGapNote')))
    pg.fill('#capMin', '60'); pg.wait_for_timeout(400)
    check('the page says one cable-to-cable gap was left out', '1 cable-to-cable gap' in pg.inner_text('#noGapNote'), pg.inner_text('#noGapNote'))
    check('...and the 915 row says so in the table', 'Longer than the limit' in pg.locator('#betweenTbl table.t').first.inner_text())
    pg.fill('#capMin', ''); pg.wait_for_timeout(400)
    pg.select_option('#unitSel', 'u:UNIT-B'); pg.wait_for_timeout(400); s = stats(pg)
    check('unit B: 4 tests, 2 cables, 30 min, 15 min', s.get('tests used') == '4' and s.get('cables') == '2' and s.get('to do one cable (average)') == '30 min' and s.get('between one cable and the next') == '15 min', s)
    check('"Showing" note names the unit', 'UNIT-B' in pg.inner_text('#unitNote'))
    pg.select_option('#unitSel', '*'); pg.wait_for_timeout(400); s = stats(pg)
    check('all units mixed: 15 tests, 8 cables, and a warning', s.get('tests used') == '15' and s.get('cables') == '8' and 'mixed' in pg.inner_text('#unitNote'), (s, pg.inner_text('#unitNote')))
    pg.select_option('#unitSel', 'u:UNIT-A'); pg.wait_for_timeout(300)
    pg.fill('#capMin', '-5'); pg.wait_for_timeout(400)
    check('a negative limit gives a clear message', 'needs a number' in pg.inner_text('#errbar'), pg.inner_text('#errbar'))
    pg.fill('#capMin', ''); pg.wait_for_timeout(300)

    # changing the unit column to (none) mixes everything and hides the unit picker
    pg.locator('#tsSlot .colpick').nth(4).locator('select').select_option(''); pg.wait_for_timeout(500)
    check('no unit column: the unit picker is hidden and all rows are used', not pg.is_visible('#unitSel') and stats(pg).get('tests used') == '15', stats(pg))
    pg.locator('#tsSlot .colpick').nth(4).locator('select').select_option('4'); pg.wait_for_timeout(500)

    # ---- the Excel download
    dls = []; pg.on('download', lambda d: dls.append(d))
    pg.click('#dlAll'); pg.wait_for_timeout(2200)
    names = [d.suggested_filename for d in dls]
    check('Excel file and a log both download', any(n.endswith('.xlsx') for n in names) and any(n.endswith('_log.txt') for n in names), names)
    x = [d for d in dls if d.suggested_filename.endswith('.xlsx')][0]; x.save_as(f'{D}/tta_out.xlsx')
    lg = [d for d in dls if d.suggested_filename.endswith('.txt')][0]; lg.save_as(f'{D}/tta_out_log.txt')
    ow = openpyxl.load_workbook(f'{D}/tta_out.xlsx')
    check('workbook has Summary, By cable, Between cables, By unit, Skipped rows', ow.sheetnames == ['Summary', 'By cable', 'Between cables', 'By unit', 'Skipped rows'], ow.sheetnames)
    bc = {r[0]: r for r in ow['By cable'].iter_rows(min_row=2, values_only=True)}
    c1 = bc.get('C-001')
    check('By cable: C-001 = 3 tests, started 15:00, finished 15:30, 30 minutes', c1 and c1[1] == 3 and c1[3] == dt.datetime(2026, 12, 7, 15, 0) and c1[4] == dt.datetime(2026, 12, 7, 15, 30) and c1[5] == 30, c1)
    c3 = bc.get('C-003')
    check('By cable: C-003 (one test) has no minutes and says why', c3 and c3[5] is None and 'Only one test' in c3[6], c3)
    check('By cable: unit A has 6 cables only', len(bc) == 6 and 'C-101' not in bc, list(bc))
    bw = list(ow['Between cables'].iter_rows(min_row=2, values_only=True))
    check('Between cables: 5 lines; C-004 to C-005 is an overlap with no minutes; C-005 to C-006 is 915', len(bw) == 5 and bw[3][4] is None and 'Overlaps' in bw[3][5] and bw[4][4] == 915, bw)
    sm = {r[0]: r[1] for r in ow['Summary'].iter_rows(min_row=2, values_only=True) if r[0]}
    check('Summary has the unit, averages and counts', sm.get('Test unit shown') == 'UNIT-A' and sm.get('Average minutes to do a cable (first test to last test)') == 16.25 and sm.get('Cables counted') == 4 and sm.get('Cables with one test (not counted)') == 2 and sm.get('Shortest cable (min)') == 10 and sm.get('Longest cable (min)') == 30 and sm.get('Average minutes between cables') == 240 and sm.get('Tests used') == 11 and sm.get('Rows skipped (whole file)') == 2, sm)
    bu = list(ow['By unit'].iter_rows(min_row=2, values_only=True))
    check('By unit: both units with their own averages', [r[0] for r in bu] == ['UNIT-A', 'UNIT-B'] and bu[0][3] == 16.25 and bu[1][3] == 30 and bu[1][4] == 15, bu)
    sk = list(ow['Skipped rows'].iter_rows(min_row=2, values_only=True))
    check('Skipped rows sheet lists both with the sheet row numbers', len(sk) == 2 and {k[0] for k in sk} == {13, 14}, sk)
    lt = open(f'{D}/tta_out_log.txt', encoding='utf-8-sig').read()
    check('log has the file, the skipped rows and each cable', 'tta_main.xlsx' in lt and 'skipped row 13' in lt and 'C-001: 3 test(s)' in lt and '30 min to do the cable' in lt, lt[:300])

    # ---- CSV with text dates, guessed headers, one unit
    pg.reload(); pg.wait_for_timeout(600)
    load(pg, f'{D}/tta_text.csv'); s = stats(pg)
    check('CSV: columns guessed (Date, Time, Fiber ID, Port, Serial)', colsel(pg) == {'date': '0', 'time': '1', 'cable': '2', 'conn': '3', 'unit': '4'}, colsel(pg))
    check('CSV: one unit, so no picker; 7 tests, 2 cables', not pg.is_visible('#unitSel') and s.get('tests used') == '7' and s.get('cables') == '2', s)
    check('CSV: F1 took 60 min, F2 took 20 min -> 40 min to do a cable, 30 min between (text dates in five styles and a combined date+time)', s.get('to do one cable (average)') == '40 min' and s.get('between one cable and the next') == '30 min', s)
    check('CSV: no rows skipped', 'could not be used' not in pg.inner_text('#readInfo'), pg.inner_text('#readInfo'))
    check('CSV: the connector count is shown', '2' in pg.locator('#cableTbl table.t').first.inner_text())

    pg.reload(); pg.wait_for_timeout(600)
    load(pg, f'{D}/tta_nohdr.csv'); s = stats(pg)
    check('CSV with no header row: header box is unticked, 3 tests used', not pg.is_checked('#tsSlot input[type=checkbox]') and s.get('tests used') == '3', (s, pg.inner_text('#readInfo')))
    check('...20 min to do a cable (X2 has one test), 10 min between cables', s.get('to do one cable (average)') == '20 min' and s.get('between one cable and the next') == '10 min', s)

    pg.reload(); pg.wait_for_timeout(600)
    load(pg, f'{D}/tta_once.csv'); s = stats(pg)
    check('every cable tested once: says there is no time to measure, cable gap still works', s.get('to do one cable (average)') == '-' and s.get('between one cable and the next') == '10 min' and 'only once' in pg.inner_text('#noGapNote'), (s, pg.inner_text('#noGapNote')))

    pg.reload(); pg.wait_for_timeout(600)
    load(pg, f'{D}/tta_bad.csv')
    check('a file with nothing usable says so and shows no results', 'No usable test rows' in pg.inner_text('#readInfo') and not pg.is_visible('#resCard'), pg.inner_text('#readInfo'))

    # old .xls is refused with the standard message
    open(f'{D}/old.xls', 'wb').write(b'\xd0\xcf\x11\xe0 not really')
    pg.reload(); pg.wait_for_timeout(600); pg.locator('#tsSlot input[type=file]').set_input_files(f'{D}/old.xls'); pg.wait_for_timeout(500)
    check('.xls file gives the "save as .xlsx" message', '.xlsx' in pg.inner_text('#errbar'), pg.inner_text('#errbar'))

    real = [e for e in errs if 'needs a number of minutes' not in e and 'is an old .xls file' not in e]   # those two are the messages the test asks for
    check('no script errors (apart from the two refusals asked for above)', not real, real)
    b.close()
sys.exit(1 if fails else 0)
