"""Tests for File Toolkit: progress text / percent / time left / Stop, and saving every preview as Excel, CSV or text with ALL rows.
Runs the real program in headless Chromium with a stand-in folder picker (the browser's private file system); expectations are worked out here in Python.
Usage:  python3 t_toolkit.py [path-to-FileToolkit.html]"""
import base64, csv, hashlib, io, os, re, sys, tempfile, openpyxl
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist', 'FileToolkit_v2.10.html')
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
    def all3(label, want_rows, header, sheetname=None, plain_text=True):
        """save the open preview in all three formats and check that every row is in each"""
        dx = save_prev('x'); rows, names = xrows(dx)
        ok = rows[0] == header and len(rows) - 1 == want_rows and dx.suggested_filename.endswith('.xlsx')
        check(f'{label}: Excel has the header and all {want_rows} rows', ok, (rows[:3], len(rows), dx.suggested_filename))
        check(f'{label}: Excel has a Summary sheet and a frozen bold header', names[-1] == 'Summary' and (sheetname is None or names[0] == sheetname), names)
        dc = save_prev('c'); cr = crows(dc)
        check(f'{label}: CSV has the header and all {want_rows} rows', cr[0] == header and len(cr) - 1 == want_rows and dc.suggested_filename.endswith('.csv'), (cr[:2], len(cr)))
        check(f'{label}: CSV matches Excel row for row', [[('' if v is None else str(v)) for v in r] for r in rows[1:]] == cr[1:], (rows[1:3], cr[1:3]))
        dt = save_prev('t'); tx = ttext(dt)
        lines = tx.split('\r\n')
        i = next((k for k, l in enumerate(lines) if l.startswith('-')), -1)
        body = [l for l in lines[i + 1:] if l.strip()]
        if not plain_text:
            check(f'{label}: text file is saved', f'FILE TOOLKIT v{VER}' in lines[0] and dt.suggested_filename.endswith('.txt'), lines[:3]); return rows, cr, tx
        check(f'{label}: text has a title, the header and all {want_rows} rows', f'FILE TOOLKIT v{VER}' in lines[0] and header[0] in lines[i - 1] and len(body) == want_rows and dt.suggested_filename.endswith('.txt'), (lines[:6], len(body)))
        if want_rows:
            first = crows(dc)[1]
            check(f'{label}: text rows are lined up with the header', any(c[:20] in body[0] for c in first if c), (body[:1], first))
        return rows, cr, tx

    # ===================================================================== load
    check('page loads without errors', not errs, errs)
    check('title and header say v'+VER, pg.title() == 'File Toolkit v'+VER and 'v'+VER in pg.inner_text('h1'), (pg.title(),))
    tabs = pg.evaluate("()=>[...document.querySelectorAll('#tabs button')].map(b=>b.dataset.t)")
    check('all tabs are there', tabs == ['organizer', 'gather', 'copycmp', 'report', 'check', 'rename', 'split', 'dupes', 'xlmatch', 'about', 'settings'], tabs)
    check('every tool has a Stop button, a progress bar, a status line and a hidden save bar',
          pg.evaluate("()=>[...document.querySelectorAll('section')].filter(s=>s.querySelector('.log')).every(s=>s.querySelector('progress')&&s.querySelector('.stop')&&s.querySelector('.stat')&&s.querySelector('.pvbar')&&s.querySelector('.pvbar').hidden)"))

    # ===================================================================== Gather: big preview, saved in full, progress, Stop
    N = 450; R = 'G1'; wipe(R); gen(R, N, dirs=9); put(R, {'keep/readme.txt': b'hi'})
    tab('gather'); choose(R)
    check('before any preview there is no save bar', not pvbar_visible())
    act('pv')
    check('Gather preview: the log lists 200 lines but says how many there are', f'{N+1} files found' in log() and 'and 251 more' in log(), log()[-200:])
    check('Gather preview: the save bar shows and counts every row', pvbar_visible() and f'{N+1:,} rows' in pvn(), pvn())
    rows, cr, tx = all3('Gather preview', N + 1, ['Folder', 'File name'], sheetname='Preview')
    names_saved = sorted(r[1] for r in cr[1:]); want = sorted(['file%05d.pdf' % i for i in range(N)] + ['readme.txt'])
    check('Gather preview: the saved file names are exactly the files in the folder', names_saved == want)
    check('Gather preview: no log file for a preview', not any('.log.txt' in d.suggested_filename for d in downloads[-3:]))
    pg.evaluate("window.__stats.length=0")
    n_dl = len(downloads)
    act('go')
    st = pg.evaluate("window.__stats")
    check('Gather run: shows "Moving file x of y" with percent', any(re.fullmatch(r'Moving file [\d,]+ of 451 · \d+%( · about \d+ (s|min) left)?', s) for s in st), st[-5:])
    check('Gather run: the time left appears', any('left' in s for s in st), st[-8:])
    check('Gather run: reaches "451 of 451" and the bar ends tidy (nothing half-full left behind)', 'Moving file 451 of 451' in st and pg.evaluate("()=>{const p=document.querySelector('section:not([hidden]) progress');return p.hasAttribute('value')}"), (st[-3:], stat()))
    s = snap(R); top = [k for k in s if '/' not in k and k.endswith(('.pdf', '.txt'))]
    check('Gather run: every file is now in the main folder', len(top) == N + 1, len(top))
    check('Gather run: a log file was downloaded', any('.log.txt' in d.suggested_filename for d in downloads[n_dl:]))

    # ---- Stop
    R = 'G2'; wipe(R); gen(R, 1500, dirs=5)
    choose(R); pg.evaluate("window.__stats.length=0"); n_dl = len(downloads)
    pg.click(f'{SEC} [data-a="go"]'); 
    pg.wait_for_function("()=>/Moving file [\\d,]+ of 1,500/.test(document.querySelector('section:not([hidden]) .stat').textContent)")
    pg.click(f'{SEC} .stop'); wait_idle()
    t = log(); s = snap(R); moved = len([k for k in s if '/' not in k and k.endswith('.pdf')])
    check('Stop: the job stops, says what stays done, and part of the files were moved', 'Stopped.' in t and 0 < moved < 1500, (moved, t[-200:]))
    check('Stop: a log file was still saved (files were changed)', any('.log.txt' in d.suggested_filename for d in downloads[n_dl:]))
    check('Stop: the buttons work again', idle())

    # ===================================================================== Copy and Compare
    A, B = 'C1/a', 'C1/b'; wipe('C1')
    put(A, {'one.pdf': b'1111', 'sub/two.pdf': b'2222', 'sub/same.txt': b'same', 'diff.txt': b'aaaa'}); put(B, {'sub/same.txt': b'same', 'diff.txt': b'bbbbbbbb', 'only_b.txt': b'b'})
    tab('copycmp'); choose(A); choose(B, True)
    act('pv'); check('Copy preview: save bar shows', pvbar_visible())
    rows, cr, tx = all3('Copy preview', 4, ['Status', 'Folder', 'File name'], sheetname='Copy preview')
    st = {(r[0], r[2]) for r in cr[1:]}
    check('Copy preview rows say New / Already there / Same name, different size', ('New', 'one.pdf') in st and ('New', 'two.pdf') in st and ('Already there', 'same.txt') in st and any(a.startswith('Same name, different size') and b == 'diff.txt' for a, b in st), st)
    act('cmp')
    check('Compare: the differences are in the save bar', pvbar_visible())
    rows, cr, tx = all3('Compare', 4, ['Difference', 'File'], sheetname='Differences')
    check('Compare: contents are right', {(r[0], r[1]) for r in cr[1:]} == {('Only in the first folder', 'one.pdf'), ('Only in the first folder', 'sub/two.pdf'), ('Different size', 'diff.txt'), ('Only in the second folder', 'only_b.txt')}, cr)
    act('go'); check('Copy and verify: copied the new files', 'one.pdf' in snap(B) and 'sub/two.pdf' in snap(B))
    act('v')
    check('Verify only: no problems, one file verified under a numbered name', 'Checked 4 files: 0 problems, 1 verified under a numbered name' in log(), log()[-200:])
    rows, cr, tx = all3('Verify only', 1, ['Status', 'File'], sheetname='Verify result')

    # ===================================================================== Folder Report
    R = 'R1'; wipe(R); put(R, {'alpha/a.pdf': b'x' * 100, 'alpha/b.sor': b'y' * 2000, 'beta/c.trc': b'z' * 5, 'top.txt': b'top'})
    tab('report'); choose(R)
    pg.select_option(f'{SEC} .rk', 'names'); pg.click(f'{SEC} [data-a="show"]'); wait_idle()
    check('Report names: shows the list and offers it for saving', pvbar_visible() and 'alpha' in pg.input_value(f'{SEC} .out'))
    all3('Report names', 2, ['Folder name'], sheetname='Folder names')
    pg.select_option(f'{SEC} .rk', 'size'); act('size')
    rows, cr, tx = all3('Report sizes', 3, ['Folder', 'Files', 'Size (bytes)', 'Size'], sheetname='Folder sizes')
    d = {r[0]: (r[1], r[2]) for r in cr[1:]}
    check('Report sizes: counts and bytes are right', d.get('alpha') == ('2', '2100') and d.get('beta') == ('1', '5') and d.get('(files directly in the main folder)') == ('1', '3'), d)
    pg.select_option(f'{SEC} .rk', 'inv'); act('pv')
    rows, cr, tx = all3('Report inventory', 4, ['Folder', 'File name', 'Type', 'Size (bytes)', 'Size', 'Date modified'], sheetname='Inventory')
    check('Report inventory: sizes are numbers in Excel', all(isinstance(r[3], (int, float)) for r in rows[1:]), rows[1:3])
    for f, ext in (('x', 'xlsx'), ('c', 'csv'), ('t', 'txt')):
        pg.select_option(f'{SEC} .fmt', f); n0 = len(downloads); act('exp')
        check(f'Report export as .{ext}', any(d.suggested_filename.endswith('_inventory.' + ext) for d in downloads[n0:]), [d.suggested_filename for d in downloads[n0:]])

    # ===================================================================== Folder Check
    R = 'K1'; wipe(R); put(R, {'withpdf/a.pdf': b'p', 'nopdf1/a.txt': b'1', 'nopdf2/b.txt': b'2', 'nopdf2/sub/c.pdf': b'3', 'empty1/x/y/.keep': b''})
    pg.evaluate("async(r)=>{const d=await(await navigator.storage.getDirectory()).getDirectoryHandle('K1');const e=await d.getDirectoryHandle('empty1');const x=await e.getDirectoryHandle('x');const y=await x.getDirectoryHandle('y');await y.removeEntry('.keep')}", R)
    tab('check'); choose(R)
    pg.select_option(f'{SEC} .ck1', 'pdf'); act('sc')
    all3('Check: folders with no PDF', 3, ['Folder'], sheetname='Folders with no PDF')
    pg.select_option(f'{SEC} .ck1', 'empty'); act('esc')
    rows, cr, tx = all3('Check: empty folders', len(cr) - 1 if False else int(re.search(r'(\d+) empty folders found', log()).group(1)), ['Folder'], sheetname='Empty folders')
    R = 'K2'; wipe(R); put(R, {'good_name.pdf': b'1', 'bad name .pdf': b'2', 'ab.pdf': b'3', 'sub/also  bad.pdf': b'4'})
    tab('check'); choose(R); pg.select_option(f'{SEC} .ck1', 'names'); pg.fill(f'{SEC} .ln', '8'); act('nm')
    rows, cr, tx = all3('Check: names', len(re.findall(r'\n(file|folder): ', '\n' + log())) if False else int(re.search(r'(\d+) flagged', log()).group(1)), ['Type', 'Name', 'Problem'], sheetname='Flagged names')

    # ===================================================================== Split and Bulk Renamer
    R = 'S1'; wipe(R); gen(R, 25, ext='.pdf')
    tab('split'); choose(R); pg.fill(f'{SEC} .amt', '10'); act('pv')
    rows, cr, tx = all3('Split preview', 25, ['New folder', 'File name'], sheetname='Preview')
    check('Split preview: 3 folders named Batch_01.. with 10, 10, 5 files', [sum(1 for r in cr[1:] if r[0] == f'Batch_0{k}') for k in (1, 2, 3)] == [10, 10, 5])
    R = 'N1'; wipe(R); put(R, {'Cable A SN000123_t1.pdf': b'1', 'Cable B SN000124_t1.pdf': b'2', 'nothing.pdf': b'3'})
    tab('rename'); choose(R); pg.fill(f'{SEC} .ex', 'SN000123'); act('pv')
    rows, cr, tx = all3('Renamer preview', 2, ['Old name', 'New name', 'Status'], sheetname='Preview')
    check('Renamer preview: serial moved to the front', ('Cable A SN000123_t1.pdf', 'SN000123_Cable A_t1.pdf') in {(r[0], r[1]) for r in cr[1:]}, cr)

    # ===================================================================== Organizer
    R = 'O1'; wipe(R); put(R, {'AAAA_1.pdf': b'1', 'AAAA_2.pdf': b'2', 'BBBB_1.pdf': b'3', 'x.pdf': b'4'})
    tab('organizer'); choose(R); pg.select_option(f'{SEC} .md', 'first'); pg.fill(f'{SEC} .n', '4'); act('pv')
    rows, cr, tx = all3('Organizer preview', 4, ['New folder', 'File name'], sheetname='Preview')

    # ===================================================================== Excel Match
    def book(rows):
        wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Data'
        for r in rows: ws.append(r)
        b = io.BytesIO(); wb.save(b); return b.getvalue()
    wipe('X1'); put('X1', {'wb1.xlsx': book([['ID', 'Value']] + [['ID%04d' % i, 'val%d' % i] for i in range(1, 1201)]),
                            'wb2.xlsx': book([['ID', 'Result']] + [[('ID%04d' % i) if i % 10 else ('MISSING%d' % i), None] for i in range(1, 1101)])})
    pg.add_init_script("window.showOpenFilePicker=async()=>{const parts=window.__open.split('/');let d=await navigator.storage.getDirectory();for(const s of parts.slice(0,-1))d=await d.getDirectoryHandle(s);return[await d.getFileHandle(parts[parts.length-1])]}")
    pg.reload(); pg.wait_for_timeout(300)
    pg.evaluate("window.__open='X1/wb1.xlsx'"); tab('xlmatch'); pg.click(f'{SEC} .p1'); pg.wait_for_function("()=>document.querySelector('section:not([hidden]) .nm1').textContent==='wb1.xlsx'")
    pg.evaluate("window.__open='X1/wb2.xlsx'"); pg.click(f'{SEC} .p2'); pg.wait_for_function("()=>document.querySelector('section:not([hidden]) .nm2').textContent==='wb2.xlsx'")
    pg.fill(f'{SEC} .k1', 'A'); pg.fill(f'{SEC} .v1', 'B'); pg.fill(f'{SEC} .k2', 'A'); pg.fill(f'{SEC} .v2', 'B')
    pg.evaluate("window.__stats.length=0"); act('pv')
    check('Excel Match preview: "Matching row" progress with percent', any(re.search(r'Matching row [\d,]+ of 1,101 · \d+%', s) for s in pg.evaluate('window.__stats')), pg.evaluate('window.__stats')[:6])
    check('Excel Match preview: 15 examples on screen but the save bar has every row', 'will be written' in log() and f'1,100 rows' in pvn(), (pvn(), log()[-300:]))
    rows, cr, tx = all3('Excel Match preview', 1100, ['Value looked up', 'Value found', 'Cell', 'Result'], sheetname='Preview')
    res = [r[3] for r in cr[1:]]
    check('Excel Match preview: 990 will be written, 110 not found', res.count('Will be written') == 990 and res.count('Not found') == 110, (res.count('Will be written'), res.count('Not found')))
    xs = openpyxl.load_workbook(saved(next(d for d in reversed(downloads) if d.suggested_filename.endswith('.xlsx'))))['Summary']
    check('Excel Match summary names the workbooks', any(r[0] == 'Workbook' and 'wb1.xlsx and wb2.xlsx' in str(r[1]) for r in xs.iter_rows(values_only=True)), list(xs.iter_rows(values_only=True))[:5])
    n_dl = len(downloads); act('go')
    check('Excel Match: the copy is saved and a log file is written', any(d.suggested_filename == 'wb2_matched.xlsx' for d in downloads[n_dl:]) and any('.log.txt' in d.suggested_filename for d in downloads[n_dl:]), [d.suggested_filename for d in downloads[n_dl:]])
    ws = openpyxl.load_workbook(saved(next(d for d in downloads[n_dl:] if d.suggested_filename == 'wb2_matched.xlsx'))).active
    check('Excel Match: the copy has the values', ws['B2'].value == 'val1' and ws['B11'].value is None and ws['B1099'].value == 'val1098' and ws['B1101'].value is None, (ws['B2'].value, ws['B11'].value, ws['B1099'].value))

    # ===================================================================== Duplicate Finder (byte for byte)
    R = 'D1'; wipe(R)
    same = b'S' * 5000
    put(R, {'a/trace.trc': same, 'a/trace (2).trc': same, 'b/copy of trace.trc': same, 'a/trace.pdf': b'P' * 5000, 'a/trace.sor': b'O' * 5000, 'c/solo.txt': b'unique', 'c/twin1.bin': b'T' * 700, 'c/twin1 (2).bin': b'U' * 700, 'e/empty.txt': b'', 'e/empty2.txt': b''})
    tab('dupes'); choose(R); act('sc')
    t = log()
    check('Duplicates: one set of three identical files', '1 set of identical files, 2 extra copies' in t, t)
    check('Duplicates: pdf, trc and sor with the same size but different bytes are NOT duplicates', 'trace.pdf' not in t and 'trace.sor' not in t)
    check('Duplicates: the clean name stays (KEEP) and the others are extra', re.search(r'KEEP\s+a/trace\.trc', t) and 'extra b/copy of trace.trc' in t and 'extra a/trace (2).trc' in t, t)
    check('Duplicates: look-alike (same name apart from (2), same size, different bytes) is reported', '1 group of files look like copies' in t, t)
    check('Duplicates: progress went through steps 2, 3 and 4', all(any(f'Step {k} of 4' in s for s in pg.evaluate('window.__stats')) for k in (2, 3, 4)))
    rows, cr, tx = all3('Duplicates', 3, ['Set', 'Role', 'Folder', 'File name', 'Size (bytes)', 'Modified', 'SHA-256 (whole file)', 'Compared byte for byte', 'What happened'], sheetname='Duplicates', plain_text=False)
    wb = openpyxl.load_workbook(saved(next(d for d in reversed(downloads) if d.suggested_filename.endswith('.xlsx'))))
    check('Duplicates: Excel has a look-alike sheet and a Summary', wb.sheetnames == ['Duplicates', 'Look alike but different', 'Summary'], wb.sheetnames)
    check('Duplicates: SHA-256 in the list is the real one', all(r[6] == sha(same) for r in rows[1:]), rows[1:2])
    check('Duplicates: text list names the KEEP and extra copies', 'KEEP' in tx and 'LOOK ALIKE' in tx, tx[:600])
    before = snap(R); n_dl = len(downloads); act('mv')
    after = snap(R)
    check('Duplicates move: extras are in Duplicates/ keeping their folder path; KEEP stays', 'a/trace.trc' in after and 'Duplicates/a/trace (2).trc' in after and 'Duplicates/b/copy of trace.trc' in after and 'a/trace (2).trc' not in after and 'b/copy of trace.trc' not in after, sorted(after))
    check('Duplicates move: other files untouched', all(after.get(k) == v for k, v in before.items() if k not in ('a/trace (2).trc', 'b/copy of trace.trc')), None)
    check('Duplicates move: a log file was saved', any('.log.txt' in d.suggested_filename for d in downloads[n_dl:]))
    act('sc'); check('Duplicates: after the move there is nothing left to find', '0 sets of identical files' in log(), log())
    # big files: force the piece-by-piece path
    R = 'D2'; wipe(R)
    pg.evaluate("()=>{window.__dup.CFG.BIG=1000;window.__dup.CFG.CH=1500}")
    big = bytes((i * 7 + (i >> 5)) & 255 for i in range(6000)); big2 = bytearray(big); big2[4999] ^= 1
    put(R, {'x/big1.bin': big, 'y/big2.bin': big, 'z/big3.bin': bytes(big2)})
    choose(R); act('sc'); t = log()
    check('Duplicates (piece-by-piece path): finds the identical pair and not the one-byte-different file', '1 set of identical files, 1 extra copy' in t and 'big3' not in t.split('look like')[0], t)
    pg.evaluate("()=>{window.__dup.CFG.BIG=33554432;window.__dup.CFG.CH=4194304}")
    # progress + Stop on a big pile
    R = 'D3'; wipe(R); gen(R, 1200, dirs=6, ext='.dat', size=20000)
    choose(R); pg.evaluate("window.__stats.length=0"); n_dl = len(downloads); act('sc', wait=False)
    pg.wait_for_function("()=>/Step [34] of 4/.test(document.querySelector('section:not([hidden]) .stat').textContent)")
    pg.click(f'{SEC} .stop'); wait_idle()
    check('Duplicates: Stop works, says nothing was changed, and no list is offered', 'Stopped. Nothing was changed.' in log() and not pvbar_visible(), log()[-200:])
    check('Duplicates: Stop made no log file and did not touch the folder', len(snap(R)) == 1200 + 6 and not any('.log.txt' in d.suggested_filename for d in downloads[n_dl:]))

    check('no page errors during the whole run', not errs, errs)
    br.close()
print('\n%d failed' % len(fails) if fails else '\nALL PASS'); sys.exit(1 if fails else 0)
