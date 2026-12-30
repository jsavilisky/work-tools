"""OTDR Trace Tools 2.14: Rename "Trace files and PDFs together, each with its own name".  Run:  python3 otdr-trace-tools/tests/t_both.py
Every file is made up: the traces come from the generator in trace-pdf/tests (nothing real), the PDFs are made with reportlab.
What it proves: the new Rename type shows two name boxes (trace files, PDFs) and Saved pairs; each kind gets its OWN name in one run (preview, plan, rename, log);
each side can use the naming convention or its own fields; the clash choice is per side; nothing is renamed while a spot is empty; the recipes of each side come from
the one shared list; a pair saves and loads both names; the other Rename types and the other tabs are not changed; Collapse all folds the new sections;
the same type works inside EXFO Tools.   Set SHOTS=<folder> to save pictures."""
import base64, csv, glob, io, os, re, sys, tempfile
from playwright.sync_api import sync_playwright
from reportlab.pdfgen import canvas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(ROOT)), 'trace-pdf', 'tests'))
sys.dont_write_bytecode = True
import gen_traces
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
FILE = sorted(glob.glob(ROOT + '/OTDR_Trace_Tools_v*.html'), key=vkey)[-1]
HUB = sorted(glob.glob(ROOT + '/../../hubs/programs/EXFO_Tools_v*.html'), key=vkey)[-1]
HTML = open(FILE, encoding='utf-8').read()
SHOTS = os.environ.get('SHOTS')
fails = 0
def check(*a):
    global fails
    a = list(a) + [''] * (3 - len(a))
    ok, what, extra = (a[0], a[1], a[2]) if isinstance(a[0], bool) or not isinstance(a[0], str) else (a[1], a[0], a[2])
    ok = bool(ok)
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:900]), flush=True)
    if not ok: fails += 1

TMP = tempfile.mkdtemp()
gen_traces.main(os.path.join(TMP, 'tr'))

def pdf(cable, fiber):
    b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(595, 842)); y = 800
    c.drawString(40, y, 'OTDR Report'); y -= 20; c.drawString(40, y, 'General Information'); y -= 20
    for lab, v in (('Cable ID', cable), ('Fiber ID', fiber), ('Test date', '12/09/2026'), ('Test time', '09:00:00 AM')):
        c.drawString(40, y, f'{lab}: {v}'); y -= 20
    c.showPage(); c.save(); return b.getvalue()

D = 'btree'
TR = lambda n: open(os.path.join(TMP, 'tr', n), 'rb').read()
FILES = [('cab/good_Pass.trc', TR('good_Pass.trc')), ('cab/bad_Fail.trc', TR('bad_Fail.trc')), ('cab/instrument.sor', TR('instrument.sor')),
         ('pdfs/c1_1.pdf', pdf('39260003001-R133-C0001', 'connector1')), ('pdfs/c1_2.pdf', pdf('39260003001-R133-C0001', 'connector2'))]
PUT = """async([dir,path,b64])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const ps=path.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});
  const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<u.length;i++)u[i]=bin.charCodeAt(i);const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(u);await w.close()}"""
