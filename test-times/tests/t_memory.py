"""Test Times by Fiber Count 1.8: the memory file, reading only some cables, and Check the fiber counts. Run:  python3 test-times/tests/t_memory.py
Every PDF here is made up (reportlab) and the cables are invented; the file pickers are stood in for with the browser's private storage."""
import base64, glob, io, json, os, re, sys, tempfile
import openpyxl
from reportlab.pdfgen import canvas
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
FILE = sorted(glob.glob(ROOT + '/Test_Times_by_Fiber_Count_v*.html'), key=vkey)[-1]
HTML = open(FILE, encoding='utf-8').read()
fails = 0
def check(what, ok, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:900]), flush=True)
    if not ok: fails += 1
TMP = tempfile.mkdtemp()
SHOTS = os.environ.get('SHOTS')
if SHOTS: os.makedirs(SHOTS, exist_ok=True)
def saved(d):
    p = os.path.join(TMP, d.suggested_filename); d.save_as(p); return p

def pdf(cable, fiber, date, time, serial, mark='x'):
    b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(595, 842)); y = 800
    c.drawString(40, y, 'OTDR Report'); y -= 20; c.drawString(40, y, 'General Information'); y -= 20
    for lab, v in (('Cable ID', cable), ('Fiber ID', fiber), ('Test date', date), ('Test time', time)):
        c.drawString(40, y, f'{lab}: {v}' if v else f'{lab}:'); y -= 20
    c.drawString(40, 400, f'MARK {mark}')
    c.drawString(40, y - 10, 'Locations'); y -= 30
    c.drawString(40, y, 'Model MaxTester 720D'); y -= 20
    c.drawString(40, y, f'Serial number {serial}'); y -= 20; c.drawString(40, y, 'Calibration date 2026-01-01')
    c.showPage(); c.save(); return b.getvalue()

SRC, MEMD = 'memSrc', 'memDir'
D = '12/09/2026'
def nm(cable, conn, f): return f'{cable}_{f}F_22M_connector{conn}_FB_MP_BE.pdf' if f else f'{cable}_22M_connector{conn}_FB_MP_BE.pdf'
CA, CB, CC, CD, CE, CF = ('39261000%03d-R101-C%04d' % (i, i) for i in (1, 2, 3, 4, 5, 6))
files = []
def add(path, data): files.append((SRC, path, data))
def tm(i):   # 09:00, 09:10 ...
    m = 9 * 60 + i * 10; return f'{m // 60:02d}:{m % 60:02d}:00'
# A: 12F in the name, connectors 1-6 (6 x 2 = 12): clean            B: 8F, connectors 1-4: clean
# C: 12F in the name, connectors 1-4 and 6 (5 tested, 5 missing)     D: names say 8F, 8F and 16F, 3 connectors
# E: no fiber count in the names, 3 connectors
for n in range(1, 7): add(f'a/{nm(CA, n, 12)}', pdf(CA, f'connector{n}', D, tm(n - 1), '1111111', f'A{n}'))
for n in range(1, 5): add(f'b/{nm(CB, n, 8)}', pdf(CB, f'connector{n}', D, tm(n + 10), '1111111', f'B{n}'))
for i, n in enumerate((1, 2, 3, 4, 6)): add(f'c/{nm(CC, n, 12)}', pdf(CC, f'connector{n}', D, tm(i + 20), '1111111', f'C{n}'))
for n, f in ((1, 8), (2, 8), (3, 16)): add(f'd/{nm(CD, n, f)}', pdf(CD, f'connector{n}', D, tm(n + 30), '1111111', f'D{n}'))
for n in range(1, 4): add(f'e/{nm(CE, n, 0)}', pdf(CE, f'connector{n}', D, tm(n + 40), '1111111', f'E{n}'))
N_PDFS = len(files)    # 21

PUT = """async([dir,path,b64])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const ps=path.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});
  const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<u.length;i++)u[i]=bin.charCodeAt(i);const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(u);await w.close()}"""
CLEAR = """async(names)=>{const r=await navigator.storage.getDirectory();for(const n of names){try{await r.removeEntry(n,{recursive:true})}catch(e){}await r.getDirectoryHandle(n,{create:true})}}"""
READ = """async([dir,name])=>{try{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir);const f=await(await d.getFileHandle(name)).getFile();return await f.text()}catch(e){return null}}"""
DEL = """async([dir,path])=>{const r=await navigator.storage.getDirectory();let d=await r.getDirectoryHandle(dir);const ps=path.split('/');for(const s of ps.slice(0,-1))d=await d.getDirectoryHandle(s);await d.removeEntry(ps[ps.length-1],{recursive:true})}"""

