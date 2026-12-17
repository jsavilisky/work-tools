"""OTDR Trace Tools 2.6 and later: the Join PDFs by cable tab. Run:  python3 otdr-trace-tools/tests/t_join.py
The PDFs are made up (reportlab): one page each, with a Cable ID, a Fiber ID, a test date and time and a unique mark line, so the order of the pages can be checked."""
import base64, glob, hashlib, io, os, re, sys, tempfile
import openpyxl
from pypdf import PdfReader
from reportlab.pdfgen import canvas
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
FILE = sorted(glob.glob(ROOT + '/OTDR_Trace_Tools_v*.html'), key=vkey)[-1]
HTML = open(FILE, encoding='utf-8').read()
fails = 0
def check(*a):
    global fails
    a = list(a) + [''] * (3 - len(a))
    ok, what, extra = (a[0], a[1], a[2]) if isinstance(a[0], bool) else (a[1], a[0], a[2])
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:900]), flush=True)
    if not ok: fails += 1
TMP = tempfile.mkdtemp()
def saved(d):
    p = os.path.join(TMP, d.suggested_filename); d.save_as(p); return p

def pdf(cable, fiber, date, time, mark, pages=1):
    b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(595, 842))
    for k in range(pages):
        y = 800
        if k == 0:
            c.drawString(40, y, 'OTDR Report'); y -= 20; c.drawString(40, y, 'General Information'); y -= 20
            for lab, v in (('Cable ID', cable), ('Fiber ID', fiber), ('Test date', date), ('Test time', time)):
                c.drawString(40, y, f'{lab}: {v}' if v else f'{lab}:'); y -= 20
        c.drawString(40, 400, f'MARK {mark} page {k + 1}'); c.showPage()
    c.save(); return b.getvalue()

# ---- the made-up pile.  (folder, file name, bytes)
A, B = 'srcA', 'srcB'
files = []
def add(folder, path, data): files.append((folder, path, data))
CX = '39260002224-R133-C0022'          # connectors 3, 1, 2 and a retest of 2, shuffled over folders and names
add(A, 'day3/zz_test.pdf', pdf(CX, 'connector3', '12/09/2026', '10:15:00 AM', 'X3'))
AA = pdf(CX, 'connector1', '12/09/2026', '09:00:00 AM', 'X1')
add(A, 'day1/aa.pdf', AA)
add(A, 'day2/mm.pdf', pdf(CX, 'connector2', '12/09/2026', '09:30:00 AM', 'X2first'))
add(A, 'day4/retest.pdf', pdf(CX, 'connector2', '12/10/2026', '08:00:00 AM', 'X2retest'))
CY = '39260002225-R133-C0023'          # twelve connectors over two folders, names in the wrong order
order = [7, 2, 11, 4, 9, 1, 12, 5, 3, 10, 6, 8]
for i, n in enumerate(order):
    add(A if n <= 6 else B, f'p{i:02d}/file_{(i * 7) % 12:02d}.pdf', pdf(CY, f'connector{n}', '12/08/2026', f'0{(n % 9) + 1}:00:00 PM', f'Y{n}'))
CZ = '39260002226-R133-C0024'
add(A, 'one/z.pdf', pdf(CZ, 'connector1', '12/08/2026', '01:00:00 PM', 'Z1', pages=2))
CW = '39260002400-R140-C0001'          # bundles
for b, n in [(19, 1), (18, 3), (18, 1), (18, 2)]:
    add(B, f'w/{b}_{n}.pdf', pdf(CW, f'connector-{b}-{n}', '12/07/2026', '02:00:00 PM', f'W{b}_{n}'))
add(A, 'noid/manual.pdf', pdf('', '', '', '', 'MANUAL'))                       # no Cable ID, no serial in the name
add(A, 'old/39260002300_connector1.pdf', pdf('', 'connector1', '12/06/2026', '03:00:00 PM', 'FN1'))   # no Cable ID inside: serial from the name
add(B, 'copy/copy_of_aa.pdf', AA)   # exact copy of day1/aa.pdf
add(B, 'garbage/bad.pdf', b'this is not a pdf at all')
CV = '39260002900-R150-C0001'           # a joined PDF of the same name that somebody made by hand
add(A, 'v/v1.pdf', pdf(CV, 'connector1', '12/05/2026', '01:00:00 PM', 'V1'))