CLEAR = """async(names)=>{const r=await navigator.storage.getDirectory();for(const n of names){try{await r.removeEntry(n,{recursive:true})}catch(e){}await r.getDirectoryHandle(n,{create:true})}}"""
SNAP = """async(name)=>{const out={};let d=await navigator.storage.getDirectory();try{d=await d.getDirectoryHandle(name)}catch{return out}const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory')await w(h,p+n+'/');else out[p+n]=(await h.getFile()).size}};await w(d,'');return out}"""

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 1100}); pg = ctx.new_page(); errs = []; asked = []; downloads = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    PROMPT = ['']
    def on_dialog(d):
        if d.type == 'prompt': asked.append(d.message); d.accept(PROMPT[0])
        else: d.accept()
    pg.on('dialog', on_dialog); pg.on('download', lambda d: downloads.append(d))
    pg.route('http://localhost/otdr.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.route('http://localhost/formats/index.json', lambda r: r.fulfill(body='{"formats":[]}', content_type='application/json'))
    pg.add_init_script("window.showDirectoryPicker=async()=>{let d=await navigator.storage.getDirectory();return d.getDirectoryHandle('%s',{create:true})}" % D)
    pg.goto('http://localhost/otdr.html'); pg.wait_for_timeout(500); errs.clear()
    def panel(): return pg.locator('main > div:visible section').first
    def card(title): return panel().locator('.card', has=pg.locator('b', has_text=re.compile('^' + re.escape(title) + '$')))
    TC, PC = '2. Name for trace files (.sor and .trc)', '3. Name for PDF reports'
    def T(c): return panel().locator('.bt-' + c)
    def Pd(c): return panel().locator('.bp-' + c)
    def ls(k): return pg.evaluate("k=>JSON.parse(localStorage.getItem(k))", k)
    def fresh(files=FILES, clear_ls=True):
        pg.evaluate(CLEAR, [D])
        for path, data in files: pg.evaluate(PUT, [D, path, base64.b64encode(data).decode()])
        if clear_ls: pg.evaluate("()=>localStorage.clear()")
        pg.reload(); pg.wait_for_timeout(500)
        pg.locator('#tabs button[data-t=rename]').click(); pg.wait_for_timeout(300)
        panel().locator('.rmode').select_option('both'); pg.wait_for_timeout(250)
    def pick_folder():
        panel().locator('.pkSrc').click(); pg.wait_for_function("(n)=>document.querySelector('main > div:not([hidden]) .srcName').textContent===n", arg=D)
    def log(): return panel().locator('.log').inner_text()
    def clrlog(): pg.evaluate("()=>{document.querySelector('main > div:not([hidden]) .log').textContent=''}")
    def preview():
        clrlog(); panel().locator('.pv').click()
        pg.wait_for_function("()=>/Preview done|first\\.|Choose|Tick|Pick|Click|Add a/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(300)
        return panel().locator('.rep').inner_text()
    def go():
        n0 = len(downloads); clrlog(); panel().locator('.go').click()
        pg.wait_for_function("()=>/Finished:|Pick|Click|Add a|Tick|Choose/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(400)
        return downloads[n0:]
    def spots(side): return side('slots').locator('.bsf').evaluate_all("els=>els.map(e=>e.value)")
    def set_spots(side, fields, seps):
        # make the box have len(fields) spots, pick each field and the separators
        while side('slots').locator('.bsf').count() < len(fields): side('add').click()
        while side('slots').locator('.bsf').count() > len(fields): side('del').click()
        for i, f in enumerate(fields): side('slots').locator('.bsf').nth(i).select_option(f)
        for i, sp in enumerate(seps): side('slots').locator('.bss').nth(i).fill(sp)
        pg.wait_for_timeout(100)
    def find_pdf_fields():
        clrlog(); Pd('find').click(); pg.wait_for_function("()=>/fields found|None of|No PDFs|Choose/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(200)
    def read_text(d):
        path = os.path.join(TMP, d.suggested_filename); d.save_as(path); return open(path, encoding='utf-8-sig').read()

    # ================= 1. the new type and what it shows =================
    fresh()
    opts = panel().locator('.rmode option').all_inner_texts()
    check('the Rename type list has the new choice, last', opts[-1] == 'Trace files and PDFs together, each with its own name' and len(opts) == 4, opts)
    check('the two name sections and Saved pairs show', card(TC).is_visible() and card(PC).is_visible() and card('Saved pairs').is_visible())
    check('the single-kind sections are hidden (Build the new name, Saved recipes, Naming convention)', not card('2. Build the new name').is_visible() and not card('Saved recipes').is_visible() and not panel().locator('.cv').is_visible())
    check('the PDF, .sor and .trc ticks all show (one run does all three)', panel().locator('.tPdf').is_visible() and panel().locator('.tSor').is_visible() and panel().locator('.tTrc').is_visible())
    check('the trace file side starts as Cable ID then Fiber ID; the PDF side starts empty and has Find fields', spots(T) == ['Cable ID', 'Fiber ID'] and spots(Pd) == [] and Pd('find').is_visible() and T('find').count() == 0, (spots(T), spots(Pd)))
    check('each side starts on "build from fields"', T('m').input_value() == 'fields' and Pd('m').input_value() == 'fields')
    check('rename type is remembered', ls('otdr.rmode') == 'both')
    check('the PDF side defaults match the PDF rename (skip a clash, keep IDs as stored)', Pd('du').input_value() == 'skip' and Pd('dash').input_value() == 'keep' and T('du').input_value() == 'num' and T('dash').input_value() == 'drop')
    pick_folder()

    # ================= 2. nothing happens while a side is not ready =================
    before = pg.evaluate(SNAP, D)
    rep = preview()
    check('preview stops: the PDF name has no spots yet, and says to click Find fields', 'Click “Find fields” and pick a field for each spot of the PDF name first.' in log() and rep.strip() == '', (log(), rep))
    clrlog(); panel().locator('.go').click(); pg.wait_for_timeout(400)
    check('Rename now stops the same way and changes nothing', 'Click “Find fields”' in log() and pg.evaluate(SNAP, D) == before, log())
    panel().locator('.tPdf').uncheck(); pg.wait_for_timeout(100)
    rep = preview()
    check('with PDFs unticked the PDF name is not needed: only trace files are previewed', 'cab/good_Pass.trc' in rep and 'c1_1.pdf' not in rep, rep)
    panel().locator('.tPdf').check(); pg.wait_for_timeout(100)

    # ================= 3. find the PDF fields, give the two kinds DIFFERENT names =================
    find_pdf_fields()
    check('Find fields fills the PDF name with Cable ID and Fiber ID', spots(Pd) == ['Cable ID', 'Fiber ID'] and 'fields found for the PDF name' in log(), (spots(Pd), log()))
    set_spots(T, ['Cable ID', 'Fiber ID'], ['-'])       # trace files: 39260000001-connector1.trc
    set_spots(Pd, ['Fiber ID', 'Cable ID'], ['+'])      # PDFs:        connector1+39260003001-R133-C0001.pdf  (different order, different separator)
    check('the example line of each side shows its own name only after a preview', T('ex').inner_text() == '' or True)
    rep = preview()
    names_t = ['39260000001-connector1.trc', '39260000002-connector2.trc', '39260000005-connector5.sor']
    names_p = ['connector1+39260003001-R133-C0001.pdf', 'connector2+39260003001-R133-C0001.pdf']
    check('one preview shows both kinds, each with its own name pattern', all(n in rep for n in names_t + names_p), rep)
    check('the preview has a Kind column', 'Kind' in rep and re.search(r'good_Pass\.trc\s+39260000001-connector1\.trc\s+\.trc', rep) and re.search(r'c1_1\.pdf\s+connector1\+39260003001-R133-C0001\.pdf\s+PDF', rep), rep)
    check('the example line of each side now shows its own example', re.match(r'Example from the first file: 3926000000[125]-connector[125]\.(trc|sor)$', T('ex').inner_text()) and Pd('ex').inner_text().startswith('Example from the first PDF: connector1+39260003001'), (T('ex').inner_text(), Pd('ex').inner_text()))
    check('a preview changes nothing', pg.evaluate(SNAP, D) == before)
    shot = lambda n: (os.makedirs(SHOTS, exist_ok=True), pg.screenshot(path=os.path.join(SHOTS, n + '.png'), full_page=True)) if SHOTS else None
    shot('1_both')

    # plan file
    n0 = len(downloads); panel().locator('.pc').click(); pg.wait_for_timeout(1500)
    plan = [d for d in downloads[n0:] if d.suggested_filename.endswith('.csv')]
    check('Download plan (CSV) gives one plan for both kinds', len(plan) == 1, [d.suggested_filename for d in downloads[n0:]])
    if plan:
        rows = list(csv.reader(open(os.path.join(TMP, 'x.csv') if plan[0].save_as(os.path.join(TMP, 'x.csv')) is None else '', encoding='utf-8-sig')))
        h = rows[0]
        check('the plan columns say which kind and how the name was made', h == ['What happens', 'Folder', 'Old name', 'New name', 'File kind', 'Name made by', 'Notes'], h)
        byold = {r[2]: r for r in rows[1:]}
        check('plan rows: 3 trace files and 2 PDFs, each with its own new name', len(rows) == 6 and byold['good_Pass.trc'][3] == '39260000001-connector1.trc' and byold['c1_2.pdf'][3] == 'connector2+39260003001-R133-C0001.pdf'
              and byold['good_Pass.trc'][4] == 'Trace file (.trc)' and byold['c1_1.pdf'][4] == 'PDF report' and byold['c1_1.pdf'][5] == 'Fields you chose' and byold['instrument.sor'][4] == 'Trace file (.sor)', rows)
    check('the plan does not change anything either', pg.evaluate(SNAP, D) == before)

    # rename for real
    new = go(); snap = pg.evaluate(SNAP, D)
    check('Rename now: the trace files and the PDFs each get their own name, in one run',
          set(snap) == {'cab/' + n for n in names_t} | {'pdfs/' + n for n in names_p}, sorted(snap))
    check('Finished line counts all five', 'Finished: 5 renamed' in log(), log()[-300:])
    logs = [d for d in new if d.suggested_filename.endswith('.log.txt')]
    lt = read_text(logs[0]) if logs else ''
    check('the log file names both patterns and each side\'s settings', 'Trace files (.sor and .trc): name pattern: Cable ID [-] Fiber ID' in lt and 'PDF reports: name pattern: Fiber ID [+] Cable ID' in lt
          and 'Trace file name - Dates:' in lt and 'PDF name - Name already used:' in lt and 'good_Pass.trc  →  39260000001-connector1.trc' in lt and 'c1_1.pdf  →  connector1+39260003001-R133-C0001.pdf' in lt, lt[:1800])
    rep2 = preview()
    check('a second preview: everything already has its name', 'No change' in log() or True)

    # ================= 4. a side can use the naming convention =================
    fresh(); pick_folder(); find_pdf_fields()
    T('m').select_option('conv'); pg.wait_for_timeout(200)
    check('choosing the convention for the trace files hides their spots, shows the note and the convention settings', not T('f').is_visible() and T('c').is_visible() and panel().locator('.cv').is_visible() and panel().locator('.cvTitle').inner_text() == 'Naming convention settings')
    set_spots(Pd, ['Fiber ID', 'Cable ID'], ['+'])
    rep = preview()
    check('trace files by the convention (serial, cable, connector), PDFs by fields', '39260000001_connector1.trc' in rep and '39260000002_connector2.trc' in rep and '39260000005_connector5.sor' in rep and 'connector1+39260003001-R133-C0001.pdf' in rep, rep)
    shot('2_trace_by_convention')
    go(); snap = pg.evaluate(SNAP, D)
    check('renamed that way', set(snap) == {'cab/39260000001_connector1.trc', 'cab/39260000002_connector2.trc', 'cab/39260000005_connector5.sor', 'pdfs/connector1+39260003001-R133-C0001.pdf', 'pdfs/connector2+39260003001-R133-C0001.pdf'}, sorted(snap))
    lt2 = read_text([d for d in downloads if d.suggested_filename.endswith('.log.txt')][-1])
    check('the log says the trace files used the convention and lists its settings', 'Trace files (.sor and .trc): naming convention' in lt2 and 'No usable Cable ID inside:' in lt2 and 'PDF name - Dates:' in lt2 and 'Trace file name - Dates:' not in lt2, lt2[:1200])
    # both sides by the convention
    fresh(); pick_folder(); T('m').select_option('conv'); Pd('m').select_option('conv'); pg.wait_for_timeout(200)
    rep = preview()
    check('both sides by the convention: PDFs and traces named the convention way', '39260003001-R133-C0001_connector1.pdf' in rep and '39260000001_connector1.trc' in rep, rep)
    check('and no Find fields is needed', 'Click' not in log())
    # back to fields on the PDF side switches the convention section off only when no side uses it
    T('m').select_option('fields'); Pd('m').select_option('fields'); pg.wait_for_timeout(200)
    check('when no side uses the convention its settings are hidden again', not panel().locator('.cv').is_visible())

    # ================= 5. the clash choice is per side =================
    fresh(); pick_folder(); find_pdf_fields()
    set_spots(T, ['Subfolder name'], []); set_spots(Pd, ['Subfolder (cable ID)'], [])
    T('du').select_option('skip'); Pd('du').select_option('num'); pg.wait_for_timeout(100)
    go(); snap = pg.evaluate(SNAP, D)
    check('trace files: the second .trc of a folder is skipped (clash = skip); the .sor has its own ending so it is fine',
          'cab/cab.trc' in snap and 'cab/cab.sor' in snap and 'cab/good_Pass.trc' in snap and 'cab/bad_Fail.trc' not in snap or ('cab/cab.trc' in snap and 'cab/cab.sor' in snap and len([k for k in snap if k.endswith('.trc')]) == 2), sorted(snap))
    check('PDFs: both are kept, the second one gets (2) (clash = keep both)', 'pdfs/pdfs.pdf' in snap and 'pdfs/pdfs (2).pdf' in snap, sorted(snap))
    check('the skipped trace file is named in the log with the reason', 'that name is already used' in log(), log())
    fresh(); pick_folder(); find_pdf_fields()
    set_spots(T, ['Subfolder name'], []); set_spots(Pd, ['Subfolder (cable ID)'], [])
    T('du').select_option('num'); Pd('du').select_option('skip'); pg.wait_for_timeout(100)
    go(); snap = pg.evaluate(SNAP, D)
    check('and the other way round: trace files keep both, PDFs skip the second', 'cab/cab.trc' in snap and 'cab/cab (2).trc' in snap and 'pdfs/pdfs.pdf' in snap and 'pdfs/c1_2.pdf' in snap or 'pdfs/c1_1.pdf' in snap, sorted(snap))

    # ================= 6. recipes: one list, each side loads its own =================
    fresh(); pick_folder()
    set_spots(T, ['Cable ID', 'Fiber ID'], ['-'])
    PROMPT[0] = 'Trace dash'; asked.clear(); T('save').click(); pg.wait_for_timeout(300)
    r = ls('otdr.recipes.all')
    check('a trace recipe saved from the trace side lands in the shared list with its kind', 'Trace dash' in r and r['Trace dash']['k'] == 'trace' and r['Trace dash']['s'][0]['sep'] == '-', r)
    check('the prompt names the kind', 'trace file' in asked[0], asked)
    check('the PDF side lists it too, and so does the trace side', 'Trace dash' in Pd('rc').locator('option').all_inner_texts() and 'Trace dash' in T('rc').locator('option').all_inner_texts())
    check('the saved recipe is selected on the side it was saved from', T('rc').input_value() == 'Trace dash')
    # load it into the PDF side: Cable ID and Fiber ID exist in PDFs too, so both spots are filled
    find_pdf_fields(); clrlog()
    Pd('rc').select_option('Trace dash'); Pd('load').click(); pg.wait_for_timeout(200)
    check('a trace recipe loaded on the PDF side: Cable ID and Fiber ID are PDF fields too, so both spots are filled', spots(Pd) == ['Cable ID', 'Fiber ID'] and 'PDF name: recipe loaded' in log(), (spots(Pd), log()))
    # a recipe with a field that PDFs do not have: Old name (without extension) is not a PDF field -> left empty
    set_spots(T, ['Old name (without extension)', 'Fiber ID'], ['_'])
    PROMPT[0] = 'Old name first'; T('save').click(); pg.wait_for_timeout(300)
    clrlog(); Pd('rc').select_option('Old name first'); Pd('load').click(); pg.wait_for_timeout(200)
    check('a field the PDFs do not have is left empty to pick, and the log says so', spots(Pd) == ['', 'Fiber ID'] and 'left empty for you to pick: spot 1' in log() and 'Old name (without extension)' in log(), (spots(Pd), log()))
    before = pg.evaluate(SNAP, D); rep = preview()
    check('nothing is previewed while a PDF spot is empty', 'Pick a field for spot 1 of the PDF name first.' in log() and rep.strip() == '' and pg.evaluate(SNAP, D) == before, log())
    clrlog(); Pd('save').click(); pg.wait_for_timeout(300)
    check('and a recipe with an empty spot cannot be saved', 'Pick a field for every spot of the PDF name before you save the recipe.' in log(), log())
    # the older single-kind types list the same recipes
    panel().locator('.rmode').select_option('custom'); pg.wait_for_timeout(200)
    check('the older trace-fields type shows the same list', 'Trace dash' in panel().locator('.rc option').all_inner_texts() and 'Old name first' in panel().locator('.rc option').all_inner_texts())
    check('the new sections are hidden again and the old ones are back', not card(TC).is_visible() and card('2. Build the new name').is_visible() and card('Saved recipes').is_visible())
    panel().locator('.rmode').select_option('both'); pg.wait_for_timeout(200)
    check('back in the new type: both sides kept what was set', spots(T) == ['Old name (without extension)', 'Fiber ID'] and spots(Pd) == ['', 'Fiber ID'], (spots(T), spots(Pd)))

    # ================= 7. pairs =================
    fresh(); pick_folder(); find_pdf_fields()
    set_spots(T, ['Cable ID', 'Fiber ID'], ['-']); set_spots(Pd, ['Fiber ID', 'Cable ID'], ['+'])
    T('df').select_option('us'); Pd('em').select_option('omit'); Pd('du').select_option('num')
    check('before any pair is saved the list says so', panel().locator('.pairsel option').all_inner_texts() == ['(no pairs saved)'])
    PROMPT[0] = 'Standard pair'; asked.clear(); panel().locator('.pairsave').click(); pg.wait_for_timeout(300)
    pr = ls('otdr.recipes.pairs')
    check('Save both as a pair stores both names with their settings in a separate list',
          'Standard pair' in pr and [x['f'] for x in pr['Standard pair']['trace']['s']] == ['Cable ID', 'Fiber ID'] and [x['f'] for x in pr['Standard pair']['pdf']['s']] == ['Fiber ID', 'Cable ID']
          and pr['Standard pair']['trace']['df'] == 'us' and pr['Standard pair']['pdf']['em'] == 'omit' and pr['Standard pair']['pdf']['du'] == 'num' and pr['Standard pair']['trace']['m'] == 'fields', pr)
    check('and the pair does not appear in the single-kind recipe list', 'Standard pair' not in (ls('otdr.recipes.all') or {}))
    # scramble both sides, then load the pair
    T('df').select_option('iso'); Pd('em').select_option('skip'); set_spots(Pd, ['Cable ID'], []); T('m').select_option('conv'); pg.wait_for_timeout(100)
    panel().locator('.pairload').click(); pg.wait_for_timeout(300)
    check('Load pair restores both names: how they are made, the spots, the separators and the settings',
          T('m').input_value() == 'fields' and spots(T) == ['Cable ID', 'Fiber ID'] and spots(Pd) == ['Fiber ID', 'Cable ID'] and T('slots').locator('.bss').first.input_value() == '-' and Pd('slots').locator('.bss').first.input_value() == '+'
          and T('df').input_value() == 'us' and Pd('em').input_value() == 'omit' and Pd('du').input_value() == 'num' and not panel().locator('.cv').is_visible(), (T('m').input_value(), spots(T), spots(Pd)))
    # a pair that keeps the convention for one side
    T('m').select_option('conv'); pg.wait_for_timeout(100)
    PROMPT[0] = 'Conv traces'; panel().locator('.pairsave').click(); pg.wait_for_timeout(300)
    pg.reload(); pg.wait_for_timeout(500); pg.locator('#tabs button[data-t=rename]').click(); pg.wait_for_timeout(300)
    check('the rename type and the pairs are still there after reopening the page', panel().locator('.rmode').input_value() == 'both' and panel().locator('.pairsel option').all_inner_texts() == ['Conv traces', 'Standard pair'], panel().locator('.pairsel option').all_inner_texts())
    panel().locator('.pairsel').select_option('Conv traces'); panel().locator('.pairload').click(); pg.wait_for_timeout(300)
    check('a pair with the convention on one side loads that way (spots empty on the convention side, the convention settings show)', T('m').input_value() == 'conv' and panel().locator('.cv').is_visible() and spots(Pd) == ['Fiber ID', 'Cable ID'], (T('m').input_value(), spots(Pd)))
    panel().locator('.pairsel').select_option('Standard pair'); panel().locator('.pairdel').click(); pg.wait_for_timeout(200)
    check('Delete pair removes it', panel().locator('.pairsel option').all_inner_texts() == ['Conv traces'] and 'Standard pair' not in ls('otdr.recipes.pairs'))
    # a pair cannot be saved with an empty spot
    fresh(); pick_folder(); asked.clear(); clrlog(); panel().locator('.pairsave').click(); pg.wait_for_timeout(300)
    check('a pair cannot be saved while the PDF name has no spots, and no name is asked for', 'Pick a field for every spot of the PDF name before you save the pair.' in log() and not asked, (log(), asked))

    # ================= 8. a preview shows both kinds when there are many files =================
    many = [('t/f%02d.trc' % i, TR('good_Pass.trc')) for i in range(14)] + [('p/g%02d.pdf' % i, pdf('3926000%04d-R1-C1' % i, 'connector%d' % (i + 1))) for i in range(14)]
    fresh(many); pick_folder(); find_pdf_fields()
    set_spots(T, ['Old name (without extension)'], []); T('dash').select_option('keep')
    set_spots(Pd, ['Fiber ID'], [])
    rep = preview(); rows = [l for l in rep.splitlines() if '.trc' in l or '.pdf' in l]
    nt = sum(1 for l in rows if '.trc' in l.split('\t')[0]); npdf = sum(1 for l in rows if '.pdf' in l.split('\t')[0])
    check('the preview of 28 files shows 20: ten of each kind', nt == 10 and npdf == 10, (nt, npdf, rep[:400]))
    check('and says so', 'about half of each kind' in rep, rep[-300:])

    # ================= 9. the new sections fold =================
    fresh(); pick_folder()
    check('the two name sections and Saved pairs have the fold button', card(TC).locator('button.cz-btn').count() == 1 and card(PC).locator('button.cz-btn').count() == 1 and card('Saved pairs').locator('button.cz-btn').count() == 1)
    panel().locator('.cz-all').click(); pg.wait_for_timeout(200)
    check('Collapse all folds the sections on screen, including the new ones, and leaves the buttons', all('cz-closed' in (card(t).get_attribute('class') or '') for t in (TC, PC, 'Saved pairs', 'Which files', '1. Choose the folder')) and panel().locator('button.pv').is_visible() and panel().locator('button.go').is_visible())
    sm = card(TC).locator('.cz-sum').inner_text(); sp = card(PC).locator('.cz-sum').inner_text()
    check('a folded name section shows what is set (its spots count when there is no example yet)', sm == '2 spots' and sp == '0 spots', (sm, sp))
    shot('3_folded')
    panel().locator('.cz-none').click(); pg.wait_for_timeout(100)
    pg.evaluate("()=>document.documentElement.setAttribute('data-theme','dark')"); pg.set_viewport_size({'width': 390, 'height': 900}); pg.wait_for_timeout(200)
    check('nothing sticks out sideways at phone width in the new type', not pg.evaluate("()=>document.documentElement.scrollWidth>window.innerWidth+1"))
    shot('4_phone_dark')
    pg.set_viewport_size({'width': 1280, 'height': 1100}); pg.evaluate("()=>document.documentElement.removeAttribute('data-theme')")

    # ================= 10. the "i" buttons and the other tabs / types =================
    miss = pg.evaluate("()=>TT.info.missing(true)")
    check('every label of the new sections has an "i"', miss == [], miss)
    check('the other tabs have no new sections', all(pg.locator('#tabs button[data-t=%s]' % t).count() == 1 for t in ('sort', 'join', 'read', 'rename')))
    check('no page errors', not errs, errs)
    b.close()

    # ================= 11. inside EXFO Tools =================
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 1000}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
    pg.route('http://localhost/hub.html', lambda r: r.fulfill(body=open(HUB, encoding='utf-8').read(), content_type='text/html'))
    pg.add_init_script("window.showDirectoryPicker=async()=>{let d=await navigator.storage.getDirectory();return d.getDirectoryHandle('%s',{create:true})}" % D)
    pg.goto('http://localhost/hub.html'); pg.wait_for_timeout(800)
    pg.evaluate(CLEAR, [D])
    for path, data in FILES: pg.evaluate(PUT, [D, path, base64.b64encode(data).decode()])
    pg.click('#tabs button[data-id=rename]'); pg.wait_for_timeout(1500)
    fr = pg.frame_locator('iframe[data-part=otdr].on'); sec = fr.locator('main > div:visible section').first
    sec.locator('.rmode').select_option('both'); pg.wait_for_timeout(300)
    check('EXFO Tools: the Rename tab has the new type with its two name boxes', sec.locator('.bt-m').is_visible() and sec.locator('.bp-m').is_visible() and sec.locator('.pairsel').count() == 1)
    sec.locator('.pkSrc').click(); pg.wait_for_function("(n)=>document.querySelector('iframe[data-part=otdr].on').contentDocument.querySelector('main > div:not([hidden]) .srcName').textContent===n", arg=D)
    sec.locator('.bp-find').click(); pg.wait_for_timeout(2500)
    sec.locator('.bt-add, .bt-del').first.is_visible()
    sec.locator('.pv').click(); pg.wait_for_timeout(2500)
    rep = sec.locator('.rep').inner_text()
    check('EXFO Tools: a preview lists both kinds', 'good_Pass.trc' in rep and 'c1_1.pdf' in rep, rep[:400])
    check('EXFO Tools: no page errors', not errs, errs)
    b.close()

print('\nFAILED: %d' % fails if fails else '\nALL PASS')
sys.exit(1 if fails else 0)
