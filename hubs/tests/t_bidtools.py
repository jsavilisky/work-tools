"""Bid Tools: the Test Times tab and the Job Bid tab, and the memory file that passes from one to the other by itself.
Run:  python3 hubs/tests/t_bidtools.py
Everything here is made up (reportlab PDFs of invented cables); the file pickers are stood in for with the browser's private storage."""
import base64, glob, io, json, os, re, sys
from reportlab.pdfgen import canvas
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
def newest(pattern): return sorted(glob.glob(ROOT + '/' + pattern), key=vkey)[-1]
HUB = open(newest('hubs/programs/Bid_Tools_v*.html'), encoding='utf-8').read()
TIMES = open(newest('test-times/Test_Times_by_Fiber_Count_v*.html'), encoding='utf-8').read()
BID = open(newest('bid-calculator/Job_Bid_Calculator_v*.html'), encoding='utf-8').read()
fails = 0
def check(what, ok, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:900]), flush=True)
    if not ok: fails += 1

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

SRC, MEMD = 'bidSrc', 'bidMem'
D = '12/09/2026'
def nm(cable, conn, f): return f'{cable}_{f}F_22M_connector{conn}_FB_MP_BE.pdf' if f else f'{cable}_22M_connector{conn}_FB_MP_BE.pdf'
CA, CE = ('39261000%03d-R101-C%04d' % (i, i) for i in (1, 5))
files = []
def tm(i):
    m = 9 * 60 + i * 10; return f'{m // 60:02d}:{m % 60:02d}:00'
for n in range(1, 7): files.append((SRC, f'a/{nm(CA, n, 12)}', pdf(CA, f'connector{n}', D, tm(n - 1), '1111111', f'A{n}')))
for n in range(1, 4): files.append((SRC, f'e/{nm(CE, n, 0)}', pdf(CE, f'connector{n}', D, tm(n + 40), '1111111', f'E{n}')))
N_PDFS = len(files)   # 9

PUT = """async([dir,path,b64])=>{const r=await navigator.storage.getDirectory();let d=await r.getDirectoryHandle(dir,{create:true});const ps=path.split('/');for(const s of ps.slice(0,-1))d=await d.getDirectoryHandle(s,{create:true});
  const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<u.length;i++)u[i]=bin.charCodeAt(i);const w=await(await d.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(u);await w.close()}"""
CLEAR = """async(names)=>{const r=await navigator.storage.getDirectory();for(const n of names){try{await r.removeEntry(n,{recursive:true})}catch(e){}await r.getDirectoryHandle(n,{create:true})}}"""
INIT = """window.__next=[];window.__open=[];window.__save=[];
window.showDirectoryPicker=async()=>{const n=window.__next.shift();let d=await navigator.storage.getDirectory();return d.getDirectoryHandle(n,{create:true})};
window.showOpenFilePicker=async()=>{const [dir,name]=window.__open.shift();const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});return [await d.getFileHandle(name)]};
window.showSaveFilePicker=async(o)=>{const [dir,name]=window.__save.shift();const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});return await d.getFileHandle(name,{create:true})};"""
OTHER = json.dumps({'program': 'Test Times by Fiber Count', 'format': 1, 'saved': '2026-12-01T10:00:00.000Z', 'pdfs': [], 'fixes': {}})
IGN = ('403', 'proxy', 'redirector', 'Allowed domains', 'If a host', 'agent-proxy', 'accounts.google', 'android.clients', 'connect_rejected', 'Failed to load resource')

