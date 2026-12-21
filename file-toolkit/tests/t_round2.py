"""Round 2 tests for File Toolkit: the file-name boxes, the Columns order, dropping a folder and the Look button.
Runs the real program in headless Chromium with a stand-in folder picker (the browser's private file system); expectations are worked out here in Python.
A folder dragged from Windows cannot be made here, so a folder in the browser's private file store is dropped with a synthetic drop event.
Usage:  python3 t_round2.py [path-to-FileToolkit.html]"""
import base64, csv, hashlib, io, os, re, sys, tempfile, openpyxl
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist', 'FileToolkit_v2.11.html')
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
    def drop_folder(card_sel, name):
        pg.evaluate("""async([sel,name])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(name);
          const z=document.querySelector(sel);const dt={files:[],types:['Files'],items:[{kind:'file',getAsFileSystemHandle:()=>Promise.resolve(d)}]};
          const e=new Event('drop',{bubbles:true,cancelable:true});e.dataTransfer=dt;z.dispatchEvent(e)}""", [card_sel, name])
    # ---- Look button
    th = pg.locator('header .tt-theme')
    check('Look button is in the header once', th.count() == 1)
    th.click(); th.click(); check('Look: Dark after two clicks', pg.evaluate("document.documentElement.dataset.theme") == 'dark')
    bgd = pg.evaluate("getComputedStyle(document.body).backgroundColor"); th.click()
    check('Look: back to Auto after three clicks', pg.evaluate("document.documentElement.dataset.theme") is None)
    check('Dark gave a dark page', bgd not in ('rgb(243, 241, 238)', 'rgb(255, 255, 255)'), bgd)

    # ---- Folder Report: name boxes + Columns + drop
    R = 'R2'; wipe(R); put(R, {'alpha/a.pdf': b'x' * 100, 'alpha/b.sor': b'y' * 2000, 'beta/c.trc': b'z' * 5, 'top.txt': b'top'})
    tab('report')
    check('the tab has a name box for the log and one beside the preview Save button', pg.locator(f'{SEC} .nmrow .tt-name').count() >= 1 and pg.locator(f'{SEC} .pvbar .tt-name').count() == 1)
    pg.evaluate("""async(name)=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(name);
      const z=document.querySelector('section:not([hidden]) .pk').closest('.card');const e=new Event('drop',{bubbles:true,cancelable:true});
      e.dataTransfer={files:[],types:['Files'],items:[{kind:'file',getAsFileSystemHandle:()=>Promise.resolve(d)}]};z.dispatchEvent(e)}""", R)
    pg.wait_for_function("()=>document.querySelector('section:not([hidden]) .path').textContent==='R2'")
    check('dropping a folder on the folder box chooses it (same as the button)', pg.inner_text(f'{SEC} .path') == 'R2', pg.inner_text(f'{SEC} .path'))
    pg.select_option(f'{SEC} .rk', 'size'); act('size')
    nm_log, nm_prev = pg.locator(f'{SEC} .nmrow .tt-name input[type=text]').nth(0), pg.locator(f'{SEC} .pvbar .tt-name input[type=text]')
    std_log, std_prev = nm_log.input_value(), nm_prev.input_value()
    check('standard names keep the program, the tab and {datetime}', std_log.startswith('FileToolkit_') and '{datetime}' in std_log and '{datetime}' in std_prev, (std_log, std_prev))
    d = save_prev('x'); fn = d.suggested_filename
    check('standard preview name = program + tab + list + date and time', re.fullmatch(r'FileToolkit_.*_\d{4}-\d\d-\d\d_\d{6}\.xlsx', fn) is not None, fn)
    rows0, _ = xrows(d); H0 = rows0[0]
    nm_prev.fill('Folder sizes {date}')
    d = save_prev('c'); check('typed name with {date} is used, and the type changes the extension', d.suggested_filename == 'Folder sizes ' + today + '.csv', d.suggested_filename)
    csv0 = crows(d)
    # Columns: move the last column to the top
    pg.click(f'{SEC} .pvbar .tt-cols'); pg.wait_for_selector('.tt-colbox')
    n = pg.locator('.tt-colbox .tt-colrow').count()
    check('Columns box lists every column of the preview', n == len(H0), (n, H0))
    for i in range(n - 1, 0, -1): pg.locator('.tt-colbox .tt-colrow').nth(i).locator('button').first.click()
    pg.get_by_role('button', name='Done').click(); pg.wait_for_timeout(150)
    d = save_prev('x'); rows1, _ = xrows(d)
    check('Excel preview has the new column order', rows1[0] == [H0[-1]] + H0[:-1], (H0, rows1[0]))
    check('the data moved with its columns', [r[0] for r in rows1[1:]] == [r[-1] for r in rows0[1:]] and len(rows1) == len(rows0))
    d = save_prev('c'); c1 = crows(d)
    check('CSV preview has the new column order too', c1[0] == [csv0[0][-1]] + csv0[0][:-1], c1[0])
    d = save_prev('t'); t1 = ttext(d)
    ln = [l for l in t1.splitlines() if 'Files' in l and 'Size (bytes)' in l][0]
    check('text preview follows the order as well', ln.index(H0[-1]) < ln.index(H0[0]), ln)
    # another list (names) keeps its own order
    pg.select_option(f'{SEC} .rk', 'names'); pg.click(f'{SEC} [data-a="show"]'); wait_idle()
    d = save_prev('x'); rows2, _ = xrows(d)
    check('a different list is not affected by the order set for sizes', rows2[0] == ['Folder name'], rows2[0])
    # the order and the name are remembered after a reload
    pg.reload(); pg.wait_for_timeout(500); tab('report'); choose(R); pg.select_option(f'{SEC} .rk', 'size'); act('size')
    check('the typed name is remembered after reopening', pg.locator(f'{SEC} .pvbar .tt-name input[type=text]').input_value() == 'Folder sizes {date}')
    d = save_prev('x'); rows3, _ = xrows(d)
    check('the column order is remembered after reopening', rows3[0] == rows1[0], rows3[0])
    pg.click(f'{SEC} .pvbar .tt-cols'); pg.get_by_role('button', name=re.compile('Standard columns')).click(); pg.get_by_role('button', name='Done').click(); pg.wait_for_timeout(100)
    pg.locator(f'{SEC} .pvbar .tt-name .tt-rs').click()
    d = save_prev('x'); rows4, _ = xrows(d)
    check('Standard order and Use the standard name put both back', rows4[0] == H0 and re.fullmatch(r'FileToolkit_.*\.xlsx', d.suggested_filename) is not None and '{' not in d.suggested_filename, (rows4[0], d.suggested_filename))

    # ---- the run log gets the typed name
    pg.locator(f'{SEC} .nmrow .tt-name input[type=text]').nth(0).fill('My report log'); n0 = len(downloads); act('size')
    pg.wait_for_timeout(300)
    names = [x.suggested_filename for x in downloads[n0:]]
    check('the log file uses the name typed for it', 'My report log.log.txt' in names, names)

    # ---- Folder Check: a different tab, its names are separate from Report
    tab('check')
    check('another tab has its own name boxes with their own standard names', pg.locator(f'{SEC} .nmrow .tt-name input[type=text]').nth(0).input_value().startswith('FileToolkit_') and pg.locator(f'{SEC} .nmrow .tt-name input[type=text]').nth(0).input_value() != 'My report log')

    # ---- Excel Match: name box for the matched copy
    tab('xlmatch')
    check('Excel Match has a name box for the matched copy', pg.locator(f'{SEC} .tt-name input[type=text]').count() >= 1 and any(v == '{file}_matched' for v in [pg.locator(f'{SEC} .tt-name input[type=text]').nth(i).input_value() for i in range(pg.locator(f'{SEC} .tt-name input[type=text]').count())]))
    check('no page errors during the whole run', not errs, errs[:3])
    br.close()
print('\nALL PASS' if not fails else '\nFAILED: ' + ', '.join(fails)); sys.exit(1 if fails else 0)
