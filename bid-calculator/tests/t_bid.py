"""Job Bid Calculator: the memory file (read only), the rate table, the job arithmetic, the plus and minus, the hours-and-minutes words and the "i" buttons.
Run:  python3 bid-calculator/tests/t_bid.py          (tests the newest Job_Bid_Calculator_v*.html;  VERSION=1.0 python3 ... tests that one from retired/bid-calculator/)
Everything here is made up: the memory file is built in this script from invented cables, and the file picker is stood in for with the browser's private storage."""
import glob, json, os, re, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
VERSION = os.environ.get('VERSION')
FILES = sorted(glob.glob(ROOT + '/Job_Bid_Calculator_v*.html') + (glob.glob(ROOT + '/../retired/bid-calculator/Job_Bid_Calculator_v*.html') if VERSION else []), key=vkey)
FILE = [f for f in FILES if VERSION and f.endswith('_v%s.html' % VERSION)][0] if VERSION else FILES[-1]
HTML = open(FILE, encoding='utf-8').read()
VER = re.search(r'_v([\d.]+)\.html$', FILE).group(1)
fails = 0
def check(what, ok, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:900]), flush=True)
    if not ok: fails += 1
SHOTS = os.environ.get('SHOTS')
if SHOTS: os.makedirs(SHOTS, exist_ok=True)

# ---- the made-up memory file ----
D = '12/09/2026'
recs, size, t, cid = [], 1000, 5, 0
def hhmm(m): return f'{m // 60:02d}:{m % 60:02d}:00'
def rec(cable, conn, f, time, sz, unit='1111111'):
    n = f'{cable}_{f}F_22M_connector{conn}_FB_MP_BE.pdf' if f else f'{cable}_22M_connector{conn}_FB_MP_BE.pdf'
    return [n, 'a/', 'memSrc', sz, 1765000000000 + sz, cable, f'connector{conn}', D, time, unit]
def newday(d):
    global D, t
    D = d; t = 5
