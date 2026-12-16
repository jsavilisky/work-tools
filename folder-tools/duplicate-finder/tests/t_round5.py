"""Round 5 tests for Duplicate Finder: the result tabs and the Columns box (tick to leave a column out). Runs the real program in headless Chromium with a stand-in folder picker (the browser's private file system)
and compares what it did with expectations worked out in Python from how the files were built (not with the program's own code).
Usage:  python3 t_dup.py [path-to-program.html]"""
import base64, csv, hashlib, io, os, random, re, sys, time, openpyxl
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'programs', 'Duplicate_Finder_v2.5.html')
HTML = open(PROG, encoding='utf-8').read()
fails = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + ((' | ' + str(extra)[:900]) if (extra and not ok) else ''), flush=True)
    if not ok: fails.append(name)
sha = lambda b: hashlib.sha256(b).hexdigest()
rnd = random.Random(7)
blob = lambda n: bytes(rnd.getrandbits(8) for _ in range(n))

PUT = """async({root,files})=>{const r=await navigator.storage.getDirectory();let d=r;for(const s of root.split('/'))d=await d.getDirectoryHandle(s,{create:true});
for(const[p,b]of Object.entries(files)){const parts=p.split('/');let cur=d;for(const s of parts.slice(0,-1))cur=await cur.getDirectoryHandle(s,{create:true});const fh=await cur.getFileHandle(parts[parts.length-1],{create:true});const w=await fh.createWritable();await w.write(Uint8Array.from(atob(b),c=>c.charCodeAt(0)));await w.close()}}"""
SNAP = """async(root)=>{const out={};let d=await navigator.storage.getDirectory();try{for(const s of root.split('/'))d=await d.getDirectoryHandle(s)}catch{return out}
const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory'){out[p+n+'/']=['dir'];await w(h,p+n+'/')}else{const f=await h.getFile();out[p+n]=[hex(await crypto.subtle.digest('SHA-256',await f.arrayBuffer())),f.lastModified]}}};await w(d,'');return out}"""
WIPE = """async(root)=>{let d=await navigator.storage.getDirectory();const parts=root.split('/');for(const s of parts.slice(0,-1))d=await d.getDirectoryHandle(s,{create:true});await d.removeEntry(parts[parts.length-1],{recursive:true}).catch(()=>{})}"""

