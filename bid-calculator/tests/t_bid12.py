"""Job Bid Calculator 1.2: a memory file where most cables have no fiber count in their file names.
The Rates tab says plainly how many cables are in the rate table, the red box says what it means and offers (never forces) the connector setting with a preview, the Job result warns when the table
uses under half of the cables, and the bid sheet says how many cables the rates came from.
Run:  python3 bid-calculator/tests/t_bid12.py        (tests the newest Job_Bid_Calculator_v*.html; stops quietly when that is older than 1.2)
Everything is made up: the memory file is built here from invented cables, and the file pickers are stood in for with the browser's private storage."""
import base64, glob, json, os, re, sys, tempfile
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
FILES = sorted(glob.glob(ROOT + '/Job_Bid_Calculator_v*.html'), key=vkey)
FILE = FILES[-1]
HTML = open(FILE, encoding='utf-8').read()
VER = re.search(r'_v([\d.]+)\.html$', FILE).group(1)
if vkey(FILE) < (1, 2):
    print('Job Bid Calculator %s has none of the 1.2 features: nothing to test here.' % VER); sys.exit(0)
fails = 0
def check(what, ok, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:900]), flush=True)
    if not ok: fails += 1
SHOTS = os.environ.get('SHOTS')
if SHOTS: os.makedirs(SHOTS, exist_ok=True)
TMP = tempfile.mkdtemp()

# ---- a made-up memory file: 25 cables on one day, 5 minutes between them ----
def hhmm(m): return f'{m // 60:02d}:{m % 60:02d}:00'
D = '12/09/2026'
recs, state = [], dict(t=5, size=1000, n=0)
def cable(conns, dur, fiber_in_name=None, retest_only=False):
    """one cable with every connector 1..conns tested (a one-connector cable is tested twice), `dur` minutes from first to last test"""
    state['n'] += 1; c = '39261000%03d-R101-C%04d' % (state['n'], state['n']); start = state['t']
    tests = [(1, start)] + [(k, start + k - 1) for k in range(2, conns)] + [(max(conns, 1), start + dur)]
    if conns == 1: tests = [(1, start), (1, start + dur)]
    for k, (conn, m) in enumerate(tests):
        state['size'] += 1
        nm = ('%s_%dF_22M_connector%d_FB_MP_BE.pdf' % (c, fiber_in_name, conn)) if fiber_in_name else ('%s_22M_connector%d_FB_MP_BE.pdf' % (c, conn))
        recs.append([nm, 'a/', 'memSrc', state['size'], 1765000000000 + state['size'], c, 'connector%d' % conn, D, hhmm(m), '1111111'])
    state['t'] += dur + 5; assert state['t'] < 1400
for d in (30, 32, 34, 36, 38): cable(6, d, fiber_in_name=12)       # 5 cables with a fiber count in the name: 12F, 34 minutes
for _ in range(10): cable(6, 30)                                  # 10 cables with no fiber count, 6 connectors each: 12F by connectors, 30 minutes
for _ in range(6): cable(12, 40)                                  # 6 cables, 12 connectors: 24F by connectors, 40 minutes
for _ in range(4): cable(1, 20)                                   # 4 cables with one connector (tested twice): 2F by connectors, 20 minutes
MEM = {'program': 'Test Times by Fiber Count', 'format': 1, 'saved': '2026-12-20T10:00:00.000Z', 'pdfs': recs, 'fixes': {}}
# a second made-up file where every cable has a fiber count in the name: nothing to warn about
recs2, state2 = [], dict(t=5, size=5000, n=0)
recs_save, state_save = recs, state
recs, state = recs2, state2
for d in (30, 32, 34, 36, 38, 40): cable(6, d, fiber_in_name=12)
MEM_OK = {'program': 'Test Times by Fiber Count', 'format': 1, 'saved': '2026-12-20T10:00:00.000Z', 'pdfs': recs2, 'fixes': {}}
recs, state = recs_save, state_save

