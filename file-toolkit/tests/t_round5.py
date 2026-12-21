"""Round 5 tests for File Toolkit: the Columns box leaves columns out of the saved preview (tick boxes).
Runs the real program in headless Chromium with a stand-in folder picker (the browser's private file system); expectations are worked out here in Python.
The Excel logs are opened and read here with openpyxl.
Usage:  python3 t_round4.py [path-to-FileToolkit.html]"""
import base64, csv, hashlib, io, os, re, sys, tempfile, openpyxl
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist', 'FileToolkit_v2.12.html')
VER = re.search(r'_v([0-9.]+)\.html$', PROG).group(1)
HTML = open(PROG, encoding='utf-8').read()
fails = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + ((' | ' + str(extra)[:900]) if (extra and not ok) else ''), flush=True)
    if not ok: fails.append(name)

PUT = """async({root,files})=>{const r=await navigator.storage.getDirectory();let d=r;for(const s of root.split('/'))d=await d.getDirectoryHandle(s,{create:true});
for(const[p,b]of Object.entries(files)){const parts=p.split('/');let cur=d;for(const s of parts.slice(0,-1))cur=await cur.getDirectoryHandle(s,{create:true});const fh=await cur.getFileHandle(parts[parts.length-1],{create:true});const w=await fh.createWritable();await w.write(Uint8Array.from(atob(b),c=>c.charCodeAt(0)));await w.close()}}"""
GEN = """async({root,n,dirs,ext,size})=>{const r=await navigator.storage.getDirectory();let d=r;for(const s of root.split('/'))d=await d.getDirectoryHandle(s,{create:true});
const sub=[];for(let k=0;k<dirs;k++)sub.push(await d.getDirectoryHandle('d'+String(k).padStart(2,'0'),{create:true}));
for(let i=0;i<n;i++){const dd=dirs?sub[i%dirs]:d;const fh=await dd.getFileHandle('file'+String(i).padStart(5,'0')+ext,{create:true});const w=await fh.createWritable();await w.write(new Uint8Array(size||10).fill(i&255));await w.close()}}"""
SNAP = """async(root)=>{const out={};let d=await navigator.storage.getDirectory();try{for(const s of root.split('/'))d=await d.getDirectoryHandle(s)}catch{return out}
const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory'){out[p+n+'/']=['dir'];await w(h,p+n+'/')}else{const f=await h.getFile();out[p+n]=[hex(await crypto.subtle.digest('SHA-256',await f.arrayBuffer())),f.size]}}};await w(d,'');return out}"""
WIPE = """async(root)=>{let d=await navigator.storage.getDirectory();const parts=root.split('/');for(const s of parts.slice(0,-1))d=await d.getDirectoryHandle(s,{create:true});await d.removeEntry(parts[parts.length-1],{recursive:true}).catch(()=>{})}"""
sha = lambda b: hashlib.sha256(b).hexdigest()
TMP = tempfile.mkdtemp()
def saved(d):
    path = os.path.join(TMP, d.suggested_filename); d.save_as(path); return path