with sync_playwright() as p:
    kw = {'executable_path': os.environ['CHROME_PATH']} if os.environ.get('CHROME_PATH') else {}
    br = p.chromium.launch(**kw); ctx = br.new_context(accept_downloads=True); pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs, dialogs, downloads = [], [], []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: (dialogs.append(d.message), d.accept()))
    pg.on('download', lambda d: downloads.append(d))
    pg.route('http://localhost/dup.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.showDirectoryPicker=async()=>{const n=window.__pick;let d=await navigator.storage.getDirectory();for(const s of n.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d}")
    pg.goto('http://localhost/dup.html')

    def put(root, files): pg.evaluate(PUT, {'root': root, 'files': {k: base64.b64encode(v).decode() for k, v in files.items()}})
    def snap(root): return pg.evaluate(SNAP, root)
    def wipe(root): pg.evaluate(WIPE, root)
    def choose(name):
        pg.evaluate('(n)=>window.__pick=n', name); pg.click('.pick')
        pg.wait_for_function("(n)=>document.querySelector('.dirName').textContent===n", arg=name.split('/')[-1])
    def idle(): return pg.evaluate("()=>[...document.querySelectorAll('button[data-act]')].every(b=>!b.disabled)")
    def wait_idle(timeout=300000): pg.wait_for_function("()=>[...document.querySelectorAll('button[data-act]')].every(b=>!b.disabled)", timeout=timeout)
    def find(): pg.click('.go'); pg.wait_for_timeout(100); wait_idle(); pg.wait_for_timeout(100)
    def setopt(kp=None, tf=None, ex=None, ne=None):
        if kp is not None: pg.select_option('.kp', kp)
        if tf is not None: pg.fill('.tf', tf); pg.dispatch_event('.tf', 'change')
        if ex is not None: pg.fill('.ex', ex); pg.dispatch_event('.ex', 'change')
        if ne is not None: pg.set_checked('.ne', ne)
    def logtext(): return pg.inner_text('.log')
    def sets(): return pg.evaluate("()=>DF.S.sets.map(s=>({n:s.n,hash:s.hash,size:s.size,files:s.files.map(x=>x.p+x.n)}))")
    def near(): return pg.evaluate("()=>DF.S.near.map(g=>g.map(x=>x.p+x.n))")
    def stats(): return pg.evaluate("()=>DF.S.stats")
    def dltext(d): return open(d.path(), 'rb').read().decode('utf-8-sig')

    # ============================ Round 5 ============================
    check('page loads without errors', not errs, errs)
    a = blob(5000); c = blob(3000); n1 = blob(2000); n2 = blob(2000)
    put('r5/one', {'x/same.bin': a, 'y/same copy.bin': a, 'other.bin': c, 'z/Report.txt': n1, 'z/Report (2).txt': n2})
    choose('r5/one'); find()
    check('two sets of files were found: one identical set, one look-alike group', len(sets()) == 1 and len(near()) == 1, (sets(), near()))
    tabs = pg.eval_on_selector_all('.res .tt-tab', 'a => a.map(x => x.textContent.trim())')
    check('the lists are on tabs: identical sets and look-alikes', len(tabs) == 2 and tabs[0].startswith('Identical sets (1)') and tabs[1].startswith('Look alike, NOT duplicates (1)'), tabs)
    check('the result sentence stays above the tabs', pg.evaluate("!document.querySelector('.res .tt-tabs').contains(document.querySelector('.res .card'))") and 'identical files' in pg.inner_text('.res .card'))
    check('the identical sets tab is open first and shows the KEEP row', pg.is_visible('.res .tt-pane:not([hidden]) table.wide') and 'KEEP' in pg.inner_text('.res .tt-pane:not([hidden])'))
    pg.click('.res .tt-tab >> nth=1'); pg.wait_for_timeout(150)
    check('the look-alike tab shows the group and hides the sets', 'Report' in pg.inner_text('.res .tt-pane:not([hidden])') and 'KEEP' not in pg.inner_text('.res .tt-pane:not([hidden])'))
    pg.keyboard.press('ArrowLeft'); check('the arrow keys switch tabs', 'KEEP' in pg.inner_text('.res .tt-pane:not([hidden])'))
    # a folder with no look-alikes: no tab bar, just the list
    put('r5/two', {'a/p.bin': a, 'b/q.bin': a, 'c.bin': c}); choose('r5/two'); find()
    check('with only one list there is no tab bar', pg.locator('.res .tt-tabbar').is_hidden() and 'KEEP' in pg.inner_text('.res'), pg.inner_text('.res')[:200])

    # ---- the Columns box leaves a column out of the saved list
    choose('r5/one'); find()
    pg.click('.dx ~ .tt-cols'); pg.wait_for_timeout(200)
    names = pg.eval_on_selector_all('.tt-colbox .tt-colrow .nm', 'a => a.map(x => x.textContent)')
    check('the Columns box lists the saved columns, each with a tick box', len(names) == 9 and pg.locator('.tt-colbox input.on:checked').count() == 9, names)
    pg.uncheck('.tt-colbox input[aria-label="Save the column SHA-256 (whole file)"]'); pg.uncheck('.tt-colbox input[aria-label="Save the column Role"]')
    check('the box counts the columns that will be saved', '7 of 9 columns will be saved' in pg.inner_text('.tt-colnote'), pg.inner_text('.tt-colnote'))
    pg.click('.tt-colbox .ok'); pg.wait_for_timeout(200)
    check('the Columns button says two are left out', pg.inner_text('.dx ~ .tt-cols') == 'Columns… (2 left out)', pg.inner_text('.dx ~ .tt-cols'))
    pg.select_option('.sf', 'x'); n0 = len(downloads); pg.click('.dx'); pg.wait_for_timeout(1500)
    check('the list was downloaded', len(downloads) == n0 + 1, len(downloads))
    wb = openpyxl.load_workbook(io.BytesIO(open(downloads[-1].path(), 'rb').read())); hdr = [c.value for c in next(wb.worksheets[0].iter_rows(max_row=1))]
    check('the saved Excel list leaves out the two columns and keeps the rest in order', hdr == [x for x in names if x not in ('SHA-256 (whole file)', 'Role')], hdr)
    pg.select_option('.sf', 'c'); pg.click('.dx'); pg.wait_for_timeout(1200)
    first = dltext(downloads[-1]).splitlines()[0]
    check('the saved CSV leaves them out too', 'SHA-256' not in first and 'Role' not in first and first.startswith('Set,Folder'), first)
    pg.click('.dx ~ .tt-cols'); pg.wait_for_timeout(200); pg.click('.tt-colbox .rs'); pg.click('.tt-colbox .ok'); pg.wait_for_timeout(200)
    check('Standard columns brings them back', pg.inner_text('.dx ~ .tt-cols') == 'Columns…')
    check('no page errors', not errs, errs)
    br.close()
print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails)); sys.exit(1 if fails else 0)
