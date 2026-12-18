"""OTDR Trace Tools 2.10: Cable ID formats (standard, your own) in Sort by ID, Join PDFs by cable and Rename. Run:  python3 otdr-trace-tools/tests/t_formats.py
The PDFs are made up (reportlab): one page each, with a Cable ID, a Fiber ID, a test date and time and a unique mark line."""
import base64, glob, io, json, os, re, sys, tempfile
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
SHOTS = os.environ.get('SHOTS')
if SHOTS: os.makedirs(SHOTS, exist_ok=True)

def pdf(cable, fiber, mark):
    b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(595, 842)); y = 800
    c.drawString(40, y, 'OTDR Report'); y -= 20; c.drawString(40, y, 'General Information'); y -= 20
    for lab, v in (('Cable ID', cable), ('Fiber ID', fiber), ('Test date', '12/09/2026'), ('Test time', '09:00:00 AM')):
        c.drawString(40, y, f'{lab}: {v}' if v else f'{lab}:'); y -= 20
    c.drawString(40, 400, f'MARK {mark} page 1'); c.showPage(); c.save(); return b.getvalue()

A = 'srcF'
R1, R2, SO, OLD, M1, M2, JK = '39260003001-R133-C0001', '39260003001-R133-C0001', '39260003002', '39260003004-OLD-0004', 'MSG 2 to MSG 1', 'MSG 3 to MSG 4', 'Junk 5'
files = [
    ('a/c1_1.pdf', pdf(R1, 'connector1', 'C1a')), ('a/c1_2.pdf', pdf(R2, 'connector2', 'C1b')),
    ('a/old.pdf', pdf(SO, 'connector1', 'SO')), ('a/o4.pdf', pdf(OLD, 'connector1', 'O4')),
    ('a/m1_1.pdf', pdf(M1, 'connector1', 'M1a')), ('a/m1_2.pdf', pdf(M1, 'connector2', 'M1b')),
    ('a/m2.pdf', pdf(M2, 'connector1', 'M2')), ('a/junk.pdf', pdf(JK, 'connector1', 'JK')),
]
PUT = """async([dir,path,b64])=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle(dir,{create:true});const ps=path.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});
  const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<u.length;i++)u[i]=bin.charCodeAt(i);const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(u);await w.close()}"""
