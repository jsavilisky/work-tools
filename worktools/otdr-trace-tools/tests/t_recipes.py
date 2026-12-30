"""OTDR Trace Tools 2.11: Rename recipes are ONE list for trace fields and PDF fields.  Run:  python3 otdr-trace-tools/tests/t_recipes.py
Every file is made up: the traces come from the generator in trace-pdf/tests (nothing real), the PDFs are made with reportlab.
What it proves: the two older lists are merged once and left as they were; a name used in both lists gets (trace) or (PDF); a recipe made for the other kind keeps every
spot, fills the ones whose field is there (also under its other name) and leaves the rest empty to pick; nothing is previewed, saved or renamed while a spot is empty;
Find fields fills in the spots a recipe left empty; saving over a name used by the other kind keeps both."""
import base64, glob, io, json, os, re, sys, tempfile
from playwright.sync_api import sync_playwright
from reportlab.pdfgen import canvas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(ROOT)), 'trace-pdf', 'tests'))
sys.dont_write_bytecode = True
import gen_traces
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
FILE = sorted(glob.glob(ROOT + '/OTDR_Trace_Tools_v*.html'), key=vkey)[-1]
HTML = open(FILE, encoding='utf-8').read()
fails = 0
def check(*a):
    global fails
    a = list(a) + [''] * (3 - len(a))
    ok, what, extra = (a[0], a[1], a[2]) if isinstance(a[0], bool) else (a[1], a[0], a[2])
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:700]), flush=True)
    if not ok: fails += 1

TMP = tempfile.mkdtemp()
gen_traces.main(os.path.join(TMP, 'tr'))

def pdf(cable, fiber):
    b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(595, 842)); y = 800
    c.drawString(40, y, 'OTDR Report'); y -= 20; c.drawString(40, y, 'General Information'); y -= 20
    for lab, v in (('Cable ID', cable), ('Fiber ID', fiber), ('Test date', '12/09/2026'), ('Test time', '09:00:00 AM')):
        c.drawString(40, y, f'{lab}: {v}'); y -= 20
    c.showPage(); c.save(); return b.getvalue()

D = 'rtree'
FILES = [('cab/' + n, open(os.path.join(TMP, 'tr', n), 'rb').read()) for n in ('good_Pass.trc', 'bad_Fail.trc', 'instrument.sor')] + [
    ('pdfs/c1_1.pdf', pdf('39260003001-R133-C0001', 'connector1')), ('pdfs/c1_2.pdf', pdf('39260003001-R133-C0001', 'connector2'))]
PUT = """async([dir,path,b64])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const ps=path.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});
  const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<u.length;i++)u[i]=bin.charCodeAt(i);const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(u);await w.close()}"""
CLEAR = """async(names)=>{const r=await navigator.storage.getDirectory();for(const n of names){try{await r.removeEntry(n,{recursive:true})}catch(e){}await r.getDirectoryHandle(n,{create:true})}}"""
SNAP = """async(name)=>{const out={};let d=await navigator.storage.getDirectory();try{d=await d.getDirectoryHandle(name)}catch{return out}const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory')await w(h,p+n+'/');else out[p+n]=(await h.getFile()).size}};await w(d,'');return out}"""

TRACE_OLD = {'Plain': {'s': [{'f': 'Cable ID', 'sep': '_'}, {'f': 'Fiber ID', 'sep': ''}], 'df': 'iso', 'em': 'skip', 'du': 'num', 'dash': 'drop'},
             'Same name': {'s': [{'f': 'Cable ID', 'sep': '-'}, {'f': 'Job ID', 'sep': ''}], 'df': 'iso', 'em': 'skip', 'du': 'num', 'dash': 'drop'},
             'Subfolder pair': {'s': [{'f': 'Subfolder name', 'sep': '_'}, {'f': 'Cable ID', 'sep': ''}], 'df': 'iso', 'em': 'skip', 'du': 'num', 'dash': 'drop'}}
