"""Test Times by Fiber Count 1.8: filter Check the fiber counts by the connectors found, Select all, and set one fiber count for many cables.
Run:  python3 test-times/tests/t_bulk.py
The PDFs are made up (reportlab). Every number checked below is worked out by hand from what is written here."""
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
SHOTS = os.environ.get('SHOTS')
if SHOTS: os.makedirs(SHOTS, exist_ok=True)

def pdf(cable, fiber, date, time):
    b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(595, 842)); y = 800
    c.drawString(40, y, 'OTDR Report'); y -= 20; c.drawString(40, y, 'General Information'); y -= 20
    for lab, v in (('Cable ID', cable), ('Fiber ID', fiber), ('Test date', date), ('Test time', time)):
        c.drawString(40, y, f'{lab}: {v}'); y -= 20
    c.drawString(40, 400, f'MARK {cable}{fiber}{time}')
    c.showPage(); c.save(); return b.getvalue()

SRC = 'srcB'
D = '12/09/2026'
files = []
clock = [0]          # minutes since 08:00, every cable starts 30 minutes after the one before
def hhmm(m):
    t = 8 * 60 + m; h, mi = divmod(t, 60); ap = 'AM' if h < 12 else 'PM'; h12 = h % 12 or 12
    return f'{h12:02d}:{mi:02d}:00 {ap}'
def cable(n, connectors, fiber=0):
    """connectors = the connector numbers tested, one minute apart; fiber = the count in the file names (0 = none)"""
    cid = '3926002%04d-R133-C%04d' % (n, n)
    for k, c in enumerate(connectors):
        nm = f'{cid}_{fiber}F_22M_connector{c}.pdf' if fiber else f'{cid}_22M_connector{c}.pdf'
        files.append((f'k{n}/{nm}', pdf(cid, f'connector{c}', D, hhmm(clock[0] + k))))
    clock[0] += 30
    return cid
A = [cable(n, range(1, 9)) for n in range(1, 5)]                  # four cables with connectors 1-8, no fiber count
B = [cable(n, range(1, 13)) for n in range(5, 8)]                 # three cables with connectors 1-12, no fiber count
C = [cable(n, (1, 2, 3, 5)) for n in range(8, 10)]                # two cables with connectors 1-3, 5 (4 is missing), no fiber count
E = cable(10, range(1, 13), 24)                                   # one cable, 12 connectors, 24F in the name: nothing to check
BIG = [cable(n, (1, 2)) for n in range(11, 121)]                  # 110 cables with connectors 1-2, no fiber count

PUT = """async([dir,path,b64])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const ps=path.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});
  const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<u.length;i++)u[i]=bin.charCodeAt(i);const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(u);await w.close()}"""
