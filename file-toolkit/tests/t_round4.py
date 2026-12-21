"""Round 4 tests for File Toolkit: Bulk Renamer, Find and replace by pattern (simple # and @ patterns, Advanced options, regular expressions).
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
    # ---------------- helpers for the skipped-files box
    def sk_set(mode=None, folder=None, logname=None):
        if mode: pg.select_option(f'{SEC} .tt-skip select', mode)
        if folder is not None: pg.fill(f'{SEC} .tt-skip input[aria-label="Name of the folder for skipped files"]', folder)
        if logname is not None: pg.fill(f'{SEC} .tt-skip .tt-name input[type=text]', logname)
    def new_logs(n0): return [d for d in downloads[n0:] if d.suggested_filename.startswith('Skipped_files_') or d.suggested_filename.endswith('.xlsx') and 'kipped' in d.suggested_filename]
    def read_log(path_or_d):
        wb = openpyxl.load_workbook(path_or_d if isinstance(path_or_d, str) else saved(path_or_d))
        rows = [list(r) for r in wb['Skipped files'].iter_rows(values_only=True)]
        about = {r[0]: r[1] for r in wb['About this run'].iter_rows(min_row=2, values_only=True)}
        return rows, about
    GETFILE = """async([root,path])=>{let d=await navigator.storage.getDirectory();for(const s of root.split('/'))d=await d.getDirectoryHandle(s);const ps=path.split('/');for(const s of ps.slice(0,-1))d=await d.getDirectoryHandle(s);const f=await(await d.getFileHandle(ps[ps.length-1])).getFile();return Array.from(new Uint8Array(await f.arrayBuffer()))}"""

    def renames(root): return sorted(k for k in snap(root) if not k.endswith('/'))
    FILES = {'R131C0026_trace.sor': b'1', 'r132c0027.sor': b'2', 'R133C0028.pdf': b'3', 'R134C00299_x.sor': b'4', 'ZR135C0030.sor': b'5', 'SN-AB1234.sor': b'6', 'R12C0026.sor': b'7', 'notes.txt': b'8', 'sub/R200C0001_a.sor': b'9'}
    R = 'R4/ren'
    def setup(find, repl, adv=False, whole=False, rx=False, case=False, deep=True):
        wipe(R); put(R, FILES); tab('rename'); choose(R); pg.select_option(f'{SEC} .md', 'pat')
        pg.fill(f'{SEC} .pat-f', find); pg.fill(f'{SEC} .pat-r', repl)
        for sel, v in (('.pat-cs', case), ('.deep', deep)): (pg.check if v else pg.uncheck)(f'{SEC} {sel}')
        (pg.check if adv else pg.uncheck)(f'{SEC} .pat-adv')
        if adv: (pg.check if whole else pg.uncheck)(f'{SEC} .pat-wh'); (pg.check if rx else pg.uncheck)(f'{SEC} .pat-rx')
        sk_set('leave')

    tab('rename'); pg.select_option(f'{SEC} .md', 'pat')
    check('Bulk Renamer: "Find and replace by pattern" is one of the choices', 'by pattern' in pg.inner_text(f'{SEC} .md'))
    check('the instructions with the example are showing and the Advanced options are closed', pg.is_visible(f'{SEC} [data-m="pat"] .howbox') and 'R###C#### and Replace with R###-C####' in pg.inner_text(f'{SEC} [data-m="pat"]').replace('\u00a0', ' ') and pg.locator(f'{SEC} .pat-advbox').is_hidden())
    pg.check(f'{SEC} .pat-adv'); lg = pg.inner_text(f'{SEC} .pat-advbox')
    check('ticking Advanced options opens the options and the legend of commands', pg.locator(f'{SEC} .pat-advbox').is_visible() and pg.is_visible(f'{SEC} .pat-wh') and pg.is_visible(f'{SEC} .pat-rx') and 'Legend of commands' in lg and 'any one digit' in lg and '\\d' in lg and '{2,4}' in lg and '$1' in lg, lg[:300])
    pg.uncheck(f'{SEC} .pat-adv'); check('unticking closes them again', pg.locator(f'{SEC} .pat-advbox').is_hidden())
    check('the other choices still show only their own boxes', (pg.select_option(f'{SEC} .md', 'rep') and pg.locator(f'{SEC} [data-m="pat"]').is_hidden() and pg.locator(f'{SEC} [data-m="rep"]').is_visible()))

    # ---- the example from the request: Preview changes nothing, Rename now does it
    setup('R###C####', 'R###-C####'); before = renames(R)
    act('pv'); lg = log()
    check('Preview lists the new names and changes nothing', renames(R) == before and 'R131C0026_trace.sor  →  R131-C0026_trace.sor' in lg, lg[-500:])
    n0 = len(downloads); act('go'); s = renames(R)
    new = ['R131-C0026_trace.sor', 'R132-C0027.sor', 'R133-C0028.pdf', 'R134-C00299_x.sor', 'ZR135-C0030.sor', 'sub/R200-C0001_a.sor']
    check('R131C0026 becomes R131-C0026 and the ending is kept (.sor, .pdf)', all(n in s for n in new), s)
    check('the lower-case ID is found too, and the ID inside longer text, and with a 5th digit or a letter beside it (anywhere in the text)', 'R132-C0027.sor' in s and 'R134-C00299_x.sor' in s and 'ZR135-C0030.sor' in s, s)
    check('names that do not fit the shape are not touched', all(n in s for n in ['SN-AB1234.sor', 'R12C0026.sor', 'notes.txt']), s)
    L = new_logs(n0); rows, about = read_log(L[0]) if L else (None, None)
    check('the skipped files are logged with the reason (Leave: the log downloads)', rows and sorted(r[0] for r in rows[1:]) == ['R12C0026.sor', 'SN-AB1234.sor', 'notes.txt'] and all(r[2] == 'the pattern “R###C####” is not in the name' for r in rows[1:]), rows)
    # ---- match case
    setup('R###C####', 'R###-C####', case=True); act('go'); s = renames(R)
    check('Match upper and lower case exactly leaves r132c0027.sor alone', 'r132c0027.sor' in s and 'R131-C0026_trace.sor' in s, s)
    # ---- the counts must match: nothing is renamed and the message says why
    setup('R###C####', 'R###-C###'); act('pv'); lg = log()
    check('too few # on the right: stopped with a plain message, nothing changes', renames(R) == sorted(FILES) and 'Find has 7 #' in lg and 'Replace has only 6' in lg, lg[-400:])
    setup('R###C###', 'R###-C####'); act('pv'); lg = log()
    check('too many # on the right: stopped, and it says how to type a real #', 'not enough digits' in lg and '\\#' in lg, lg[-400:])
    setup('', 'x'); act('pv'); check('nothing typed in Find: asks for the pattern', 'Type the pattern to find' in log(), log()[-200:])
    # ---- letters and @
    wipe(R); put(R, {'SN-AB1234.sor': b'1', 'SN-cd5678.sor': b'2', 'SN-1234.sor': b'3'}); tab('rename'); choose(R); pg.select_option(f'{SEC} .md', 'pat')
    pg.fill(f'{SEC} .pat-f', 'SN-@@####'); pg.fill(f'{SEC} .pat-r', 'SN@@####'); sk_set('leave'); act('go'); s = renames(R)
    check('@ is any letter: SN-AB1234 becomes SNAB1234 (the dash is removed), SN-1234 is left', 'SNAB1234.sor' in s and 'SNcd5678.sor' in s and 'SN-1234.sor' in s, s)
    # ---- advanced: only a complete ID
    setup('R###C####', 'R###-C####', adv=True, whole=True); act('go'); s = renames(R)
    check('Advanced: only a complete ID skips an ID stuck to more digits or letters, but not one followed by _', 'R131-C0026_trace.sor' in s and 'R134C00299_x.sor' in s and 'ZR135C0030.sor' in s, s)
    setup('R###C####', 'R###-C####', adv=False, whole=False); pg.check(f'{SEC} .pat-adv'); pg.check(f'{SEC} .pat-wh'); pg.uncheck(f'{SEC} .pat-adv'); act('go'); s = renames(R)
    check('a hidden Advanced option is not applied when Advanced options is not ticked', 'R134-C00299_x.sor' in s, s)
    # ---- advanced: regular expressions
    setup('(R\\d{3})(C\\d{4})', '$1-$2', adv=True, rx=True); act('go'); s = renames(R)
    check('Advanced: a regular expression with $1 and $2 does the same job', 'R131-C0026_trace.sor' in s and 'R133-C0028.pdf' in s and 'sub/R200-C0001_a.sor' in s, s)
    setup('^', 'X-', adv=True, rx=True); act('go'); s = renames(R)
    check('Advanced: ^ adds text to the start of every name (find and add)', 'X-R131C0026_trace.sor' in s and 'X-notes.txt' in s, s)
    setup('(R[', 'x', adv=True, rx=True); act('pv'); lg = log()
    check('Advanced: a broken regular expression is explained, not a crash', 'not a valid regular expression' in lg and renames(R) == sorted(FILES), lg[-300:])
    setup('Cost #', 'Cost no.', adv=True, rx=True)
    check('no page errors during the whole run', not errs, errs[:3])
    br.close()
print('\nALL PASS' if not fails else '\nFAILED: ' + ', '.join(fails)); sys.exit(1 if fails else 0)