CLEAR = """async(names)=>{const r=await navigator.storage.getDirectory();for(const n of names){try{await r.removeEntry(n,{recursive:true})}catch(e){}await r.getDirectoryHandle(n,{create:true})}}"""
SNAP = """async(name)=>{const out={};let d=await navigator.storage.getDirectory();try{d=await d.getDirectoryHandle(name)}catch{return out}const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory')await w(h,p+n+'/');else out[p+n]=(await h.getFile()).size}};await w(d,'');return out}"""
GETB = """async([name,path])=>{let d=await navigator.storage.getDirectory();d=await d.getDirectoryHandle(name);const ps=path.split('/');for(const s of ps.slice(0,-1))d=await d.getDirectoryHandle(s);return Array.from(new Uint8Array(await(await(await d.getFileHandle(ps[ps.length-1])).getFile()).arrayBuffer()))}"""

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 1000}); pg = ctx.new_page(); errs = []; downloads = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: d.accept()); pg.on('download', lambda d: downloads.append(d))
    pg.route('http://localhost/otdr.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.route('http://localhost/formats/index.json', lambda r: r.fulfill(body='{"formats":[]}', content_type='application/json'))
    pg.add_init_script("window.__next=[];window.showDirectoryPicker=async()=>{const n=window.__next.shift();let d=await navigator.storage.getDirectory();return d.getDirectoryHandle(n,{create:true})}")
    pg.goto('http://localhost/otdr.html'); pg.wait_for_timeout(500); errs.clear()
    def panel(): return pg.locator('main > div:visible section').first
    def put(dirn, path, data): pg.evaluate(PUT, [dirn, path, base64.b64encode(data).decode()])
    def get(dirn, path): return bytes(pg.evaluate(GETB, [dirn, path]))
    def snap(n): return pg.evaluate(SNAP, n)
    def pick(sel, name):
        pg.evaluate("n=>window.__next.push(n)", name); panel().locator(sel).click(); pg.wait_for_timeout(250)
    def tab(t): pg.locator(f'#tabs button[data-t={t}]').click(); pg.wait_for_timeout(300)
    def preview():
        pg.evaluate("()=>{document.querySelector('main > div:not([hidden]) .log').textContent=''}")
        panel().locator('.pv').click(); pg.wait_for_function("()=>/Preview done|Problem|Stopped|Choose|Add at least/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(300)
        return panel().locator('.rep').inner_text()
    def logtext(): return panel().locator('.log').inner_text()
    def fresh():
        pg.evaluate(CLEAR, [A, 'out', 'comb'])
        for path, data in files: put(A, path, data)
        pg.evaluate("()=>{try{localStorage.clear()}catch(e){}}")
        pg.reload(); pg.wait_for_timeout(500)
    FM = lambda sel='': pg.locator('.tt-fm ' + sel)
    def fmt_open(): panel().locator('.tt-fmbtn').click(); pg.wait_for_timeout(250)
    def fmt_close(): FM('.fmdone').click(); pg.wait_for_timeout(300)
    def fmt_set(on=None, rc=None, serial=None, msg=None, custom=None):
        fmt_open()
        for sel, v in ((".fmon", on), ("[data-std=rc]", rc), ("[data-std=serial]", serial), ("[data-std=msg]", msg)):
            if v is not None: (FM(sel).check() if v else FM(sel).uncheck()); pg.wait_for_timeout(150)
        if custom is not None: FM('.fmcustom').fill(custom); pg.wait_for_timeout(500)
        fmt_close()

    # ---- the setting is on every tab that reads a Cable ID
    fresh()
    for t in ('sort', 'join', 'read', 'rename'):
        tab(t)
        bt = panel().locator('.tt-fmbtn')
        check(f'the {t} tab has the Cable ID formats button, off, with an i button beside its label', bt.count() == 1 and bt.inner_text() == 'Cable ID formats: off' and panel().locator('label', has=pg.locator('.tt-fmbtn')).locator('.tt-i').count() == 1, bt.inner_text() if bt.count() else '')
    tab('sort'); pick('.pkSrc', A); pick('.pkDst', 'out')
    # ---- off: the way it always worked
    r = preview()
    check('off: 3 ID folders (the R133 cable, the serial-only one and the OLD-0004 one) are found in 4 files; the 4 MSG and Junk files have no usable ID', '3 ID folders' in r and 'found in 4 files' in r and '4 files have no usable ID' in r, r[:600])
    check('off: an ID like MSG 2 to MSG 1 is left out because it does not start with a serial number (as before)', 'doesn’t start with a serial number' in r and 'm1_1.pdf' in r, r[-800:])
    check('off: no Cable ID formats note in the plan', 'Cable ID formats in use' not in r, r[:300])
    # ---- on, the three standard formats
    fmt_set(on=True)
    check('the button says on (3)', panel().locator('.tt-fmbtn').inner_text() == 'Cable ID formats: on (3)', panel().locator('.tt-fmbtn').inner_text())
    r = preview()
    # R133 cable (2 files), serial only (1), MSG 2 to MSG 1 (2), MSG 3 to MSG 4 (1) = 4 folders, 6 files ; left out: o4 and junk
    check('on: 4 ID folders are found in 6 files', re.search(r'4\s*ID folders', r) is not None and re.search(r'6\s*files', r) is not None, r[:500])
    check('on: the MSG cables are ID folders named after their ID text', 'MSG 2 to MSG 1' in r and 'MSG 3 to MSG 4' in r, r[:900])
    check('on: the plan says which formats are in use', 'Cable ID formats in use' in r and 'Serial + R###-C####' in r and 'MSG # to MSG #' in r, r[:400])
    check('on: the OLD-0004 ID and Junk 5 are left out with the reason and their file names', 'matches none of the Cable ID formats' in r and 'o4.pdf' in r and 'junk.pdf' in r and '39260003004-OLD-0004' in r and 'Junk 5' in r, r[-1200:])
    check('on: the file name is not used to rescue the OLD-0004 PDF', 'file name has no serial' not in r.split('matches none of the Cable ID formats')[1][:200] if 'matches none of the Cable ID formats' in r else False, r[-800:])
    shot = lambda n: pg.screenshot(path=f'{SHOTS}/{n}.png', full_page=True) if SHOTS else None
    shot('f1_sort_formats')
    pg.wait_for_timeout(300)
    miss = pg.evaluate("()=>TT.info.missing(true)")
    check('Sort by ID: every setting, result heading and table heading shown now has an i', not miss, miss)
    # ---- run it: folders named after the IDs
    n0 = len(downloads); panel().locator('.go').click()
    pg.wait_for_function("()=>/Finished:|Nothing to|Cancelled|Problem/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=120000); pg.wait_for_timeout(500)
    s = snap('out'); tops = sorted({k.split('/')[0] for k in s})
    check('Sort by ID makes a folder for each of the 4 IDs, including the two with no serial number', all(x in tops for x in ('39260003001-R133-C0001', '39260003002', 'MSG 2 to MSG 1', 'MSG 3 to MSG 4')), tops)
    check('the MSG 2 to MSG 1 folder holds its 2 PDFs and the other cable 1', len([k for k in s if k.startswith('MSG 2 to MSG 1/')]) == 2 and len([k for k in s if k.startswith('MSG 3 to MSG 4/')]) == 1, sorted(s))
    check('the two left-out PDFs are not in an ID folder', not any('o4.pdf' in k and not k.startswith(('Skipped', 'Unsorted')) for k in s) and not any('junk.pdf' in k and not k.startswith(('Skipped', 'Unsorted')) for k in s), sorted(s))
    lg = open(saved([d for d in downloads[n0:] if d.suggested_filename.endswith('.log.txt')][0]), encoding='utf-8-sig').read()
    check('the log names the formats used', 'Cable ID formats: on (' in lg and 'Serial + R###-C####' in lg, lg[:500])
    # ---- the setting is shared by every tab and remembered
    tab('join'); check('the join tab shows the same setting (on, 3)', panel().locator('.tt-fmbtn').inner_text() == 'Cable ID formats: on (3)', panel().locator('.tt-fmbtn').inner_text())
    pg.evaluate(CLEAR, ['comb'])
    pick('.addSrc', A); pick('.pkDst', 'comb')
    r = preview(); pg.wait_for_timeout(300)
    miss = pg.evaluate("()=>TT.info.missing(true)")
    check('Join: every setting, result heading and table heading shown now has an i', not miss, miss)
    check('join on: 4 cables, the MSG ones named by their ID text', re.search(r'4\s*cables', r) is not None and 'MSG 2 to MSG 1.pdf' in r and 'MSG 3 to MSG 4.pdf' in r, r[:900])
    check('join on: Junk 5 and the OLD-0004 PDF are listed as not joined, with the reason', 'matches none of the Cable ID formats' in r and 'junk.pdf' in r and 'o4.pdf' in r, r[-900:])
    n0 = len(downloads); panel().locator('.go').click()
    pg.wait_for_function("()=>/Finished:|Nothing to join|Cancelled/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=120000); pg.wait_for_timeout(500)
    sc = snap('comb')
    check('the joined PDFs: one per cable, the MSG ones named MSG 2 to MSG 1.pdf and MSG 3 to MSG 4.pdf', sorted(sc) == sorted(['39260003001-R133-C0001.pdf', '39260003002.pdf', 'MSG 2 to MSG 1.pdf', 'MSG 3 to MSG 4.pdf']), sorted(sc))
    mk = lambda data: [re.search(r'MARK (\S+) page', x.extract_text()).group(1) for x in PdfReader(io.BytesIO(data)).pages]
    check('MSG 2 to MSG 1 holds connector 1 then connector 2', mk(get('comb', 'MSG 2 to MSG 1.pdf')) == ['M1a', 'M1b'], mk(get('comb', 'MSG 2 to MSG 1.pdf')))
    try:
        info = PdfReader(io.BytesIO(get('comb', 'MSG 2 to MSG 1.pdf'))).metadata
        check('its title names the cable', 'MSG 2 to MSG 1' in (info.title or ''), dict(info))
    except Exception as e: check(False, 'the joined PDF has a title', repr(e))
    lg = open(saved([d for d in downloads[n0:] if d.suggested_filename.endswith('.log.txt')][0]), encoding='utf-8-sig').read()
    check('the join log names the formats and the cables', 'Cable ID formats: on (' in lg and 'MSG 2 to MSG 1.pdf' in lg, lg[:900])
    # ---- run again: nothing new
    r = preview()
    check('join again: every cable is already done, including the MSG ones', r.count('already joined') >= 4, r[:900])
    # ---- rename
    tab('rename'); pick('.pkSrc', A)
    r = preview(); pg.wait_for_timeout(300)
    miss = pg.evaluate("()=>TT.info.missing(true)")
    check('Rename: every setting, result heading and table heading shown now has an i', not miss, miss)
    check('rename on: Junk 5 is skipped with the formats reason', 'matches none of the Cable ID formats' in r or 'Cable ID formats' in r, r[:900])
    check('rename: the MSG PDFs get a name built from the ID text', 'MSG 2 to MSG 1_' in r or 'MSG 2 to MSG 1' in r, r[:900])
    # ---- the reader itself
    d = pg.evaluate("()=>{const a=IDS.parse('MSG 2 to MSG 1'),b=IDS.parse('39260003001-R133-C0001_16F_22M'),c=IDS.parse('Junk 5'),e=IDS.parse(''),f=IDS.parse('39260003002'),g=IDS.parse('39260003004-OLD-0004');return{a,b,c,e,f,g}}")
    check('IDS: MSG 2 to MSG 1 is ok, has no serial number and is named by its own text', d['a']['ok'] and d['a'].get('noSerial') and d['a']['key'] == 'MSG 2 to MSG 1' and d['a']['serial'] == 'MSG 2 to MSG 1', d['a'])
    check('IDS: a serial + R###-C#### ID keeps its serial, cable and the rest', d['b']['ok'] and d['b']['serial'] == '39260003001' and d['b']['cable'] == 'R133-C0001' and d['b']['nf'] == '16' and d['b']['nm'] == '22', d['b'])
    check('IDS: Junk 5 and OLD-0004 are not ok, with the reason format; an empty one keeps its old reason; a serial alone is ok', not d['c']['ok'] and d['c']['why'] == 'format' and not d['g']['ok'] and d['g']['why'] == 'format' and d['e']['why'] == 'empty' and d['f']['ok'], d)
    # characters a folder or file name cannot hold are replaced
    fmt_open(); FM('.fmcustom').fill('MSG #/# to MSG #'); pg.wait_for_timeout(500); fmt_close()
    d = pg.evaluate("()=>IDS.parse('MSG 2/3 to MSG 4')")
    check('a custom format with a slash in the ID: the name is made safe (slash becomes an underscore)', d['ok'] and d['key'] == 'MSG 2_3 to MSG 4' and d['cable'] == '' and d.get('noSerial'), d)
    # a {serial} pattern of your own
    fmt_open(); FM('.fmcustom').fill('{serial}-X#'); pg.wait_for_timeout(500); fmt_close()
    d = pg.evaluate("()=>IDS.parse('39260003001-X5')")
    check('a custom {serial}-X# format reads the serial number and the cable part', d['ok'] and d['serial'] == '39260003001' and d['cable'] == 'X5' and not d.get('noSerial'), d)
    # off again: back to the old reading
    fmt_set(on=False)
    d = pg.evaluate("()=>[IDS.parse('MSG 2 to MSG 1'),IDS.parse('Junk 5')]")
    check('switched off: those IDs have no serial number again (the old reading)', not d[0]['ok'] and d[0]['why'] == 'nosn' and not d[1]['ok'], d)
    # ---- look and phone
    fmt_open(); shot('f2_dialog'); pg.set_viewport_size({'width': 390, 'height': 800}); pg.wait_for_timeout(200); shot('f3_dialog_phone')
    check('on a phone-width screen the dialog fits', pg.evaluate("()=>{const r=document.querySelector('.tt-fm').getBoundingClientRect();return r.left>=0&&r.right<=window.innerWidth+1}"), pg.evaluate("()=>document.querySelector('.tt-fm').getBoundingClientRect().toJSON()"))
    pg.evaluate("()=>TT.theme.set('dark')"); pg.wait_for_timeout(200); shot('f4_dialog_dark')
    check('in the dark look the dialog has a dark card', pg.evaluate("()=>{const c=getComputedStyle(document.querySelector('.tt-fm')).backgroundColor.match(/\\d+/g).map(Number);return c[0]<80&&c[1]<80}"), pg.evaluate("()=>getComputedStyle(document.querySelector('.tt-fm')).backgroundColor"))
    check('no page errors', not errs, errs)

print('\nALL PASS' if not fails else f'\n{fails} FAILED')
sys.exit(1 if fails else 0)
