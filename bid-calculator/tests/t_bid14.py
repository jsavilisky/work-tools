"""Job Bid Calculator 1.4: the time bar that stays on screen, each cable done by one tester, scoping time and who scopes, the older bids and the bid sheets.
Run:  python3 bid-calculator/tests/t_bid14.py        (tests the newest Job_Bid_Calculator_v*.html; stops quietly when that is older than 1.4)
Everything here is made up: hours per cable are typed, the one memory file is built in this script from invented cables, and the file pickers are stood in for with the browser's private storage."""
import base64, glob, json, os, re, sys, tempfile
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
VERSION = os.environ.get('VERSION')
FILES = sorted(glob.glob(ROOT + '/Job_Bid_Calculator_v*.html'), key=vkey)
FILE = [f for f in FILES if VERSION and f.endswith('_v%s.html' % VERSION)][0] if VERSION else FILES[-1]
HTML = open(FILE, encoding='utf-8').read()
VER = re.search(r'_v([\d.]+)\.html$', FILE).group(1)
if vkey(FILE) < (1, 4):
    print('Job Bid Calculator %s has none of the 1.4 features: nothing to test here.' % VER); sys.exit(0)
OLDF = glob.glob(ROOT + '/Job_Bid_Calculator_v1.3.html') + glob.glob(ROOT + '/../retired/bid-calculator/Job_Bid_Calculator_v1.3.html')
HTML13 = open(OLDF[0], encoding='utf-8').read() if OLDF else None
fails = 0
def check(what, ok, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:900]), flush=True)
    if not ok: fails += 1
SHOTS = os.environ.get('SHOTS')
if SHOTS: os.makedirs(SHOTS, exist_ok=True)
TMP = tempfile.mkdtemp()