PDF_OLD = {'Same name': {'s': [{'f': 'Cable ID', 'sep': '_'}, {'f': 'Fiber ID', 'sep': ''}], 'df': 'us', 'em': 'omit', 'du': 'skip', 'dash': 'keep'},
           'PDF only': {'s': [{'f': 'Subfolder (cable ID)', 'sep': '_'}, {'f': 'PDF file name', 'sep': '_'}, {'f': 'Cable ID', 'sep': ''}], 'df': 'iso', 'em': 'skip', 'du': 'skip', 'dash': 'keep'}}

PROMPT = ['']
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 1000}); pg = ctx.new_page(); errs = []; asked = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    def on_dialog(d):
        if d.type == 'prompt': asked.append(d.message); d.accept(PROMPT[0])
        else: d.accept()
    pg.on('dialog', on_dialog)
    pg.route('http://localhost/otdr.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.route('http://localhost/formats/index.json', lambda r: r.fulfill(body='{"formats":[]}', content_type='application/json'))
    pg.add_init_script("window.showDirectoryPicker=async()=>{let d=await navigator.storage.getDirectory();return d.getDirectoryHandle('%s',{create:true})}" % D)
    pg.goto('http://localhost/otdr.html'); pg.wait_for_timeout(500); errs.clear()
    def panel(): return pg.locator('main > div:visible section').first
    def ls(k): return pg.evaluate("k=>JSON.parse(localStorage.getItem(k))", k)
    def fresh(old_trace=TRACE_OLD, old_pdf=PDF_OLD):
        pg.evaluate(CLEAR, [D])
        for path, data in FILES: pg.evaluate(PUT, [D, path, base64.b64encode(data).decode()])
        pg.evaluate("([t,d])=>{localStorage.clear();if(t)localStorage.setItem('otdr.recipes',JSON.stringify(t));if(d)localStorage.setItem('ftk.recipes',JSON.stringify(d))}", [old_trace, old_pdf])
        pg.reload(); pg.wait_for_timeout(500)
        pg.locator('#tabs button[data-t=rename]').click(); pg.wait_for_timeout(300)
    def mode(m): panel().locator('.rmode').select_option(m); pg.wait_for_timeout(200)
    def names(): return panel().locator('.rc option').all_inner_texts()
    def load(n): panel().locator('.rc').select_option(n); panel().locator('.rload').click(); pg.wait_for_timeout(200)
    def spots(): return panel().locator('.slots .sf').evaluate_all("els=>els.map(e=>e.value)")
    def spot_texts(): return panel().locator('.slots .sf').evaluate_all("els=>els.map(e=>e.options[e.selectedIndex].text)")
    def log(): return panel().locator('.log').inner_text()
    def clrlog(): pg.evaluate("()=>{document.querySelector('main > div:not([hidden]) .log').textContent=''}")
    def preview():
        clrlog(); panel().locator('.pv').click()
        pg.wait_for_function("()=>/Preview done|first\\.|Choose|Tick/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(300)
        return panel().locator('.rep').inner_text()
    def pick_folder():
        panel().locator('.pkSrc').click(); pg.wait_for_function("(n)=>document.querySelector('main > div:not([hidden]) .srcName').textContent===n", arg=D)

    # ================= 1. the two older lists become one =================
    fresh(); mode('custom')
    check('one list holds both kinds; a name that was in both gets (trace) or (PDF)', names() == ['PDF only', 'Plain', 'Same name (PDF)', 'Same name (trace)', 'Subfolder pair'], names())
    check('the older two lists were left as they were', ls('otdr.recipes') == TRACE_OLD and ls('ftk.recipes') == PDF_OLD)
    allr = ls('otdr.recipes.all')
    check('each recipe remembers its kind', allr['Plain']['k'] == 'trace' and allr['PDF only']['k'] == 'pdf' and allr['Same name (PDF)']['k'] == 'pdf' and allr['Same name (trace)']['k'] == 'trace', {n: r['k'] for n, r in allr.items()})
    mode('pdf')
    check('the same list shows in PDF mode', names() == ['PDF only', 'Plain', 'Same name (PDF)', 'Same name (trace)', 'Subfolder pair'], names())
    pg.evaluate("()=>{const t=JSON.parse(localStorage.getItem('otdr.recipes'));t['Late addition']={s:[{f:'Cable ID',sep:''}],df:'iso',em:'skip',du:'num',dash:'drop'};localStorage.setItem('otdr.recipes',JSON.stringify(t))}")
    pg.reload(); pg.wait_for_timeout(500); pg.locator('#tabs button[data-t=rename]').click(); mode('custom')
    check('the older lists are brought in once only (a later change to them is not copied)', 'Late addition' not in names(), names())

    # ================= 2. no older recipes at all =================
    fresh({}, {}); mode('custom')
    check('with nothing saved the list says so', names() == ['(no recipes saved)'], names())
    check('and the shared list is empty, not missing', ls('otdr.recipes.all') == {})

    # ================= 3. a trace recipe in trace mode (same kind) =================
    fresh(); mode('custom'); pick_folder()
    load('Plain')
    check('same kind: spots and separators come back as saved', spots() == ['Cable ID', 'Fiber ID'] and panel().locator('.ss').first.input_value() == '_', spots())
    check('same kind: nothing is left empty', 'Left empty' not in log())
    load('Same name (PDF)')
    check('a PDF recipe in trace mode: Cable ID and Fiber ID are fields of trace files too, so both spots are filled', spots() == ['Cable ID', 'Fiber ID'], spots())
    check('and its date style, empty-field and name choices came with it', panel().locator('.df').input_value() == 'us' and panel().locator('.em').input_value() == 'omit' and panel().locator('.du').input_value() == 'skip' and panel().locator('.dash').input_value() == 'keep')

    # ================= 4. a PDF recipe in trace mode: keep the spot, ask to pick =================
    clrlog(); load('PDF only')
    check('"Subfolder (cable ID)" is the same thing as "Subfolder name", so that spot is filled', spots()[0] == 'Subfolder name', spots())
    check('"PDF file name" is not a trace field: the spot is kept and empty', len(spots()) == 3 and spots()[1] == '' and spots()[2] == 'Cable ID', spots())
    check('the empty spot asks to pick and says what the recipe had', 'Pick a field' in spot_texts()[1] and 'PDF file name' in spot_texts()[1], spot_texts())
    check('the log says which spot was left empty', 'Left empty for you to pick: spot 2' in log() and 'PDF file name' in log(), log())
    check('the separators of every spot are kept', panel().locator('.ss').count() == 2 and panel().locator('.ss').nth(0).input_value() == '_' and panel().locator('.ss').nth(1).input_value() == '_')
    check('the example line asks for a pick instead of showing a wrong name', 'Pick a field for the empty spot' in panel().locator('.ex').inner_text(), panel().locator('.ex').inner_text())
    before = pg.evaluate(SNAP, D)
    rep = preview()
    check('preview stops and names the empty spot', 'Pick a field for spot 2 first.' in log() and rep.strip() == '', (log(), rep))
    clrlog(); panel().locator('.go').click(); pg.wait_for_timeout(500)
    check('Rename now stops the same way and changes nothing', 'Pick a field for spot 2 first.' in log() and pg.evaluate(SNAP, D) == before, log())
    clrlog(); panel().locator('.rsave').click(); pg.wait_for_timeout(300)
    check('a recipe with an empty spot cannot be saved, and no name is asked for', 'Pick a field for every spot before you save the recipe.' in log() and not asked, (log(), asked))
    panel().locator('.slots .sf').nth(1).select_option('Fiber ID'); pg.wait_for_timeout(100)
    check('picking a field fills the spot', spots() == ['Subfolder name', 'Fiber ID', 'Cable ID'], spots())
    rep = preview()
    check('now the preview works with the picked field', 'cab_connector1_39260000001.trc' in rep and 'cab_connector2_39260000002.trc' in rep and 'cab_connector5_39260000005.sor' in rep, rep[:600])
    check('nothing was renamed by a preview', pg.evaluate(SNAP, D) == before)

    # ================= 5. saving: same name for the other kind keeps both =================
    PROMPT[0] = 'PDF only'; asked.clear(); panel().locator('.rsave').click(); pg.wait_for_timeout(300)
    n = names()
    check('saving a trace recipe under a name a PDF recipe has: both keep it, with (trace) and (PDF) after it', 'PDF only (PDF)' in n and 'PDF only (trace)' in n and 'PDF only' not in n, n)
    allr = ls('otdr.recipes.all')
    check('the old PDF recipe is untouched and the new one is the trace kind', allr['PDF only (PDF)']['k'] == 'pdf' and [x['f'] for x in allr['PDF only (PDF)']['s']] == ['Subfolder (cable ID)', 'PDF file name', 'Cable ID']
          and allr['PDF only (trace)']['k'] == 'trace' and [x['f'] for x in allr['PDF only (trace)']['s']] == ['Subfolder name', 'Fiber ID', 'Cable ID'], allr)
    check('the saved recipe is selected and a line says so', panel().locator('.rc').input_value() == 'PDF only (trace)' and 'saved' in log())
    PROMPT[0] = 'Plain'; panel().locator('.rsave').click(); pg.wait_for_timeout(300)
    check('saving under a name of the same kind replaces it, as before (no suffix)', 'Plain (trace)' not in names() and [x['f'] for x in ls('otdr.recipes.all')['Plain']['s']] == ['Subfolder name', 'Fiber ID', 'Cable ID'], names())
    PROMPT[0] = 'Brand new'; panel().locator('.rsave').click(); pg.wait_for_timeout(300)
    check('a new name is saved as it is', 'Brand new' in names() and ls('otdr.recipes.all')['Brand new']['k'] == 'trace', names())
    PROMPT[0] = '   '; n0 = len(names()); panel().locator('.rsave').click(); pg.wait_for_timeout(300)
    check('a blank name saves nothing', len(names()) == n0)
    panel().locator('.rc').select_option('Brand new'); panel().locator('.rdel').click(); pg.wait_for_timeout(200)
    check('delete removes it from the one list', 'Brand new' not in names() and 'Brand new' not in ls('otdr.recipes.all'), names())

    # ================= 6. PDF mode: a trace recipe before and after Find fields =================
    fresh(); mode('pdf'); pick_folder()
    load('Plain')
    check('before Find fields the PDF fields are not known: both spots are kept and empty', spots() == ['', ''] and 'Cable ID' in spot_texts()[0] and 'Fiber ID' in spot_texts()[1], (spots(), spot_texts()))
    check('the log tells you to click Find fields', 'Click “Find fields” first' in log(), log())
    rep = preview()
    check('preview asks for Find fields first', 'Click “Find fields”, then pick a field for spot 1, 2 first.' in log(), log())
    clrlog(); panel().locator('.rfind').click()
    pg.wait_for_function("()=>/fields found/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(300)
    check('Find fields fills in the spots the recipe had left empty', spots() == ['Cable ID', 'Fiber ID'], spots())
    check('and says how many', '2 empty spots were filled in from the recipe' in log(), log())
    rep = preview()
    check('the PDF preview then uses them', '39260003001-R133-C0001_connector1.pdf' in rep and '39260003001-R133-C0001_connector2.pdf' in rep, rep[:500])
    load('Subfolder pair')
    check('"Subfolder name" is filled at once in PDF mode as "Subfolder (cable ID)"; Cable ID is a PDF field', spots() == ['Subfolder (cable ID)', 'Cable ID'], spots())
    load('PDF only')
    check('a PDF recipe in PDF mode comes back exactly as saved', spots() == ['Subfolder (cable ID)', 'PDF file name', 'Cable ID'], spots())

    # ================= 7. the two kinds of spots stay separate while you switch =================
    mode('custom'); pg.wait_for_timeout(200)
    check('switching to trace fields shows the trace spots again, not the PDF ones', 'PDF file name' not in spots(), spots())

    check('no page errors', not errs, errs[:3])
    b.close()
print('\nall checks passed' if not fails else '\n%d CHECK(S) FAILED' % fails)
sys.exit(1 if fails else 0)