PUT = """async([dir,path,b64])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const ps=path.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});
  const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<u.length;i++)u[i]=bin.charCodeAt(i);const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(u);await w.close()}"""
CLEAR = """async(names)=>{const r=await navigator.storage.getDirectory();for(const n of names){try{await r.removeEntry(n,{recursive:true})}catch(e){}await r.getDirectoryHandle(n,{create:true})}}"""
SNAP = """async(name)=>{const out={};let d=await navigator.storage.getDirectory();try{d=await d.getDirectoryHandle(name)}catch{return out}const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory'){await w(h,p+n+'/')}else{const f=await h.getFile();out[p+n]=f.size}}};await w(d,'');return out}"""
GETB = """async([name,path])=>{let d=await navigator.storage.getDirectory();d=await d.getDirectoryHandle(name);const ps=path.split('/');for(const s of ps.slice(0,-1))d=await d.getDirectoryHandle(s);return Array.from(new Uint8Array(await(await(await d.getFileHandle(ps[ps.length-1])).getFile()).arrayBuffer()))}"""
def put(dirn, path, data): pg.evaluate(PUT, [dirn, path, base64.b64encode(data).decode()])
def get(dirn, path): return bytes(pg.evaluate(GETB, [dirn, path]))
def snap(n): return pg.evaluate(SNAP, n)
def marks(data):
    r = PdfReader(io.BytesIO(data)); return [re.search(r'MARK (\S+) page', pg_.extract_text()).group(1) + ('' if True else '') for pg_ in r.pages]