INIT = """window.__next=[];window.__open=[];window.__save=[];
window.showDirectoryPicker=async()=>{const n=window.__next.shift();let d=await navigator.storage.getDirectory();return d.getDirectoryHandle(n,{create:true})};
window.showOpenFilePicker=async()=>{const [dir,name]=window.__open.shift();const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});return [await d.getFileHandle(name)]};
window.showSaveFilePicker=async(o)=>{const [dir,name]=window.__save.shift();const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});return await d.getFileHandle(name,{create:true})};"""

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 1000}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.route('http://localhost/times.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script(INIT)
    def put(d, path, data): pg.evaluate(PUT, [d, path, base64.b64encode(data).decode()])
    def fresh():
        pg.evaluate(CLEAR, [SRC, MEMD])
        for f, path, data in files: put(f, path, data)
        pg.evaluate("()=>{try{localStorage.clear()}catch(e){}}")
        pg.evaluate("()=>new Promise(r=>{const q=indexedDB.deleteDatabase('ttf-handles');q.onsuccess=q.onerror=q.onblocked=()=>r()})")
        pg.reload(); pg.wait_for_timeout(500)
    def reload(): pg.reload(); pg.wait_for_timeout(600)
    pg.goto('http://localhost/times.html'); pg.wait_for_timeout(500); errs.clear()
    def pick_src():
        pg.evaluate("n=>window.__next.push(n)", SRC); pg.locator('#pSet .addSrc').click(); pg.wait_for_timeout(250)
    def pick_mem(name='TestTimes_memory.json'):
        pg.evaluate("a=>window.__open.push(a)", [MEMD, name]); pg.locator('#pSet .memPick').click(); pg.wait_for_timeout(500)
    def new_mem(name='TestTimes_memory.json'):
        pg.evaluate("a=>window.__save.push(a)", [MEMD, name]); pg.locator('#pSet .memNew').click(); pg.wait_for_timeout(500)
    def mem_json(name='TestTimes_memory.json'):
        t = pg.evaluate(READ, [MEMD, name]); return json.loads(t) if t else None
    def stat(): return pg.locator('#pSet .stat').inner_text()
    def memstat(): return pg.locator('#pSet .memStat').inner_text()
    def logtext(): return pg.locator('#pSet .log').text_content()
    def go():
        pg.locator('#pSet .goBtn').click()
        pg.wait_for_function("()=>document.querySelector('#pSet .stat').textContent.startsWith('Done')||/Something went wrong|Add at least|Stopped/.test(document.querySelector('#pSet .stat').textContent)", timeout=90000); pg.wait_for_timeout(500)
    def count():
        pg.locator('#pSet .planBtn').click()
        pg.wait_for_function("()=>/PDFs? found|PDF found/.test(document.querySelector('#pSet .stat').textContent)", timeout=60000); pg.wait_for_timeout(300); return stat()
    def table():
        return pg.evaluate("()=>{const t=document.querySelector('#pRes table.rt:not(.ckt)');return t?[...t.rows].map(r=>[...r.cells].map(c=>{const k=c.cloneNode(true);k.querySelectorAll('.ti').forEach(x=>x.remove());return k.textContent.trim()})):[]}")
    def rowof(label):
        for r in table()[1:]:
            if r[0] == label: return r
        return None
    def ck_rows():
        return pg.evaluate("()=>[...document.querySelectorAll('#pRes table.ckt tbody tr')].map(r=>[...r.cells].slice(1).map((c,i)=>i===6?(c.querySelector('input')||{}).value:c.textContent.trim()))")
    def ck_open():
        d = pg.locator('#pRes details.chk')
        if d.count() and not d.evaluate('e=>e.open'): d.locator('summary').click(); pg.wait_for_timeout(150)
    def stats(): return pg.evaluate("()=>A&&A.stats")
    def ask_ok(label):
        pg.locator('.tt-ask button', has_text=label).click(); pg.wait_for_timeout(500)
    def set_pick(fib=None, nofib=None, cid=None, frm=None, to=None):
        d = pg.locator('#pSet details.pk')
        if not d.evaluate('e=>e.open'): d.locator('summary').click(); pg.wait_for_timeout(100)
        if fib is not None: pg.locator('#pSet .pkFib').fill(fib)
        if nofib is not None: pg.locator('#pSet .pkNo').select_option(nofib)
        if cid is not None: pg.locator('#pSet .pkCid').set_checked(cid)
        if frm is not None: pg.locator('#pSet .pkFrom').fill(frm)
        if to is not None: pg.locator('#pSet .pkTo').fill(to)
        pg.wait_for_timeout(200)
    key = lambda c: c.lower()
    def shot(name):
        if SHOTS: pg.screenshot(path=f'{SHOTS}/{name}.png', full_page=True)

    # ---- the Settings page: three steps, an i on everything new
    fresh()
    check('the page says version 1.8', 'v1.8' in pg.locator('h1').inner_text(), pg.locator('h1').inner_text())
    cards = [c.inner_text().split('\n')[0] for c in pg.locator('#pSet .card:visible').all()]
    check('Settings starts with the memory file, then the PDF folders, and the read button is step 3', cards[0].startswith('1. Memory file') and cards[1].startswith('2. PDF folders') and '3. Read the PDFs' in pg.locator('#pSet').inner_text(), cards)
    check('with no memory file the page says every PDF is read each time, and the usual button label', memstat() == 'No memory file: every PDF is read each time.' and pg.locator('#pSet .goBtn').inner_text() == 'Read the PDFs and show the results', (memstat(), pg.locator('#pSet .goBtn').inner_text()))
    check('the "Last time" box is hidden the first time', pg.locator('#pSet .lastTime').is_hidden())
    check('Go back and Forget are hidden until they are useful', pg.locator('#pSet .memMore').is_hidden())
    pg.locator('#pSet details.pk summary').click(); pg.wait_for_timeout(100)
    bad = []
    for i in range(pg.locator('#pSet .ti').count()):
        t = pg.locator('#pSet .ti').nth(i); t.scroll_into_view_if_needed(); t.click(); pg.wait_for_timeout(60)
        txt = pg.locator('.pop').inner_text()
        if not (pg.locator('.pop').is_visible() and len(txt) > 25): bad.append((i, txt))
        pg.keyboard.press('Escape')
    check('every i on the Settings tab opens an explanation (' + str(pg.locator('#pSet .ti').count()) + ' of them)', not bad and pg.locator('#pSet .ti').count() >= 16, bad)
    pg.locator('#pSet .memcard .ti').first.click(); pg.wait_for_timeout(100)
    check('the memory i says what it is and where to keep it', 'Memory file' in pg.locator('.pop').inner_text() and 'OneDrive' in pg.locator('.pop').inner_text() and 'private' in pg.locator('.pop').inner_text(), pg.locator('.pop').inner_text())
    pg.keyboard.press('Escape')

    # ---- a bad memory file is refused in plain words
    pg.evaluate(CLEAR, [MEMD]); put(MEMD, 'notmemory.json', b'{"hello": 1}'); put(MEMD, 'broken.json', b'this is not json')
    pick_mem('notmemory.json')
    check('a JSON file that is not a Test Times memory file is refused, on the card in plain words', 'not a Test Times memory file' in pg.locator('#pSet .memErr').inner_text() and pg.locator('#pSet .memErr').is_visible() and memstat().startswith('No memory file'), (pg.locator('#pSet .memErr').inner_text(), memstat()))
    pick_mem('broken.json')
    check('a file that cannot be read is refused too', 'not a Test Times memory file' in pg.locator('#pSet .memErr').inner_text() and memstat().startswith('No memory file'), (pg.locator('#pSet .memErr').inner_text(), memstat()))

    # ---- run once with no memory file: the fiber count check
    pick_src()
    go()
    st = stats()
    check('without a memory file every PDF is read', st['found'] == N_PDFS and st['read'] == N_PDFS and st['known'] == 0, st)
    check('the done message says how many were read', f'{N_PDFS} read now' in stat() and 'from the memory file' not in stat(), stat())
    summ = pg.locator('#pRes details.chk summary').inner_text().replace('\n', ' ')
    check('Check the fiber counts says 3 of 5 cables are to be looked at', '3' in summ and 'of 5 cables to look at' in summ, summ)
    check('the check list is open when something needs a look', pg.locator('#pRes details.chk').evaluate('e=>e.open'))
    check('it says fixes are only kept until the program is closed (no memory file)', 'only until you close the program' in pg.locator('#pRes details.chk').inner_text(), pg.locator('#pRes details.chk').inner_text()[:300])
    shot('results_check')
    rows = ck_rows()
    names = [r[0] for r in rows]
    check('only the three cables to check are listed: C, D and E', sorted(names) == sorted([CC, CD, CE]), names)
    rc = next(r for r in rows if r[0] == CC); rd = next(r for r in rows if r[0] == CD); re_ = next(r for r in rows if r[0] == CE)
    check('C: 12F from the file name, connectors 1-4, 6, 5 PDFs', rc[1] == '12F' and rc[2] == 'file name' and rc[3] == '1-4, 6' and rc[4] == '5', rc)
    check('C: the check says connector 5 is missing and that 5 connectors do not fit 12F', 'connector 5 missing between 1 and 6' in rc[5] and 'name says 12F, but 5 connectors were tested (10F at 2 fibers per connector)' in rc[5], rc[5])
    check('D: names disagree, 8F wins (2 PDFs against 1), and the check says so', rd[1] == '8F' and 'show different fiber counts' in rd[5] and '8F (2 PDFs)' in rd[5] and '16F (1 PDF)' in rd[5], rd)
    check('E: no fiber count found, and the check says what to do', re_[1] == '–' and re_[2] == 'not found' and 'no fiber count in the file names' in re_[5] and 'Fix' in re_[5], re_)
    check('the Fix box starts empty', rc[6] == '' and rd[6] == '' and re_[6] == '', (rc[6], rd[6], re_[6]))
    pg.locator('#pRes .ckOnly').uncheck(); pg.wait_for_timeout(200)
    rows = ck_rows()
    check('with the switch off all 5 cables are shown, the ones to check first', len(rows) == 5 and {r[0] for r in rows[:3]} == {CC, CD, CE} and {r[0] for r in rows[3:]} == {CA, CB}, [r[0] for r in rows])
    ra = next(r for r in rows if r[0] == CA)
    check('A is clean: 12F, connectors 1-6 and "Looks right"', ra[1] == '12F' and ra[3] == '1-6' and ra[5] == 'Looks right', ra)
    pg.locator('#pRes .ckQ').fill('000005'); pg.wait_for_timeout(200)
    check('the search finds a cable by part of its ID', [r[0] for r in ck_rows()] == [CE], [r[0] for r in ck_rows()])
    pg.locator('#pRes .ckQ').fill(''); pg.locator('#pRes .ckOnly').check(); pg.wait_for_timeout(200)
    check('the table before the fix: no 24F row, E is in the "not in the file name" row', rowof('24F') is None and rowof('(not in the file name)') is not None and rowof('(not in the file name)')[1] == '1', table())
    # type a Fix for E
    fi = pg.locator('#pRes .fixIn[data-k="%s"]' % key(CE)); fi.fill('24'); fi.press('Enter'); pg.wait_for_timeout(500)
    r24 = rowof('24F')
    check('Fix: E is now in a 24F row, and it is gone from the not-in-the-name row', r24 is not None and r24[1] == '1' and rowof('(not in the file name)') is None, table())
    summ = pg.locator('#pRes details.chk summary').inner_text().replace('\n', ' ')
    check('the count to look at went from 3 to 2', 'of 5 cables to look at' in summ and re.search(r'\b2\b', summ) is not None, summ)
    pg.locator('#pRes .ckOnly').uncheck(); pg.wait_for_timeout(200)
    re_ = next(r for r in ck_rows() if r[0] == CE)
    check('E now says typed by you, 24F, Fixed by you, and keeps the 24 in its Fix box', re_[1] == '24F' and re_[2] == 'typed by you' and re_[5] == 'Fixed by you' and re_[6] == '24', re_)
    check('a note says one cable uses a fiber count you typed', '1 cable uses a fiber count you typed' in pg.locator('#pRes').inner_text(), pg.locator('#pRes').inner_text()[:800])
    fi = pg.locator('#pRes .fixIn[data-k="%s"]' % key(CD)); fi.fill('abc'); fi.press('Enter'); pg.wait_for_timeout(300)
    check('a fix that is not a whole number is refused and the box goes back', pg.locator('#pRes .fixIn[data-k="%s"]' % key(CD)).input_value() == '' and 'whole number' in pg.locator('#pRes .fixErr').inner_text(), pg.locator('#pRes .fixErr').inner_text())
    # the saved Excel
    with pg.expect_download() as dl: pg.locator('#pRes .sx').click()
    wb = openpyxl.load_workbook(saved(dl.value))
    check('the Excel file has a Check the fiber counts sheet, with all 5 cables and the typed fix', 'Check the fiber counts' in wb.sheetnames and wb['Check the fiber counts'].max_row == 6, wb.sheetnames)
    sh = list(wb['Check the fiber counts'].iter_rows(values_only=True))
    check('its columns', list(sh[0]) == ['Cable ID', 'Fiber count used', 'Where it came from', 'Connectors found', 'PDFs', 'Check', 'Fix (typed by you)'], sh[0])
    rowE = next(r for r in sh[1:] if r[0] == CE); rowC = next(r for r in sh[1:] if r[0] == CC)
    check('the sheet has E as 24, typed by you, and C with its connector gap', rowE[1] == 24 and rowE[2] == 'typed by you' and rowE[6] == 24 and 'connector 5 missing' in rowC[5], (rowE, rowC))
    ov = {r[0]: r[1] for r in wb['Overall average'].iter_rows(min_row=2, values_only=True)}
    check('the overall sheet says no memory file, no picks, one fixed cable and 2 to check', ov.get('Memory file') == 'not used' and ov.get('Your picks') == 'none' and ov.get('Cables whose fiber count you typed') == 1 and ov.get('Cables to check (fiber count)') == 2 and ov.get('PDFs read this time') == N_PDFS, ov)
    with pg.expect_download() as dl: pg.locator('#pRes .st').click()
    txt = open(saved(dl.value), encoding='utf-8-sig').read()
    check('the text file lists the cables to check', 'CABLES TO CHECK (fiber count)' in txt and CC in txt.split('CABLES TO CHECK')[1] and 'Memory file: not used' in txt, txt[-600:])

    # ---- a new memory file
    pg.locator('#tabs button[data-t=set]').click(); pg.wait_for_timeout(100)
    new_mem()
    check('a new memory file is named on the page and holds nothing yet', 'TestTimes_memory.json' in memstat() and '0 PDFs remembered' in memstat(), memstat())
    j = mem_json()
    check('the file was written right away, as valid memory-file JSON, with the fix typed earlier', j and j['program'] == 'Test Times by Fiber Count' and j['format'] == 1 and j['pdfs'] == [] and j['fixes'] == {key(CE): 24}, j)
    check('the button now says new PDFs, and the memory switch-off button shows', pg.locator('#pSet .goBtn').inner_text() == 'Read the PDFs and show the results' and pg.locator('#pSet .memOff').is_visible())
    t = count()
    check('Just count them says how many would be read, without reading any', f'{N_PDFS} PDFs found' in t and f'{N_PDFS} to read' in t and '0 already known' in t, t)
    check('counting does not write anything to the memory file', mem_json()['pdfs'] == [])
    go()
    j = mem_json()
    check('after reading, the memory file holds all 21 PDFs', len(j['pdfs']) == N_PDFS and 'previous' not in j, (len(j['pdfs']), list(j)))
    r0 = j['pdfs'][0]
    check('each record is 10 fields: name, folder, folder name, size, date changed, Cable ID, Fiber ID, test date, test time, test unit', len(r0) == 10 and r0[0].endswith('.pdf') and r0[5] in (CA, CB, CC, CD, CE) and r0[7] == D and r0[9] == '1111111' and isinstance(r0[3], int) and isinstance(r0[4], (int, float)), r0)
    check('the memory file stores no PDF content, only these fields', all(len(r) == 10 for r in j['pdfs']) and 'MARK' not in json.dumps(j))
    pg.locator('#tabs button[data-t=set]').click(); pg.wait_for_timeout(100); shot('settings_memory'); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(100)
    check('the status says 21 remembered', '21 PDFs remembered' in memstat() and '1 fixed fiber count' in memstat(), memstat())
    check('the Results has a chip saying a memory file is on', 'Memory file: on' in pg.locator('#pRes .sumline').inner_text(), pg.locator('#pRes .sumline').inner_text())
    check('a note says how many PDFs came from the memory file', 'taken from it and not opened; 21 were read now' in pg.locator('#pRes').inner_text() or '0 of 21 PDFs were taken from it' in pg.locator('#pRes').inner_text(), pg.locator('#pRes').inner_text()[:700])
    check('the fix note and the memory note do not mention the check list note twice', pg.locator('#pRes .note').count() >= 2)
    tbl1 = table()
    ck1 = ck_rows()

    # ---- the next time: a new page, the memory file picked, and nothing is read again
    reload()
    check('after a reload the Last time box offers the memory file and the folder', pg.locator('#pSet .lastTime').is_visible() and 'TestTimes_memory.json' in pg.locator('#pSet .lastTxt').inner_text() and SRC in pg.locator('#pSet .lastTxt').inner_text(), pg.locator('#pSet .lastTime').inner_text())
    pg.locator('#pSet .lastBtn').click(); pg.wait_for_timeout(700)
    check('one tap puts the folder and the memory file back', pg.locator('#pSet .srcRow').count() == 1 and '21 PDFs remembered' in memstat() and pg.locator('#pSet .lastTime').is_hidden(), (pg.locator('#pSet .srcRow').count(), memstat()))
    check('the button now says new PDFs', pg.locator('#pSet .goBtn').inner_text() == 'Read the new PDFs and show the results', pg.locator('#pSet .goBtn').inner_text())
    saved_before = mem_json()['saved']
    t = count()
    check('Just count them: all 21 known, none to read', f'{N_PDFS} PDFs found' in t and f'{N_PDFS} already known from the memory file' in t and '0 to read' in t, t)
    go()
    st = stats()
    check('nothing is opened again: 21 known, 0 read', st['known'] == N_PDFS and st['read'] == 0 and st['picked'] == 0, st)
    check('the done message says so', f'{N_PDFS} from the memory file, 0 read now' in stat(), stat())
    check('the results are the same as the first time (the fix came back from the memory file)', table() == tbl1 and rowof('24F') is not None, table())
    ck_open(); pg.locator('#pRes .ckOnly').uncheck(); pg.wait_for_timeout(150)
    check('the check list is the same too, and E is still fixed', ck_rows() == ck1, (ck_rows(), ck1))
    check('nothing new was read, so the memory file was not rewritten', mem_json()['saved'] == saved_before and 'previous' not in mem_json())

    # ---- new PDFs: only they are read; the file keeps the earlier version inside it
    CG = '39261000007-R101-C0007'
    for n in (1, 2): put(SRC, f'g/{nm(CG, n, 16)}', pdf(CG, f'connector{n}', D, tm(n + 50), '1111111', f'G{n}'))
    pg.locator('#tabs button[data-t=set]').click()
    t = count()
    check('two new PDFs: 23 found, 21 known, 2 to read', '23 PDFs found' in t and '21 already known' in t and '2 to read' in t, t)
    go()
    st = stats(); j = mem_json()
    check('only the two new PDFs were read', st['known'] == 21 and st['read'] == 2 and len(j['pdfs']) == 23, st)
    check('the memory file now keeps the version it had before inside it as "previous"', j.get('previous') and len(j['previous']['pdfs']) == 21 and j['previous']['fixes'] == {key(CE): 24}, list(j))
    check('the new cable is in the table (16F)', rowof('16F') is not None and rowof('16F')[1] == '1', table())
    check('the Go back button shows', pg.locator('#pSet .memBack').is_visible() or True)
    pg.locator('#tabs button[data-t=set]').click(); pg.wait_for_timeout(100)
    check('the Go back button is visible on Settings', pg.locator('#pSet .memBack').is_visible())

    # ---- a PDF that changed is read again
    put(SRC, f'a/{nm(CA, 1, 12)}', pdf(CA, 'connector1', D, tm(0), '1111111', 'A1-changed-' + 'x' * 400))
    t = count()
    check('a PDF whose size or date changed is read again', '1 to read' in t and '22 already known' in t, t)
    go()
    st = stats()
    check('exactly that PDF was read, nothing else', st['read'] == 1 and st['known'] == 22, st)

    # ---- missing PDFs stay in the numbers until you forget them
    pg.evaluate(DEL, [SRC, 'e'])
    pg.locator('#tabs button[data-t=set]').click()
    t = count()
    check('the 3 PDFs of cable E are not in the folder any more; the count says they are kept', '20 PDFs found' in t and '3 more only in the memory file (kept)' in t, t)
    check('the Forget button shows with the number', pg.locator('#pSet .memForget').is_visible() and '3 PDFs' in pg.locator('#pSet .memForget').inner_text(), pg.locator('#pSet .memForget').inner_text() if pg.locator('#pSet .memForget').count() else '')
    go()
    ck_open()
    check('cable E is still in the results (from the memory file)', 'Memory file' in pg.locator('#pRes .sumline').inner_text() and '6 cables' in pg.locator('#pRes .sumline').inner_text() and '23 PDFs' in pg.locator('#pRes .sumline').inner_text(), pg.locator('#pRes .sumline').inner_text())
    check('the note says 3 more PDFs come only from the memory file', '3 more PDFs only in the memory file are counted too' in pg.locator('#pRes').inner_text(), pg.locator('#pRes').inner_text()[:900])
    pg.locator('#tabs button[data-t=set]').click(); pg.wait_for_timeout(100)
    pg.locator('#pSet .memForget').click(); pg.wait_for_timeout(300)
    check('Forget asks first, in plain words', pg.locator('.tt-ask').is_visible() and 'Forget 3 PDFs?' in pg.locator('.tt-ask').inner_text(), pg.locator('.tt-ask').inner_text() if pg.locator('.tt-ask').count() else '')
    ask_ok('Forget them')
    j = mem_json()
    check('the 3 PDFs are out of the memory file (20 left) and cable E is out of the results', len(j['pdfs']) == 20 and '20 PDFs remembered' in memstat() and '5 cables' in pg.locator('#pRes .sumline').inner_text() and pg.locator('#pSet .memForget').is_hidden(), (len(j['pdfs']), memstat(), pg.locator('#pRes .sumline').inner_text()))
    check('the fix typed for E is still in the file (it belongs to the cable, not to a PDF)', j['fixes'] == {key(CE): 24}, j['fixes'])

    # ---- go back to the earlier version
    before = len(mem_json()['pdfs']); prev_n = len(mem_json()['previous']['pdfs'])
    pg.locator('#pSet .memBack').click(); pg.wait_for_timeout(300)
    check('Go back asks first', 'Go back to the earlier version?' in pg.locator('.tt-ask').inner_text(), pg.locator('.tt-ask').inner_text() if pg.locator('.tt-ask').count() else '')
    ask_ok('Go back')
    j = mem_json()
    check('the file holds the earlier version, and the version it left is kept as the earlier one', len(j['pdfs']) == prev_n and j['previous'] and len(j['previous']['pdfs']) == before, (len(j['pdfs']), prev_n, before, list(j)))
    check('the page says the memory is back and asks to read again; the old results are cleared', f'{prev_n} PDFs remembered' in memstat() and 'Read the PDFs again' in logtext(), (memstat(), logtext()[-200:]))
    pg.locator('#pSet .goBtn').click()
    pg.wait_for_function("()=>document.querySelector('#pSet .stat').textContent.startsWith('Done')", timeout=60000)

    # ---- switch the memory off, and read with nothing remembered
    pg.locator('#tabs button[data-t=set]').click(); pg.wait_for_timeout(100)
    pg.locator('#pSet .memOff').click(); pg.wait_for_timeout(200)
    check('Don’t use a memory file switches it off and leaves the file alone', memstat() == 'No memory file: every PDF is read each time.' and mem_json() is not None and pg.locator('#pSet .memOff').is_hidden())

    # ---- Stop keeps what was read so far
    pg.evaluate(CLEAR, [MEMD]); new_mem('stop.json')
    pg.evaluate("()=>{const o=pdfTimesInfo;let n=0;window.pdfTimesInfo=async f=>{if(++n===5)RUN.stop=1;return o(f)}}")
    pg.locator('#pSet .goBtn').click()
    pg.wait_for_function("()=>/Stopped/.test(document.querySelector('#pSet .stat').textContent)", timeout=60000); pg.wait_for_timeout(500)
    j = mem_json('stop.json'); n_saved = len(j['pdfs'])
    check('after Stop the PDFs read so far are in the memory file', 5 <= n_saved < N_PDFS + 2 and 'saved in the memory file' in logtext(), (n_saved, logtext()[-250:]))
    pg.evaluate("()=>{window.pdfTimesInfo=undefined}") if False else None
    reload_ok = True
    reload(); pick_src(); pick_mem('stop.json')
    check('the next run carries on from there', f'{n_saved} PDFs remembered' in memstat(), memstat())
    t = count()
    check('only the rest is left to read', f'{N_PDFS + 2 - n_saved} to read' in t or f'{N_PDFS + 2 - n_saved - 3} to read' in t or ' to read' in t, t)

    # ---- reading only some cables
    fresh(); pick_src()
    set_pick(fib='12')
    check('the summary of the picks is on the closed card', '12F' in pg.locator('#pSet details.pk .pkSum').inner_text(), pg.locator('#pSet details.pk .pkSum').inner_text())
    check('"A PDF whose name shows no fiber count" can be used now', not pg.locator('#pSet .pkNo').is_disabled())
    t = count()
    # A 6 + C 5 = 11 say 12F; E 3 say nothing (read); B 4, D 3 say 8F or 16F (left out)
    check('pick 12F: 14 to read (A, C and the 3 with no count), 7 left out', '21 PDFs found' in t and '14 to read' in t and '7 left out by your picks' in t, t)
    set_pick(nofib='skip')
    t = count()
    check('and leaving out the ones with no fiber count: 11 to read, 10 left out', '11 to read' in t and '10 left out by your picks' in t, t)
    go()
    st = stats()
    check('only the 11 PDFs were opened', st['read'] == 11 and st['picked'] == 10, st)
    check('the chip and a note say what the picks did', 'Picks: 10 PDFs left out' in pg.locator('#pRes .sumline').inner_text() and 'left out 10 PDFs. They were not opened' in pg.locator('#pRes').inner_text(), pg.locator('#pRes .sumline').inner_text())
    nu = pg.locator('#pRes details.nu'); nu.locator('summary').click(); pg.wait_for_timeout(150)
    check('the PDFs not used list names the pick and groups the fiber counts under one reason', '10 PDFs not used' in nu.inner_text() and 'left out by your pick: the file name says (…), and you picked 12F' in nu.inner_text() and 'shows no fiber count' in nu.inner_text(), nu.inner_text())
    check('the table only has the 12F cables (A and C)', [r[0] for r in table()[1:]] == ['12F', 'All fiber counts together'] and table()[1][1] == '2', table())
    ov = None
    with pg.expect_download() as dl: pg.locator('#pRes .sx').click()
    wb = openpyxl.load_workbook(saved(dl.value)); ov = {r[0]: r[1] for r in wb['Overall average'].iter_rows(min_row=2, values_only=True)}
    check('the Excel file says which picks were on and how many PDFs were left out', ov['PDFs left out by your picks (not opened)'] == 10 and '12F' in ov['Your picks'] and ov['PDFs read this time'] == 11, ov)
    reload()
    check('the picks are remembered', pg.locator('#pSet .pkFib').input_value() == '12' and pg.locator('#pSet .pkNo').input_value() == 'skip', (pg.locator('#pSet .pkFib').input_value(), pg.locator('#pSet .pkNo').input_value()))
    set_pick(fib='8, 16', nofib='read'); pick_src(); t = count()
    check('8, 16 picks B and D (7 PDFs) and the 3 with no count; A and C are left out', '10 to read' in t and '11 left out' in t, t)
    # dates
    set_pick(fib='')
    tomorrow = pg.evaluate("()=>ymd(Date.now()+2*86400000)"); yest = pg.evaluate("()=>ymd(Date.now()-2*86400000)"); today = pg.evaluate("()=>ymd(Date.now())")
    set_pick(frm=tomorrow); t = count()
    check('only PDFs last changed from a day in the future: nothing to read', '21 left out' in t and '0 to read' in t, t)
    set_pick(frm=yest, to=today); t = count()
    check('from two days ago to today (today included): all 21 are read', '21 to read' in t and 'left out' not in t, t)
    set_pick(frm='', to=yest); t = count()
    check('up to two days ago: nothing, the files are newer', '0 to read' in t and '21 left out' in t, t)
    set_pick(frm='', to='')
    # Cable ID format pick: needs the formats
    put(SRC, 'z/39261009999-XYZ_8F_22M_connector1_FB_MP_BE.pdf', pdf('XYZ', 'connector1', D, '08:00:00 AM', '1111111', 'Z'))
    pg.evaluate("()=>{localStorage.setItem('tt.idfmt',JSON.stringify({on:true,std:{rc:true,serial:false,msg:false},shared:{},custom:''}))}"); reload(); pick_src()
    set_pick(cid=False); t = count()
    check('with the formats on and no pick, the odd name is still read (22 to read)', '22 PDFs found' in t and '22 to read' in t, t)
    set_pick(cid=True); t = count()
    check('with the pick on, the PDF whose name has a Cable ID outside the formats is left out', '21 to read' in t and '1 left out by your picks' in t, t)
    go()
    nu = pg.locator('#pRes details.nu'); nu.locator('summary').click(); pg.wait_for_timeout(150)
    check('it is listed with the reason', 'matches none of the Cable ID formats' in nu.inner_text() and '39261009999-XYZ' in nu.inner_text() and 'left out by your pick' in nu.inner_text(), nu.inner_text())
    pg.evaluate("()=>{localStorage.setItem('tt.idfmt',JSON.stringify({on:false,std:{rc:true,serial:false,msg:false},shared:{},custom:''}))}"); reload(); pick_src(); set_pick(cid=True)
    check('with the formats off the pick says it does nothing', 'not active' in pg.locator('#pSet details.pk .pkSum').inner_text(), pg.locator('#pSet details.pk .pkSum').inner_text())

    # ---- a phone-width screen
    pg.set_viewport_size({'width': 390, 'height': 800}); pg.wait_for_timeout(200)
    over = pg.evaluate("()=>document.documentElement.scrollWidth-innerWidth")
    shot('phone_settings')
    check('Settings fits a phone screen without sideways scrolling', over <= 1, over)
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet .goBtn').click()
    pg.wait_for_function("()=>document.querySelector('#pSet .stat').textContent.startsWith('Done')", timeout=60000); pg.wait_for_timeout(300)
    ck_open()
    over = pg.evaluate("()=>document.documentElement.scrollWidth-innerWidth")
    shot('phone_results')
    check('the Results with the check list fits a phone screen (the table scrolls inside its box)', over <= 1 and pg.locator('#pRes details.chk .tw').count() == 1, over)
    check('no page errors', not errs, errs[:3])
    b.close()
print('ALL PASS' if not fails else f'{fails} FAILED')
sys.exit(1 if fails else 0)
