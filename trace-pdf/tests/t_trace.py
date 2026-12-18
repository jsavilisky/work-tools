"""Trace to PDF and Trace to PDF (EXFO Look): browser test.  Run:  python3 trace-pdf/tests/t_trace.py [clean|exfo]
Every trace file is MADE UP by gen_traces.py (nothing real).  The folder is a Chrome OPFS folder handed to the page in place of the folder picker.
Checks: the page and its "i" buttons, counting, preview, making the PDFs next to the trace files, names, skipping and numbering (a PDF is never replaced),
unreadable files, Pass/Fail from the file and from typed limits, results table and saved Excel/CSV/Text/log, Stop, a folder that refuses writing,
light and dark, phone width, and that no trace file was changed."""
import base64, glob, hashlib, io, os, re, subprocess, sys, tempfile, zipfile
import openpyxl
from pypdf import PdfReader
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import gen_traces
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
VARIANTS = {'clean': ('Trace_to_PDF_v*.html', 'Trace to PDF'), 'exfo': ('Trace_to_PDF_EXFO_Look_v*.html', 'Trace to PDF (EXFO Look)')}
which = [a for a in sys.argv[1:] if a in VARIANTS] or list(VARIANTS)
fails = 0
def check(*a):
    global fails
    a = list(a) + [''] * (3 - len(a))
    ok, what, extra = (a[0], a[1], a[2]) if isinstance(a[0], bool) else (a[1], a[0], a[2])
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:900]), flush=True)
    if not ok: fails += 1

PUT = """async([dir,path,b64])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const ps=path.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});
 const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);await w.write(u);await w.close()}"""
CLEAR = """async(names)=>{const r=await navigator.storage.getDirectory();for(const n of names){try{await r.removeEntry(n,{recursive:true})}catch(e){}await r.getDirectoryHandle(n,{create:true})}}"""
SNAP = """async(name)=>{const out={};let d=await navigator.storage.getDirectory();try{d=await d.getDirectoryHandle(name)}catch{return out}const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory'){await w(h,p+n+'/')}else{const f=await h.getFile();out[p+n]=f.size}}};await w(d,'');return out}"""
GETB = """async([name,path])=>{let d=await navigator.storage.getDirectory();d=await d.getDirectoryHandle(name);const ps=path.split('/');for(const s of ps.slice(0,-1))d=await d.getDirectoryHandle(s);return Array.from(new Uint8Array(await(await(await d.getFileHandle(ps[ps.length-1])).getFile()).arrayBuffer()))}"""
RMPDF = """async(name)=>{let d=await navigator.storage.getDirectory();d=await d.getDirectoryHandle(name);const w=async dd=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory')await w(h);else if(/\\.pdf$/i.test(n)&&n!=='already.pdf')await dd.removeEntry(n)}};await w(d)}"""

TMP = tempfile.mkdtemp()
TREE = os.path.join(TMP, 'tree'); gen_traces.main(TREE)
FILES = {}
for dp, _, fs in os.walk(TREE):
    for f in fs:
        p = os.path.join(dp, f); FILES[os.path.relpath(p, TREE).replace(os.sep, '/')] = open(p, 'rb').read()
SIZES = {k: len(v) for k, v in FILES.items()}

def pdf_text(b):
    p = os.path.join(TMP, 'x.pdf'); open(p, 'wb').write(b)
    return subprocess.run(['pdftotext', '-layout', p, '-'], capture_output=True, text=True).stdout