def rj(x): return int(x + 0.5) if x >= 0 else -int(-x + 0.5)
def hm(h):
    tt = rj(abs(h) * 60); H, M = tt // 60, tt % 60; a = []
    if H: a.append('%d %s' % (H, 'hour' if H == 1 else 'hours'))
    if M or not H: a.append('%d %s' % (M, 'minute' if M == 1 else 'minutes'))
    return ' '.join(a)
def fn(x): return '%g' % (rj(x * 100) / 100)
def both(h): return '%s (%s h)' % (hm(h), fn(h))
def dayhm(d, P):
    w = int(d + 1e-9); rem = max(0, (d - w) * P); a = ['%d %s' % (w, 'day' if w == 1 else 'days')]
    if rj(rem * 60) > 0: a.append(hm(rem))
    return ' '.join(a) + ' (%s %s)' % (fn(d), 'day' if d == 1 else 'days')

INIT = """window.__open=[];window.showOpenFilePicker=async()=>{const [dir,name]=window.__open.shift();const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});return [await d.getFileHandle(name)]};
window.__saved=[];window.__saveName=[];window.showSaveFilePicker=async(o)=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle('saveD',{create:true});const n=(window.__saveName&&window.__saveName.shift())||o.suggestedName;window.__saved.push(n);return await d.getFileHandle(n,{create:true})};"""
PUT = """async([dir,name,text])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const w=await(await d.getFileHandle(name,{create:true})).createWritable();await w.write(text);await w.close()}"""
READ = """async([dir,name])=>{try{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir);const f=await(await d.getFileHandle(name)).getFile();const u=new Uint8Array(await f.arrayBuffer());let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s)}catch(e){return null}}"""

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 1280, 'height': 1000}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.route('http://localhost/bid.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.route('http://localhost/favicon.ico', lambda r: r.fulfill(status=204, body=''))
    pg.route('http://localhost/formats/index.json', lambda r: r.fulfill(body='{"formats":[]}', content_type='application/json'))
    pg.add_init_script(INIT)
    def raw(dir, name):
        d = pg.evaluate(READ, [dir, name]); return None if d is None else base64.b64decode(d)
    def put(name, obj, dir='memD'): pg.evaluate(PUT, [dir, name, obj if isinstance(obj, str) else json.dumps(obj)])
    def fresh():
        pg.evaluate("()=>{try{localStorage.clear();localStorage.setItem('bid.seenHow','true')}catch(e){}}")
        pg.evaluate("()=>new Promise(r=>{const q=indexedDB.deleteDatabase('bid-handles');q.onsuccess=q.onerror=q.onblocked=()=>r()})")
        pg.reload(); pg.wait_for_timeout(500)
    pg.goto('http://localhost/bid.html'); pg.wait_for_timeout(500)
    put('nf.json', MEM); put('ok.json', MEM_OK)
    fresh()
    def pickmem(name):
        pg.evaluate("a=>window.__open.push(a)", ['memD', name]); pg.locator('#pRat .memPick').click(); pg.wait_for_timeout(800)
    def tab(x): pg.locator('#tab' + x).click(); pg.wait_for_timeout(100)
    def line(i, f='', n=''):
        while pg.locator('#pJob .lnList .ln').count() <= i: pg.locator('#pJob .addLn').click()
        r = pg.locator('#pJob .lnList .ln').nth(i); r.locator('.lnF').fill(str(f)); r.locator('.lnN').fill(str(n)); pg.wait_for_timeout(80)
    def tile(label): return pg.locator('#pRat .tile', has_text=label)
    def rows(): return pg.evaluate("()=>[...document.querySelectorAll('#pRat table.rt tbody tr')].map(r=>[r.cells[0].textContent.replace(/thin/,'').trim(),r.cells[1].textContent.trim()])")
    def warns(): return pg.locator('#pJob .jobRes .note.bad').all_inner_texts()
    def b1(): return pg.locator('#pJob .bid .b1').inner_text()
    def ask_ok(): pg.locator('.tt-ask .o').click(); pg.wait_for_timeout(500)
    def ask_cancel(): pg.locator('.tt-ask .c').click(); pg.wait_for_timeout(300)

    # ---------- 1. the Rates tab with the connector setting off ----------
    check('the page opens with no errors and says version ' + VER, not errs and pg.title() == 'Job Bid Calculator v' + VER and ('v' + VER) in pg.locator('header .ver').inner_text(), (errs, pg.title()))
    pickmem('nf.json'); tab('rat')
    check('25 cables are found', '25 cables' in pg.locator('#pRat .sumline .big').inner_text(), pg.locator('#pRat .sumline .big').inner_text())
    check('the rate table has only the 5 cables whose file names show 12F', rows() == [['12F', '5']], rows())
    t = tile('In the rate table')
    check('a tile says In the rate table: 5 of 25', t.count() == 1 and '5 of 25' in t.inner_text(), pg.locator('#pRat .tile').all_inner_texts())
    check('and says why 20 cables are left out', '20 cables left out' in t.inner_text() and '20 with no fiber count' in t.inner_text(), t.inner_text())
    check('the new tile has its own i button with an explanation', t.locator('.ti').count() == 1 and pg.evaluate("()=>!!INFO.t_table&&INFO.t_table.t==='In the rate table'"))
    check('the Cables timed tile still says what it said (25 found, 25 could be timed)', '25 cables found, 25 could be timed' in tile('Cables timed').inner_text(), tile('Cables timed').inner_text())
    fb = pg.locator('#pRat .flagbox')
    h3 = fb.locator('h3').inner_text()
    check('the red box does not say "checked": it says the 20 cables still need a fiber count', h3 == '20 cables still need a fiber count or may have a wrong one', h3)
    ft = fb.locator('> p').first.inner_text()
    check('it says in words that they are not in the rate table', '20 cables have no fiber count in the file names' in ft and 'not in the rate table' in ft, ft)
    check('it offers the connector setting with a button', fb.locator('.connBtn').count() == 1 and 'Work out the fiber count from the connectors' in fb.locator('.connBtn').inner_text())
    check('and says how many cables it would add and that nothing is switched on before OK', 'would add 20 cables' in fb.locator('.sugsub').inner_text() and 'say OK' in fb.locator('.sugsub').inner_text(), fb.locator('.sugsub').inner_text())
    check('the setting itself is still off', not pg.locator('#pRat .conn').is_checked())
    check('the list of cables is folded away and opens with Show the cables', pg.locator('#pRat .flaglist').count() == 1 and not pg.locator('#pRat .flaglist').evaluate('e=>e.open') and 'no fiber count in the file names' in pg.locator('#pRat .flaglist').text_content())
    check('the notes under the table still say 20 cables are not in the table, and point to the button', any('20 cables have no fiber count and are not in the table' in x and 'the button in the red box above' in x for x in pg.locator('#pRat .note').all_inner_texts()), pg.locator('#pRat .note').all_inner_texts())
    if SHOTS: pg.screenshot(path=SHOTS + '/rates12_before.png', full_page=True)

    # ---------- 2. the Job result warns ----------
    tab('job'); line(0, 12, 10)
    w = warns()
    check('the Job result warns that the rates come from only 5 of 25 cables', any(x.startswith('The rates come from only 5 cables out of the 25 cables in the memory file.') and '20 cables have no fiber count in the file names and are left out' in x and 'tick “Work out the fiber count from the connectors”' in x for x in w), w)
    check('and the flag warning uses the plain words, not "a flag"', any('20 cables in the memory file still need a fiber count or may have a wrong one' in x for x in w) and not any('a flag' in x for x in w), w)
    before = b1()
    h_before = 34 / 60                                           # 12F by name: (30+32+34+36+38)/5 = 34 minutes per cable
    P = 10 - 0.5 - 1.0
    need = 10 * h_before + 10 * 5 / 60
    check('the 12F rate is the 5 named cables (34 min): the result is the hand-worked ' + dayhm(need / P, P), before == dayhm(need / P, P), (before, dayhm(need / P, P)))

    # ---------- 3. the suggestion: cancel does nothing, OK turns the setting on ----------
    tab('rat'); pg.locator('#pRat .connBtn').click(); pg.wait_for_timeout(300)
    q = pg.locator('.tt-ask').inner_text() if pg.locator('.tt-ask').count() else ''
    check('the button asks first and shows what would change', pg.locator('.tt-ask').count() == 1 and '20 more cables in the rate table (5 now, 25 after)' in q and '2 new fiber counts' in q, q)
    check('the question says how many cables would land in a 2F row, that they are partly tested ones, and how to turn it off', '4 cables had only one connector tested' in q and 'land in a 2F row' in q and 'turn this off again' in q and 'times 2' in q, q)
    if SHOTS: pg.screenshot(path=SHOTS + '/ask12.png')
    ask_cancel()
    check('Cancel changes nothing: the setting is off and the table has 5 cables', not pg.locator('#pRat .conn').is_checked() and rows() == [['12F', '5']], rows())
    pg.locator('#pRat .connBtn').click(); pg.wait_for_timeout(300); ask_ok()
    check('OK turns the setting on', pg.locator('#pRat .conn').is_checked() and pg.evaluate("()=>JSON.parse(localStorage.getItem('bid.set')).conn===true"))
    check('the table now has 2F with 4 cables, 12F with 15 and 24F with 6', rows() == [['2F', '4'], ['12F', '15'], ['24F', '6']], rows())
    check('the tile says 25 of 25 and that every cable found is in the table', 'In the rate table' in pg.locator('#pRat .tile').nth(1).inner_text() and '25 of 25' in tile('In the rate table').inner_text() and 'Every cable found is in the table' in tile('In the rate table').inner_text(), tile('In the rate table').inner_text())
    check('the red box and its button are gone (no cable is flagged now)', pg.locator('#pRat .flagbox').count() == 0)
    hr = pg.evaluate("()=>[...document.querySelectorAll('#pRat table.rt tbody tr')].map(r=>r.cells[2].textContent.replace(/\\s+/g,' ').trim())")
    h12 = (5 * 34 + 10 * 30) / 15 / 60                                  # 12F row after: 5 named cables + 10 by connectors
    check('the 12F rate is now the 15 cables: ' + both(h12), both(h12).split(' (')[0] in hr[1], hr)
    tab('job')
    check('the Job warning about only 5 cables is gone', not any('The rates come from only' in x for x in warns()) and warns() == [], warns())
    need2 = 10 * h12 + 10 * 5 / 60
    check('and the result is the hand-worked ' + dayhm(need2 / P, P), b1() == dayhm(need2 / P, P), (b1(), dayhm(need2 / P, P)))
    # turning it off again under How to count puts the red box and the warning back
    tab('rat'); pg.locator('#pRat .conn').uncheck(); pg.wait_for_timeout(500)
    check('turning the setting off again puts the 5-cable table, the red box and the button back', rows() == [['12F', '5']] and pg.locator('#pRat .flagbox .connBtn').count() == 1)

    # ---------- 4. saved bid and the bid sheet ----------
    tab('job'); pg.locator('#pJob .jName').fill('Short of fibers'); pg.wait_for_timeout(100)
    pg.locator('.saveBid').click(); pg.wait_for_timeout(800)
    bid = json.loads(raw('saveD', 'Bid - Short of fibers.json').decode('utf-8'))
    check('the bid file keeps the table and the counts that make "5 of 25" (rows, cables, noFiber)', sum(r['n'] for r in bid['rates']['rows']) == 5 and bid['rates']['cables'] == 25 and bid['rates']['noFiber'] == 20 and bid['version'] == VER, (bid['rates']['cables'], bid['rates']['noFiber']))
    pg.locator('#pJob .xlBtn').click(); pg.wait_for_timeout(1200)
    import datetime, openpyxl
    xn = 'Bid sheet - Short of fibers (' + datetime.date.today().isoformat() + ').xlsx'
    check('the Excel sheet is saved', xn in pg.evaluate('window.__saved'), pg.evaluate('window.__saved'))
    xp = os.path.join(TMP, 's.xlsx'); open(xp, 'wb').write(raw('saveD', xn))
    wb = openpyxl.load_workbook(xp)
    bd = {r[0]: r[1] for r in wb['Bid'].iter_rows(min_row=2, values_only=True) if r[0]}
    check('the Excel Bid sheet says: Cables behind the rates 5 of 25 cables found, 20 left out, and why', bd.get('Cables behind the rates') == '5 of 25 cables found. 20 cables left out. Reasons: 20 with no fiber count.', bd.get('Cables behind the rates'))
    check('it carries the warning too', any(k == 'Warning' for k in [r[0] for r in wb['Bid'].iter_rows(min_row=2, values_only=True)]) and 'The rates come from only 5 cables out of the 25 cables' in ' '.join(str(r[1]) for r in wb['Bid'].iter_rows(min_row=2, values_only=True) if r[0] == 'Warning'))
    pg.locator('#pJob .pdfBtn').click(); pg.wait_for_timeout(1800)
    pn = 'Bid sheet - Short of fibers (' + datetime.date.today().isoformat() + ').pdf'
    pp = os.path.join(TMP, 's.pdf'); open(pp, 'wb').write(raw('saveD', pn))
    from pypdf import PdfReader
    flat = re.sub(r'\s+', ' ', '\n'.join(pg_.extract_text() for pg_ in PdfReader(pp).pages))
    check('the PDF says 5 of 25 cables found and has the warning', '5 of 25 cables found' in flat and 'The rates come from only 5 cables' in flat, flat[:300])
    # opening that bid again (rates kept inside it) still warns
    fresh()
    pg.evaluate("a=>window.__open.push(a)", ['saveD', 'Bid - Short of fibers.json']); pg.locator('.openBid').click(); pg.wait_for_timeout(900)
    check('a reopened bid (no memory file picked) shows the same warning and the same result', any('The rates come from only 5 cables' in x for x in warns()) and b1() == before, (warns(), b1(), before))
    tab('rat')
    check('and its Rates tab shows the 5-of-25 tile and the red box from the saved rates (no suggestion button, nothing live to change)', '5 of 25' in tile('In the rate table').inner_text() and pg.locator('#pRat .flagbox').count() == 1 and pg.locator('#pRat .connBtn').count() == 0, pg.locator('#pRat .flagbox').count())

    # ---------- 5. a memory file where every cable has a fiber count in its name ----------
    fresh(); pickmem('ok.json'); tab('rat')
    check('every cable in the table: 6 of 6, no red box, no suggestion', '6 of 6' in tile('In the rate table').inner_text() and 'Every cable found is in the table' in tile('In the rate table').inner_text() and pg.locator('#pRat .flagbox').count() == 0 and pg.locator('#pRat .connBtn').count() == 0, tile('In the rate table').inner_text())
    tab('job'); line(0, 12, 10)
    check('and no warning on the Job result', warns() == [], warns())

    # ---------- 6. phone width ----------
    fresh(); pickmem('nf.json'); tab('rat'); pg.set_viewport_size({'width': 390, 'height': 800}); pg.wait_for_timeout(200)
    check('on a phone the Rates tab with the red box does not scroll sideways', pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth+1"), pg.evaluate("()=>[document.documentElement.scrollWidth,innerWidth]"))
    check('and the suggestion button fits the width', pg.evaluate("()=>{const r=document.querySelector('.connBtn').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1}"))
    if SHOTS: pg.screenshot(path=SHOTS + '/rates12_phone.png', full_page=True)
    pg.set_viewport_size({'width': 1280, 'height': 1000})
    check('no errors in the page the whole time', not errs, errs)
    b.close()
print('ALL PASS' if not fails else '%d FAILED' % fails)
sys.exit(1 if fails else 0)