def addc(f, dur, nameF=None):
    """one cable: a first test and a last test dur minutes later, then 5 minutes before the next cable starts"""
    global t, cid, size
    cid += 1; c = '39261000%03d-R101-C%04d' % (cid, cid); nf = f if nameF is None else nameF
    size += 1; recs.append(rec(c, 1, nf, hhmm(t), size)); size += 1; recs.append(rec(c, max(2, (f or 2) // 2), nf, hhmm(t + dur), size)); t += dur + 5
    return c
for d in (60, 66, 72, 78, 84, 90): addc(12, d)        # 12F: 6 cables, average 75 min, middle 75, shortest 60, longest 90
for d in (120, 130, 140): addc(24, d)                  # 24F: 3 cables (thin), average 130 min
for _ in range(5): addc(16, 90)                        # 16F: 5 cables of 90 min (not thin)
MEM = {'program': 'Test Times by Fiber Count', 'format': 1, 'saved': '2026-12-20T10:00:00.000Z', 'pdfs': recs, 'fixes': {}}
ROWS = {12: [60, 66, 72, 78, 84, 90], 24: [120, 130, 140], 16: [90] * 5}   # minutes of every cable, by fiber count
GAP = 5.0                                                                  # minutes from one cable to the next (every gap)

# ---- the same words in Python ----
def rj(x): return int(x + 0.5) if x >= 0 else -int(-x + 0.5)
def hm(h):
    tt = rj(abs(h) * 60); H, M = tt // 60, tt % 60; a = []
    if H: a.append('%d %s' % (H, 'hour' if H == 1 else 'hours'))
    if M or not H: a.append('%d %s' % (M, 'minute' if M == 1 else 'minutes'))
    return ('−' if h < 0 and tt else '') + ' '.join(a)
def fn(x):
    r = rj(x * 100) / 100
    return ('%g' % r)
def both(h): return '%s (%s h)' % (hm(h), fn(h))
def dayhm(d, P):
    w = int(d + 1e-9); rem = max(0, (d - w) * P); a = ['%d %s' % (w, 'day' if w == 1 else 'days')]
    if rj(rem * 60) > 0: a.append(hm(rem))
    return ' '.join(a) + ' (%s %s)' % (fn(d), 'day' if d == 1 else 'days')

def ref(lines, testers=1, day=10, brk=2, brkMin=15, lunch=60, su=(0, 0, 0), td=(0, 0, 0), btOn=True, bt=None, pct=(0, 0, 0), S=None):
    """the job arithmetic written again here. lines: [(hours per cable, cables)]"""
    nC = sum(n for h, n in lines); testH = sum(h * n for h, n in lines)
    g = (bt if bt is not None else GAP) if btOn else 0
    btH = nC * g / 60; work = testH + btH
    s = (sum(pct) / 100) if S is None else S
    workP = work * (1 + s); cab = nC * (su[2] + td[2]) / 60
    # from Job Bid Calculator 1.4 each cable is done by one tester: whole cables are dealt out, longest first, each to the tester with the least so far; the busiest tester sets the time
    items = sorted([(h + g / 60) * (1 + s) + (su[2] + td[2]) / 60 for h, n in lines for _ in range(n)], reverse=True)
    used = max(1, min(max(1, testers), len(items))); loads = [0.0] * used
    for x in items: loads[loads.index(min(loads))] += x
    crew = max(loads) if testers > 1 else (workP + cab)   # one tester: every cable is theirs, so the plain sum (same order as the page adds it)
    need = crew + su[0] + td[0]; P = day - brk * brkMin / 60 - lunch / 60 - su[1] - td[1]
    return dict(nC=nC, testH=testH, btH=btH, work=work, workP=workP, need=need, P=P, days=need / P if P > 0 else None)

def hpc(f): return sum(ROWS[f]) / len(ROWS[f]) / 60

INIT = """window.__open=[];window.showOpenFilePicker=async()=>{const [dir,name]=window.__open.shift();const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});return [await d.getFileHandle(name)]};"""
PUT = """async([dir,name,text])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const w=await(await d.getFileHandle(name,{create:true})).createWritable();await w.write(text);await w.close()}"""
READ = """async([dir,name])=>{try{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir);const f=await(await d.getFileHandle(name)).getFile();return await f.text()}catch(e){return null}}"""

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 1280, 'height': 1000}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.route('http://localhost/bid.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script(INIT)
    def put(name, obj): pg.evaluate(PUT, ['memD', name, obj if isinstance(obj, str) else json.dumps(obj)])
    def fresh(clear=True):
        if clear: pg.evaluate("()=>{try{localStorage.clear();localStorage.setItem('bid.seenHow','true')}catch(e){}}")
        pg.evaluate("()=>new Promise(r=>{const q=indexedDB.deleteDatabase('bid-handles');q.onsuccess=q.onerror=q.onblocked=()=>r()})")
        pg.reload(); pg.wait_for_timeout(500)
    pg.goto('http://localhost/bid.html'); pg.wait_for_timeout(500)
    put('TestTimes_memory.json', MEM)
    fresh()
    def pick(name='TestTimes_memory.json'):
        pg.evaluate("a=>window.__open.push(a)", ['memD', name]); pg.locator('#pRat .memPick').click(); pg.wait_for_timeout(700)
    def tab(x): pg.locator('#tab' + x).click(); pg.wait_for_timeout(100)
    def rate_rows():
        return pg.evaluate("()=>[...document.querySelectorAll('#pRat table.rt tbody tr')].map(r=>[...r.cells].map(c=>c.textContent.replace(/\\s+/g,' ').trim()))")
    def fill(sel, v): pg.locator('#pJob ' + sel).first.fill(str(v)); pg.wait_for_timeout(60)
    def line(i, f='', n='', o=''):
        while pg.locator('#pJob .lnList .ln').count() <= i: pg.locator('#pJob .addLn').click()
        r = pg.locator('#pJob .lnList .ln').nth(i)
        r.locator('.lnF').fill(str(f)); r.locator('.lnN').fill(str(n)); r.locator('.lnO').fill(str(o)); pg.wait_for_timeout(60)
    def b1(): return pg.locator('#pJob .bid .b1').inner_text()
    def b2(): return pg.locator('#pJob .bid .b2').inner_text()
    def work(): return pg.evaluate("()=>[...document.querySelectorAll('#pJob ol.work li')].map(l=>l.textContent.replace(/\\s+/g,' ').trim())")
    def reset_job():
        pg.evaluate("()=>{try{localStorage.removeItem('bid.job')}catch(e){}}"); pg.reload(); pg.wait_for_timeout(400)
        if pg.locator('#pRat .lastBtn').is_visible(): pg.locator('#pRat .lastBtn').click(); pg.wait_for_timeout(600)

    # ---------- 1. the page ----------
    check('the page opens with no errors and says version ' + VER, not errs and pg.title() == 'Job Bid Calculator v' + VER and ('v' + VER) in pg.locator('header .ver').inner_text(), (errs, pg.title()))
    check('before a memory file is picked the Rates tab says so', 'No rates yet' in pg.locator('#pRat .rateOut').inner_text() and 'No memory file picked yet' in pg.locator('#pRat .memStat').inner_text())

    # ---------- 2. the memory file is only read ----------
    before = pg.evaluate(READ, ['memD', 'TestTimes_memory.json'])
    pick()
    check('the memory file is read: file name, PDF count and when it was saved are shown', all(x in pg.locator('#pRat .memStat').inner_text() for x in ('TestTimes_memory.json', '28 PDFs', 'saved')), pg.locator('#pRat .memStat').inner_text())
    check('the memory file is not changed (the bytes are the same)', pg.evaluate(READ, ['memD', 'TestTimes_memory.json']) == before)
    rows = rate_rows()
    check('the rate table has one row for each fiber count (12, 16, 24)', [r[0].split('F')[0] for r in rows] == ['12', '16', '24'], rows)
    for r in rows:
        f = int(r[0].split('F')[0]); ms = ROWS[f]; avg = sum(ms) / len(ms) / 60; srt = sorted(ms)
        med = (srt[len(srt) // 2] if len(srt) % 2 else (srt[len(srt) // 2 - 1] + srt[len(srt) // 2]) / 2) / 60
        check(f'{f}F: cables behind it, hours per cable, middle cable, hours per fiber, shortest and longest',
              r[1] == str(len(ms)) and r[2].startswith(both(avg).split(' (')[0]) and fn(avg) + ' h' in r[2] and fn(med) + ' h' in r[3] and ('%g' % (round(avg / f * 1000) / 1000)) + ' h' in r[4]
              and fn(min(ms) / 60) + ' h' in r[5] and fn(max(ms) / 60) + ' h' in r[6], r)
    check('24F has only 3 cables and is marked thin, 12F and 16F are not', 'thin' in rows[2][0] and 'thin' not in rows[0][0] and 'thin' not in rows[1][0], [r[0] for r in rows])
    check('a note says one fiber count is thin', '1 fiber count has fewer than 5 cables' in pg.locator('#pRat .rateOut').inner_text())
    check('the time from one cable to the next is 5 minutes', '5 minutes' in pg.locator('#pRat .tile', has_text='From one cable to the next').inner_text(), pg.locator('#pRat .tile').all_inner_texts())
    check('the plus and minus columns use the combined percent (three boxes at 0 = 3 × 10% = 30%)', 'Minus 30%' in pg.locator('#pRat table.rt').inner_text() and 'Plus 30%' in pg.locator('#pRat table.rt').inner_text())
    check('12F minus 30% is 70% of 1.25 h and plus 30% is 130%', fn(1.25 * 0.7) + ' h' in rows[0][7] and fn(1.25 * 1.3) + ' h' in rows[0][8], rows[0])
    if SHOTS: pg.screenshot(path=SHOTS + '/rates.png', full_page=True)

    # ---------- 3. a file that is not a memory file ----------
    put('not_memory.json', {'hello': 1}); put('newer.json', {'program': 'Test Times by Fiber Count', 'format': 9, 'pdfs': []}); put('broken.json', '{not json')
    for nm, word in (('not_memory.json', 'not a Test Times memory file' if VER == '1.0' else 'not a memory file'), ('newer.json', 'newer version'), ('broken.json', 'cannot be read')):
        pick(nm)
        check(f'{nm}: a clear message is shown', word in pg.locator('#pRat .memErr').inner_text() and pg.locator('#pRat .memErr').is_visible(), pg.locator('#pRat .memErr').inner_text())
    check('after a bad file the first memory file is still in use', '12F' in pg.locator('#pRat .rateOut').inner_text())
    pick(); check('picking the good file again clears the message', not pg.locator('#pRat .memErr').is_visible())

    # ---------- 4. how to count ----------
    pg.locator('#pRat .cap').fill('100'); pg.wait_for_timeout(500)
    rows = rate_rows()
    check('a limit of 100 minutes leaves out the 120-140 minute cables, so 24F has no row', [r[0].split('F')[0] for r in rows] == ['12', '16'], rows)
    check('12F and 16F are the same with the limit', rows[0][1] == '6' and rows[1][1] == '5')
    check('a note says 3 cables were longer than the limit', '3 cables longer than 100 minutes were left out' in pg.locator('#pRat .rateOut').inner_text(), pg.locator('#pRat .rateOut').inner_text()[-500:])
    pg.locator('#pRat .cap').fill('-5'); pg.wait_for_timeout(500)
    check('a limit below 0 shows a message', pg.locator('#pRat .capErr').is_visible() and 'minutes' in pg.locator('#pRat .capErr').inner_text())
    pg.locator('#pRat .cap').fill(''); pg.wait_for_timeout(500)
    check('empty limit counts everything again', len(rate_rows()) == 3 and not pg.locator('#pRat .capErr').is_visible())
    pg.locator('#pRat .thinIn').fill('6'); pg.wait_for_timeout(500)
    rows = rate_rows()
    check('thin below 6 cables also marks 16F (5 cables) but not 12F (6 cables)', 'thin' in rows[1][0] and 'thin' not in rows[0][0], [r[0] for r in rows])
    pg.locator('#pRat .thinIn').fill('0'); pg.wait_for_timeout(400)
    check('a thin limit of 0 shows a message', pg.locator('#pRat .thinErr').is_visible())
    pg.locator('#pRat .thinIn').fill('5'); pg.wait_for_timeout(400)
    pg.locator('#pRat .cap').fill('240'); pg.wait_for_timeout(400); pg.reload(); pg.wait_for_timeout(500)
    check('the how-to-count settings are remembered after a reload', pg.locator('#pRat .cap').input_value() == '240')
    pg.locator('#pRat .cap').fill(''); pg.wait_for_timeout(300)

    # ---------- 5. fixed fiber counts and a cable with no fiber count ----------
    newday('12/10/2026')       # a second day, so the times stay inside one day
    c_extra = addc(0, 50)       # no fiber count in the name
    c_fix = addc(12, 70)        # 12F by name, but fixed to 24 in the memory file
    mem2 = dict(MEM, pdfs=recs, fixes={c_fix.lower(): 24})
    put('mem2.json', mem2); pick('mem2.json')
    rows = rate_rows(); r24 = [r for r in rows if r[0].startswith('24F')]
    check('a fiber count fixed in Test Times is used (24F now has 4 cables)', r24 and r24[0][1] == '4' and 'fixed fiber count' in pg.locator('#pRat .memStat').inner_text(), (rows, pg.locator('#pRat .memStat').inner_text()))
    check('12F still has its 6 other cables', rows[0][1] == '6')
    check('a cable with no fiber count is not in the table and a note says so', '1 cable has no fiber count' in pg.locator('#pRat .rateOut').inner_text(), pg.locator('#pRat .rateOut').inner_text()[-400:])
    pick()                       # back to the first file

    # ---------- 6. the words for time ----------
    cases = [(1.5667, '1 hour 34 minutes'), (0.75, '45 minutes'), (2, '2 hours'), (1, '1 hour'), (0, '0 minutes'), (0.9, '54 minutes'), (1.1, '1 hour 6 minutes'), (25.5, '25 hours 30 minutes'), (1 / 60, '1 minute')]
    got = pg.evaluate("c=>c.map(x=>hm(x[0]))", cases)
    check('hours and minutes are written in words (1.5667 = 1 hour 34 minutes)', got == [c[1] for c in cases], got)
    check('the decimal stays beside it (1 hour 34 minutes (1.57 h))', pg.evaluate("()=>both(1.5667)") == '1 hour 34 minutes (1.57 h)', pg.evaluate("()=>both(1.5667)"))
    check('days are written like 2 days 3 hours 42 minutes (2.44 days)', pg.evaluate("()=>dayHm(2.435,8.5)") == dayhm(2.435, 8.5), pg.evaluate("()=>dayHm(2.435,8.5)"))
    check('one day is written as 1 day', pg.evaluate("()=>dayHm(1,8.5)") == '1 day (1 day)', pg.evaluate("()=>dayHm(1,8.5)"))

    # ---------- 7. the job arithmetic ----------
    tab('job'); reset_job(); tab('job')
    check('with nothing typed the result asks for a line', 'Type a fiber count' in pg.locator('#pJob .jobRes').inner_text(), pg.locator('#pJob .jobRes').inner_text())
    check('the start values are 1 tester, a 10 hour day, 2 breaks of 15 minutes and a 60 minute lunch', [pg.locator('#pJob ' + s).input_value() for s in ('.jTest', '.jDay', '.jBrk', '.jBrkMin', '.jLunch')] == ['1', '10', '2', '15', '60'])
    check('the time between cables box shows the memory file average as its placeholder', '5' in pg.locator('#pJob .btM').get_attribute('placeholder'), pg.locator('#pJob .btM').get_attribute('placeholder'))
    line(0, 12, 10)
    e = ref([(hpc(12), 10)])
    check('10 cables at 12F: the headline is the days text', b1() == dayhm(e['days'], e['P']), (b1(), dayhm(e['days'], e['P'])))
    check('10 cables at 12F: the working time is shown with its decimal', both(e['need']) in b2(), b2())
    check('whole days to book is the next whole day', ('%d day' % -(-e['days'] // 1)) in b2().replace('days', 'day'), b2())
    w = ' | '.join(work())
    check('the working shows 10 cables × 1 hour 15 minutes (1.25 h) = 12 hours 30 minutes (12.5 h)', '10 cables × ' + both(1.25) + ' = ' + both(12.5) in w, w)
    check('the working shows the between-cables time (10 cables × 5 minutes)', '10 cables × 5 minutes = ' + both(10 * 5 / 60) in w, w)
    check('the working shows the day: 10 h − 2 breaks × 15 min − lunch 60 min = 8 hours 30 minutes (8.5 h)', '10 h − 2 breaks × 15 min − lunch 60 min = ' + both(8.5) in w, w)
    line(0, 12, 10, 2)    # typed hours override
    e = ref([(2, 10)]); check('hours per cable typed by you are used instead of the rate table and marked typed', b1() == dayhm(e['days'], e['P']) and 'typed by you' in pg.locator('#pJob .lnRes').first.inner_text(), (b1(), pg.locator('#pJob .lnRes').first.inner_text()))
    line(0, 12, 10)
    # estimated and thin lines
    line(1, 20, 2)
    est = (hpc(16) / 16) * 20
    check('20F has no history: the hours come from the nearest fiber count (16F, hours per fiber × 20) and the line says estimated', 'estimated from 16F' in pg.locator('#pJob .lnRes').nth(1).inner_text() and both(est) in pg.locator('#pJob .lnRes').nth(1).inner_text(), pg.locator('#pJob .lnRes').nth(1).inner_text())
    check('a warning says some lines are estimated', 'estimated' in pg.locator('#pJob .jobRes .note.bad').first.inner_text())
    e = ref([(hpc(12), 10), (est, 2)]); check('the two lines are added', b1() == dayhm(e['days'], e['P']), (b1(), dayhm(e['days'], e['P'])))
    line(1, 24, 2)
    check('24F is thin and the line and a warning say so', 'thin' in pg.locator('#pJob .lnRes').nth(1).inner_text() and any('thin' in x for x in pg.locator('#pJob .jobRes .note.bad').all_inner_texts()))
    line(1, 20, 2)
    # percents added, not multiplied
    fill('.pcR', 10); fill('.pcC', 10)
    e = ref([(hpc(12), 10), (est, 2)], pct=(10, 10, 0))
    check('plus 10 and plus 10 is plus 20: the time is multiplied by 1.20', b1() == dayhm(e['days'], e['P']) and '× 1.20 =' in ' | '.join(work()), (b1(), dayhm(e['days'], e['P'])))
    check('the working shows each percent (+ 0.10 retests + 0.10 crew speed + 0.00 job difficulty)', '(1 + 0.10 retests + 0.10 crew speed + 0.00 job difficulty)' in ' | '.join(work()), work())
    check('the percent is shown in the summary', 'percents +20%' in b2())
    fill('.pcC', -5)
    e = ref([(hpc(12), 10), (est, 2)], pct=(10, -5, 0))
    check('a minus percent takes time off: +10 and −5 is +5 (× 1.05)', b1() == dayhm(e['days'], e['P']) and '× 1.05 =' in ' | '.join(work()) and '− 0.05 crew speed' in ' | '.join(work()), ' | '.join(work()))
    fill('.pcC', 10)
    # the plus and minus table
    rng = pg.evaluate("()=>[...document.querySelectorAll('#pJob table.rng tbody tr')].map(r=>[...r.cells].map(c=>c.textContent.replace(/\\s+/g,' ').trim()))")
    N = dict(lines=[(hpc(12), 10), (est, 2)])
    a0 = ref(**N)
    check('the range table has the three boxes and the three added together', len(rng) == 4 and rng[0][0].startswith('Retest allowance') and rng[3][0].startswith('All three added together'), rng)
    row = rng[0]
    check('retest allowance 10%: minus, average and plus are 90%, 100% and 110% of the average working time', both(ref(**N, S=-0.1)['need']).split(' (')[0] in row[1] and both(a0['need']).split(' (')[0] in row[2] and both(ref(**N, S=0.1)['need']).split(' (')[0] in row[3], row)
    check('job difficulty left at 0 counts as 10% (marked guide)', '(guide)' in rng[2][0] and both(ref(**N, S=0.1)['need']).split(' (')[0] in rng[2][3], rng[2])
    check('the last row moves all three together: 10 + 10 + guide 10 = 30%', '30%' in rng[3][0] and both(ref(**N, S=-0.3)['need']).split(' (')[0] in rng[3][1] and both(ref(**N, S=0.3)['need']).split(' (')[0] in rng[3][3], rng[3])
    # the one-hour example from the request
    reset_job(); tab('job'); line(0, 12, 1, 1);
    pg.locator('#pJob .btOn').uncheck(); pg.wait_for_timeout(100); fill('.pcR', 10)
    rng = pg.evaluate("()=>[...document.querySelectorAll('#pJob table.rng tbody tr')].map(r=>[...r.cells].map(c=>c.textContent.replace(/\\s+/g,' ').trim()))")
    check('a cable that takes 1 hour with 10% shows minus 54 minutes, average 1 hour, plus 1 hour 6 minutes', rng[0][1].startswith('54 minutes0.9 h') and rng[0][2].startswith('1 hour1 h') and rng[0][3].startswith('1 hour 6 minutes1.1 h'), rng[0])
    check('the headline for one hour at plus 10% is 1 hour 6 minutes of working time', '1 hour 6 minutes (1.1 h) of working time' in b2(), b2())
    # testers, setup, tear down, day
    reset_job(); tab('job'); line(0, 12, 10, 3); pg.locator('#pJob .btOn').uncheck(); pg.wait_for_timeout(100)
    for kw, setv in (
        (dict(testers=2), {'.jTest': 2}),
        (dict(day=12, brk=1, brkMin=30, lunch=45), {'.jDay': 12, '.jBrk': 1, '.jBrkMin': 30, '.jLunch': 45}),
        (dict(su=(2, 0.5, 6), td=(1, 0.25, 4)), {'.suJ': 2, '.suD': 0.5, '.suC': 6, '.tdJ': 1, '.tdD': 0.25, '.tdC': 4}),
        (dict(testers=2, su=(2, 0, 0), td=(1.5, 0, 0), pct=(10, 0, 20)), {'.jTest': 2, '.suJ': 2, '.tdJ': 1.5, '.pcR': 10, '.pcD': 20})):
        reset_job(); tab('job'); line(0, 12, 10, 3); pg.locator('#pJob .btOn').uncheck(); pg.wait_for_timeout(100)
        for s, v in setv.items(): fill(s, v)
        e = ref([(3, 10)], btOn=False, **kw)
        check('job arithmetic ' + str(kw), b1() == dayhm(e['days'], e['P']) and both(e['need']) in b2(), (b1(), dayhm(e['days'], e['P']), b2(), both(e['need'])))
    reset_job(); tab('job'); line(0, 12, 10, 3); fill('.btM', 7)
    e = ref([(3, 10)], bt=7); check('a typed number of minutes between cables replaces the memory file average', b1() == dayhm(e['days'], e['P']) and '10 cables × 7 minutes' in ' | '.join(work()), ' | '.join(work()))
    fill('.jNights', 2); check('nights away are shown on the result', '2 nights away' in b2(), b2())
    fill('.jTest', 3); check('the number of testers is shown on the result', '3 testers' in b2(), b2())
    fill('.jDay', 2); fill('.jLunch', 120)
    check('a day with no working time left shows a warning instead of days', any('no working time' in x for x in pg.locator('#pJob .jobRes .note.bad').all_inner_texts()) and 'days to book' not in b2() and ' day' not in b2().replace('working time', ''), (b2(), pg.locator('#pJob .jobRes').inner_text()[:300]))
    fill('.jDay', ''); check('an empty working day asks for the length', any('length of a working day' in x for x in pg.locator('#pJob .jobRes .note.bad').all_inner_texts()))

    # ---------- 8. incomplete lines ----------
    reset_job(); tab('job'); line(0, 12, ''); check('a line with a fiber count but no cables says so', 'Type the number of cables' in pg.locator('#pJob .lnRes').first.inner_text())
    line(0, '', 5); check('a line with cables but no fiber count says so', 'Type the fiber count' in pg.locator('#pJob .lnRes').first.inner_text())
    line(0, 12, 5); line(1, 0, 3); check('an empty second line is ignored while the first is complete', b1() != '' and pg.locator('#pJob .bid').count() == 1)
    pg.locator('#pJob .del').nth(1).click(); pg.wait_for_timeout(100)
    check('a line can be removed, and the last line cannot', pg.locator('#pJob .lnList .ln').count() == 1 and pg.locator('#pJob .del').first.is_disabled())

    # ---------- 9. the job is kept, and can be cleared ----------
    reset_job(); tab('job'); fill('.jName', 'Test job'); fill('.jMgr', 'A manager'); line(0, 12, 4); fill('.pcR', 10); fill('.pcNR', 'new crew'); fill('.suN', 'long walk')
    pg.reload(); pg.wait_for_timeout(500)
    if pg.locator('#pRat .lastBtn').is_visible(): pg.locator('#pRat .lastBtn').click(); pg.wait_for_timeout(600)
    tab('job')
    check('after a reload the job and its notes are still there', pg.locator('#pJob .jName').input_value() == 'Test job' and pg.locator('#pJob .lnN').first.input_value() == '4' and pg.locator('#pJob .pcNR').input_value() == 'new crew' and pg.locator('#pJob .suN').input_value() == 'long walk')
    check('the notes show on the result', 'new crew' in pg.locator('#pJob .jobRes').inner_text() and 'long walk' in pg.locator('#pJob .jobRes').inner_text())
    pg.locator('#pJob .clrJob').click(); pg.wait_for_timeout(200); pg.locator('.tt-ask .pri').click(); pg.wait_for_timeout(300)
    check('Clear the job puts every box back to its start value', pg.locator('#pJob .jName').input_value() == '' and pg.locator('#pJob .lnN').first.input_value() == '' and pg.locator('#pJob .jDay').input_value() == '10')

    # ---------- 10. last memory file ----------
    pg.reload(); pg.wait_for_timeout(600)
    check('the last memory file is offered after a reload and Use it again loads it', pg.locator('#pRat .lastTime').is_visible() and 'TestTimes_memory.json' in pg.locator('#pRat .lastTxt').inner_text())
    pg.locator('#pRat .lastBtn').click(); pg.wait_for_timeout(700)
    check('Use it again brings the rate table back', '12F' in pg.locator('#pRat .rateOut').inner_text() and not pg.locator('#pRat .lastTime').is_visible())
    pg.locator('#pRat .memOff').click(); pg.wait_for_timeout(300)
    check('Don’t use it empties the rate table and the job result asks for the memory file', 'No rates yet' in pg.locator('#pRat .rateOut').inner_text())
    tab('job'); line(0, 12, 5)
    check('without a memory file a line explains what to do', 'Pick the memory file' in pg.locator('#pJob .lnRes').first.inner_text(), pg.locator('#pJob .lnRes').first.inner_text())
    line(0, 12, 5, 2.5)
    check('without a memory file typed hours still work', 'typed by you' in pg.locator('#pJob .lnRes').first.inner_text())
    tab('rat'); pick()

    # ---------- 11. the "i" buttons ----------
    info_ok = pg.evaluate("()=>{const m=[];for(const b of document.querySelectorAll('.ti')){if(!INFO[b.dataset.i])m.push(b.dataset.i)}return m}")
    check('every i button has its text', info_ok == [], info_ok)
    lacking = pg.evaluate("()=>[...document.querySelectorAll('.fields .lab')].filter(l=>!l.querySelector('.ti')&&!l.querySelector('input[type=checkbox]')).map(l=>l.textContent.trim())")
    check('every field label has an i button (the minutes for each break go with Breaks)', lacking == ['Minutes for each break'], lacking)
    shown = []
    for tb in ('rat', 'job'):
        tab(tb)
        for i in range(pg.locator('#p' + ('Rat' if tb == 'rat' else 'Job') + ' .ti').count()):
            bt = pg.locator('#p' + ('Rat' if tb == 'rat' else 'Job') + ' .ti').nth(i)
            if not bt.is_visible(): continue
            bt.scroll_into_view_if_needed(); bt.click(); pg.wait_for_timeout(40)
            ok = pg.locator('.pop').is_visible() and len(pg.locator('.pop').inner_text()) > 40
            if not ok: shown.append(bt.get_attribute('data-i'))
            pg.keyboard.press('Escape')
    check('every i button opens a box with words in it', shown == [], shown)

    # ---------- 12. phone width and the look ----------
    pg.set_viewport_size({'width': 390, 'height': 800}); tab('rat'); pg.wait_for_timeout(200)
    check('on a phone the Rates tab does not scroll sideways', pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth+1"), pg.evaluate("()=>[document.documentElement.scrollWidth,innerWidth]"))
    tab('job'); line(0, 12, 10); line(1, 20, 2); fill('.pcR', 10); pg.wait_for_timeout(200)
    check('on a phone the Job tab does not scroll sideways', pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth+1"), pg.evaluate("()=>[document.documentElement.scrollWidth,innerWidth]"))
    if SHOTS: pg.screenshot(path=SHOTS + '/job_phone.png', full_page=True)
    pg.set_viewport_size({'width': 1280, 'height': 1000})
    check('no errors in the page the whole time', not errs, errs)
    b.close()
print('ALL PASS' if not fails else '%d FAILED' % fails)
sys.exit(1 if fails else 0)