CLEAR = """async(names)=>{const r=await navigator.storage.getDirectory();for(const n of names){try{await r.removeEntry(n,{recursive:true})}catch(e){}await r.getDirectoryHandle(n,{create:true})}}"""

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
        return pg.evaluate("()=>{const t=document.querySelector('#pRes table.rt:not(.ckt)');return t?[...t.rows].map(r=>[...r.cells].map(c=>{const k=c.cloneNode(true);k.querySelectorAll('.ti').forEach(x=>x.remove());return k.textContent.trim()})):[]}")
    def rowof(label):
        for r in table()[1:]:
            if r[0] == label: return r
        return None
    def ck_rows():
        return pg.evaluate("()=>[...document.querySelectorAll('#pRes .ckBody tr')].map(r=>[...r.cells].slice(1,7).map(c=>c.textContent.trim()))")
    def conn_opts(): return pg.locator('#pRes select.ckConn option').all_inner_texts()
    def pick_conn(label):
        pg.locator('#pRes select.ckConn').select_option(label=label); pg.wait_for_timeout(250)
    def sel_text(): return pg.locator('#pRes .ckSelN').inner_text()
    def bar_visible(): return pg.locator('#pRes .ckBulk').is_visible()
    def ask():
        pg.wait_for_selector('.tt-ask', timeout=3000); return pg.locator('.tt-ask h3').inner_text(), pg.locator('.tt-ask p').inner_text()
    def ask_click(cls): pg.locator('.tt-ask .' + cls).click(); pg.wait_for_timeout(500)
    def msg(): return pg.locator('#pRes .ckMsg').inner_text() if pg.locator('#pRes .ckMsg').is_visible() else ''
    def shot(name):
        if SHOTS: pg.locator('#pRes details.chk').screenshot(path=f'{SHOTS}/{name}.png')
    def show_all_cables():
        if pg.locator('#pRes .ckOnly').is_checked(): pg.locator('#pRes .ckOnly').uncheck(); pg.wait_for_timeout(250)

    check('the page says version 1.8', 'v1.8' in pg.locator('h1').inner_text(), pg.locator('h1').inner_text())
    pg.evaluate("n=>window.__next.push(n)", SRC); pg.locator('#pSet .addSrc').click(); pg.wait_for_timeout(250)
    pg.locator('#pSet .goBtn').click()
    pg.wait_for_function("()=>document.querySelector('#pSet .stat').textContent.startsWith('Done')", timeout=120000); pg.wait_for_timeout(400)
    check('120 cables read', '120 cables' in pg.locator('#pRes .sumline').inner_text(), pg.locator('#pRes .sumline').inner_text())
    check('they are all in the "not in the file name" row except the 24F one', rowof('(not in the file name)')[1] == '119' and rowof('24F')[1] == '1', table())
    pg.locator('#pRes details.chk').evaluate("d=>d.open=true"); pg.wait_for_timeout(200)

    # ---- the filter
    check('the Connectors found drop-down is on the card, with an i button', pg.locator('#pRes select.ckConn').count() == 1 and pg.locator('#pRes .ckConnLab .ti').count() == 1)
    opts = conn_opts()
    check('it lists every different value with how many cables have it', sorted(opts) == sorted(['All (120 cables)', '1-2 (110 cables)', '1-8 (4 cables)', '1-12 (4 cables)', '1-3, 5 (2 cables)']), opts)
    check('the most common value is first after All', opts[1] == '1-2 (110 cables)', opts)
    check('the card says how many cables there are to look at (119 flagged)', '119' in pg.locator('#pRes details.chk summary').inner_text(), pg.locator('#pRes details.chk summary').inner_text())
    check('there is a tick box on every row and none is ticked, no bar yet', pg.locator('#pRes .ckSel').count() == 100 and pg.locator('#pRes .ckSel:checked').count() == 0 and not bar_visible() and sel_text() == '')
    pick_conn('1-8 (4 cables)')
    rows = ck_rows()
    check('the 1-8 filter shows exactly the four cables with connectors 1-8', len(rows) == 4 and sorted(r[0] for r in rows) == sorted(A) and all(r[3] == '1-8' for r in rows), rows)
    check('Select all says how many match', pg.locator('#pRes .ckAllT').inner_text() == 'Select all 4 cables that match the filters', pg.locator('#pRes .ckAllT').inner_text())
    pick_conn('1-3, 5 (2 cables)')
    check('the 1-3, 5 filter shows the two partly tested cables', sorted(r[0] for r in ck_rows()) == sorted(C), ck_rows())
    pg.locator('#pRes input.ckQ').fill(C[0][:-4].lower()); pg.wait_for_timeout(250)
    check('it works together with the Find box (one cable left)', len(ck_rows()) == 1, ck_rows())
    pg.locator('#pRes input.ckQ').fill(''); pg.wait_for_timeout(250)
    pick_conn('1-12 (4 cables)')
    check('with Only the cables to check on, 1-12 shows the three flagged cables, not the 24F one', sorted(r[0] for r in ck_rows()) == sorted(B), ck_rows())
    show_all_cables()
    check('with it off, 1-12 shows all four', sorted(r[0] for r in ck_rows()) == sorted(B + [E]), ck_rows())
    pg.locator('#pRes .ckOnly').check(); pg.wait_for_timeout(250)

    # ---- select, and the bar
    pick_conn('1-8 (4 cables)')
    pg.locator('#pRes .ckSel').first.check(); pg.wait_for_timeout(150)
    check('ticking one row says 1 cable selected and shows the bar; Select all is half ticked', sel_text() == '1 cable selected' and bar_visible() and pg.locator('#pRes .ckAll').evaluate('e=>e.indeterminate'), (sel_text(), bar_visible()))
    pg.locator('#pRes .ckAll').check(); pg.wait_for_timeout(150)
    check('Select all ticks all four', sel_text() == '4 cables selected' and pg.locator('#pRes .ckSel:checked').count() == 4 and pg.locator('#pRes .ckAll').is_checked(), sel_text())
    pg.locator('#pRes .ckAll').uncheck(); pg.wait_for_timeout(150)
    check('unticking Select all unticks them and hides the bar', sel_text() == '' and pg.locator('#pRes .ckSel:checked').count() == 0 and not bar_visible())
    pg.locator('#pRes .ckAll').check(); pick_conn('All (120 cables)')
    check('changing the filter clears the ticks', sel_text() == '' and not bar_visible() and pg.locator('#pRes .ckSel:checked').count() == 0)

    # ---- set the fiber count for the 1-8 cables
    pick_conn('1-8 (4 cables)'); pg.locator('#pRes .ckAll').check(); pg.wait_for_timeout(150)
    shot('1_selected')
    pg.locator('#pRes .ckNum').fill('abc'); pg.locator('#pRes .ckSet').click(); pg.wait_for_timeout(250)
    check('letters give an error and no question', pg.locator('#pRes .ckBulkErr').is_visible() and pg.locator('.tt-ask').count() == 0, pg.locator('#pRes .ckBulkErr').inner_text())
    pg.locator('#pRes .ckNum').fill('0'); pg.locator('#pRes .ckSet').click(); pg.wait_for_timeout(250)
    check('zero gives an error too', pg.locator('#pRes .ckBulkErr').is_visible() and pg.locator('.tt-ask').count() == 0)
    pg.locator('#pRes .ckNum').fill('16'); pg.locator('#pRes .ckSet').click()
    t, body = ask()
    check('it asks first: Set 4 cables to 16F?', t == 'Set 4 cables to 16F?' and 'typing it in the Fix column' in body and 'no memory file' in body.lower(), (t, body))
    ask_click('c')
    check('Cancel changes nothing', rowof('16F') is None and rowof('(not in the file name)')[1] == '119' and sel_text() == '4 cables selected', (table(), sel_text()))
    pg.locator('#pRes .ckSet').click(); ask(); ask_click('o')
    check('Set puts the four cables in a 16F row', rowof('16F') and rowof('16F')[1] == '4' and rowof('(not in the file name)')[1] == '115', table())
    shot('2_done')
    check('a message says so and the ticks are cleared', msg() == '4 cables now have the fiber count 16F (typed by you).' and sel_text() == '' and not bar_visible(), (msg(), sel_text()))
    pg.locator('#pRes details.chk').evaluate("d=>d.open=true"); show_all_cables(); pick_conn('1-8 (4 cables)')
    rows = ck_rows()
    check('Check the fiber counts says typed by you, 16F, "Fixed by you"', len(rows) == 4 and all(r[1] == '16F' and r[2] == 'typed by you' and r[5] == 'Fixed by you' for r in rows), rows)
    pg.locator('#pRes .ckOnly').check(); pg.wait_for_timeout(250)

    # ---- the 1-12 cables, and a typed count is not moved by the list of sizes
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.sizes').fill('2, 12, 16, 24, 32'); pg.wait_for_timeout(500); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(250)
    pick_conn('1-12 (4 cables)'); pg.locator('#pRes .ckAll').check(); pg.wait_for_timeout(150)
    check('1-12 with only the flagged cables selects three', sel_text() == '3 cables selected', sel_text())
    pg.locator('#pRes .ckNum').fill('23'); pg.locator('#pRes .ckSet').click(); t, body = ask(); ask_click('o')
    check('a typed 23 stays 23F even with a list of sizes that has 24', t == 'Set 3 cables to 23F?' and rowof('23F') and rowof('23F')[1] == '3', (t, table()))

    # ---- replace a fix, and the question says how many had one
    pg.locator('#tabs button[data-t=set]').click(); pg.locator('#pSet input.sizes').fill(''); pg.wait_for_timeout(500); pg.locator('#tabs button[data-t=res]').click(); pg.wait_for_timeout(250)
    show_all_cables(); pick_conn('1-8 (4 cables)'); pg.locator('#pRes .ckAll').check(); pg.locator('#pRes .ckNum').fill('8'); pg.locator('#pRes .ckSet').click(); t, body = ask()
    check('the question says the four already had a fix', t == 'Set 4 cables to 8F?' and '4 cables already had a fix, which is replaced' in body, (t, body))
    ask_click('o')
    check('they are now in 8F and the 16F row is gone', rowof('8F') and rowof('8F')[1] == '4' and rowof('16F') is None, table())

    # ---- clear
    show_all_cables(); pick_conn('1-8 (4 cables)'); pg.locator('#pRes .ckAll').check(); pg.locator('#pRes .ckClr').click(); t, body = ask()
    check('Clear asks first: Clear the fix on 4 cables?', t == 'Clear the fix on 4 cables?' and 'back to the fiber count the program works out' in body, (t, body))
    ask_click('o')
    check('after clearing, the four are back in the not in the file name row', rowof('8F') is None and rowof('(not in the file name)')[1] == '116' and msg() == 'Cleared the fix on 4 cables.', (table(), msg()))
    pg.locator('#pRes .ckOnly').check(); pg.wait_for_timeout(250)
    pick_conn('1-3, 5 (2 cables)'); pg.locator('#pRes .ckAll').check(); pg.locator('#pRes .ckClr').click(); pg.wait_for_timeout(250)
    check('clearing cables that have no fix says so, with no question', pg.locator('.tt-ask').count() == 0 and 'None of the 2 cables you selected has a fix to clear' in pg.locator('#pRes .ckBulkErr').inner_text(), pg.locator('#pRes .ckBulkErr').inner_text())

    # ---- more than the 100 shown
    pick_conn('1-2 (110 cables)')
    check('110 cables match but 100 are shown, with a Show more button', len(ck_rows()) == 100 and pg.locator('#pRes .ckMoreBtn').count() == 1 and pg.locator('#pRes .ckAllT').inner_text() == 'Select all 110 cables that match the filters', pg.locator('#pRes .ckAllT').inner_text())
    pg.locator('#pRes .ckAll').check(); pg.wait_for_timeout(200)
    check('Select all takes all 110, not only the 100 shown', sel_text() == '110 cables selected' and pg.locator('#pRes .ckSel:checked').count() == 100, (sel_text(), pg.locator('#pRes .ckSel:checked').count()))
    pg.locator('#pRes .ckNum').fill('2'); pg.locator('#pRes .ckSet').click(); t, body = ask(); ask_click('o')
    check('all 110 are set to 2F', t == 'Set 110 cables to 2F?' and rowof('2F') and rowof('2F')[1] == '110', (t, table()))
    pg.locator('#pRes .ckOnly').uncheck(); pick_conn('All (120 cables)'); pg.wait_for_timeout(250)

    # ---- the fixes are in the saved Excel file, in the Fix column
    pg.locator('#pRes .sx').click(); pg.wait_for_timeout(1500)
    dx = [d for d in downloads if d.suggested_filename.endswith('.xlsx')][-1]; xp = os.path.join(TMP, 'x.xlsx'); dx.save_as(xp)
    wb = openpyxl.load_workbook(xp)
    ws = wb['Check the fiber counts']; hdr = [c.value for c in ws[1]]
    fixcol = hdr.index('Fix (typed by you)'); namecol = hdr.index('Cable ID')
    fixes = {r[namecol].value: r[fixcol].value for r in ws.iter_rows(min_row=2)}
    check('the Excel Check sheet has 110 x 2 and 3 x 23 typed fixes', sum(1 for v in fixes.values() if v == 2) == 110 and sum(1 for v in fixes.values() if v == 23) == 3 and sum(1 for v in fixes.values() if v) == 113, {k: v for k, v in list(fixes.items())[:3]})
    check('no errors in the page', not errs, errs[:5])
    b.close()
print('ALL PASS' if not fails else f'{fails} FAILED')
sys.exit(1 if fails else 0)