def frame(pg, part):
    for f in pg.frames:
        if f != pg.main_frame and f.frame_element().get_attribute('data-part') == part: return f
    return None

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 1280, 'height': 1000}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and not any(s in m.text for s in IGN) else None)
    pg.route('http://localhost/bid.html', lambda r: r.fulfill(body=HUB, content_type='text/html'))
    pg.route('http://localhost/times.html', lambda r: r.fulfill(body=TIMES, content_type='text/html'))
    pg.route('http://localhost/jobbid.html', lambda r: r.fulfill(body=BID, content_type='text/html'))
    pg.route('http://localhost/favicon.ico', lambda r: r.fulfill(status=204, body=''))
    pg.route('http://localhost/formats/index.json', lambda r: r.fulfill(body='{"formats":[]}', content_type='application/json'))
    pg.add_init_script(INIT)
    pg.goto('http://localhost/bid.html'); pg.wait_for_timeout(400)

    def fresh():
        pg.evaluate(CLEAR, [SRC, MEMD])
        for d, path, data in files: pg.evaluate(PUT, [d, path, base64.b64encode(data).decode()])
        pg.evaluate(PUT, [MEMD, 'Other.json', base64.b64encode(OTHER.encode()).decode()])
        pg.evaluate("()=>{try{localStorage.clear()}catch(e){}}")
        pg.evaluate("()=>Promise.all(['ttf-handles','bid-handles'].map(n=>new Promise(r=>{const q=indexedDB.deleteDatabase(n);q.onsuccess=q.onerror=q.onblocked=()=>r()})))")
        pg.reload(); pg.wait_for_timeout(500)
    def tab(i):
        pg.click('#tabs button[data-id=%s]' % i); pg.wait_for_timeout(500)
        if i == 'bid' and bid() is not None and bid().locator('.howov').count():   # Job Bid's first-time guide: close it like a person would
            bid().locator('.howOk').click(); pg.wait_for_timeout(200)
    def tt(): return frame(pg, 'tt')
    def bid(): return frame(pg, 'bid')
    def bstat(): return bid().locator('.memStat').text_content().strip()
    def offer_open(): return not bid().evaluate("()=>document.querySelector('.ttTime').hidden")
    def offer_txt(): return bid().locator('.ttTxt').text_content().strip()
    def fix(cable, val):
        tab('times'); f = tt()
        d = f.locator('#pRes details.chk')
        if d.count() and not d.evaluate('e=>e.open'): d.locator('summary').click(); pg.wait_for_timeout(150)
        o = f.locator('#pRes .ckOnly')
        if o.count() and o.is_checked(): o.uncheck(); pg.wait_for_timeout(200)
        i = f.locator('#pRes .fixIn[data-k="%s"]' % cable.lower()); i.fill(val); i.press('Enter'); pg.wait_for_timeout(1700)

    # ---- the page: two tabs, each program keeps its own steps ----
    fresh(); errs.clear()
    ids = pg.locator('#tabs button').evaluate_all('l=>l.map(b=>b.dataset.id)')
    check('the page has the Test Times tab and the Job Bid tab', ids == ['times', 'bid'], ids)
    check('the page title is Bid Tools', 'Bid Tools' in pg.title() or 'Bid Tools' in pg.locator('header').inner_text(), pg.title())
    check('Test Times is the first tab and its program is on', tt() is not None and pg.locator('iframe[data-part=tt].on').count() == 1)
    check('the Job Bid program is not opened until its tab is (nothing to hand over yet)', bid() is None)
    check('Test Times can see the message board of the page', tt().evaluate('()=>!!(window.parent&&window.parent.TTBUS&&window.parent.TTBUS.emit)') is True)
    check('the Test Times tab hides its own title bar', tt().evaluate("()=>getComputedStyle(document.querySelector('header.tt-head')).display") == 'none')

    # ---- 1. Test Times makes a memory file; the Job Bid tab, opened later, picks it up by itself ----
    f = tt(); f.evaluate("a=>window.__save.push(a)", [MEMD, 'TT_memory.json']); f.locator('#pSet .memNew').click(); pg.wait_for_timeout(700)
    last = pg.evaluate("()=>{const m=TTBUS.last('memory');return m?{name:m.name,pdfs:m.pdfs,fh:!!m.fh}:null}")
    check('Test Times told the page about its new memory file', last == {'name': 'TT_memory.json', 'pdfs': 0, 'fh': True}, last)
    tab('bid')
    check('the Job Bid tab picked up the same memory file by itself', 'TT_memory.json' in bstat() and 'updates itself when Test Times saves it' in bstat(), bstat())
    check('so there is no offer card to press', not offer_open())
    check('and its Don\'t use it button is there', bid().locator('.memOff').evaluate('e=>!e.hidden'))

    # ---- 2. Test Times reads PDFs and saves: the Job Bid tab shows the new count by itself ----
    tab('times'); f = tt()
    f.evaluate("n=>window.__next.push(n)", SRC); f.locator('#pSet .addSrc').click(); pg.wait_for_timeout(300)
    f.locator('#pSet .goBtn').click()
    f.wait_for_function("()=>document.querySelector('#pSet .stat').textContent.startsWith('Done')", timeout=90000); pg.wait_for_timeout(1700)
    tab('bid')
    check('after Test Times read the PDFs, the Job Bid tab says %d PDFs remembered' % N_PDFS, ('%d PDFs remembered' % N_PDFS) in bstat() and 'updates itself' in bstat(), bstat())
    tab('times')
    check('Test Times has its own count too', ('%d PDFs remembered' % N_PDFS) in tt().locator('#pSet .memStat').text_content(), tt().locator('#pSet .memStat').text_content())

    # ---- 3. a fix typed in Test Times shows up in the Job Bid tab ----
    fix(CE, '24'); tab('bid')
    check('a fiber count typed in Test Times arrives in the Job Bid tab (1 fixed fiber count)', '1 fixed fiber count' in bstat(), bstat())
    rl_before = bid().evaluate("()=>JSON.stringify(RL)")

    # ---- 4. a saved bid keeps its own rates ----
    bid().evaluate("()=>{RS='saved';BIDR=JSON.parse(JSON.stringify(RL));recalc()}")
    saved_before = bid().evaluate("()=>JSON.stringify(BIDR)")
    fix(CE, '8'); tab('bid')
    check('a saved bid is not changed by the hand-over (its own rates stay)', bid().evaluate("()=>JSON.stringify(BIDR)") == saved_before and bid().evaluate("()=>RS") == 'saved')
    check('but the live rates behind it did follow Test Times', bid().evaluate("()=>JSON.stringify(RL)") != rl_before)
    bid().evaluate("()=>{RS='live';BIDR=null;recalc()}")

    # ---- 5. a different memory file picked in the Job Bid tab is never switched ----
    bid().evaluate("a=>window.__open.push(a)", [MEMD, 'Other.json']); bid().locator('.memPick').click(); pg.wait_for_timeout(700)
    check('a memory file picked here is used: it says Other.json and not "updates itself"', 'Other.json' in bstat() and 'updates itself' not in bstat(), bstat())
    check('the tab offers the file Test Times uses, and says which one this tab has', offer_open() and 'TT_memory.json' in offer_txt() and 'Other.json' in offer_txt(), offer_txt())
    fix(CE, '12'); tab('bid')
    check('when Test Times saves again, this tab keeps Other.json', 'Other.json' in bstat() and 'TT_memory.json' not in bstat(), bstat())
    check('and the offer is still there', offer_open())
    bid().locator('.ttBtn').click(); pg.wait_for_timeout(700)
    check('"Use that file" switches to the Test Times file and it updates itself again', 'TT_memory.json' in bstat() and 'updates itself' in bstat() and '1 fixed fiber count' in bstat() and not offer_open(), bstat())

    # ---- 6. Don't use it is respected ----
    bid().locator('.memOff').click(); pg.wait_for_timeout(300)
    check('Don\'t use it empties the tab', bstat() == 'No memory file picked yet.', bstat())
    fix(CE, '16'); tab('bid')
    check('Test Times saving again does not bring the file back by itself', bstat() == 'No memory file picked yet.', bstat())
    check('but the offer is shown', offer_open() and 'TT_memory.json' in offer_txt(), offer_txt())
    bid().locator('.ttBtn').click(); pg.wait_for_timeout(700)
    check('"Use that file" brings it back', 'TT_memory.json' in bstat() and 'updates itself' in bstat() and not offer_open(), bstat())

    # ---- 7. Test Times lets go of its file ----
    tab('times'); tt().locator('#tabs button').first.click(); pg.wait_for_timeout(200); tt().locator('#pSet .memOff').click(); pg.wait_for_timeout(1200); tab('bid')
    check('when Test Times drops its memory file, the Job Bid tab keeps its own copy but no longer says it updates itself', 'TT_memory.json' in bstat() and 'updates itself' not in bstat(), bstat())
    check('and there is nothing to offer', not offer_open())
    tab('times'); f = tt(); f.evaluate("a=>window.__open.push(a)", [MEMD, 'TT_memory.json']); f.locator('#pSet .memPick').click(); pg.wait_for_timeout(1700); tab('bid')
    check('when Test Times picks the same file again, the Job Bid tab follows again without being asked', 'TT_memory.json' in bstat() and 'updates itself' in bstat(), bstat())
    check('no page or console errors across the hand-over', not errs, errs[:3])

    # ---- 7b. the time bar of the Job tab stays at the top inside the page (Bid Tools 1.1 and later, Job Bid Calculator 1.4 and later) ----
    if 'jobSum' in BID:
        tab('bid'); f = bid(); f.locator('#tabjob').click(); pg.wait_for_timeout(150)
        f.locator('#pJob .btOn').uncheck() if f.locator('#pJob .btOn').is_checked() else None
        r0 = f.locator('#pJob .lnList .ln').first
        r0.locator('.lnF').fill(''); r0.locator('.lnN').fill('1'); r0.locator('.lnO').fill('3'); f.locator('#pJob .jTest').fill('4'); pg.wait_for_timeout(250)
        check('Bid Tools: 4 testers and 1 cable of 3 hours is 3 hours, at the top of the Job Bid tab', f.locator('#pJob .jobSum').inner_text().startswith('0 days 3 hours (0.35 days)') and '3 hours (3 h) of working time' in f.locator('#pJob .jobSum').inner_text(), f.locator('#pJob .jobSum').inner_text())
        h = f.evaluate("()=>[document.documentElement.scrollHeight, innerHeight]")
        check('the Job Bid tab is longer than its window (so the scrolling is real)', h[0] > h[1] + 300, h)
        f.evaluate("()=>window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(250)
        top = f.evaluate("()=>document.querySelector('#pJob .jobSum').getBoundingClientRect().top")
        check('scrolled to the bottom of the Job Bid tab inside Bid Tools, the time bar is still at the top of the window', abs(top) < 2, top)
        f.evaluate("()=>window.scrollTo(0,0)")

    # ---- 8. on their own, nothing changes ----
    errs.clear()
    for url in ('http://localhost/times.html', 'http://localhost/jobbid.html'):
        pg.goto(url); pg.wait_for_timeout(500)
    check('Job Bid on its own: no offer card, no Test Times text, no errors', pg.evaluate("()=>document.querySelector('.ttTime').hidden") is True and 'updates itself' not in pg.locator('.memStat').text_content() and not errs, errs[:3])
    pg.goto('http://localhost/times.html'); pg.wait_for_timeout(400)
    pg.evaluate("a=>window.__save.push(a)", [MEMD, 'Solo.json']); pg.locator('#pSet .memNew').click(); pg.wait_for_timeout(600)
    check('Test Times on its own still makes a memory file, with no errors', 'Solo.json' in pg.locator('#pSet .memStat').text_content() and not errs, errs[:3])
    b.close()
print('\nBid Tools: %s' % ('ALL PASS' if not fails else '%d FAILED' % fails)); sys.exit(1 if fails else 0)