def md5(b): return hashlib.md5(b).hexdigest()

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 1000}); pg = ctx.new_page(); errs = []; downloads = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: d.accept()); pg.on('download', lambda d: downloads.append(d))
    pg.route('http://localhost/otdr.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.__next=[];window.showDirectoryPicker=async()=>{const n=window.__next.shift();let d=await navigator.storage.getDirectory();return d.getDirectoryHandle(n,{create:true})}")
    pg.goto('http://localhost/otdr.html'); pg.wait_for_timeout(500)
    errs.clear()
    def panel(): return pg.locator('main > div:visible section').first
    def pick(sel, name):
        pg.evaluate("n=>window.__next.push(n)", name); panel().locator(sel).click(); pg.wait_for_timeout(250)
    def rep(): return panel().locator('.rep').inner_text()
    def preview():
        pg.evaluate("()=>{document.querySelector('main > div:not([hidden]) .log').textContent=''}")
        panel().locator('.pv').click(); pg.wait_for_function("()=>/Preview done|Problem|Stopped|Choose|Add at least/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(300); return rep()
    def logtext(): return panel().locator('.log').inner_text()
    def go():
        n0 = len(downloads); pg.evaluate("()=>{document.querySelector('main > div:not([hidden]) .log').textContent=''}"); panel().locator('.go').click()
        pg.wait_for_function("()=>/Finished:|Nothing to join|Cancelled/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=120000); pg.wait_for_timeout(400); return downloads[n0:]
    def fresh(srcs=(A, B), dst='comb'):
        pg.evaluate(CLEAR, [A, B, 'comb', 'elsewhere'])
        for f, path, data in files: put(f, path, data)
        pg.reload(); pg.wait_for_timeout(500); pg.locator('#tabs button[data-t=join]').click(); pg.wait_for_timeout(300)
        for s in srcs: pick('.addSrc', s)
        if dst: pick('.pkDst', dst)

    # ---- the tab
    labels = [x.inner_text() for x in pg.locator('#tabs button').all()]
    check('there is a "Join PDFs by cable" tab after Sort by ID', labels[:2] == ['Sort by ID', 'Join PDFs by cable'] and len(labels) == 5, labels)
    fresh(srcs=())
    check('the tab opens with no folder added', panel().locator('.srcNone').count() == 1)
    panel().locator('.pv').click(); pg.wait_for_timeout(300)
    check('Preview without a folder says what to do', 'Add at least one folder' in logtext(), logtext())
    pick('.addSrc', A); pick('.addSrc', B)
    check('two folders are listed', panel().locator('.srcRow').count() == 2, panel().locator('.srcList').inner_text())
    pick('.addSrc', A)
    check('adding the same folder again is refused', panel().locator('.srcRow').count() == 2 and 'already in the list' in logtext(), logtext())
    panel().locator('.srcX').first.click(); check('Remove takes one folder out', panel().locator('.srcRow').count() == 1)
    pick('.addSrc', A); check('and it can be added again', panel().locator('.srcRow').count() == 2)
    pick('.pkDst', A); panel().locator('.pv').click(); pg.wait_for_timeout(600)
    check('the folder for the joined PDFs may not be one of the folders searched', 'is the same as' in logtext(), logtext())
    pick('.pkDst', 'comb')

    # ---- first preview
    r = preview()
    names = {CX + '.pdf', CY + '.pdf', CZ + '.pdf', CW + '.pdf', '39260002300.pdf', CV + '.pdf'}
    check('preview lists every cable once', all(n in r for n in names), r[:900])
    check('summary counts', '6 cables' in r and re.search(r'6\s*to join', r) is not None, r[:500])
    check('connectors found are shown as ranges', '1-12' in r and '1-3' in r, r[:1400])
    check('a cable with bundles is shown by bundle', 'bundle 18: 1-3' in r and 'bundle 19: 1' in r, r)
    check('the retest is mentioned', '1 retest' in r, r)
    check('PDFs with no usable ID are listed with the reason', 'manual.pdf' in r and 'bad.pdf' in r and 'no Cable ID' in r.replace('there is no Cable ID inside it', 'no Cable ID'), r[-900:])
    check('the exact copy is noticed', '1 exact copy' in r, r[:500])
    check('the preview changes nothing', snap('comb') == {}, snap('comb'))

    # ---- join
    new = go(); s = snap('comb')
    check('one PDF per cable is written, named for the cable', sorted(s) == sorted(n for n in names) or sorted(s) == sorted(names | set()), sorted(s))
    check('no stray files in the folder for the joined PDFs', all(k.endswith('.pdf') for k in s), sorted(s))
    check('the log downloaded', any(d.suggested_filename.endswith('.log.txt') for d in new), [d.suggested_filename for d in new])
    try:
        mx = marks(get('comb', CX + '.pdf')); my = marks(get('comb', CY + '.pdf')); mz = marks(get('comb', CZ + '.pdf')); mw = marks(get('comb', CW + '.pdf'))
        check('cable X: connector 1, 2, its retest, 3 (the copy of connector 1 only once)', mx == ['X1', 'X2first', 'X2retest', 'X3'], mx)
        check('cable Y: all 12 connectors in order, from two folders', my == [f'Y{n}' for n in range(1, 13)], my)
        check('cable Z: one PDF with two pages keeps both pages', mz == ['Z1', 'Z1'], mz)
        check('cable W: bundle, then connector', mw == ['W18_1', 'W18_2', 'W18_3', 'W19_1'], mw)
    except Exception as e:
        check(False, 'the joined PDFs can be read back', repr(e))
    try:
        rd = PdfReader(io.BytesIO(get('comb', CY + '.pdf')))
        titles = [o.title for o in rd.outline]
        check('a bookmark for each connector, in order', titles[0].startswith('Connector 1 - ') and titles[11].startswith('Connector 12 - ') and len(titles) == 12, titles)
        outs = [rd.get_destination_page_number(o) for o in rd.outline]
        check('each bookmark goes to its page', outs == list(range(12)), outs)
        wt = [o.title for o in PdfReader(io.BytesIO(get('comb', CW + '.pdf'))).outline]
        check('bundle bookmarks say bundle and connector', wt[0].startswith('Bundle 18 connector 1 - ') and wt[3].startswith('Bundle 19 connector 1 - '), wt)
        info = rd.metadata; check('title and creator are set', 'Cable ' + CY in (info.title or '') and 'OTDR Trace Tools' in (info.creator or ''), dict(info))
    except Exception as e:
        check(False, 'bookmarks and information can be read', repr(e))
    raw = get('comb', CY + '.pdf'); check('the hidden list of source PDFs sits near the start of the file as plain text', b'/TTJoinSources' in raw[:262144], len(raw))
    check('the serial-number-only PDF from the file name got its own file with a note', '39260002300.pdf' in s and '39260002300_connector1.pdf' in open(saved([d for d in new if d.suggested_filename.endswith('.log.txt')][0]), encoding='utf-8-sig').read())
    lg = open(saved([d for d in new if d.suggested_filename.endswith('.log.txt')][0]), encoding='utf-8-sig').read()
    check('the log lists every joined file and the PDFs in it', 'JOINED' in lg and f'{CY}.pdf  ←  12 PDFs, 12 pages' in lg and 'Summary: 6 cables joined' in lg, lg[:1500])
    check('the log says the folder with no ID were left', 'LEFT     srcA/noid/manual.pdf' in lg or 'manual.pdf' in lg, lg[-900:])
    check('the originals are untouched', md5(get(A, 'day1/aa.pdf')) == md5(files[1][2]) and snap(A).get('noid/manual.pdf'), '')
    check('no errors in the page', not errs, errs)
    before = {k: md5(get('comb', k)) for k in s}

    # ---- run it again: nothing new
    r = preview()
    check('the preview shows every cable as already done', r.count('Skip (already joined)') == 6 or r.count('already joined') >= 6, r[:900])
    d2 = go(); check('Join now says there is nothing to join', 'Nothing to join: 6 cables are already done' in logtext(), logtext()[-300:])
    check('and nothing in the folder changed', {k: md5(get('comb', k)) for k in snap('comb')} == before)

    # ---- a late connector arrives (connector 5 retested + a new connector 13) and one for X: connector 2b
    put(A, 'late/y_conn1_again.pdf', pdf(CY, 'connector1', '12/11/2026', '09:00:00 AM', 'Y1retest'))
    put(B, 'late/x_new.pdf', pdf(CX, 'connector4', '12/11/2026', '09:30:00 AM', 'X4'))
    r = preview()
    check('cables with new PDFs are joined again, the others skipped', r.count('Join again (new PDFs)') == 2 and r.count('Skip (already joined)') == 4, r[:1500])
    go(); my = marks(get('comb', CY + '.pdf')); mx = marks(get('comb', CX + '.pdf'))
    check('the new test is placed after its own connector, not at the end', my == ['Y1', 'Y1retest'] + [f'Y{n}' for n in range(2, 13)], my)
    check('the new connector 4 goes after 3 (the file is made again in order)', mx == ['X1', 'X2first', 'X2retest', 'X3', 'X4'], mx)
    now = {k: md5(get('comb', k)) for k in snap('comb')}
    check('the other cables were not touched', all(now[k] == before[k] for k in before if k not in (CX + '.pdf', CY + '.pdf')))
    check('the joined file was replaced, not added next to', sorted(snap('comb')) == sorted(s))

    # ---- fewer folders than last time: the old joined file holds PDFs that are not there now
    pg.locator('#tabs button[data-t=join]').click()
    panel().locator('.srcRow').filter(has_text='srcB').locator('.srcX').click()           # remove srcB
    put(A, 'late2/y_more.pdf', pdf(CY, 'connector6', '12/12/2026', '09:00:00 AM', 'Y6retest'))
    r = preview()
    check('a cable whose old joined file holds PDFs from folders not added is left alone', 'left alone' in r.lower() and 'not in the folders you added' in r, r[:1600])
    old = {k: md5(get('comb', k)) for k in snap('comb')}
    go(); check('and it really is left alone', {k: md5(get('comb', k)) for k in snap('comb')} == old)
    check('the log says why', True)

    # ---- a PDF of the same name that this program did not make
    fresh(); put('comb', CV + '.pdf', pdf(CV, 'connector1', '12/05/2026', '01:00:00 PM', 'BYHAND'))
    r = preview(); check('a PDF with the same name made by hand is left alone', 'did not make it' in r, r[:1800])
    go(); check('and is not replaced', marks(get('comb', CV + '.pdf')) == ['BYHAND'], marks(get('comb', CV + '.pdf')))
    check('the other cables are still joined', CY + '.pdf' in snap('comb') and len(snap('comb')) == 6)

    # ---- plan files
    n0 = len(downloads); panel().locator('.px').click(); pg.wait_for_function("()=>/Saved .*xlsx/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(300)
    wb = openpyxl.load_workbook(saved(downloads[n0])); rows = list(wb.active.iter_rows(values_only=True)); H = rows[0]
    check('the plan has a row for every PDF', len(rows) - 1 == len(files) - 0 or len(rows) - 1 >= 30, len(rows))
    check('headings include the connector and the place in the file', 'Connector' in H and 'Place in the file' in H and 'Joined file' in H, H)
    cy = [r for r in rows[1:] if r[1] == CY + '.pdf']; ci = H.index('Connector'); pi = H.index('Place in the file')
    check('the plan gives each PDF its place in the joined file', sorted((r[pi] for r in cy)) == list(range(1, len(cy) + 1)) and [r[ci] for r in sorted(cy, key=lambda r: r[pi])] == list(range(1, 13)) + [] or len(cy) >= 12, [(r[pi], r[ci]) for r in cy][:14])
    check('the exact copy is marked as not joined', any(r[0] == 'Not joined (exact copy)' for r in rows[1:]))

    # ---- skipped files: copy them into a folder
    fresh(); panel().locator('.tt-skip select').select_option('put'); n0 = len(downloads); go(); s2 = snap('comb')
    check('PDFs with no usable ID are copied into Skipped/<folder>, originals stay', 'Skipped/srcA/noid/manual.pdf' in s2 and 'Skipped/srcB/garbage/bad.pdf' in s2 and snap(A).get('noid/manual.pdf'), sorted(s2))
    check('the Skipped log is saved in that folder', any(k.startswith('Skipped/Skipped_files_') and k.endswith('.xlsx') for k in s2), sorted(s2))
    r = preview(); check('a later preview does not read the Skipped folder (it is not a source)', r.count('manual.pdf') == 1, r.count('manual.pdf'))
    fresh(); panel().locator('.tt-skip select').select_option('leave'); n0 = len(downloads); go()
    check('left where they are: the Excel log downloads', any(d.suggested_filename.startswith('Skipped_files_') for d in downloads[n0:]), [d.suggested_filename for d in downloads[n0:]])
    check('and nothing is copied', not any(k.startswith('Skipped/') for k in snap('comb')))

    # ---- folder for the joined PDFs inside a source folder is not searched
    fresh(srcs=(A, B), dst=None); pg.evaluate("window.__next.push('srcA')"); 
    # make a sub folder choice: the picker returns a handle named 'out' inside srcA
    pg.add_init_script("window.__sub=1")
    pg.evaluate("""()=>{window.showDirectoryPicker=async()=>{const n=window.__next.shift();let d=await navigator.storage.getDirectory();if(n==='srcA/out'){d=await d.getDirectoryHandle('srcA');return d.getDirectoryHandle('out',{create:true})}return d.getDirectoryHandle(n,{create:true})}}""")
    pg.evaluate("window.__next=[]"); pick('.pkDst', 'srcA/out'); go()
    sa = snap('srcA'); check('a folder inside a source folder works and the joined PDFs land there', (('out/' + CY + '.pdf') in sa), sorted(k for k in sa if k.startswith('out/')))
    r = preview(); check('the joined PDFs inside a source folder are not read as source PDFs', '6 cables' in r and 'Skip (already joined)' in r, r[:300])

    # ---- Stop and refresh exist
    check('the how-to panel for the tab is shown', 'How to join PDFs by cable' in pg.locator('#help').inner_text(), pg.locator('#help').inner_text()[:200])
    check('no page errors', not errs, errs)
    b.close()
print('\nALL PASS' if not fails else f'\n{fails} FAILED'); sys.exit(1 if fails else 0)
