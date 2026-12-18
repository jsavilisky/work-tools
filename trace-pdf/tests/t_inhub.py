"""Trace to PDF inside EXFO Tools: does the tab really work there?  Run:  python3 trace-pdf/tests/t_inhub.py
The trace files are MADE UP (gen_traces.py).  The EXFO Tools page is opened over http://localhost, its Trace to PDF tab is opened, a made-up folder is added,
the PDFs are made and checked, and the Results tab is reached.  Also: the page title bar of the program is hidden but its Settings / Results row is not,
the "i" buttons are there, a second tab visit keeps the results, and nothing sticks out at phone width."""
import base64, glob, io, os, re, sys, tempfile
from pypdf import PdfReader
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import gen_traces
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
HUB = sorted(glob.glob(ROOT + '/hubs/programs/EXFO_Tools_v*.html'), key=vkey)[-1]
fails = 0
def check(*a):
    global fails
    a = list(a) + [''] * (3 - len(a))
    ok, what, extra = (a[0], a[1], a[2]) if isinstance(a[0], bool) else (a[1], a[0], a[2])
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:700]), flush=True)
    if not ok: fails += 1

TMP = tempfile.mkdtemp(); gen_traces.main(os.path.join(TMP, 'tree'))
FILES = {}
for dp, _d, fs in os.walk(os.path.join(TMP, 'tree')):
    for f in fs:
        full = os.path.join(dp, f); FILES[os.path.relpath(full, os.path.join(TMP, 'tree')).replace(os.sep, '/')] = open(full, 'rb').read()
PUT = """async([dir,path,b64])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const ps=path.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});
 const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);await w.write(u);await w.close()}"""
CLEAR = """async(names)=>{const r=await navigator.storage.getDirectory();for(const n of names){try{await r.removeEntry(n,{recursive:true})}catch(e){}await r.getDirectoryHandle(n,{create:true})}}"""
SNAP = """async(name)=>{const out={};let d=await navigator.storage.getDirectory();try{d=await d.getDirectoryHandle(name)}catch{return out}const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory')await w(h,p+n+'/');else out[p+n]=(await h.getFile()).size}};await w(d,'');return out}"""
GETB = """async([name,path])=>{let d=await navigator.storage.getDirectory();d=await d.getDirectoryHandle(name);const ps=path.split('/');for(const s of ps.slice(0,-1))d=await d.getDirectoryHandle(s);return Array.from(new Uint8Array(await(await(await d.getFileHandle(ps[ps.length-1])).getFile()).arrayBuffer()))}"""

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 1000}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: d.accept())
    pg.add_init_script("window.__next=[];window.showDirectoryPicker=async()=>{const n=window.__next.shift();let d=await navigator.storage.getDirectory();return d.getDirectoryHandle(n,{create:true})}")
    pg.route('http://localhost/hub.html', lambda r: r.fulfill(body=open(HUB, encoding='utf-8').read(), content_type='text/html'))
    pg.goto('http://localhost/hub.html'); pg.wait_for_timeout(800)
    pg.evaluate(CLEAR, ['hubtr'])
    for k, v in FILES.items(): pg.evaluate(PUT, ['hubtr', k, base64.b64encode(v).decode()])

    check('the tab row has a Trace to PDF tab, after Rename', pg.locator('#tabs button[data-id=tpdf]').count() == 1 and pg.locator('#tabs button').evaluate_all('l=>l.map(b=>b.dataset.id)').index('tpdf') == pg.locator('#tabs button').evaluate_all('l=>l.map(b=>b.dataset.id)').index('rename') + 1)
    pg.click('#tabs button[data-id=tpdf]'); pg.wait_for_selector('iframe[data-part=tpdf].on', timeout=20000); pg.wait_for_timeout(800)
    F = pg.frame_locator('iframe[data-part=tpdf].on')
    check('the tab shows Trace to PDF, with its title bar hidden', F.locator('header.tt-head').evaluate('e=>getComputedStyle(e).display') == 'none' and F.locator('#pSet .goBtn').is_visible())
    check('its Settings / Results row is there', F.locator('#tabs button').count() == 2, F.locator('#tabs').inner_text())
    check('"i" buttons are there inside the tab', F.locator('.tt-i').count() > 20, F.locator('.tt-i').count())
    fr = [f for f in pg.frames if f != pg.main_frame and 'Trace to PDF' in (f.title() or '')]
    check('the program inside is Trace to PDF v1.1', len(fr) == 1 and re.search(r'Trace to PDF v1\.1', fr[0].title()), [f.title() for f in pg.frames])

    # ---- make the PDFs from inside the page
    pg.evaluate("window.__next=['hubtr']")
    for f in pg.frames: f.evaluate("window.__next=['hubtr']")
    F.locator('#pSet .addSrc').click(); pg.wait_for_function("()=>true"); pg.wait_for_timeout(1500)
    found = F.locator('#pSet .found').inner_text()
    check('the folder is added and the files are counted', '.sor' in found and '.trc' in found, found)
    F.locator('#pSet .goBtn').click()
    for _ in range(300):
        if F.locator('#pRes .rt').count() or not F.locator('#pSet .goBtn').is_disabled(): break
        pg.wait_for_timeout(200)
    pg.wait_for_timeout(1500)
    snap = pg.evaluate(SNAP, 'hubtr')
    pdfs = sorted(k for k in snap if k.endswith('.pdf'))
    check('PDFs were written next to the trace files from inside EXFO Tools', 'good_Pass.pdf' in pdfs and 'bad_Fail.pdf' in pdfs and 'sub/deeper/many_events.pdf' in pdfs, pdfs)
    pr = PdfReader(io.BytesIO(bytes(pg.evaluate(GETB, ['hubtr', 'good_Pass.pdf']))))
    txt = ' '.join(pg_.extract_text() for pg_ in pr.pages)
    check('a PDF has the EXFO report sections and the made-up Cable ID', 'General Information' in txt and 'Event Table' in txt and '39260000001' in txt, txt[:200])
    check('the Results tab opened by itself and lists the files', F.locator('#pRes').is_visible() or F.locator('#pRes table').count() > 0, F.locator('#tabs').inner_text())
    # ---- leave the tab and come back
    pg.click('#tabs button[data-id=rename]'); pg.wait_for_timeout(500); pg.click('#tabs button[data-id=tpdf]'); pg.wait_for_timeout(500)
    check('coming back to the tab keeps the results', F.locator('#pRes table').count() > 0 or 'PDF' in F.locator('#pRes').inner_text())
    # ---- the Rename tab beside it still has its (shared) recipes box
    pg.click('#tabs button[data-id=rename]'); pg.wait_for_timeout(500)
    R = pg.frame_locator('iframe[data-part=otdr].on')
    R.locator('.rmode').first.select_option('custom'); pg.wait_for_timeout(300)
    check('the Rename tab inside EXFO Tools has the shared recipe note', 'One list for both kinds of rename' in R.locator('.cu').first.inner_text() or 'One list for both kinds of rename' in R.locator('main').inner_text(), '')
    # ---- phone width
    pg.set_viewport_size({'width': 390, 'height': 800}); pg.click('#tabs button[data-id=tpdf]'); pg.wait_for_timeout(600)
    sw = pg.evaluate("()=>document.documentElement.scrollWidth"); check('phone width: the page does not stick out sideways', sw <= 392, sw)
    check('no page or console errors', not [e for e in errs if 'AbortError' not in e], errs[:3])
    b.close()
print('\nall checks passed' if not fails else '\n%d CHECK(S) FAILED' % fails)
sys.exit(1 if fails else 0)
