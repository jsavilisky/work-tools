"""Creates all sample data the smoke tests use, under tests/data/.  Needs: openpyxl, reportlab."""
import csv, datetime, os, random, shutil
import openpyxl
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'data')
shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
random.seed(5)

# --- A.xlsx: serial list with header, mixed types, dates, spaces, a duplicate, leading zeros, a second sheet
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Serials'
ws.append(['Serial', 'Job', 'Tested', 'Qty'])
for r in [['ABC-001', 'J1', datetime.date(2026, 11, 2), 2], ['abc-002 ', 'J1', datetime.datetime(2026, 11, 3, 14, 30), 1], ['ABC-003', 'J2', None, 3], ['ABC-003', 'J2', datetime.date(2026, 11, 4), 1],
          [' ABC-004', 'J3', datetime.date(2026, 11, 5), 2], ['0007', 'J3', None, 1], ['ABC-005', 'J4', None, 4], [12345, 'J4', None, 1], ['ABC-006', 'J5', datetime.date(2026, 11, 9), 2]]:
    ws.append(r)
ws['C2'].number_format = 'yyyy-mm-dd'
ws2 = wb.create_sheet('Other'); ws2.append(['x', 'y']); ws2.append([1, 2])
wb.save(f'{D}/A.xlsx')
with open(f'{D}/B.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Serial', 'Note'])
    for s in ['ABC-001', 'ABC-002', 'ABC-004', '7', 'ABC-007', 'ABC-007', '12345', 'abc 006']: w.writerow([s, 'n'])

# --- clean.xlsx: messy names, duplicate row, numbers as text (used by Cleanup and Audit tests)
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Data'
ws.append(['Cable ID', 'Name', 'Notes', 'Amount', 'Code'])
names = ['  john   smith ', 'JANE DOE', 'bob  jones', "Mary-Ann O'Neil", ' Tom Kerr ']
for i in range(1, 60):
    ws.append([f'CBL-{i:04d}', random.choice(names), f'note {i%5}, extra,{i}', str(i * 10) if i % 3 else i * 10, str(i)])
ws.append(['CBL-0001', '  john   smith ', 'dup row', '10', '1'])
wb.save(f'{D}/clean.xlsx')

# --- folder tree for the Audit test
for sub in ['folder/sub', 'folder/CBL-0004']: os.makedirs(f'{D}/{sub}')
for n in ['CBL-0001.pdf', 'CBL-0001.sor', 'CBL-0002_report.pdf', 'CBL-0003.sor', 'CBL-0004/x.pdf', 'XCBL-0006.pdf', 'CBL-0007.pdf', 'CBL-0007_v2.pdf', 'random.txt', 'Thumbs.db', '~$tmp.xlsx', 'sub/cbl_0008.PDF', 'sub/CBL-0009.pdf']:
    open(f'{D}/folder/{n}', 'w').close()

# --- merge/split workbooks (different column orders, a blank row, a CSV, and a broken file)
for n, (hdr, rows) in {'m1.xlsx': (['Cable', 'Tech', 'Result'], [['C1', 'Al', 'PASS'], ['C2', 'Bo', 'FAIL'], ['C3', 'Al', 'PASS']]),
                       'm2.xlsx': (['Tech', 'Cable', 'Notes', 'Result'], [['Cy', 'C4', 'x', 'PASS'], ['Al', 'C5', 'y', 'FAIL']]),
                       'm3.xlsx': (['cable ', 'TECH', 'Result'], [['C6', 'bo', 'PASS'], [None, None, None], ['C7', 'Al', 'PASS']])}.items():
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Data'; ws.append(hdr); [ws.append(r) for r in rows]; wb.create_sheet('Other').append(['q']); wb.save(f'{D}/{n}')
with open(f'{D}/m4.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Cable', 'Tech', 'Result']); w.writerow(['C8', 'Dee', 'PASS'])
open(f'{D}/bad.xlsx', 'wb').write(b'not a zip')

# --- PDFs
os.makedirs(f'{D}/pdfs')
for name, n in [('A_cable1.pdf', 2), ('B_cable10.pdf', 3), ('B_cable2.pdf', 1), ('C_cable3.pdf', 4)]:
    c = canvas.Canvas(f'{D}/pdfs/{name}')
    for i in range(n): c.drawString(100, 750, f'{name} page {i+1} of {n}'); c.showPage()
    c.save()
open(f'{D}/pdfs/broken.pdf', 'wb').write(b'%PDF-1.4 garbage')
c = canvas.Canvas(f'{D}/ten.pdf')
for i in range(10): c.drawString(100, 750, f'TEN page {i+1}'); c.showPage()
c.save()

# --- label data
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Labels'
ws.append(['Serial', 'Description', 'Location', 'Qty'])
for r in [['CBL-0001', 'Fiber patch 3m LC-LC', 'Rack 14 / U22', 2], ['CBL-0002', 'Fiber patch 5m SC-LC', 'Rack 14 / U23', 1], ['SN12345678', 'OTDR EXFO MaxTester', 'Case 3', 1], ['0123456789', 'Tool kit', 'Truck 2', 1],
          ['Very-long-asset-tag-ABCDEFGHIJ-0001', 'A very long description that will not fit in a small label at all, so it shrinks', 'Warehouse north bay 4 shelf 12', 1]]:
    ws.append(r)
wb.save(f'{D}/labels.xlsx')
print('sample data written to', D)
