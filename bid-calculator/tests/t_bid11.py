"""Job Bid Calculator 1.1: the friendly screens (start button, How to use this, plain words), saving and reopening a bid file, keeping or refreshing the saved rates,
the Excel and PDF bid sheet, the company settings file, "use only tests from this date" and the cables-to-check flag.
Run:  python3 bid-calculator/tests/t_bid11.py        (tests the newest Job_Bid_Calculator_v*.html; stops quietly when that is older than 1.1)
Everything here is made up: the memory files are built in this script from invented cables, and the file pickers are stood in for with the browser's private storage."""
import base64, glob, json, os, re, sys, tempfile
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
VERSION = os.environ.get('VERSION')
FILES = sorted(glob.glob(ROOT + '/Job_Bid_Calculator_v*.html'), key=vkey)
FILE = [f for f in FILES if VERSION and f.endswith('_v%s.html' % VERSION)][0] if VERSION else FILES[-1]
HTML = open(FILE, encoding='utf-8').read()
VER = re.search(r'_v([\d.]+)\.html$', FILE).group(1)
if vkey(FILE) < (1, 1):
    print('Job Bid Calculator %s has none of the 1.1 features: nothing to test here.' % VER); sys.exit(0)
fails = 0
def check(what, ok, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:900]), flush=True)
    if not ok: fails += 1
SHOTS = os.environ.get('SHOTS')
if SHOTS: os.makedirs(SHOTS, exist_ok=True)
TMP = tempfile.mkdtemp()

