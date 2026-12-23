"""Test Times by Fiber Count 1.7 and later: the list of fiber counts we have, and double the times.
Run:  python3 test-times/tests/t_sizes.py
The PDFs are made up (reportlab). Every number checked below is worked out by hand from the times written here."""
import base64, glob, io, os, re, sys, tempfile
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
def near(a, b, tol=0.011):
    try: return abs(float(a) - float(b)) <= tol
    except Exception: return False

def pdf(cable, fiber, date, time):
    b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(595, 842)); y = 800
    c.drawString(40, y, 'OTDR Report'); y -= 20; c.drawString(40, y, 'General Information'); y -= 20
    for lab, v in (('Cable ID', cable), ('Fiber ID', fiber), ('Test date', date), ('Test time', time)):
        c.drawString(40, y, f'{lab}: {v}'); y -= 20
    c.drawString(40, 400, f'MARK {cable}{fiber}{time}')
    c.showPage(); c.save(); return b.getvalue()

SRC = 'srcS'
D = '12/09/2026'
files = []
def cable(n, fiber, times):
    """cable number n; fiber = the count in the file name (0 = none); times = clock times, one test (one connector) each"""
    cid = '3926001%04d-R133-C%04d' % (n, n)
    for k, t in enumerate(times, 1):
        nm = f'{cid}_{fiber}F_22M_connector{k}.pdf' if fiber else f'{cid}_22M_connector{k}.pdf'
        files.append((f'k{n}/{nm}', pdf(cid, f'connector{k}', D, t + ':00')))
    return cid
K1 = cable(1, 23, ('09:00 AM', '09:10 AM'))        # 10 min
K2 = cable(2, 24, ('09:20 AM', '09:50 AM'))        # 30 min
K3 = cable(3, 22, ('10:00 AM', '10:20 AM'))        # 20 min
K4 = cable(4, 19, ('11:00 AM', '11:30 AM'))        # 30 min
K5 = cable(5, 20, ('12:00 PM', '12:12 PM'))        # 12 min
K6 = cable(6, 2, ('01:00 PM', '01:04 PM'))         # 4 min
K7 = cable(7, 7, ('01:10 PM', '01:20 PM'))         # 10 min
K8 = cable(8, 2000, ('02:00 PM', '02:30 PM'))      # 30 min
K9 = cable(9, 11, ('03:00 PM', '03:06 PM'))        # 6 min
K10 = cable(10, 0, ['04:%02d PM' % m for m in range(0, 11)])   # no fiber count in the names, 11 connectors, 10 min
K11 = cable(11, 0, ('05:00 PM', '05:03 PM', '05:06 PM'))         # no fiber count in the names, 3 connectors, 6 min

PUT = """async([dir,path,b64])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const ps=path.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});
  const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<u.length;i++)u[i]=bin.charCodeAt(i);const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(u);await w.close()}"""