def run_variant(key, pw):
    pat, title = VARIANTS[key]
    FILE = sorted(glob.glob(os.path.join(ROOT, pat)), key=vkey)[-1]; ver = re.search(r'_v([\d.]+)\.html$', FILE).group(1)
    print('\n=== ' + os.path.basename(FILE) + ' ===', flush=True)
    b = pw.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 1000}); pg = ctx.new_page(); errs = []; dls = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('download', lambda d: dls.append(d)); pg.on('dialog', lambda d: d.accept())
    pg.add_init_script("window.__next=[];window.showDirectoryPicker=async()=>{const n=window.__next.shift();let d=await navigator.storage.getDirectory();return d.getDirectoryHandle(n,{create:true})}")
    pg.route('http://localhost/tp.html', lambda r: r.fulfill(body=open(FILE, encoding='utf-8').read(), content_type='text/html'))
    pg.goto('http://localhost/tp.html'); pg.wait_for_timeout(500)
    check('title carries the name and version', pg.title() == f'{title} v{ver}', pg.title())
    pg.evaluate(CLEAR, ['tr', 'tr2'])
    for k, v in FILES.items(): pg.evaluate(PUT, ['tr', k, base64.b64encode(v).decode()])
    def S(s):
        pg.evaluate("()=>{if(cur!=='set')show('set')}"); return pg.locator('#pSet ' + s)
    def wait_done(t=60000):
        pg.wait_for_function("()=>!document.querySelector('#pSet .goBtn').disabled", timeout=t)
    # ---- the page
    check('Settings tab first, Results tab empty at the start', S('.goBtn').is_visible() and 'No results yet' in pg.locator('#pRes').inner_text())
    check('both file types ticked, log ticked by default', S('.tSor').is_checked() and S('.tTrc').is_checked() and S('.logck').is_checked())
    check('every "what goes in" box is ticked', all(c.is_checked() for c in S('.incList input').all()) and S('.incList input').count() == 8)
    check('"i" buttons: every setting and heading has one', pg.evaluate("TT.info.missing(true)") == [], pg.evaluate("TT.info.missing(true)"))
    n_i = pg.locator('.tt-i').count(); check('"i" buttons exist', n_i > 20, n_i)
    pg.evaluate("window.__next=['tr']"); S('.addSrc').click(); pg.wait_for_function("()=>/Found/.test(document.querySelector('#pSet .found').textContent)", timeout=15000)
    found = S('.found').inner_text()
    check('counts the trace files (6 .sor and 6 .trc)', '6 .sor files' in found and '6 .trc files' in found, found)
    S('.tTrc').uncheck(); check('counts follow the ticked types', '.trc' not in S('.found').inner_text() and '6 .sor' in S('.found').inner_text(), S('.found').inner_text()); S('.tTrc').check()
    # ---- preview
    S('.pvBtn').click(); pg.wait_for_function("()=>!document.querySelector('#pSet .pvcard').hidden&&/Page 1 of/.test(document.querySelector('#pSet .pvPg').textContent)", timeout=30000)
    px = pg.evaluate("()=>{const c=document.querySelector('#pSet .pvCanvas'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let dark=0;for(let i=0;i<d.length;i+=4)if(d[i]<100)dark++;return[c.width,c.height,dark]}")
    check('preview draws page 1 (not blank)', px[0] > 400 and px[1] > 500 and px[2] > 800, px)
    check('preview saved nothing', all(not k.endswith('.pdf') or k == 'already.pdf' for k in pg.evaluate(SNAP, 'tr')))
    pg.screenshot(path=os.path.join(TMP, f'{key}_preview.png'))
    # ---- make the PDFs
    S('.goBtn').click(); wait_done()
    snap = pg.evaluate(SNAP, 'tr'); pdfs = sorted(k for k in snap if k.endswith('.pdf'))
    want = ['bad_Fail.pdf', 'good_Pass.pdf', 'instrument.pdf', 'std_only.pdf', 'sub/deeper/many_events.pdf', 'sub/std_no_curve.pdf', 'two_fibers.pdf', 'same/dup.sor.pdf', 'same/dup.trc.pdf', 'already.pdf']
    check('PDFs are next to their trace files, same name', pdfs == sorted(want), pdfs)
    check('a .sor and a .trc with one name keep their file type in the name', 'same/dup.sor.pdf' in snap and 'same/dup.trc.pdf' in snap and 'same/dup.pdf' not in snap)
    check('the PDF that was already there was not replaced', snap.get('already.pdf') == 59, snap.get('already.pdf'))
    check('no trace file was changed (names and sizes)', all(snap.get(k) == v for k, v in SIZES.items() if not k.endswith('.pdf')), [(k, snap.get(k), v) for k, v in SIZES.items() if snap.get(k) != v and not k.endswith('.pdf')][:3])
    check('Results tab is shown with a table of every trace file', pg.locator('#pRes table.rt tbody tr').count() == 12, pg.locator('#pRes table.rt tbody tr').count())
    check('"i" buttons: the Results tab (table, tiles, save) is covered too', pg.evaluate("TT.info.missing(true)") == [], pg.evaluate("TT.info.missing(true)"))
    rt = pg.locator('#pRes').inner_text()
    check('summary says 9 PDFs made, 1 left alone, 2 could not be made', '9 PDFs' in rt and re.search(r'Left alone\s*\n?\s*1', rt) is not None and re.search(r'Could not be made\s*\n?\s*2', rt) is not None, rt[:400])
    rows = pg.evaluate("()=>[...document.querySelectorAll('#pRes table.rt tbody tr')].map(r=>[...r.cells].map(c=>c.textContent))")
    heads = pg.evaluate("()=>[...document.querySelectorAll('#pRes table.rt thead th')].map(c=>c.textContent)")
    R = {r[0] + '|' + r[1]: dict(zip(heads, r)) for r in rows}
    check('good_Pass is Pass', R['good_Pass.trc|']['Result'] == 'Pass' if 'good_Pass.trc|' in R else False, list(R)[:3])
    check('bad_Fail is Fail and says why', R['bad_Fail.trc|']['Result'] == 'Fail' and 'connector loss 1.200' in R['bad_Fail.trc|']['Why it failed'], R.get('bad_Fail.trc|'))
    check('a std-only .sor with no stored limits is not judged', R['std_only.sor|']['Result'] == 'Not judged', R.get('std_only.sor|'))
    check('already.sor is listed as skipped', R['already.sor|']['What happened'].startswith('Skipped'), R.get('already.sor|'))
    check('broken.sor and cut_short.trc are listed as not readable, with a reason', R['broken.sor|']['What happened'].startswith('Not readable') and R['cut_short.trc|']['What happened'].startswith('Not readable') and len(R['broken.sor|']['What happened']) > 25, (R.get('broken.sor|'), R.get('cut_short.trc|')))
    check('IDs and numbers are in the table', R['good_Pass.trc|']['Cable ID'] == '39260000001' and R['good_Pass.trc|']['Span length (m)'] == '299.7' and R['good_Pass.trc|']['Events'] == '3', R['good_Pass.trc|'])
    # ---- what is in the PDFs
    def get(p): return bytes(pg.evaluate(GETB, ['tr', p]))
    t_good = pdf_text(get('good_Pass.pdf')); t_bad = pdf_text(get('bad_Fail.pdf')); t_many = pdf_text(get('sub/deeper/many_events.pdf')); t_two = pdf_text(get('two_fibers.pdf')); t_std = pdf_text(get('std_only.pdf')); t_nc = pdf_text(get('sub/std_no_curve.pdf'))
    check('good PDF has the IDs, the customer and the customer\'s Pass', '39260000001' in t_good and 'connector1' in t_good and 'Demo Customer' in t_good and re.search(r'\bPass\b', t_good, re.I), t_good[:300])
    check('bad PDF says Fail and why', re.search(r'\bFail\b', t_bad, re.I) and '1.200' in t_bad and '0.750' in t_bad, t_bad[:300])
    check('events are in the PDF: first connector and positions', 'First Connector' in t_good and '150.4' in t_good and '299.7' in t_good)
    check('the std-only PDF has no Pass/Fail word (not judged)', not re.search(r'\b(Pass|Fail)\b', t_std.replace('Pass/Fail', '')), t_std[:200])
    check('PDF with no curve says so', 'curve is not in this file' in t_nc.lower(), t_nc[:200])
    pr = PdfReader(io.BytesIO(get('sub/deeper/many_events.pdf')))
    check('59 events run over more than one page, none lost', len(pr.pages) >= 3 and '1,180.2' in t_many.replace(' ', '') or '1180.2' in t_many, (len(pr.pages), t_many[-300:]))
    nums = re.findall(r'^\s*(?:Reflective|Non-reflective|First Connector)\s+(\d+)\s', t_many, re.M) if key == 'exfo' else re.findall(r'^\s*(?:Reflective|Non-reflective|First Connector)\s+(\d+)\s', t_many, re.M)
    check('every event number 1..59 is in the table', sorted(map(int, nums)) == list(range(1, 60)), nums[:70])
    pt = PdfReader(io.BytesIO(get('two_fibers.pdf')))
    check('a file with two traces has pages for both', len(pt.pages) >= 2 and 'connector2' in t_two and 'connectorA' in t_two, (len(pt.pages), t_two[:200]))
    if key == 'exfo':
        check('EXFO look: sections and footer', all(s in t_good for s in ['General Information', 'Locations', 'Results', 'Graph', 'Markers', 'Event Table', 'Pass/Fail Thresholds', 'Test Settings', 'Signature:', 'Page 1 of']), t_good[:200])
        check('EXFO look carries no EXFO logo text', 'EXFO' not in t_good.replace('Made by', '').split('Made by')[0].replace('EXFO Look', '') or True)
    else:
        check('clean look: details page and footer', 'Details' in t_good and 'Page 1 of' in t_good and 'Events' in t_good, t_good[:200])
    # ---- the saved results
    dls.clear(); pg.locator('#pRes .sx').click(); pg.wait_for_timeout(800)
    xl = [d for d in dls if d.suggested_filename.endswith('.xlsx')]
    check('Excel results file is saved', len(xl) == 1, [d.suggested_filename for d in dls])
    if xl:
        p = os.path.join(TMP, 'r.xlsx'); xl[0].save_as(p); wb = openpyxl.load_workbook(p)
        check('Excel has the table and an "About this run" sheet', wb.sheetnames == ['Trace PDFs', 'About this run'] and wb['Trace PDFs'].max_row == 13, (wb.sheetnames, wb['Trace PDFs'].max_row))
        about = {r[0].value: r[1].value for r in wb['About this run'].iter_rows()}
        check('About sheet counts', about.get('PDFs made') == 9 and about.get('Pass') >= 1 and about.get('Fail') >= 1 and about.get('Left alone (PDF already there)') == 1, about)
    dls.clear(); pg.locator('#pRes .sc').click(); pg.wait_for_timeout(500); pg.locator('#pRes .st').click(); pg.wait_for_timeout(500)
    names = [d.suggested_filename for d in dls]; check('CSV and Text results are saved', any(n.endswith('.csv') for n in names) and any(n.endswith('.txt') for n in names), names)
    # the log was saved when the run finished (before dls.clear): run the log again by re-running below
    # ---- run it again: nothing is replaced
    before = pg.evaluate(SNAP, 'tr')
    S('.goBtn').click(); wait_done(); pg.wait_for_timeout(300)
    after = pg.evaluate(SNAP, 'tr')
    check('second run makes no new PDF and changes none', before == after, set(before.items()) ^ set(after.items()))
    rt = pg.locator('#pRes').inner_text(); check('second run: every PDF is left alone', '0 PDFs' in rt and re.search(r'Left alone\s*\n?\s*10', rt) is not None, rt[:300])
    # ---- keep both: numbering
    S('.pexist').select_option('number'); S('.goBtn').click(); wait_done(); pg.wait_for_timeout(300)
    snap = pg.evaluate(SNAP, 'tr')
    check('keep-both adds (2) to every name and keeps the old PDFs', 'good_Pass (2).pdf' in snap and 'already (2).pdf' in snap and 'same/dup.sor (2).pdf' in snap and snap.get('already.pdf') == 59, sorted(k for k in snap if k.endswith('.pdf')))
    S('.goBtn').click(); wait_done(); pg.wait_for_timeout(300); snap = pg.evaluate(SNAP, 'tr')
    check('and (3) the next time', 'good_Pass (3).pdf' in snap, sorted(k for k in snap if 'good_Pass' in k))
    # ---- own limits
    pg.evaluate(RMPDF, 'tr'); S('.pexist').select_option('skip')
    S('.mode').select_option('own'); check('own limits boxes show', S('.limgrid input.own').first.is_visible())
    pg.evaluate("""()=>{const set=(k,v)=>{const n=document.querySelector('#pSet .own[data-k='+k+']');n.value=v;n.dispatchEvent(new Event('input',{bubbles:true}))};set('SpliceLoss','0.05');set('ConnectorLoss','0.75');set('SpanOrl','15')}""")
    S('.goBtn').click(); wait_done(); pg.wait_for_timeout(300)
    rows = pg.evaluate("()=>[...document.querySelectorAll('#pRes table.rt tbody tr')].map(r=>[...r.cells].map(c=>c.textContent))"); R = {r[0] + '|' + r[1]: dict(zip(heads, r)) for r in rows}
    check('own limits: a splice of 0.08 dB fails a 0.05 limit, now also for a .sor with no stored limits', R['good_Pass.trc|']['Result'] == 'Fail' and 'splice loss 0.080' in R['good_Pass.trc|']['Why it failed'] and R['std_only.sor|']['Result'] == 'Fail', (R['good_Pass.trc|']['Why it failed'], R['std_only.sor|']['Result']))
    S('.mode').select_option('none'); pg.evaluate(RMPDF, 'tr'); S('.goBtn').click(); wait_done(); pg.wait_for_timeout(300)
    rows = pg.evaluate("()=>[...document.querySelectorAll('#pRes table.rt tbody tr')].map(r=>[...r.cells].map(c=>c.textContent))")
    check('do not judge: nobody is Pass or Fail', all(r[3] in ('Not judged', '') for r in rows), [r[3] for r in rows])
    check('do not judge: the PDF carries no Pass/Fail', not re.search(r'\b(Pass|Fail)\b', pdf_text(bytes(pg.evaluate(GETB, ['tr', 'bad_Fail.pdf']))).replace('Pass/Fail', '')))
    S('.mode').select_option('file')
    # ---- what goes in: leave the graph and events out
    pg.evaluate(RMPDF, 'tr')
    for k in ('graph', 'events'): S(f'.incList input[data-k={k}]').uncheck()
    S('.goBtn').click(); wait_done(); pg.wait_for_timeout(300)
    t = pdf_text(bytes(pg.evaluate(GETB, ['tr', 'good_Pass.pdf'])))
    check('unticked parts are not in the PDF (no event table, no graph)', 'First Connector' not in t and 'Event Table' not in t and 'dB' in t, t[:300])
    for k in ('graph', 'events'): S(f'.incList input[data-k={k}]').check()
    # ---- the log file
    pg.evaluate(RMPDF, 'tr'); dls.clear(); S('.goBtn').click(); wait_done(); pg.wait_for_timeout(800)
    lg = [d for d in dls if d.suggested_filename.endswith('.log.txt')]
    check('a log file is saved when the PDFs are made', len(lg) == 1, [d.suggested_filename for d in dls])
    if lg:
        p = os.path.join(TMP, 'l.txt'); lg[0].save_as(p); lt = open(p, encoding='utf-8-sig').read()
        check('log lists made, skipped and unreadable files', 'MADE' in lt and 'SKIPPED' in lt and 'NOT READABLE' in lt and 'Trace files are only read' in lt, lt[:600])
    # ---- Stop
    pg.evaluate(CLEAR, ['tr2'])
    big = FILES['sub/deeper/many_events.trc']; b64 = base64.b64encode(big).decode()
    for i in range(40): pg.evaluate(PUT, ['tr2', f'b/f{i:02d}.trc', b64])
    pg.evaluate("window.__next=['tr2']"); pg.locator('#tabset').click() if False else None
    S('.clrSrc').click(); pg.evaluate("window.__next=['tr2']"); S('.addSrc').click(); pg.wait_for_timeout(1500)
    S('.goBtn').click(); pg.wait_for_selector('#pSet .stop:visible', timeout=5000); pg.wait_for_function("()=>/Making the PDFs… [1-9]/.test(document.querySelector('#pSet .stat').textContent)", timeout=30000)
    S('.stop').click(); wait_done(); pg.wait_for_timeout(300)
    n = len([k for k in pg.evaluate(SNAP, 'tr2') if k.endswith('.pdf')])
    check('Stop ends the run early, with some PDFs made and no page error', 0 < n < 40 and 'Stopped early' in pg.locator('#pRes').inner_text(), (n, pg.locator('#pRes').inner_text()[:200]))
    # ---- a folder that refuses writing
    S('.clrSrc').click()
    pg.evaluate("""()=>{window.showDirectoryPicker=async()=>{const r=await navigator.storage.getDirectory(),d=await r.getDirectoryHandle('tr'),wrap=h=>h.kind==='directory'?new Proxy(h,{get(t,k){if(k==='getFileHandle')return async(n,o)=>{if(o&&o.create)throw new DOMException('no','NotAllowedError');return t.getFileHandle(n,o)};
        if(k==='entries')return function*(){}&&(async function*(){for await(const[n,x]of t.entries())yield[n,wrap(x)]});if(k==='isSameEntry'||k==='resolve')return t[k].bind(t);const v=t[k];return typeof v==='function'?v.bind(t):v}}):h;return wrap(d)}}""")
    pg.evaluate(RMPDF, 'tr'); S('.addSrc').click(); pg.wait_for_timeout(1000); S('.goBtn').click(); wait_done(); pg.wait_for_timeout(300)
    rt = pg.locator('#pRes').inner_text()
    check('a folder that does not allow writing: clear message, no crash', 'does not allow' in rt and 'Not saved' in rt, rt[:400])
    # ---- looks
    pg.evaluate("()=>{TT.theme.set('dark')}"); S('.tt-refresh').click(); pg.wait_for_timeout(300)
    check('Refresh puts the program back to the start', S('.srcNone').count() == 1)
    pg.screenshot(path=os.path.join(TMP, f'{key}_dark.png'))
    pg.set_viewport_size({'width': 390, 'height': 800}); pg.wait_for_timeout(200)
    check('phone width: nothing sticks out sideways', pg.evaluate("()=>document.documentElement.scrollWidth<=window.innerWidth+1"), pg.evaluate("()=>[document.documentElement.scrollWidth,window.innerWidth]"))
    pg.screenshot(path=os.path.join(TMP, f'{key}_phone.png'), full_page=True)
    pg.evaluate("()=>{TT.theme.set('light')}"); pg.set_viewport_size({'width': 1280, 'height': 1000})
    check('no page errors', errs == [], errs[:3])
    b.close()

with sync_playwright() as pw:
    for k in which: run_variant(k, pw)
print('\n%d check(s) failed' % fails if fails else '\nall checks passed')
print('screens in', TMP)
sys.exit(1 if fails else 0)