# ---- made-up memory files ----
def hhmm(m): return f'{m // 60:02d}:{m % 60:02d}:00'
class Mk:
    def __init__(self): self.recs, self.size, self.cid = [], 1000, 0
    def cable(self, f, dur, date, start, conns=None, unit='1111111', extra=()):
        """one cable: a first test at `start` minutes and a last test `dur` minutes later (all inside one day unless dur runs past midnight: then the last test is on the next date)"""
        self.cid += 1; c = '39261000%03d-R101-C%04d' % (self.cid, self.cid); self.size += 1
        def r(conn, d, m):
            self.size += 1
            return [f'{c}_{f}F_22M_connector{conn}_FB_MP_BE.pdf', 'a/', 'memSrc', self.size, 1765000000000 + self.size, c, f'connector{conn}', d, hhmm(m), unit]
        last = max(2, f // 2) if conns is None else conns
        self.recs.append(r(1, date, start))
        for (cn, dd, mm) in extra: self.recs.append(r(cn, dd, mm))
        end = start + dur
        if end >= 1440: self.recs.append(r(last, NEXT[date], end - 1440))
        else: self.recs.append(r(last, date, end))
        return c
    def mem(self, fixes=None, saved='2026-12-20T10:00:00.000Z'):
        return {'program': 'Test Times by Fiber Count', 'format': 1, 'saved': saved, 'pdfs': self.recs, 'fixes': fixes or {}}
NEXT = {'12/09/2026': '12/10/2026', '12/12/2026': '12/13/2026'}
def build(groups, fixed=False, saved='2026-12-20T10:00:00.000Z'):
    """groups: [(fiber count, (minutes per cable, ...), date)]: the cables of one date follow each other with a 5 minute gap, so no cable crosses midnight"""
    m = Mk(); t = {}; names = []
    for f, ds, date in groups:
        for d in ds:
            t.setdefault(date, 5); names.append((m.cable(f, d, date, t[date]), f)); t[date] += d + 5
            assert t[date] < 1400, 'invented data runs past midnight'
    return m.mem({c.lower(): f for c, f in names} if fixed else None, saved), m
G1 = [(12, (60, 66, 72, 78, 84, 90), '12/09/2026'), (24, (120, 130, 140), '12/09/2026'), (16, (90,) * 5, '12/09/2026')]
G2 = [(12, (80, 86, 92, 98, 104, 110), '12/09/2026'), (24, (150, 160, 170), '12/10/2026'), (16, (110,) * 5, '12/10/2026')]
MEM1, _ = build(G1)                                                  # 12F 75 min, 24F 130 min (thin), 16F 90 min
MEM2, _ = build(G2, saved='2026-12-21T10:00:00.000Z')                # slower
MEM1_FIXED, _ = build(G1, fixed=True)                                # every cable's fiber count fixed: nothing left to check
H1 = {12: 75 / 60, 24: 130 / 60, 16: 90 / 60}; H2 = {12: 95 / 60, 24: 160 / 60, 16: 110 / 60}
GAP = 5.0

# a memory file for "use only tests from this date": three cables on 12/09 and 12/12, and one that starts on 12/09 at 23:00 and ends on 12/10
mk = Mk()
for i, d in enumerate((60, 66, 72)): mk.cable(12, d, '12/09/2026', 5 + i * 100)          # before the date
mk.cable(12, 90, '12/09/2026', 23 * 60, extra=[(3, '12/10/2026', 10)])                  # starts 12/09 23:00, a test at 00:10, ends 12/10 00:30
for i, d in enumerate((100, 110, 120)): mk.cable(12, d, '12/12/2026', 5 + i * 150)        # after the date
MEM_FROM = mk.mem()

# ---- the same words in Python ----
def rj(x): return int(x + 0.5) if x >= 0 else -int(-x + 0.5)
def hm(h):
    tt = rj(abs(h) * 60); H, M = tt // 60, tt % 60; a = []
    if H: a.append('%d %s' % (H, 'hour' if H == 1 else 'hours'))
    if M or not H: a.append('%d %s' % (M, 'minute' if M == 1 else 'minutes'))
    return ('−' if h < 0 and tt else '') + ' '.join(a)
def fn(x): return '%g' % (rj(x * 100) / 100)
def both(h): return '%s (%s h)' % (hm(h), fn(h))
def dayhm(d, P):
    w = int(d + 1e-9); rem = max(0, (d - w) * P); a = ['%d %s' % (w, 'day' if w == 1 else 'days')]
    if rj(rem * 60) > 0: a.append(hm(rem))
    return ' '.join(a) + ' (%s %s)' % (fn(d), 'day' if d == 1 else 'days')
def need_for(H, lines, gap=GAP, day=10, brk=2, brkMin=15, lunch=60):
    nC = sum(n for f, n in lines); h = sum(H[f] * n for f, n in lines) + nC * gap / 60
    P = day - brk * brkMin / 60 - lunch / 60
    return h, h / P, P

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
    pg.on('requestfailed', lambda r: errs.append('FAILED REQUEST ' + r.url) if os.environ.get('DBG') else None)
    def raw(dir, name):
        d = pg.evaluate(READ, [dir, name]); return None if d is None else base64.b64decode(d)
    def put(name, obj, dir='memD'): pg.evaluate(PUT, [dir, name, obj if isinstance(obj, str) else json.dumps(obj)])
    def saved_json(name): return json.loads(raw('saveD', name).decode('utf-8'))
    def drop_saved(): pg.evaluate("async()=>{const r=await navigator.storage.getDirectory();try{await r.removeEntry('saveD',{recursive:true})}catch(e){}window.__saved=[]}")
    def fresh(seen=True, keep_ls=False):
        if not keep_ls: pg.evaluate("s=>{try{localStorage.clear();if(s)localStorage.setItem('bid.seenHow','true')}catch(e){}}", seen)
        pg.evaluate("()=>new Promise(r=>{const q=indexedDB.deleteDatabase('bid-handles');q.onsuccess=q.onerror=q.onblocked=()=>r()})")
        pg.reload(); pg.wait_for_timeout(500)
    pg.goto('http://localhost/bid.html'); pg.wait_for_timeout(500)
    put('mem1.json', MEM1); put('mem2.json', MEM2); put('mem_fixed.json', MEM1_FIXED); put('mem_from.json', MEM_FROM)
    def pickmem(name='mem1.json'):
        pg.evaluate("a=>window.__open.push(a)", ['memD', name]); pg.locator('#pRat .memPick').click(); pg.wait_for_timeout(700)
    def tab(x): pg.locator('#tab' + x).click(); pg.wait_for_timeout(100)
    def fill(sel, v): pg.locator('#pJob ' + sel).first.fill(str(v)); pg.wait_for_timeout(60)
    def line(i, f='', n='', o=''):
        while pg.locator('#pJob .lnList .ln').count() <= i: pg.locator('#pJob .addLn').click()
        r = pg.locator('#pJob .lnList .ln').nth(i)
        r.locator('.lnF').fill(str(f)); r.locator('.lnN').fill(str(n)); r.locator('.lnO').fill(str(o)); pg.wait_for_timeout(60)
    def b1(): return pg.locator('#pJob .bid .b1').inner_text()
    def b2(): return pg.locator('#pJob .bid .b2').inner_text()
    def go(): return pg.locator('.startGo').inner_text()
    def stat(): return pg.locator('.bidStat').inner_text()
    def bmsg(): return pg.locator('.bidMsg').inner_text()
    def rate_rows():
        return pg.evaluate("()=>[...document.querySelectorAll('#pRat table.rt tbody tr')].map(r=>[...r.cells].map(c=>c.textContent.replace(/\\s+/g,' ').trim()))")
    def vis(): return pg.evaluate("()=>document.body.innerText")
    def ask_ok(): pg.locator('.tt-ask .o').click(); pg.wait_for_timeout(300)
    def ask_cancel(): pg.locator('.tt-ask .c').click(); pg.wait_for_timeout(300)
    def openbid(name, dir='saveD'):
        pg.evaluate("a=>window.__open.push(a)", [dir, name]); pg.locator('.openBid').click(); pg.wait_for_timeout(800)

    # ---------- 1. the first visit: How to use this ----------
    fresh(seen=False)
    check('the first visit opens the How to use this screen with three steps and a picture on each', pg.locator('.howov').count() == 1 and pg.locator('.howov .steps li').count() == 3 and pg.locator('.howov .pic svg').count() == 3, pg.locator('.howov').count())
    t = pg.locator('.howov').inner_text()
    check('its three steps are pick the memory file, type the job, save the bid and make the sheet', 'Pick the memory file' in t and 'Type the job' in t and 'Save the bid and make the sheet' in t, t[:300])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    check('Escape closes it, and it does not open again on the next visit', pg.locator('.howov').count() == 0 and pg.evaluate("()=>localStorage.getItem('bid.seenHow')") == 'true')
    pg.reload(); pg.wait_for_timeout(400)
    check('after a reload the screen stays closed', pg.locator('.howov').count() == 0)
    pg.locator('.howBtn').click(); pg.wait_for_timeout(150)
    check('How to use this is always one tap away', pg.locator('.howov').count() == 1 and pg.locator('.howOk').inner_text() == 'Close')
    pg.locator('.howOk').click(); pg.wait_for_timeout(100)
    check('Close closes it', pg.locator('.howov').count() == 0)

    # ---------- 2. plain words: the word JSON is never shown ----------
    txt_rat = vis(); tab('job'); txt_job = vis()
    check('no screen shows the word JSON', not re.search(r'json', txt_rat + txt_job, re.I), re.findall(r'.{30}json.{30}', txt_rat + txt_job, re.I))
    check('the notes behind every i button never say JSON', not re.search(r'json', pg.evaluate("()=>JSON.stringify(Object.values(INFO))"), re.I))
    check('every i button has its explanation', pg.evaluate("()=>[...document.querySelectorAll('.ti')].every(b=>INFO[b.dataset.i])"))
    check('the memory file and the bid file each have a plain sentence beside them', 'holds the test times from past jobs' in txt_rat and 'keeps one bid' in txt_rat, txt_rat[:600])
    tab('rat')

    # ---------- 3. the big next-step button ----------
    check('with nothing loaded the button says Start here: pick your memory file', go() == 'Start here: pick your memory file', go())
    pg.evaluate("a=>window.__open.push(a)", ['memD', 'mem1.json']); pg.locator('.startGo').click(); pg.wait_for_timeout(900)
    check('pressing it opens the memory file and the Rates tab shows the table', 'memory file' in pg.locator('#pRat .memStat').inner_text().lower() and pg.locator('#pRat table.rt tbody tr').count() == 3 and pg.locator('#pRat').is_visible(), (pg.locator('#pRat .memStat').inner_text(), pg.locator('#pRat table.rt tbody tr').count(), pg.locator('#pRat').is_visible()))
    check('then it says Next: type the cables in your job', go() == 'Next: type the cables in your job', go())
    pg.locator('.startGo').click(); pg.wait_for_timeout(200)
    check('pressing it goes to the Job tab and puts the cursor in the first fiber box', pg.locator('#pJob').is_visible() and pg.evaluate("()=>document.activeElement.classList.contains('lnF')"))
    line(0, 12, 10); line(1, 20, 2, ''); fill('.pcR', 10); fill('.pcNR', 'new crew'); fill('.suJ', 1.5); fill('.suN', 'long walk'); fill('.jNights', 2); fill('.jMgr', 'Pat'); pg.wait_for_timeout(200)
    check('with cables typed it asks for a job name', go() == 'Next: type a name for this job', go())
    pg.locator('.startGo').click(); pg.wait_for_timeout(100)
    check('pressing it puts the cursor in the job name box', pg.evaluate("()=>document.activeElement.classList.contains('jName')"))
    fill('.jName', 'Hospital job'); pg.wait_for_timeout(150)
    check('then it says Next: save this bid', go() == 'Next: save this bid', go())
    check('before saving the page says the bid has not been saved', 'not been saved' in stat(), stat())

    # ---------- 4. save a bid file ----------
    mem_before = raw('memD', 'mem1.json')
    shown_b1, shown_b2 = b1(), b2(); rows_before = rate_rows()
    pg.locator('.startGo').click(); pg.wait_for_timeout(900)
    check('the big button saves it with a name that starts with words: Bid - Hospital job.json', pg.evaluate('window.__saved') == ['Bid - Hospital job.json'], pg.evaluate('window.__saved'))
    bid = saved_json('Bid - Hospital job.json')
    check('the bid file says what it is (a Job Bid Calculator bid, format 2 from version 1.4 on, 1 before, version ' + VER + ')', bid['program'] == 'Job Bid Calculator' and bid['kind'] == 'bid' and bid['format'] == (2 if tuple(int(x) for x in VER.split('.')) >= (1, 4) else 1) and bid['version'] == VER, {k: bid[k] for k in ('program', 'kind', 'format', 'version')})
    j = bid['job']
    check('it holds everything typed in: job, manager, lines, notes, setup, percent, nights', j['name'] == 'Hospital job' and j['mgr'] == 'Pat' and [(l['f'], l['n']) for l in j['lines']] == [('12', '10'), ('20', '2')] and j['pct']['r'] == '10' and j['pct']['nr'] == 'new crew' and j['su']['j'] == '1.5' and j['su']['note'] == 'long walk' and j['nights'] == '2' and j['day'] == '10' and j['lunch'] == '60', j)
    rr = bid['rates']
    check('it holds the rates used, with the numbers the table shows (12F 75 min, 16F 90 min, 24F 130 min)', [(r['f'], r['n']) for r in rr['rows']] == [(12, 6), (16, 5), (24, 3)] and all(abs(r['hpc'] - H1[r['f']]) < 1e-9 for r in rr['rows']) and abs(rr['between'] - GAP) < 1e-9, rr['rows'])
    check('it holds the memory file name and the date it was saved', rr['mem']['name'] == 'mem1.json' and rr['mem']['saved'] == '2026-12-20T10:00:00.000Z' and rr['mem']['pdfs'] == 28, rr['mem'])
    check('it holds the result that was on screen', bid['result']['text'] == shown_b1 and bid['result']['daysToBook'] >= 1, (bid['result'], shown_b1))
    check('the memory file was not changed by saving (same bytes)', raw('memD', 'mem1.json') == mem_before)
    check('after saving the status names the file and the button says to make the sheet', 'Bid - Hospital job.json' in stat() and 'saved' in stat() and go() == 'Next: make the bid sheet to print or send', (stat(), go()))
    check('the message after saving says how to open it later', 'Open a saved bid' in bmsg(), bmsg())
    pg.locator('#pJob .jMgr').fill('Pat Smith'); pg.wait_for_timeout(150)
    check('changing a box says the bid changed since it was saved, and the button asks to save again', 'changed since it was saved' in stat() and go() == 'Next: save this bid', (stat(), go()))
    check('the page would warn before the tab is closed with unsaved changes', pg.evaluate("()=>{const e=new Event('beforeunload',{cancelable:true});window.dispatchEvent(e);return e.defaultPrevented}"))
    pg.locator('.saveBid').click(); pg.wait_for_timeout(700)
    check('Save this bid writes into the same file (no second Save box) and the new manager is in it', pg.evaluate('window.__saved') == ['Bid - Hospital job.json'] and saved_json('Bid - Hospital job.json')['job']['mgr'] == 'Pat Smith', pg.evaluate('window.__saved'))
    check('and the status says saved again', 'changed since' not in stat() and 'saved' in stat())
    check('with nothing changed the page does not warn on close', not pg.evaluate("()=>{const e=new Event('beforeunload',{cancelable:true});window.dispatchEvent(e);return e.defaultPrevented}"))
    pg.evaluate("a=>window.__saveName.push(a)", 'Bid - Hospital job copy.json'); pg.locator('.saveAs').click(); pg.wait_for_timeout(700)
    check('Save as a new file asks where again and makes a second bid file', pg.evaluate('window.__saved') == ['Bid - Hospital job.json', 'Bid - Hospital job copy.json'] and raw('saveD', 'Bid - Hospital job copy.json') is not None)
    # ---------- 5. reopen the bid on a clean page: the form comes back exactly ----------
    state_before = pg.evaluate("()=>JSON.parse(localStorage.getItem('bid.job'))")
    fresh()
    check('a clean page has an empty job', pg.locator('#pJob .jName').input_value() == '' and go() == 'Start here: pick your memory file')
    openbid('Bid - Hospital job.json')
    state_after = pg.evaluate("()=>JSON.parse(localStorage.getItem('bid.job'))")
    check('opening the bid restores every box exactly', state_after == state_before, (state_before, state_after))
    check('and it goes to the Job tab and shows the same result without any memory file picked', pg.locator('#pJob').is_visible() and b1() == shown_b1 and b2() == shown_b2, (b1(), shown_b1))
    check('the Rates tab shows the saved table (same rows and numbers) with no memory file picked', rate_rows() == rows_before, (rate_rows(), rows_before))
    check('the Job tab says the rates are saved inside the bid, from the memory file and its date', 'saved inside this bid' in pg.locator('#pJob .rsrc').inner_text() and 'mem1.json' in pg.locator('#pJob .rsrc').inner_text(), pg.locator('#pJob .rsrc').inner_text())
    check('the status says the bid is saved, and the big button asks for the sheet', 'Bid - Hospital job.json' in stat() and 'changed since' not in stat() and go() == 'Next: make the bid sheet to print or send', (stat(), go()))
    check('the message after opening says what to do next', 'Save this bid' in bmsg(), bmsg())

    # ---------- 6. keep the old rates, or refresh them ----------
    tab('rat'); pickmem('mem2.json'); tab('job')
    check('picking a newer memory file does NOT change the opened bid (same result, same table)', b1() == shown_b1 and b2() == shown_b2, (b1(), shown_b1))
    src = pg.locator('#pJob .rsrc').inner_text()
    ln = [(12, 10), (20, 2)]
    h1, d1, P1 = need_for(H1, [(12, 10)]); h2, d2, P2 = need_for(H2, [(12, 10)])
    check('the Job tab offers Refresh the rates from the latest memory file', pg.locator('#pJob .refreshBtn').is_visible() and 'mem2.json' in src, src)
    check('it says the bid would go up and by how much (a worked example: 10 cables of 12F)', 'would go up by' in src, src)
    tab('rat')
    check('the Rates tab still shows the saved rates, with a note that the settings do not change the numbers', rate_rows() == rows_before and pg.locator('#pRat .cntNote').is_visible() and 'saved in it' in pg.locator('#pRat .cntNote').inner_text(), rate_rows())
    pg.locator('#pRat .cap').fill('240'); pg.wait_for_timeout(500); tab('job')
    check('changing How to count does not move a bid that keeps its saved rates', b1() == shown_b1)
    pg.locator('#pJob .refreshBtn').click(); pg.wait_for_timeout(250)
    check('Refresh first asks, and the question shows the old and the new hours', pg.locator('.tt-ask').count() == 1 and 'would go up by' in pg.locator('.tt-ask').inner_text() and '→' in pg.locator('.tt-ask').inner_text(), pg.locator('.tt-ask').inner_text() if pg.locator('.tt-ask').count() else '')
    ask_cancel()
    check('Cancel leaves the rates and the result as they were', b1() == shown_b1 and 'saved inside this bid' in pg.locator('#pJob .rsrc').inner_text())
    pg.locator('#pJob .refreshBtn').click(); pg.wait_for_timeout(250); ask_ok()
    # expected with the new rates and the typed lines: 12F x10 (95 min) + 20F x2 estimated from 24F (hours per fiber of 24F x 20)
    est = H2[16] / 16 * 20          # 20F has no history: the nearest fiber count is 16F (and 24F is as near, so the lower one wins)
    h_new = (H2[12] * 10 + est * 2) + 12 * GAP / 60
    ps = 0.10; work = h_new * (1 + ps); need = work + 1.5; P = 10 - 0.5 - 1.0; avg_need = h_new + 1.5
    check('Refresh uses the newer rates: the result matches the hand-worked number ' + dayhm(need / P, P), b1() == dayhm(need / P, P), (b1(), dayhm(need / P, P)))
    check('the status says changed since it was saved, and the bid shows live rates now', 'changed since' in stat() and 'saved inside this bid' not in pg.locator('#pJob .rsrc').inner_text())
    check('the message says to press Save this bid to keep them', 'Save this bid' in bmsg(), bmsg())
    pg.evaluate("a=>window.__saveName.push(a)", 'Bid - Hospital job new rates.json'); pg.locator('.saveAs').click(); pg.wait_for_timeout(700)
    nb = saved_json('Bid - Hospital job new rates.json')
    check('saving as a new file keeps the refreshed rates, with the later memory file date', abs(nb['rates']['rows'][0]['hpc'] - H2[12]) < 1e-9 and nb['rates']['mem']['saved'] == '2026-12-21T10:00:00.000Z' and nb['rates']['mem']['name'] == 'mem2.json' and nb['rates']['set']['cap'] == '240', nb['rates']['mem'])
    old = saved_json('Bid - Hospital job.json')
    check('the first bid file still holds the old rates (never overwritten by the refresh)', abs(old['rates']['rows'][0]['hpc'] - H1[12]) < 1e-9 and old['rates']['mem']['name'] == 'mem1.json')
    # opening the older file again gives the old numbers
    openbid('Bid - Hospital job.json')
    check('opening the older bid again gives the old rates and the old result, even with the newer memory file picked', b1() == shown_b1 and rate_rows() == rows_before, (b1(), shown_b1))
    check('the settings it was saved with are the old ones (no limit), not the 240 typed since', saved_json('Bid - Hospital job.json')['rates']['set']['cap'] == '')

    # ---------- 7. a saved bid survives a reload and the newer memory file ----------
    pg.reload(); pg.wait_for_timeout(600); tab('rat')
    if pg.locator('#pRat .lastBtn').is_visible(): pg.locator('#pRat .lastBtn').click(); pg.wait_for_timeout(700)
    check('the memory file is picked again (newer rates are available)', 'mem2.json' in pg.locator('#pRat .memStat').inner_text()); tab('job')
    check('after a reload the bid still uses its saved rates (not the memory file that is picked again)', b1() == shown_b1 and 'saved inside this bid' in pg.locator('#pJob .rsrc').inner_text(), (b1(), shown_b1))
    check('and it still knows which bid file it is', 'Bid - Hospital job.json' in stat(), stat())

    # ---------- 8. opening the wrong kind of file, and opening over unsaved changes ----------
    put('mem1.json', MEM1, 'saveD'); put('notbid.json', {'hello': 1}, 'saveD'); put('broken.json', '{{{', 'saveD')
    for nm, word in (('mem1.json', 'memory file'), ('notbid.json', 'not a bid file'), ('broken.json', 'cannot be read')):
        openbid(nm)
        check(f'{nm}: a clear message that says what to do next', word in bmsg() and ('Press' in bmsg() or 'Use' in bmsg() or 'choose' in bmsg().lower()), bmsg())
    check('a bid that failed to open does not change the one on screen', b1() == shown_b1)
    pg.locator('#pJob .jMgr').fill('Someone else'); pg.wait_for_timeout(100)
    openbid('Bid - Hospital job new rates.json')
    check('opening another bid over unsaved changes asks first', pg.locator('.tt-ask').count() == 1 and 'not saved' in pg.locator('.tt-ask').inner_text())
    ask_cancel()
    check('Cancel keeps the bid on screen with its change', pg.locator('#pJob .jMgr').input_value() == 'Someone else')
    openbid('Bid - Hospital job new rates.json'); ask_ok(); pg.wait_for_timeout(500)
    check('OK opens it: the manager box is back to what that file holds', pg.locator('#pJob .jMgr').input_value() == 'Pat Smith' and 'mem2.json' in pg.locator('#pJob .rsrc').inner_text())

    # ---------- 9. the bid sheets ----------
    drop_saved()
    tab('job'); sheet_b1 = b1(); wk = pg.evaluate("()=>[...document.querySelectorAll('#pJob ol.work li')].map(l=>l.textContent.replace(/\\s+/g,' ').trim())")
    pg.locator('#pJob .xlBtn').click(); pg.wait_for_timeout(1000)
    xn = 'Bid sheet - Hospital job (' + __import__('datetime').date.today().isoformat() + ').xlsx'
    check('the Excel sheet is saved with a name that starts with words and holds the job and the date', pg.evaluate('window.__saved') == [xn], pg.evaluate('window.__saved'))
    xp = os.path.join(TMP, 'sheet.xlsx'); open(xp, 'wb').write(raw('saveD', xn))
    import openpyxl
    wb = openpyxl.load_workbook(xp)
    check('the Excel file has the Bid, Job lines, The working, Minus and plus and Rates used sheets', wb.sheetnames == ['Bid', 'Job lines', 'The working', 'Minus and plus', 'Rates used'], wb.sheetnames)
    bd = {r[0]: r[1] for r in wb['Bid'].iter_rows(min_row=2, values_only=True) if r[0]}
    check('the Bid sheet has the job, the manager and the same result as the screen', bd['Job name'] == 'Hospital job' and bd['Manager'] == 'Pat Smith' and bd['Result'] == sheet_b1 and bd['Made by'] == 'Job Bid Calculator v' + VER, bd)
    check('it says which memory file the rates came from and when it was saved', 'mem2.json' in bd['Rates from'] and '2026' in bd['Rates from'], bd['Rates from'])
    check('it holds the setup note and the percent note', bd.get('Note: Retest allowance') == 'new crew' and bd.get('Note: Setup') == 'long walk', [k for k in bd if k.startswith('Note')])
    jl = list(wb['Job lines'].iter_rows(min_row=2, values_only=True))
    if os.environ.get('DBG'): print('JL', jl, '\nRATES', rate_rows(), '\nWORK', wk)
    check('the Job lines sheet holds each line with the hours as numbers and as words', jl[0][0] == 12 and jl[0][1] == 10 and abs(jl[0][2] - H2[12]) < 1e-3 and jl[0][3] == both(H2[12]) and jl[1][0] == 20 and 'estimated' in jl[1][6], jl)
    wsw = [r[1] for r in wb['The working'].iter_rows(min_row=2, values_only=True)]
    check('The working sheet has every step of the working shown on screen', len(wsw) == len(wk) and all(re.sub(r'\s+', ' ', a).replace('−', '−') == b for a, b in zip(wsw, wk)), (len(wsw), len(wk), wsw[:2], wk[:2]))
    mp = list(wb['Minus and plus'].iter_rows(min_row=2, values_only=True))
    check('the Minus and plus sheet has the three boxes and the combined row', len(mp) == 4 and mp[0][5] == both(avg_need) and mp[3][0].startswith('All three added together'), mp[0])
    rt = list(wb['Rates used'].iter_rows(min_row=2, values_only=True))
    check('the Rates used sheet has one row per fiber count with the saved numbers', [r[0] for r in rt] == [12, 16, 24] and abs(rt[0][2] - H2[12]) < 1e-3 and rt[2][9] == 'thin', rt)
    pg.locator('#pJob .pdfBtn').click(); pg.wait_for_timeout(1800)
    pn = 'Bid sheet - Hospital job (' + __import__('datetime').date.today().isoformat() + ').pdf'
    check('the PDF sheet is saved too', pn in pg.evaluate('window.__saved'), pg.evaluate('window.__saved'))
    pp = os.path.join(TMP, 'sheet.pdf'); open(pp, 'wb').write(raw('saveD', pn))
    from pypdf import PdfReader
    rd = PdfReader(pp); txt = '\n'.join(pg_.extract_text() for pg_ in rd.pages); flat = re.sub(r'\s+', ' ', txt)
    check('the PDF holds the job name, the manager, the result and the memory file', all(x in flat for x in ('Hospital job', 'Pat Smith', sheet_b1.replace('\n', ' '), 'mem2.json')), flat[:400])
    check('the PDF has the cables, the working, the plus and minus and the rates, on numbered pages', all(x in flat for x in ('The cables in the job', 'The working', 'How far each box can move it', 'Rates used', 'Page 1 of %d' % len(rd.pages))) and len(rd.pages) <= 3, (len(rd.pages), flat[-300:]))
    check('every line of the working is in the PDF', all(re.sub(r'\s+', ' ', w.replace('−', '-')).split(' (')[0][:40] in flat for w in wk), [w for w in wk if re.sub(r'\s+', ' ', w.replace('−', '-')).split(' (')[0][:40] not in flat][:2])
    check('no letter was lost to a question mark in the PDF', '?' not in flat, re.findall(r'.{20}\?.{20}', flat)[:3])
    check('the sheet message says it is saved and that nothing else was changed', 'Saved' in pg.locator('.sheetMsg').inner_text() and 'Nothing else was changed' in pg.locator('.sheetMsg').inner_text())
    if SHOTS: pg.screenshot(path=SHOTS + '/job11.png', full_page=True)
    # a job name with characters a file name cannot hold
    fill('.jName', 'Hospital/job: 2*'); drop_saved(); pg.locator('#pJob .pdfBtn').click(); pg.wait_for_timeout(1500)
    check('a job name with / : * is cleaned in the suggested file name', pg.evaluate('window.__saved')[0].startswith('Bid sheet - Hospital_job_ 2_ ('), pg.evaluate('window.__saved'))
    fill('.jName', 'Hospital job')
    pg.locator('#pJob .clrJob').click(); pg.wait_for_timeout(250)
    check('Clear the job asks first', pg.locator('.tt-ask').count() == 1); ask_ok()
    check('after Clear the job the sheet buttons are off, the bid is a new one and the live rates are used', pg.locator('#pJob .pdfBtn').is_disabled() and pg.locator('#pJob .xlBtn').is_disabled() and 'not been saved' in stat() and 'saved inside this bid' not in pg.locator('#pJob .rsrc').inner_text())

    # ---------- 10. the company settings file ----------
    fresh(); tab('rat'); pickmem('mem1.json')
    check('before any settings file the Rates tab says the built-in start values are used', 'built-in' in pg.locator('#pRat .cfgStat').inner_text() and pg.locator('#pRat .cfgAgain').is_hidden())
    tab('job'); fill('.jDay', 12); fill('.jBrk', 3); fill('.jLunch', 45); tab('rat'); pg.locator('#pRat .cap').fill('240'); pg.locator('#pRat .from').fill('2026-01-15'); pg.locator('#pRat .from').dispatch_event('change'); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const g=TTFMT.get();g.on=true;g.custom='MSG # to MSG #';}");
    drop_saved(); pg.locator('#pRat .cfgSave').click(); pg.wait_for_timeout(800)
    cn = 'Company settings - Job Bid Calculator.json'
    check('Save my settings as the company file writes a settings file', pg.evaluate('window.__saved') == [cn], pg.evaluate('window.__saved'))
    cf = saved_json(cn)
    check('it holds the working day, breaks, lunch, how to count and the date to start from', cf['kind'] == 'settings' and cf['program'] == 'Job Bid Calculator' and cf['start'] == {'day': '12', 'brk': '3', 'brkMin': '15', 'lunch': '45'} and cf['count']['cap'] == '240' and cf['count']['from'] == '2026-01-15', cf)
    check('the status names the file and the start values', cn in pg.locator('#pRat .cfgStat').inner_text() and 'working day 12 h' in pg.locator('#pRat .cfgStat').inner_text(), pg.locator('#pRat .cfgStat').inner_text())
    # a different manager: a clean page, one box typed by hand, then the company file is opened
    put('co_mem.json', MEM1, 'saveD'); put('Bid - x.json', {'program': 'Job Bid Calculator', 'kind': 'bid', 'format': 1, 'job': {}}, 'saveD'); put('broken.json', '{{{', 'saveD'); put('notbid.json', {'hello': 1}, 'saveD')
    fresh(); tab('job'); fill('.jDay', 9); fill('.jLunch', 50); tab('rat')
    pg.evaluate("a=>window.__open.push(a)", ['saveD', cn]); pg.locator('#pRat .cfgOpen').click(); pg.wait_for_timeout(900)
    check('opening the company file changes the Rates settings (limit 240, start date 2026-01-15)', pg.locator('#pRat .cap').input_value() == '240' and pg.locator('#pRat .from').input_value() == '2026-01-15')
    tab('job')
    vals = {k: pg.locator('#pJob ' + k).input_value() for k in ('.jDay', '.jBrk', '.jBrkMin', '.jLunch')}
    check('day and lunch typed by hand stay (9 and 50), the breaks (still at the old start value 2) become 3', vals == {'.jDay': '9', '.jBrk': '3', '.jBrkMin': '15', '.jLunch': '50'}, vals)
    check('the message says what happened to the job', 'were updated' in pg.locator('#pRat .cfgMsg').inner_text() and 'Opened ' + cn in pg.locator('#pRat .cfgMsg').inner_text(), pg.locator('#pRat .cfgMsg').inner_text())
    check('the Cable ID formats are switched on with the custom format from the file', 'formats: on' in pg.locator('#fFmt').inner_text() and pg.evaluate("()=>TTFMT.get().custom") == 'MSG # to MSG #' and pg.evaluate("()=>TTFMT.on()"), pg.locator('#fFmt').inner_text())
    pg.locator('#pJob .clrJob').click(); pg.wait_for_timeout(200); ask_ok()
    vals = {k: pg.locator('#pJob ' + k).input_value() for k in ('.jDay', '.jBrk', '.jBrkMin', '.jLunch')}
    check('a new job (after Clear) starts from the company values: day 12, 3 breaks, lunch 45', vals == {'.jDay': '12', '.jBrk': '3', '.jBrkMin': '15', '.jLunch': '45'}, vals)
    pg.reload(); pg.wait_for_timeout(500)
    vals = {k: pg.locator('#pJob ' + k).input_value() for k in ('.jDay', '.jLunch')}
    tab('rat')
    check('the company values are remembered after a reload, and the settings file name is shown', vals == {'.jDay': '12', '.jLunch': '45'} and cn in pg.locator('#pRat .cfgStat').inner_text(), (vals, pg.locator('#pRat .cfgStat').inner_text()))
    check('Read it again appears', pg.locator('#pRat .cfgAgain').is_visible())
    for nm, word in (('co_mem.json', 'memory file'), ('Bid - x.json', 'bid file'), ('broken.json', 'cannot be read'), ('notbid.json', 'not a company settings file')):
        pg.evaluate("a=>window.__open.push(a)", ['saveD', nm]); pg.locator('#pRat .cfgOpen').click(); pg.wait_for_timeout(500)
        check(f'the settings box refuses {nm} with a clear message', word in pg.locator('#pRat .cfgMsg').inner_text(), pg.locator('#pRat .cfgMsg').inner_text())
    # the other way round: a settings file offered to the bid box
    pg.evaluate("a=>window.__open.push(a)", ['saveD', cn]); pg.locator('.openBid').click(); pg.wait_for_timeout(500)
    check('the bid box refuses a settings file and says which button to use', 'settings file' in bmsg() and 'Open the company settings' in bmsg(), bmsg())
    pg.evaluate("()=>{const g=TTFMT.get();g.on=false;g.custom='';}")

    # ---------- 11. use only tests from this date ----------
    fresh(); pickmem('mem_from.json')
    rows = rate_rows(); allc = pg.locator('#pRat .sumline .big').inner_text()
    check('with no start date every cable counts (7 cables, all 12F)', '7 cables' in allc and rows[0][1] == '7', (allc, rows))
    pg.locator('#pRat .from').fill('2026-12-10'); pg.locator('#pRat .from').dispatch_event('change'); pg.wait_for_timeout(400)
    rows = rate_rows(); txtr = pg.locator('#pRat .rateOut').inner_text()
    avg_after = (100 + 110 + 120) / 3 / 60
    check('with 2026-12-10 only the three later cables count: 12F, 3 cables, ' + hm(avg_after), len(rows) == 1 and rows[0][1] == '3' and hm(avg_after) in rows[0][2], rows)
    check('the cable that started 12/09 at 23:00 (with tests on 12/10) is left out as a whole, not counted as a short cable of its 12/10 tests; the note says 4 cables started earlier', '4 cables that started earlier were left out' in txtr, txtr[-400:])
    check('a chip says which date the tests start from', 'Tests from 2026-12-10 on' in txtr)
    pg.reload(); pg.wait_for_timeout(400)
    if pg.locator('#pRat .lastBtn').is_visible(): pg.locator('#pRat .lastBtn').click(); pg.wait_for_timeout(700)
    check('the setting is remembered after a reload', pg.locator('#pRat .from').input_value() == '2026-12-10')
    pg.locator('#pRat .from').fill(''); pg.locator('#pRat .from').dispatch_event('change'); pg.wait_for_timeout(400)
    check('emptying the date counts every cable again', '7 cables' in pg.locator('#pRat .sumline .big').inner_text())

    # ---------- 12. the cables still to check ----------
    fresh(); pickmem('mem1.json'); tab('rat')
    tab('rat')
    check('the Rates tab says how many cables still have a flag in Test Times', pg.locator('#pRat .flagbox h3').inner_text().startswith('14 cables still need a fiber count or may have a wrong one'), pg.locator('#pRat .flagbox h3').inner_text() if pg.locator('#pRat .flagbox').count() else 'no box')
    ft = pg.locator('#pRat .flagbox').text_content()
    check('the list gives the cable and why (connectors missing between 1 and N)', 'missing between 1 and' in ft and '39261000001-R101-C0001' in ft, ft[:300])
    tab('job'); line(0, 12, 10); pg.wait_for_timeout(200)
    check('the Job result carries a red warning about the flags', '14 cables in the memory file still need a fiber count or may have a wrong one' in pg.locator('#pJob .jobRes .note.bad').first.inner_text(), pg.locator('#pJob .jobRes .note.bad').all_inner_texts())
    fresh(); pickmem('mem_fixed.json'); tab('rat')
    check('when every cable is fixed there is no flag box and no warning', pg.locator('#pRat .flagbox').count() == 0)
    tab('job'); line(0, 12, 10); pg.wait_for_timeout(200)
    hh, dd, PP = need_for(H1, [(12, 10)])
    check('and the Job result has no warning and the number is the hand-worked one (' + dayhm(dd, PP) + ')', pg.locator('#pJob .jobRes .note.bad').count() == 0 and b1() == dayhm(dd, PP), (b1(), dayhm(dd, PP)))

    # ---------- 13. phone width and the look ----------
    fresh(); pickmem('mem1.json'); tab('job'); line(0, 12, 10)
    pg.set_viewport_size({'width': 390, 'height': 800}); pg.wait_for_timeout(200)
    check('on a phone the Job tab (with the start bar) does not scroll sideways', pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth+1"), pg.evaluate("()=>[document.documentElement.scrollWidth,innerWidth]"))
    tab('rat'); check('on a phone the Rates tab does not scroll sideways', pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth+1"))
    pg.locator('.howBtn').click(); pg.wait_for_timeout(200)
    check('on a phone the How to use this screen fits the width', pg.evaluate("()=>{const r=document.querySelector('.how').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1}"))
    if SHOTS: pg.screenshot(path=SHOTS + '/how_phone.png')
    pg.locator('.howOk').click()
    if SHOTS: pg.screenshot(path=SHOTS + '/job_phone11.png', full_page=True)
    pg.set_viewport_size({'width': 1280, 'height': 1000})
    check('no memory file was ever written to: the files in the memory folder are unchanged', raw('memD', 'mem1.json') == mem_before)
    check('no errors in the page the whole time', not errs, errs)
    b.close()
print('ALL PASS' if not fails else '%d FAILED' % fails)
sys.exit(1 if fails else 0)