# ---- a made-up memory file: 12F cables of 60 to 90 minutes (six) and 24F cables of 120 to 140 minutes (three) ----
def hhmm(m): return f'{m // 60:02d}:{m % 60:02d}:00'
recs, size, cid, t = [], 1000, 0, 5
for f, ds in ((12, (60, 66, 72, 78, 84, 90)), (24, (120, 130, 140))):
    for d in ds:
        cid += 1; c = '39261000%03d-R101-C%04d' % (cid, cid)
        for conn, m in ((1, t), (max(2, f // 2), t + d)):
            size += 1; recs.append([f'{c}_{f}F_22M_connector{conn}_FB_MP_BE.pdf', 'a/', 'memSrc', size, 1765000000000 + size, c, f'connector{conn}', '12/09/2026', hhmm(m), '1111111'])
        t += d + 5
MEM = {'program': 'Test Times by Fiber Count', 'format': 1, 'saved': '2026-12-20T10:00:00.000Z', 'pdfs': recs, 'fixes': {}}

# ---- the same words and the same arithmetic in Python ----
def rj(x): return int(x + 0.5) if x >= 0 else -int(-x + 0.5)
def hm(h):
    tt = rj(abs(h) * 60); H, M = tt // 60, tt % 60; a = []
    if H: a.append('%d %s' % (H, 'hour' if H == 1 else 'hours'))
    if M or not H: a.append('%d %s' % (M, 'minute' if M == 1 else 'minutes'))
    return ('\u2212' if h < 0 and tt else '') + ' '.join(a)
def fn(x): return '%g' % (rj(x * 100) / 100)
def both(h): return '%s (%s h)' % (hm(h), fn(h))
def dayhm(d, P):
    w = int(d + 1e-9); rem = max(0, (d - w) * P); a = ['%d %s' % (w, 'day' if w == 1 else 'days')]
    if rj(rem * 60) > 0: a.append(hm(rem))
    return ' '.join(a) + ' (%s %s)' % (fn(d), 'day' if d == 1 else 'days')
def deal(items, T):
    """whole cables dealt out, longest first, each to the tech with the least so far. items: [(hours of one cable, cables)]. Gives the loads, busiest first"""
    cnt = sum(n for _, n in items); used = max(1, min(max(1, T), cnt)); loads = [0.0] * used
    for t_, n in sorted(items, key=lambda x: -x[0]):
        for _ in range(n):
            j = min(range(used), key=lambda k: loads[k]); loads[j] += t_
    return sorted(loads, reverse=True)
def job(lines, testers=1, gap=0, pct=0, su=(0, 0), td=(0, 0), sc=(0, 0), who='same', scopers=1, fpc=2, day=10, brk=2, brkMin=15, lunch=60, perday=0):
    """lines: [(fiber count or None, cables, hours per cable)]. su/td: (hours per job, minutes per cable). sc: (minutes per connector, minutes per cable)"""
    per_set = (su[1] + td[1]) / 60
    sh = [((0 if f is None else -(-f // fpc)) * sc[0] + sc[1]) / 60 for f, n, h in lines]
    tt = [((h + gap / 60) * (1 + pct / 100) + per_set + (sh[i] if who == 'same' else 0), n) for i, (f, n, h) in enumerate(lines)]
    loads = deal(tt, testers)
    scope = deal([(sh[i], n) for i, (f, n, h) in enumerate(lines)], scopers)[0] if who == 'other' else 0
    need = max(loads[0], scope) + su[0] + td[0]
    P = day - brk * brkMin / 60 - lunch / 60 - perday
    return dict(need=need, P=P, days=need / P, crew=loads[0], scope=scope, loads=loads)

INIT = """window.__open=[];window.showOpenFilePicker=async()=>{const [dir,name]=window.__open.shift();const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});return [await d.getFileHandle(name)]};
window.__saved=[];window.__saveName=[];window.showSaveFilePicker=async(o)=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle('saveD',{create:true});const n=(window.__saveName&&window.__saveName.shift())||o.suggestedName;window.__saved.push(n);return await d.getFileHandle(n,{create:true})};"""
PUT = """async([dir,name,text])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const w=await(await d.getFileHandle(name,{create:true})).createWritable();await w.write(text);await w.close()}"""
READ = """async([dir,name])=>{try{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir);const f=await(await d.getFileHandle(name)).getFile();const u=new Uint8Array(await f.arrayBuffer());let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s)}catch(e){return null}}"""

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 1280, 'height': 700}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.route('http://localhost/bid.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.route('http://localhost/favicon.ico', lambda r: r.fulfill(status=204, body=''))
    pg.route('http://localhost/formats/index.json', lambda r: r.fulfill(body='{"formats":[]}', content_type='application/json'))
    pg.add_init_script(INIT)
    def raw(dir, name):
        d = pg.evaluate(READ, [dir, name]); return None if d is None else base64.b64decode(d)
    def put(name, obj, dir='memD'): pg.evaluate(PUT, [dir, name, obj if isinstance(obj, str) else json.dumps(obj)])
    def saved_json(name): return json.loads(raw('saveD', name).decode('utf-8'))
    def drop_saved(): pg.evaluate("async()=>{const r=await navigator.storage.getDirectory();try{await r.removeEntry('saveD',{recursive:true})}catch(e){}window.__saved=[]}")
    def fresh():
        pg.evaluate("()=>{try{localStorage.clear();localStorage.setItem('bid.seenHow','true')}catch(e){}}")
        pg.evaluate("()=>new Promise(r=>{const q=indexedDB.deleteDatabase('bid-handles');q.onsuccess=q.onerror=q.onblocked=()=>r()})")
        pg.reload(); pg.wait_for_timeout(500)
    pg.goto('http://localhost/bid.html'); pg.wait_for_timeout(500)
    put('mem.json', MEM)
    fresh()
    def tab(x): pg.locator('#tab' + x).click(); pg.wait_for_timeout(100)
    def fill(sel, v): pg.locator('#pJob ' + sel).first.fill(str(v)); pg.wait_for_timeout(60)
    def pick_opt(s, v): pg.locator('#pJob ' + s).first.select_option(v); pg.wait_for_timeout(100)
    def line(i, f='', n='', o=''):
        while pg.locator('#pJob .lnList .ln').count() <= i: pg.locator('#pJob .addLn').click()
        r = pg.locator('#pJob .lnList .ln').nth(i)
        r.locator('.lnF').fill(str(f)); r.locator('.lnN').fill(str(n)); r.locator('.lnO').fill(str(o)); pg.wait_for_timeout(60)
    def b1(): return pg.locator('#pJob .bid .b1').inner_text()
    def b2(): return pg.locator('#pJob .bid .b2').inner_text()
    def bar(): return re.sub(r'\s+', ' ', pg.locator('#pJob .jobSum').inner_text()).strip()
    def work(): return pg.evaluate("()=>[...document.querySelectorAll('#pJob ol.work li')].map(l=>l.textContent.replace(/\\s+/g,' ').trim())")
    def warns(): return pg.locator('#pJob .jobRes .note.bad').all_inner_texts()
    def reset_job():
        pg.evaluate("()=>{try{localStorage.removeItem('bid.job');localStorage.removeItem('bid.old')}catch(e){}}"); pg.reload(); pg.wait_for_timeout(400)
        if pg.locator('#pRat .lastBtn').is_visible(): pg.locator('#pRat .lastBtn').click(); pg.wait_for_timeout(500)
        tab('job')
        if pg.locator('#pJob .btOn').is_checked(): pg.locator('#pJob .btOn').uncheck()
        pg.wait_for_timeout(80)
    def open_bid(name, dir='saveD'):
        pg.evaluate("a=>window.__open.push(a)", [dir, name]); pg.locator('.openBid').click(); pg.wait_for_timeout(500)
        if pg.locator('.tt-ask').count() and pg.locator('.tt-ask').is_visible(): pg.locator('.tt-ask .o').click()
        pg.wait_for_timeout(700)
    def pickmem(name='mem.json'):
        tab('rat')
        pg.evaluate("a=>window.__open.push(a)", ['memD', name]); pg.locator('#pRat .memPick').click(); pg.wait_for_timeout(700)
    def shows(e, what):
        d = dayhm(e['days'], e['P'])
        check(what, b1() == d and both(e['need']) in b2() and d in bar() and both(e['need']) in bar(), (b1(), b2(), bar(), d, both(e['need'])))

    # ---------- 1. the page ----------
    check('the page opens with no errors and says version ' + VER, not errs and pg.title() == 'Job Bid Calculator v' + VER and ('v' + VER) in pg.locator('header .ver').inner_text(), (errs, pg.title()))

    # ---------- 2. the time bar stays on screen ----------
    reset_job()
    check('with nothing typed the bar says where the time will show', 'shows here' in bar() and pg.locator('#pJob .jobSum').is_visible(), bar())
    line(0, '', 1, 2.083333)
    check('2 hours 5 minutes reads like your example: 0 days 2 hours 5 minutes (0.25 days)', bar().startswith('0 days 2 hours 5 minutes (0.25 days)'), bar())
    check('the bar also says the working time', '2 hours 5 minutes (2.08 h) of working time' in bar(), bar())
    line(0, '', 5, 3); fill('.jTest', 2)
    fill('.suJ', 1); fill('.tdJ', 1); fill('.suD', 0.25); fill('.suC', 3); fill('.tdC', 2); fill('.pcNR', 'a note'); fill('.scK', 1); fill('.scN', 'a note')
    pg.wait_for_timeout(200)
    h = pg.evaluate("()=>document.documentElement.scrollHeight")
    check('the Job tab is longer than the screen (so scrolling is really tested)', h > 1500, h)
    before = bar()
    pg.evaluate("()=>window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(250)
    r = pg.evaluate("()=>{const e=document.querySelector('#pJob .jobSum').getBoundingClientRect();return {top:e.top,h:e.height,w:e.width,vw:innerWidth}}")
    check('scrolled to the very bottom, the bar is still at the top of the screen', abs(r['top']) < 2 and 20 < r['h'] < 90, r)
    pg.evaluate("()=>{const e=document.querySelector('#pJob .pcR');e.value='30';e.dispatchEvent(new Event('input',{bubbles:true}));window.scrollTo(0,document.documentElement.scrollHeight)}"); pg.wait_for_timeout(300)
    e = job([(None, 5, 3)], testers=2, pct=30, su=(1, 3), td=(1, 2), sc=(1, 0), who='same', perday=0.25)
    check('changing a box far down the page changes the bar at once, with no scrolling back', bar() != before and dayhm(e['days'], e['P']) in bar(), (bar(), dayhm(e['days'], e['P'])))
    r2 = pg.evaluate("()=>document.querySelector('#pJob .jobSum').getBoundingClientRect().top")
    check('and the bar is still at the top', abs(r2) < 2, r2)
    if SHOTS: pg.screenshot(path=SHOTS + '/bar_desktop.png')
    pg.evaluate("()=>window.scrollTo(0,0)"); tab('rat')
    check('on the Rates tab the bar is not shown', not pg.locator('#pJob .jobSum').is_visible())
    tab('job')
    pg.set_viewport_size({'width': 390, 'height': 760}); pg.wait_for_timeout(250)
    pg.evaluate("()=>window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(250)
    r = pg.evaluate("()=>{const e=document.querySelector('#pJob .jobSum');const b=e.getBoundingClientRect();return {top:b.top,h:b.height,over:e.scrollWidth>e.clientWidth+1,page:document.documentElement.scrollWidth>innerWidth+1}}")
    check('on a phone the bar is at the top, small (under 120 px), not cut off, and the page is not wider than the screen', abs(r['top']) < 2 and r['h'] < 120 and not r['over'] and not r['page'], r)
    if SHOTS: pg.screenshot(path=SHOTS + '/bar_phone.png')
    pg.set_viewport_size({'width': 1280, 'height': 700}); pg.wait_for_timeout(200)

    # ---------- 3. each cable is done by one tester ----------
    for what, kw, lines, expect in (
        ('1 cable of 3 hours with 4 testers: only 1 tester works on it, so 3 hours (not 0.75)', dict(testers=4), [(None, 1, 3)], 3),
        ('5 cables of 3 hours with 4 testers: one tester has 2 cables, so 6 hours (not 3.75)', dict(testers=4), [(None, 5, 3)], 6),
        ('10 cables of 3 hours with 4 testers: the busiest tester has 3 cables, so 9 hours', dict(testers=4), [(None, 10, 3)], 9),
        ('3 cables of 3 hours with 8 testers: 3 hours', dict(testers=8), [(None, 3, 3)], 3),
        ('10 cables of 3 hours with 2 testers: 5 each, 15 hours (an even split gives the same)', dict(testers=2), [(None, 10, 3)], 15),
        ('1 tester, 10 cables of 3 hours: 30 hours, as before', dict(testers=1), [(None, 10, 3)], 30)):
        reset_job()
        for i, (f, n, hh) in enumerate(lines): line(i, '' if f is None else f, n, hh)
        fill('.jTest', kw['testers']); e = job(lines, **kw)
        check(what + ' (hand-worked)', abs(e['need'] - expect) < 1e-9, e)
        shows(e, what + ': the result and the bar')
    reset_job(); line(0, '', 1, 3); fill('.jTest', 4); wk = work()
    check('1 cable, 4 testers: the working says only 1 of the 4 testers has a cable, who does what, and the busiest sets the time', any('Only 1 of the 4 testers has a cable to do' in x for x in wk) and any(x.startswith('Tester 1:') and '3 hours (3 h)' in x for x in wk) and any('The busiest tester sets the time' in x for x in wk) and any('never split' in x for x in wk), wk)
    check('and the result says 4 testers (1 used)', '4 testers (1 used)' in b2(), b2())
    reset_job(); line(0, '', 5, 3); fill('.jTest', 4); wk = work()
    check('5 cables, 4 testers: Tester 1 has 2 cables, Tester 4 has 1, no "only" line', any(x.startswith('Tester 1:') and '6 hours (6 h)' in x for x in wk) and any(x.startswith('Tester 4:') and '3 hours (3 h)' in x for x in wk) and not any('Only' in x for x in wk) and '4 testers' in b2() and 'used' not in b2(), wk)
    reset_job(); line(0, '', 10, 3); fill('.jTest', 1)
    check('one tester: no line about testers in the working', not any('testers at once' in x or x.startswith('Tester 1') for x in work()), work())
    # a big cable and four small ones with 2 testers: 8 + 0 and 3 x 4 = 12 ... dealt longest first: Tester 1 gets 8, Tester 2 gets 3, 3, 3 (9), then the last 3 goes to Tester 2 (12)? no, to the one with less: 9 < 8 is false, so 8 + 3 = 11
    reset_job(); line(0, 24, 1, 8); line(1, 12, 4, 3); fill('.jTest', 2); lines = [(24, 1, 8), (12, 4, 3)]; e = job(lines, testers=2)
    check('a big cable (8 h) and four small ones (3 h) with 2 testers: 11 hours, not the even split of 10 (hand-worked: 8 + 3 and 3 + 3 + 3)', abs(e['need'] - 11) < 1e-9 and e['loads'] == [11, 9], e)
    shows(e, 'the page shows the same 11 hours')
    wk = work(); check('the working lists each tester with the cables they do', any(x.startswith('Tester 1:') and '11 hours (11 h)' in x for x in wk) and any(x.startswith('Tester 2:') and '9 hours (9 h)' in x for x in wk), wk)
    # the percents, the move to the next cable, setup and tear down
    reset_job(); line(0, '', 5, 3); fill('.jTest', 4); pg.locator('#pJob .btOn').check(); fill('.btM', 6); fill('.pcR', 10); fill('.suJ', 1); fill('.tdJ', 0.5); fill('.suC', 6); fill('.tdC', 0)
    lines = [(None, 5, 3)]; e = job(lines, testers=4, gap=6, pct=10, su=(1, 6), td=(0.5, 0))
    shows(e, 'with the move between cables (6 min), plus 10 percent, setup per cable (6 min), setup per job (1 h) and tear down (0.5 h): the page agrees with the hand-worked sum (' + both(e['need']) + ')')
    rng = pg.evaluate("()=>[...document.querySelectorAll('#pJob table.rng tbody tr')].map(r=>[...r.cells].map(c=>c.textContent.replace(/\\s+/g,' ').trim()))")
    e0 = job(lines, testers=4, gap=6, pct=0, su=(1, 6), td=(0.5, 0))
    check('the minus and plus table shares the cables the same way: its average column (boxes at 0) is ' + both(e0['need']), bool(rng) and all(r[2].startswith(hm(e0['need'])) and fn(e0['need']) + ' h' in r[2] for r in rng), rng)

    # ---------- 4. scoping ----------
    reset_job()
    card = pg.locator('#pJob .card', has=pg.locator('h3', has_text='Scoping'))
    check('there is a Scoping card with minutes per connector, minutes per cable, who scopes and a note', card.count() == 1 and card.locator('.scK').count() == 1 and card.locator('.scC').count() == 1 and card.locator('.scWho').count() == 1 and card.locator('.scN').count() == 1)
    check('it starts empty, with the testing tech scoping, and no number of scoping techs shown', card.locator('.scK').input_value() == '' and card.locator('.scC').input_value() == '' and card.locator('.scWho').input_value() == 'same' and not card.locator('.scNum').is_visible())
    pick_opt('.scWho', 'other')
    check('choosing another tech shows the number of scoping techs, starting at 1', card.locator('.scNum').is_visible() and card.locator('.scNum').input_value() == '1', card.locator('.scNum').input_value())
    pick_opt('.scWho', 'same'); check('and choosing the testing tech hides it again', not card.locator('.scNum').is_visible())
    check('every scoping setting has an i button', card.locator('.ti').count() >= 3, card.locator('.ti').count())
    card.locator('.ti').first.click(); pg.wait_for_timeout(250)
    t_ = pg.locator('#tt-pop').inner_text()
    check('the first i explains scoping and the fibers per connector', 'coping' in t_ and 'per connector' in t_.lower() and 'fibers per connector' in t_.lower(), t_[:300])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)

    # the testing tech also scopes: 24F, 10 cables of 3 hours, 12 connectors at 2 minutes and 5 minutes a cable = 29 minutes a cable
    reset_job(); line(0, 24, 10, 3); fill('.scK', 2); fill('.scC', 5)
    lines = [(24, 10, 3)]; e = job(lines, sc=(2, 5)); wk = work()
    check('the tester also scopes: 10 cables of 3 hours and 29 minutes of scoping each (hand-worked 34.83 h)', abs(e['need'] - (30 + 10 * 29 / 60)) < 1e-9, e)
    shows(e, 'the page shows 34 hours 50 minutes')
    check('the working shows the connectors (24 ÷ 2 = 12 connectors × 2 min + 5 min per cable)', any('24 ÷ 2 = 12 connectors × 2 min + 5 min per cable' in x and '29 minutes' in x for x in wk), wk)
    check('and says the tech testing the cables also scopes', any('also scopes' in x for x in wk), wk)
    fill('.jTest', 2); e = job(lines, testers=2, sc=(2, 5)); shows(e, 'with 2 testers the scoping is dealt out with the cables (5 cables each, 17 hours 25 minutes)')
    # another tech scopes
    reset_job(); line(0, 24, 10, 3); fill('.scK', 2); fill('.scC', 5); pick_opt('.scWho', 'other')
    e = job(lines, sc=(2, 5), who='other'); wk = work()
    check('another tech scopes: the tester takes 30 hours and the scoping tech 4 hours 50 minutes at the same time, so 30 hours', abs(e['need'] - 30) < 1e-9 and abs(e['scope'] - 10 * 29 / 60) < 1e-9, e)
    shows(e, 'the page shows 30 hours')
    check('the working says another tech scopes and that the job takes the longer of the two', any('Another tech scopes' in x for x in wk) and any('longer of the two' in x for x in wk), wk)
    fill('.scK', 20); e = job(lines, sc=(20, 5), who='other')
    check('when scoping is the slow part (245 minutes a cable) the job takes as long as the scoping: 40 hours 50 minutes', abs(e['need'] - 10 * 245 / 60) < 1e-9, e)
    shows(e, 'the page shows it')
    fill('.scNum', 2); e = job(lines, sc=(20, 5), who='other', scopers=2)
    check('two scoping techs share the cables whole (5 each, 20 hours 25 minutes), so the tester (30 hours) sets the time again', abs(e['need'] - 30) < 1e-9 and abs(e['scope'] - 5 * 245 / 60) < 1e-9, e)
    shows(e, 'the page shows 30 hours'); wk = work()
    check('the working lists the two scoping techs', any(x.startswith('Scoping tech 1') for x in wk) and any(x.startswith('Scoping tech 2') for x in wk), wk)
    fill('.pcR', 50); e = job(lines, sc=(20, 5), who='other', scopers=2, pct=50)
    check('the 50% retest box makes the tester 45 hours and leaves the scoping alone', abs(e['crew'] - 45) < 1e-9 and abs(e['need'] - 45) < 1e-9, e)
    shows(e, 'the page shows 45 hours')
    fill('.pcR', 0); fill('.suJ', 2); e = job(lines, sc=(20, 5), who='other', scopers=2, su=(2, 0)); shows(e, 'setup for the job (2 hours) is added after the longer of the two')
    # a line with typed hours and no fiber count: minutes per connector cannot be used
    reset_job(); line(0, '', 3, 2); fill('.scK', 2); fill('.scC', 5); e = job([(None, 3, 2)], sc=(2, 5))
    shows(e, 'a typed line with no fiber count uses the minutes per cable only (5 minutes a cable)')
    check('and says so in a red warning', any('fiber count' in x and 'connector' in x for x in warns()), warns())
    # no scoping typed: nothing about scoping in the working
    reset_job(); line(0, 24, 10, 3); check('no scoping typed: no scoping lines in the working and no warning', not any('coping' in x for x in work()) and not warns(), (work(), warns()))
    # the fibers per connector setting on the Rates tab is the one used
    reset_job(); pickmem(); tab('rat'); pg.locator('#pRat .fpc').fill('4'); pg.wait_for_timeout(400); tab('job')
    line(0, 24, 10, 3); fill('.scK', 2); fill('.scC', 0); wk = work()
    check('with 4 fibers per connector on the Rates tab, 24F is 6 connectors', any('24 ÷ 4 = 6 connectors × 2 min' in x for x in wk), wk)
    # a line taken from the rate table is shared the same way: 24F is 130 minutes in the memory file
    reset_job(); pickmem(); tab('job'); line(0, 24, 3, ''); fill('.jTest', 2)
    check('a line from the rate table (24F, 130 minutes, 3 cables, 2 testers) is dealt out whole: 2 cables on one tester = 4 hours 20 minutes', '4 hours 20 minutes' in b1() or '4 hours 20 minutes' in b2(), (b1(), b2()))

    # ---------- 5. the bid file, the old bids and the bid sheets ----------
    reset_job(); line(0, 24, 10, 3); line(1, 12, 4, 2); fill('.jName', 'Scope job'); fill('.jMgr', 'Pat Smith'); fill('.jTest', 3); fill('.scK', 2); fill('.scC', 5); pick_opt('.scWho', 'other'); fill('.scNum', 2); fill('.scN', 'two scopers')
    lines = [(24, 10, 3), (12, 4, 2)]; e = job(lines, testers=3, sc=(2, 5), who='other', scopers=2); shows(e, 'a two-kind job with 3 testers and 2 scoping techs')
    drop_saved(); pg.locator('.saveBid').click(); pg.wait_for_timeout(900)
    bid = saved_json('Bid - Scope job.json')
    check('the bid file is format 2 and holds the scoping boxes, who scopes and how many', bid['format'] == 2 and bid['version'] == VER and bid['job']['sc'] == {'k': '2', 'c': '5', 'who': 'other', 'n': '2', 'note': 'two scopers'}, (bid['format'], bid['job'].get('sc')))
    check('and the result (the time it was saved with)', abs(bid['result']['workingHours'] - e['need']) < 1e-6, bid.get('result'))
    reset_job(); check('after clearing the boxes the scoping is gone', pg.locator('#pJob .scK').input_value() == '' and pg.locator('#pJob .scWho').input_value() == 'same')
    open_bid('Bid - Scope job.json')
    if False: print('MSG', pg.locator('.bidMsg').inner_text(), '| tab visible', pg.locator('#pJob').is_visible(), pg.locator('#pJob .scK').input_value())
    check('opening it brings the scoping back: 2 minutes, 5 minutes, another tech, 2 techs, the note', pg.locator('#pJob .scK').input_value() == '2' and pg.locator('#pJob .scC').input_value() == '5' and pg.locator('#pJob .scWho').input_value() == 'other' and pg.locator('#pJob .scNum').input_value() == '2' and pg.locator('#pJob .scN').input_value() == 'two scopers' and pg.locator('#pJob .scNum').is_visible(), pg.locator('#pJob .scWho').input_value())
    shows(e, 'and it shows the same time again'); check('a bid saved by 1.4 does not show the older-bid note', pg.locator('#pJob .jobRes .note', has_text='Older bid').count() == 0)
    # the older program (1.3) refuses a format 2 bid instead of giving a wrong time
    if HTML13:
        q = ctx.new_page(); q.add_init_script(INIT)
        q.route('http://localhost/bid13.html', lambda r: r.fulfill(body=HTML13, content_type='text/html')); q.route('http://localhost/favicon.ico', lambda r: r.fulfill(status=204, body=''))
        q.route('http://localhost/formats/index.json', lambda r: r.fulfill(body='{"formats":[]}', content_type='application/json'))
        q.goto('http://localhost/bid13.html'); q.wait_for_timeout(500); q.evaluate("()=>{try{localStorage.setItem('bid.seenHow','true')}catch(e){}}"); q.reload(); q.wait_for_timeout(500)
        q.evaluate("a=>window.__open.push(a)", ['saveD', 'Bid - Scope job.json']); q.locator('.openBid').click(); q.wait_for_timeout(900)
        check('Job Bid Calculator 1.3 will not open a 1.4 bid: it says it was saved by a newer version', 'newer version' in q.locator('.bidMsg').inner_text(), q.locator('.bidMsg').inner_text())
        q.close()
    else:
        print('SKIP Job Bid Calculator 1.3 is not in the folder: the "newer version" check is skipped')
    # a bid saved by 1.3: 4 testers, 1 cable of 3 hours, saved as 45 minutes (the even split)
    oldbid = {'program': 'Job Bid Calculator', 'kind': 'bid', 'format': 1, 'version': '1.3', 'saved': '2026-12-22T10:00:00.000Z',
              'job': {'name': 'Old job', 'mgr': '', 'lines': [{'f': '', 'n': '1', 'o': '3'}], 'testers': '4', 'day': '10', 'brk': '2', 'brkMin': '15', 'lunch': '60', 'nights': '', 'btOn': False, 'bt': ''},
              'result': {'workingHours': 0.75, 'days': 0.088, 'daysToBook': 1, 'workHoursInOneDay': 8.5, 'percentSum': 0, 'text': '0 days 45 minutes (0.09 days)'}}
    put('Bid - old.json', oldbid, 'saveD')
    open_bid('Bid - old.json')
    eo = job([(None, 1, 3)], testers=4); shows(eo, 'an older bid with 4 testers and 1 cable now says 3 hours, the new way')
    nt = pg.locator('#pJob .jobRes .note', has_text='Older bid').all_inner_texts()
    check('and a note says what it said when it was saved (0 days 45 minutes (0.09 days)) and what it says now', len(nt) == 1 and '0 days 45 minutes (0.09 days)' in nt[0] and dayhm(eo['days'], eo['P']) in nt[0], nt)
    check('the older file has no scoping, so none is filled in', pg.locator('#pJob .scK').input_value() == '' and pg.locator('#pJob .scWho').input_value() == 'same')
    pg.reload(); pg.wait_for_timeout(600); tab('job')
    check('the note stays after a refresh of the page', pg.locator('#pJob .jobRes .note', has_text='Older bid').count() == 1)
    pg.locator('.saveBid').click(); pg.wait_for_timeout(900)   # saves into the same file it was opened from
    check('saving the bid again takes the note away', pg.locator('#pJob .jobRes .note', has_text='Older bid').count() == 0, pg.locator('.bidMsg').inner_text())
    check('and the same file is now format 2 with the scoping boxes in it', saved_json('Bid - old.json')['format'] == 2 and 'sc' in saved_json('Bid - old.json')['job'] and saved_json('Bid - old.json')['version'] == VER)
    oldbid['job']['testers'] = '1'; oldbid['result']['workingHours'] = 3.0; put('Bid - old1.json', oldbid, 'saveD')
    open_bid('Bid - old1.json')
    check('an older bid with 1 tester says the same time as before and gets no note', pg.locator('#pJob .jobRes .note', has_text='Older bid').count() == 0 and both(3.0) in b2(), b2())
    put('Bid - future.json', dict(oldbid, format=3), 'saveD')
    open_bid('Bid - future.json')
    check('a bid with a format number from the future is refused with a plain message', 'newer version' in pg.locator('.bidMsg').inner_text(), pg.locator('.bidMsg').inner_text())

    # the bid sheets
    reset_job(); line(0, 24, 10, 3); line(1, 12, 4, 2); fill('.jName', 'Scope job'); fill('.jTest', 3); fill('.scK', 2); fill('.scC', 5); pick_opt('.scWho', 'other'); fill('.scNum', 2); fill('.scN', 'two scopers')
    wk = work(); big = b1()
    drop_saved(); pg.locator('#pJob .xlBtn').click(); pg.wait_for_timeout(1200)
    xn = 'Bid sheet - Scope job (' + __import__('datetime').date.today().isoformat() + ').xlsx'
    check('the Excel sheet is saved', xn in pg.evaluate('window.__saved'), pg.evaluate('window.__saved'))
    import openpyxl
    xp = os.path.join(TMP, 's.xlsx'); open(xp, 'wb').write(raw('saveD', xn)); wb = openpyxl.load_workbook(xp)
    bd = {r[0]: r[1] for r in wb['Bid'].iter_rows(min_row=2, values_only=True) if r[0]}
    check('the Bid sheet has the result, the testers used and the scoping with who does it', bd.get('Result') == big and str(bd.get('Testers')) == '3' and str(bd.get('Testers with a cable to do')) == '3' and 'Scoping' in bd and 'Who scopes' in bd and bd.get('Note: Scoping') == 'two scopers', bd)
    check('the Bid sheet says 2 techs scope and the minutes', '2' in str(bd.get('Who scopes')) and 'another' in str(bd.get('Who scopes')).lower() and '2 min' in str(bd.get('Scoping')) and '5 min' in str(bd.get('Scoping')), (bd.get('Who scopes'), bd.get('Scoping')))
    wsw = [r[1] for r in wb['The working'].iter_rows(min_row=2, values_only=True)]
    check('The working sheet has every step as on screen, with the scoping and the tester lines', len(wsw) == len(wk) and any('Scoping tech 1' in x for x in wsw) and any(x.startswith('Tester 1:') for x in wsw), (len(wsw), len(wk)))
    pg.locator('#pJob .pdfBtn').click(); pg.wait_for_timeout(1800)
    pn = 'Bid sheet - Scope job (' + __import__('datetime').date.today().isoformat() + ').pdf'
    pp = os.path.join(TMP, 's.pdf'); open(pp, 'wb').write(raw('saveD', pn))
    from pypdf import PdfReader
    flat = re.sub(r'\s+', ' ', '\n'.join(pg_.extract_text() for pg_ in PdfReader(pp).pages))
    check('the PDF holds the scoping, who scopes, the tester lines and the scoping techs', all(x in flat for x in ('Scoping', 'Tester 1:', 'Scoping tech 1')), flat[:300])
    check('and the result line with the testers', '3 testers' in flat and big.replace('\n', ' ') in flat, flat[:300])
    check('no letter was lost to a question mark in the PDF', '?' not in flat, re.findall(r'.{20}\?.{20}', flat)[:3])

    check('no errors in the page', not errs, errs)
    b.close()
print('ALL PASS' if not fails else '%d FAILED' % fails)
sys.exit(1 if fails else 0)