with sync_playwright() as p:
    kw = {'executable_path': os.environ['CHROME_PATH']} if os.environ.get('CHROME_PATH') else {}
    br = p.chromium.launch(**kw); ctx = br.new_context(accept_downloads=True); pg = ctx.new_page(); pg.set_default_timeout(180000)
    errs, dialogs, downloads = [], [], []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: (dialogs.append(d.message), d.accept()))
    pg.on('download', lambda d: downloads.append(d))
    pg.route('http://localhost/ft.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("""window.showDirectoryPicker=async()=>{const n=window.__pick;let d=await navigator.storage.getDirectory();for(const s of n.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d};
      window.__stats=[];addEventListener('DOMContentLoaded',()=>new MutationObserver(()=>{const s=document.querySelector('section:not([hidden]) .stat');if(s)window.__stats.push(s.textContent)}).observe(document.body,{subtree:true,childList:true,characterData:true}))""")
    pg.goto('http://localhost/ft.html')

    def put(root, files): pg.evaluate(PUT, {'root': root, 'files': {k: base64.b64encode(v).decode() for k, v in files.items()}})
    def gen(root, n, dirs=0, ext='.pdf', size=10): pg.evaluate(GEN, {'root': root, 'n': n, 'dirs': dirs, 'ext': ext, 'size': size})
    def snap(root): return pg.evaluate(SNAP, root)
    def wipe(root): pg.evaluate(WIPE, root)
    SEC = 'section:not([hidden])'
    def tab(i): pg.click(f'#tabs button[data-t="{i}"]'); pg.wait_for_timeout(50)
    def choose(name, second=False):
        pg.evaluate('(n)=>window.__pick=n', name); pg.click(f'{SEC} .pk2' if second else f'{SEC} .pk')
        pg.wait_for_function("([n,s])=>document.querySelector('section:not([hidden]) '+(s?'.path2':'.path')).textContent===n", arg=[name.split('/')[-1], second])
    def idle(): return pg.evaluate("()=>[...document.querySelectorAll('section:not([hidden]) [data-a]')].every(b=>!b.disabled)")
    def wait_idle(): pg.wait_for_timeout(150); pg.wait_for_function("()=>[...document.querySelectorAll('section:not([hidden]) [data-a]')].every(b=>!b.disabled)")
    def act(a, wait=True):
        pg.click(f'{SEC} [data-a="{a}"]')
        if wait: wait_idle(); pg.wait_for_timeout(100)
    def log(): return pg.inner_text(f'{SEC} .log')
    def stat(): return pg.inner_text(f'{SEC} .stat')
    def pvbar_visible(): return pg.is_visible(f'{SEC} .pvbar')
    def pvn(): return pg.inner_text(f'{SEC} .pvn')

    def save_prev(fmt):
        pg.select_option(f'{SEC} .pvf', fmt)
        with pg.expect_download() as di: pg.click(f'{SEC} .pvb')
        d = di.value; pg.wait_for_timeout(100); return d
    def xrows(d, sheet=0):
        wb = openpyxl.load_workbook(saved(d)); ws = wb.worksheets[sheet] if isinstance(sheet, int) else wb[sheet]
        return [list(r) for r in ws.iter_rows(values_only=True)], wb.sheetnames
    def crows(d): return list(csv.reader(io.StringIO(open(saved(d), 'rb').read().decode('utf-8-sig'))))
    def ttext(d): return open(saved(d), 'rb').read().decode('utf-8-sig')
    import datetime as _dt
    today = _dt.date.today().isoformat()
    R = 'r5/ren'
    wipe(R); put(R, {'R131C0026_a.sor': b'1', 'R132C0027_b.sor': b'2', 'plain.sor': b'3'}); tab('rename'); choose(R); pg.select_option(f'{SEC} .md', 'pat')
    pg.fill(f'{SEC} .pat-f', 'R###C####'); pg.fill(f'{SEC} .pat-r', 'R###-C####'); act('pv')
    check('the preview is ready to save', pvbar_visible() and '2 rows' in pvn(), pvn())
    cb = pg.locator(f'{SEC} .pvbar .tt-cols')
    check('the Columns button starts with nothing left out', cb.inner_text() == 'Columns…', cb.inner_text())
    cb.click(); pg.wait_for_timeout(200)
    names = pg.eval_on_selector_all('.tt-colbox .tt-colrow .nm', 'a => a.map(x => x.textContent)')
    check('the Columns box has the saved columns with a tick box on each', names == ['Old name', 'New name', 'Status'] and pg.locator('.tt-colbox input.on:checked').count() == 3, names)
    pg.uncheck('.tt-colbox input[aria-label="Save the column Status"]')
    check('it says 2 of 3 columns will be saved', '2 of 3 columns will be saved' in pg.inner_text('.tt-colnote'), pg.inner_text('.tt-colnote'))
    pg.click('.tt-colbox .ok'); pg.wait_for_timeout(200)
    check('the button says one column is left out', cb.inner_text() == 'Columns… (1 left out)', cb.inner_text())
    rows = crows(save_prev('c'))
    check('the saved CSV has no Status column', rows[0] == ['Old name', 'New name'] and rows[1][0] == 'R131C0026_a.sor' and rows[1][1] == 'R131-C0026_a.sor', rows[:3])
    d = save_prev('x'); xr, sheets = xrows(d)
    check('the saved Excel has no Status column either', xr[0] == ['Old name', 'New name'] and len(xr) == 3, xr[:2])
    d = save_prev('t'); tt = ttext(d)
    check('the saved text has no Status column', 'Status' not in tt.split('Old name')[1].split('\n')[0] and 'Old name' in tt, tt[:400])
    # order and leaving out work together
    cb.click(); pg.wait_for_timeout(200); pg.locator('.tt-colbox .tt-colrow').nth(1).locator('button', has_text='▲').click(); pg.click('.tt-colbox .ok'); pg.wait_for_timeout(200)
    rows = crows(save_prev('c')); check('the new order is used and Status stays left out', rows[0] == ['New name', 'Old name'], rows[0])
    # the choice is remembered when the page is opened again
    pg.reload(); pg.wait_for_timeout(300); tab('rename'); choose(R); pg.select_option(f'{SEC} .md', 'pat'); pg.fill(f'{SEC} .pat-f', 'R###C####'); pg.fill(f'{SEC} .pat-r', 'R###-C####'); act('pv')
    check('the choice is remembered after reopening the page', pg.locator(f'{SEC} .pvbar .tt-cols').inner_text() == 'Columns… (1 left out)', pg.locator(f'{SEC} .pvbar .tt-cols').inner_text())
    pg.locator(f'{SEC} .pvbar .tt-cols').click(); pg.wait_for_timeout(200); pg.click('.tt-colbox .rs'); pg.click('.tt-colbox .ok'); pg.wait_for_timeout(200)
    rows = crows(save_prev('c')); check('Standard columns brings everything back in the first order', rows[0] == ['Old name', 'New name', 'Status'], rows[0])
    # nothing was renamed by any of this
    check('saving a preview changed no file', sorted(k for k in snap(R)) == ['R131C0026_a.sor', 'R132C0027_b.sor', 'plain.sor'], sorted(snap(R)))
    check('no page errors', not errs, errs)
    br.close()
print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails)); sys.exit(1 if fails else 0)