CLEAR = """async(names)=>{const r=await navigator.storage.getDirectory();for(const n of names){try{await r.removeEntry(n,{recursive:true})}catch(e){}await r.getDirectoryHandle(n,{create:true})}}"""
SIZES = '1152,12,144,16,24,2,32,48,576,64'

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 1000}); pg = ctx.new_page(); errs = []; downloads = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: d.accept()); pg.on('download', lambda d: downloads.append(d))
    pg.route('http://localhost/times.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.__next=[];window.showDirectoryPicker=async()=>{const n=window.__next.shift();let d=await navigator.storage.getDirectory();return d.getDirectoryHandle(n,{create:true})}")
    pg.goto('http://localhost/times.html'); pg.wait_for_timeout(400)
    pg.evaluate(CLEAR, [SRC])
    for path, data in files: pg.evaluate(PUT, [SRC, path, base64.b64encode(data).decode()])
    pg.evaluate("()=>{try{localStorage.clear()}catch(e){}}")
    pg.reload(); pg.wait_for_timeout(500); errs.clear()

    def table():
        return pg.evaluate("()=>{const t=document.querySelector('#pRes table.rt');return t?[...t.rows].map(r=>[...r.cells].map(c=>{const k=c.cloneNode(true);k.querySelectorAll('.ti').forEach(x=>x.remove());return k.textContent.trim()})):[]}")
    def rowof(label):
        for r in table()[1:]:
            if r[0] == label: return r
        return None
    def labels(): return [r[0] for r in table()[1:]]
    def notes(): return [n.inner_text() for n in pg.locator('#pRes .note').all()]
    def tiles(): return [t.inner_text().replace('\n', ' ') for t in pg.locator('#pRes .tile').all()]
    def chips(): return pg.locator('#pRes .chip').all_inner_texts()
    def setv(sel, v): pg.locator('#pSet ' + sel).fill(v); pg.wait_for_timeout(700)
    def ck_rows():
        return pg.evaluate("()=>[...document.querySelectorAll('#pRes .ckBody tr')].map(r=>[...r.cells].slice(1,7).map(c=>c.textContent.trim()))")
    def show_all_ck():
        if pg.locator('#pRes .ckOnly').is_checked(): pg.locator('#pRes .ckOnly').uncheck(); pg.wait_for_timeout(200)
        if pg.locator('#pRes details.chk').count() and not pg.locator('#pRes details.chk').get_attribute('open') is not None:
            pass
        pg.evaluate("()=>{const d=document.querySelector('#pRes details.chk');if(d)d.open=true}"); pg.wait_for_timeout(150)
    def save_xlsx():
        n0 = len(downloads); pg.locator('#pRes .sx').click(); pg.wait_for_timeout(1000)
        d = downloads[n0]; path = os.path.join(TMP, d.suggested_filename); d.save_as(path); return d.suggested_filename, path

    check('the page says version 1.8', 'v1.8' in pg.locator('h1').inner_text(), pg.locator('h1').inner_text())
    # the new boxes
    check('the Settings tab has the Fiber counts we have box, its limit box and the double tick', pg.locator('#pSet input.sizes').count() == 1 and pg.locator('#pSet input.lim').count() == 1 and pg.locator('#pSet input.dbl').count() == 1)
    check('each of the three has an i button', all(pg.locator('#pSet .fld', has=pg.locator(f'input.{k}')).locator('.ti').count() == 1 for k in ('sizes', 'lim', 'dbl')))
    check('the list starts empty (off), the limit says 5 and is switched off, the double tick is off', pg.locator('#pSet input.sizes').input_value() == '' and pg.locator('#pSet input.lim').input_value() == '5' and pg.locator('#pSet input.lim').is_disabled() and not pg.locator('#pSet input.dbl').is_checked())
    pg.locator('#pSet .fld', has=pg.locator('input.sizes')).locator('.ti').click(); pg.wait_for_timeout(150)
    check('the i box for the list explains it', 'Fiber counts we have' in pg.locator('.pop').inner_text() and 'up' in pg.locator('.pop').inner_text(), pg.locator('.pop').inner_text())
    pg.keyboard.press('Escape')

    # ---- 1: the list is empty: nothing changes
    pg.evaluate("n=>window.__next.push(n)", SRC); pg.locator('#pSet .addSrc').click(); pg.wait_for_timeout(250)
    pg.locator('#pSet .goBtn').click()
    pg.wait_for_function("()=>document.querySelector('#pSet .stat').textContent.startsWith('Done')", timeout=90000); pg.wait_for_timeout(300)
    check('with the list empty every count stays as the file name says', labels() == ['2F', '7F', '11F', '19F', '20F', '22F', '23F', '24F', '2000F', '(not in the file name)', 'All fiber counts together'], labels())
    r_all0 = rowof('All fiber counts together'); gap0 = tiles()[2]
    check('11 cables timed', '11 cables' in pg.locator('#pRes .sumline').inner_text(), pg.locator('#pRes .sumline').inner_text())
    check('no note about moved cables and no chip about the list', not any('moved up' in n for n in notes()) and 'Our fiber counts: on' not in chips(), (notes(), chips()))

    # ---- 2: the list
    pg.locator('#tabs button[data-t=set]').click(); setv('input.sizes', SIZES); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(200)
    check('with the list: 23, 22, 20 and 11 move up; 19, 7 and 2000 stay; 2 stays', labels() == ['2F', '7F', '12F', '19F', '24F', '2000F', '(not in the file name)', 'All fiber counts together'], labels())
    r24 = rowof('24F'); r12 = rowof('12F')
    check('24F now holds K1 (23F), K2, K3 (22F) and K5 (20F): 4 cables, average 18, per connector 9, 10 to 30', r24[1:3] == ['4', '4'] and near(r24[3], 18) and near(r24[5], 9) and near(r24[6], 10) and near(r24[7], 30), r24)
    check('12F holds K9 (11F): 6 minutes, 3 per connector', r12[1:3] == ['1', '1'] and near(r12[3], 6) and near(r12[5], 3), r12)
    check('19F, 7F and 2000F stay as they are, one cable each', all(rowof(x)[1] == '1' for x in ('19F', '7F', '2000F')))
    check('the all-together row is the same as before (nothing was lost)', rowof('All fiber counts together') == r_all0, (rowof('All fiber counts together'), r_all0))
    check('the time between cables is not changed', tiles()[2] == gap0, (tiles()[2], gap0))
    nt = notes()
    mv = [n for n in nt if 'moved up to the next size' in n]; far = [n for n in nt if 'left as' in n]
    check('a note says 4 cables moved up and names the jumps', len(mv) == 1 and mv[0].startswith('4 cables') and '23F to 24F' in mv[0] and '22F to 24F' in mv[0] and '20F to 24F' in mv[0] and '11F to 12F' in mv[0], mv)
    check('a note says 3 cables were left as they are and names them', len(far) == 1 and far[0].startswith('3 cables') and '19F' in far[0] and '7F' in far[0] and '2000F' in far[0], far)
    check('a chip says the list is on', 'Our fiber counts: on' in chips(), chips())
    pg.locator('#pRes details.chk').evaluate("d=>d.open=true"); pg.locator('#pRes .ckOnly').uncheck(); pg.wait_for_timeout(200)
    ck = {r[0]: r for r in ck_rows()}
    check('Check the fiber counts says where K1 came from', ck[K1][1] == '24F' and 'file name (23F), moved up to 24F' in ck[K1][2], ck.get(K1))
    check('K5 (20F) and K3 (22F) say they were moved up', '(20F), moved up to 24F' in ck[K5][2] and '(22F), moved up to 24F' in ck[K3][2], (ck.get(K5), ck.get(K3)))
    check('K4 (19F) is flagged: next size up 24F is 5 away, left as it is', ck[K4][1] == '19F' and '24F) is 5 fibers away' in ck[K4][5], ck.get(K4))
    check('K8 (2000F) is flagged: bigger than every size', 'bigger than every size' in ck[K8][5], ck.get(K8))
    check('K2 (24F, on the list) is not flagged for the list', 'list' not in ck[K2][5], ck.get(K2))

    # ---- 3: the connector option works with the list (you test one half of each pair, so connectors x 2)
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.conn').check(); pg.wait_for_timeout(700); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(200)
    check('with the connector option K10 (11 connectors x 2 = 22) goes to 24F and K11 (3 x 2 = 6) stays 6F', labels() == ['2F', '6F', '7F', '12F', '19F', '24F', '2000F', 'All fiber counts together'], labels())
    r24 = rowof('24F')
    check('24F now has 5 cables, average 16.4, per connector 7.38', r24[1:3] == ['5', '5'] and near(r24[3], 16.4) and near(r24[5], (5 + 15 + 10 + 6 + 10 / 11) / 5), r24)
    ck = {r[0]: r for r in ck_rows()}
    check('K10 says connectors, 22F moved up to 24F; K11 is flagged', 'connectors (22F), moved up to 24F' in ck[K10][2] and ck[K11][1] == '6F' and 'next size up (12F) is 6 fibers away' in ck[K11][5], (ck.get(K10), ck.get(K11)))

    # ---- 4: the limit box
    pg.locator('#tabs button[data-t=set]').click()
    check('the limit box is on now', not pg.locator('#pSet input.lim').is_disabled())
    setv('input.lim', '4'); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(200)
    check('with a limit of 4, a jump of 4 stays (20F, K5), a jump of 3 still moves (22F... is 2, 11F is 1)', '20F' in labels() and rowof('24F')[1] == '4', labels())
    pg.locator('#tabs button[data-t=set]').click(); setv('input.lim', '')
    check('an empty limit box shows an error', pg.locator('#pSet .limErr').is_visible(), '')
    setv('input.lim', '5'); check('and a 5 clears it', pg.locator('#pSet .limErr').is_hidden())
    setv('input.sizes', '24, abc'); check('letters in the list show an error', pg.locator('#pSet .sizesErr').is_visible())
    setv('input.sizes', SIZES); check('a good list clears it', pg.locator('#pSet .sizesErr').is_hidden())
    setv('input.sizes', ' 24 ; 12 , 24 '); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(200)
    check('spaces, semicolons and a repeated size are fine (12 and 24 only)', '12F' in labels() and '24F' in labels() and '2F' in labels() and '6F' in labels(), labels())
    pg.locator('#tabs button[data-t=set]').click(); setv('input.sizes', SIZES); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(200)

    # ---- 5: a count you type yourself is never moved
    pg.locator('#pRes details.chk').evaluate("d=>d.open=true"); pg.locator('#pRes .ckOnly').uncheck(); pg.wait_for_timeout(200)
    fx = pg.locator(f'#pRes input.fixIn[data-k="{K1.lower()}"]'); fx.fill('23'); fx.press('Enter'); pg.wait_for_timeout(500)
    check('a typed 23 stays 23F (typed by you wins)', '23F' in labels() and rowof('23F')[1] == '1' and rowof('24F')[1] == '4', labels())
    fx = pg.locator(f'#pRes input.fixIn[data-k="{K1.lower()}"]'); fx.fill(''); fx.press('Enter'); pg.wait_for_timeout(500)
    check('clearing it puts K1 back to 24F', '23F' not in labels() and rowof('24F')[1] == '5', labels())

    # ---- 6: double the times
    base = {l: rowof(l) for l in labels()}; base_tiles = tiles()
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.dbl').check(); pg.wait_for_timeout(700); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(200)
    d24 = rowof('24F')
    check('doubled: 24F average 32.8, per connector doubled, shortest 20, longest 60', near(d24[3], 2 * float(base['24F'][3])) and near(d24[3], 32.8) and near(d24[5], 2 * float(base['24F'][5])) and near(d24[6], 20) and near(d24[7], 60), (d24, base['24F']))
    check('doubled: the number of cables is the same', all(rowof(l)[1:3] == base[l][1:3] for l in base), '')
    check('doubled: the time to do a cable is written in hours and minutes too (32.8 = 32 min 48 s)', d24[4] == '32 min 48 s', d24)
    t = tiles()
    check('doubled: the first two tiles are marked and double, the third is not changed', '(doubled)' in t[0] and '(doubled)' in t[1] and '(doubled)' not in t[2] and t[2] == base_tiles[2], t)
    check('doubled: a chip and a note say so', 'Times doubled (x2)' in chips() and any(n.startswith('The times are doubled (x2)') for n in notes()), (chips(), notes()))
    pg.locator('#tabs button[data-t=set]').click(); setv('input.cap', '15'); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(200)
    d24 = rowof('24F')
    check('doubled with a 15 minute limit: the limit is on the REAL time (K2 30 and K3 20 are left out; K1, K5, K10 stay, shown doubled)', d24[1:3] == ['5', '3'] and near(d24[3], 2 * (10 + 12 + 10) / 3), d24)
    pg.locator('#tabs button[data-t=set]').click(); setv('input.cap', ''); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(200)
    name, path = save_xlsx()
    check('the Excel file name ends with (times doubled)', name.endswith(' (times doubled).xlsx'), name)
    wb = openpyxl.load_workbook(path); ws = wb['Overall average']
    check('the Overall average sheet starts with TIMES DOUBLED', ws['A2'].value == 'TIMES DOUBLED' and 'doubled' in str(ws['B2'].value), [c.value for c in ws[2]])
    by = wb['By fiber count']; hdr = [c.value for c in by[1]]
    check('the By fiber count sheet has the same headings and the same rows (no extra row)', hdr == ['Fiber count', 'Cables', 'Cables counted', 'Average minutes to do a cable', 'Average time to do a cable', 'Average minutes per connector', 'Shortest (min)', 'Longest (min)'] and by.max_row == 1 + len(base), (hdr, by.max_row))
    ov = {r[0].value: r[1].value for r in ws.iter_rows(min_row=1) if r[0].value}
    check('the sheet lists the sizes and how many cables moved', 'Fiber counts we have' in ov and '24' in str(ov['Fiber counts we have']) and ov.get('Cables moved up to a size on the list') == 5, ov.get('Fiber counts we have'))
    n0 = len(downloads); pg.locator('#pRes .sc').click(); pg.wait_for_timeout(600)
    check('the CSV name says it too', downloads[n0].suggested_filename.endswith(' (times doubled).csv'), downloads[n0].suggested_filename)
    n0 = len(downloads); pg.locator('#pRes .st').click(); pg.wait_for_timeout(600)
    pth = os.path.join(TMP, downloads[n0].suggested_filename); downloads[n0].save_as(pth); txt = open(pth, encoding='utf-8').read()
    check('the text file says TIMES DOUBLED and lists the sizes', 'TIMES DOUBLED (x2)' in txt and 'Fiber counts we have: 2, 12, 16, 24' in txt and downloads[n0].suggested_filename.endswith(' (times doubled).txt'), txt[:700])
    n0 = len(downloads); pg.locator('#pRes .sp2').click(); pg.wait_for_timeout(1500)
    check('the PDF name says it too and it opens', downloads[n0].suggested_filename.endswith(' (times doubled).pdf'), downloads[n0].suggested_filename)
    pth = os.path.join(TMP, downloads[n0].suggested_filename); downloads[n0].save_as(pth)
    import pypdf
    ptxt = ' '.join(pg_.extract_text() for pg_ in pypdf.PdfReader(pth).pages)
    check('the PDF says TIMES DOUBLED', 'TIMES DOUBLED' in ptxt and '(doubled)' in ptxt, ptxt[:400])

    # ---- 7: back to the real numbers, and what is remembered
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.dbl').uncheck(); pg.wait_for_timeout(700); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(200)
    check('unticking gives the real numbers back, exactly', all(rowof(l) == base[l] for l in base) and 'Times doubled (x2)' not in chips(), (rowof('24F'), base['24F']))
    name, path = save_xlsx()
    check('and the saved name has no (times doubled)', 'doubled' not in name and 'TIMES DOUBLED' not in [c.value for c in openpyxl.load_workbook(path)['Overall average']['A']], name)
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.dbl').check(); pg.wait_for_timeout(300)
    pg.reload(); pg.wait_for_timeout(600)
    check('after reopening, the list and the limit are remembered but the double tick is off', pg.locator('#pSet input.sizes').input_value() == SIZES and pg.locator('#pSet input.lim').input_value() == '5' and not pg.locator('#pSet input.dbl').is_checked() and not pg.locator('#pSet input.lim').is_disabled(), (pg.locator('#pSet input.sizes').input_value(), pg.locator('#pSet input.dbl').is_checked()))
    check('no errors in the page', not errs, errs[:5])
    b.close()
print('ALL PASS' if not fails else f'{fails} FAILED')
sys.exit(1 if fails else 0)
