"""Tests for Work Tools Fast 1.0 (File Toolkit 3.0): a move is one rename, every copy is compared byte for byte, several files at once.
Run from anywhere:  python3 workfast/tests/t_fast.py        (made-up data only; needs Playwright)
The real Work Tools Fast page runs in headless Chromium with a stand-in folder picker (the browser's private file system, which can rename files).
Every scenario builds folders from scratch, drives the tool with real clicks, and compares the folders with a SHA-256 snapshot taken before."""
import base64, functools, glob, http.server, os, random, re, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); PROG = ROOT + '/hubs/programs'
fails = []
def check(ok, what, extra=''):
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:900]), flush=True)
    if not ok: fails.append(what)
def newest():
    found = glob.glob(PROG + '/Work_Tools_Fast_v*.html')
    return max(found, key=lambda p: tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.')))
FILE = os.path.basename(newest())
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=PROG))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/%s' % (srv.server_address[1], FILE)
rnd = random.Random(3012)
blob = lambda n: rnd.randbytes(n)

INIT = """
window.__pick='Tool Logs';window.__mv=[];window.__cw=[];
window.showDirectoryPicker=async function(o){let d=await navigator.storage.getDirectory();for(const s of window.__pick.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d};
(()=>{FileSystemDirectoryHandle.prototype.queryPermission=async function(){return 'granted'};FileSystemDirectoryHandle.prototype.requestPermission=async function(){return 'granted'};
const m=FileSystemFileHandle.prototype.move;FileSystemFileHandle.prototype.move=async function(...a){window.__mv.push(this.name);
 if(window.__nomove)throw new DOMException('not here','NotSupportedError');
 if(window.__refuse&&window.__refuse.test(this.name))throw new DOMException('the file is in use','NoModificationAllowedError');return m.apply(this,a)};
const c=FileSystemFileHandle.prototype.createWritable;FileSystemFileHandle.prototype.createWritable=async function(...a){window.__cw.push(this.name);const w=await c.apply(this,a);
 if(window.__corrupt&&window.__corrupt.test(this.name)){let first=true;return new WritableStream({async write(ch){if(first){first=false;ch=new Uint8Array(ch);if(ch.length)ch[0]^=1}return w.write(ch)},close(){return w.close()},abort(r){return w.abort(r)}})}
 return w};
const rm=FileSystemDirectoryHandle.prototype.removeEntry;let n=0;FileSystemDirectoryHandle.prototype.removeEntry=async function(...a){const x=await rm.apply(this,a);if(window.__stopAfter&&++n>=window.__stopAfter){window.__stopAfter=0;n=0;const b=document.querySelector('section:not([hidden]) .stop');b&&b.click()}return x}})();
"""
PUT = """async({root,files,dirs})=>{const r=await navigator.storage.getDirectory();let d=r;for(const s of root.split('/'))d=await d.getDirectoryHandle(s,{create:true});
for(const p of dirs){let cur=d;for(const s of p.split('/'))cur=await cur.getDirectoryHandle(s,{create:true})}
for(const[p,b]of Object.entries(files)){const parts=p.split('/');let cur=d;for(const s of parts.slice(0,-1))cur=await cur.getDirectoryHandle(s,{create:true});const fh=await cur.getFileHandle(parts[parts.length-1],{create:true});const w=await fh.createWritable();const t=atob(b),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);await w.write(u);await w.close()}}"""
SNAP = """async([root,withTime])=>{const out={};let d=await navigator.storage.getDirectory();try{for(const s of root.split('/'))d=await d.getDirectoryHandle(s)}catch{return out}
const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory'){out[p+n+'/']='dir';await w(h,p+n+'/')}else{const f=await h.getFile();const x=hex(await crypto.subtle.digest('SHA-256',await f.arrayBuffer()));out[p+n]=withTime?[x,f.lastModified]:x}}};await w(d,'');return out}"""
WIPE = """async(root)=>{let d=await navigator.storage.getDirectory();const parts=root.split('/');for(const s of parts.slice(0,-1))d=await d.getDirectoryHandle(s,{create:true});try{await d.removeEntry(parts[parts.length-1],{recursive:true})}catch{}}"""
FLIP = """async({root,a})=>{let d=await navigator.storage.getDirectory();for(const s of root.split('/'))d=await d.getDirectoryHandle(s);const parts=a.split('/');for(const s of parts.slice(0,-1))d=await d.getDirectoryHandle(s);
const fh=await d.getFileHandle(parts[parts.length-1]);const u=new Uint8Array(await(await fh.getFile()).arrayBuffer());u[u.length-1]^=1;const w=await fh.createWritable();await w.write(u);await w.close()}"""
RENAMES = """async({root,from,to})=>{let d=await navigator.storage.getDirectory();for(const s of root.split('/'))d=await d.getDirectoryHandle(s);const fh=await d.getFileHandle(from);await fh.move(to)}"""

with sync_playwright() as p:
    kw = {'executable_path': os.environ.get('CHROME_PATH') or ('/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)}
    if not kw['executable_path']: kw = {}
    br = p.chromium.launch(args=['--no-sandbox'], **kw)
    ctx = br.new_context(viewport={'width': 1366, 'height': 900}, accept_downloads=True)
    pg = ctx.new_page(); pg.set_default_timeout(90000)
    errs, dialogs = [], []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' and 'ERR_' not in m.text and '403' not in m.text else None)
    pg.on('dialog', lambda d: (dialogs.append(d.message), d.accept()))
    pg.add_init_script(INIT); pg.goto(URL); pg.wait_for_timeout(500)

    def put(root, files=None, dirs=None): pg.evaluate(PUT, {'root': root, 'files': {k: base64.b64encode(v).decode() for k, v in (files or {}).items()}, 'dirs': dirs or []})
    def snap(root, t=False): return pg.evaluate(SNAP, [root, t])
    def wipe(root): pg.evaluate(WIPE, root)
    def setpick(n):
        for f in pg.frames:
            try: f.evaluate('(n)=>{window.__pick=n}', n)
            except Exception: pass
    def frame():
        for _ in range(100):
            el = pg.query_selector('iframe[data-part=ft]')
            if el:
                f = el.content_frame()
                if f and f.evaluate("()=>!!document.querySelector('section:not([hidden]) .pk')"): return f
            pg.wait_for_timeout(100)
        raise Exception('File Toolkit did not open')
    def open_tool(tid):
        pg.click('#openall'); pg.click('#list button.tb[data-id=%s]' % tid); pg.wait_for_timeout(500)
        fr = frame(); fr.wait_for_function("()=>!!document.querySelector('section:not([hidden]) .pk')")
        fr.evaluate("()=>{window.__mv=[];window.__cw=[];window.__nomove=0;window.__refuse=null;window.__corrupt=null;window.__stopAfter=0}"); return fr
    SEC = 'section:not([hidden])'
    def pick(fr, name, second=False):
        setpick(name); fr.click(SEC + (' .pk2' if second else ' .pk'))
        fr.wait_for_function("(t)=>document.querySelector('section:not([hidden]) .path%s').textContent===t" % ('2' if second else ''), arg=name.split('/')[-1])
    def idle(fr): fr.wait_for_timeout(200); fr.wait_for_function("()=>[...document.querySelectorAll('section:not([hidden]) [data-a]')].every(b=>!b.disabled)", timeout=180000); fr.wait_for_timeout(300)
    def click(fr, a): fr.click(SEC + ' [data-a="%s"]' % a); fr.wait_for_timeout(150); idle(fr)
    def go(fr): click(fr, 'go')
    def logtext(fr): return fr.inner_text(SEC + ' .log')
    def moves(fr): return fr.evaluate("()=>window.__mv.length")
    def writes(fr): return [n for n in fr.evaluate("()=>window.__cw") if not re.match(r'^(p\d{4}\.jsonl|log\.txt|.*settings\.json|undo-\d+\.json)$', n)]
    def fa(fr, v): fr.fill(SEC + ' .fa', str(v)); fr.dispatch_event(SEC + ' .fa', 'change')
    def panel_open():
        if pg.evaluate("document.querySelector('#logpanel').hidden"): pg.click('#logbtn')
        pg.wait_for_function("()=>{const r=document.querySelector('#logpanel .runs');return !r||![...r.querySelectorAll('p.st')].some(p=>p.textContent.startsWith('Reading the journals'))}"); pg.wait_for_timeout(150)
    def panel_close():
        if not pg.evaluate("document.querySelector('#logpanel').hidden"): pg.keyboard.press('Escape')
    def undo_latest():
        panel_open(); pg.click('#logpanel .run >> nth=0 >> button')
        pg.wait_for_function("()=>{const b=[...document.querySelectorAll('#logpanel .runs button')].map(x=>x.textContent);return b.includes('Back')&&!/^(Opening|Reading|Checking)/.test((document.querySelector('#logpanel .runs p.st')||{textContent:''}).textContent)}", timeout=60000)
        sm = pg.inner_text('#logpanel .runs p.st')
        pg.click('#logpanel .runs button.pri'); pg.wait_for_function("()=>[...document.querySelectorAll('#logpanel .runs button')].some(x=>x.textContent==='Back to the list')", timeout=120000)
        t = pg.inner_text('#logpanel .runs p.st'); pg.click('#logpanel .runs button.pri'); pg.wait_for_timeout(400); panel_close(); return sm, t
    def journal_ops(tool):
        return pg.evaluate("""async(t)=>{let d=await navigator.storage.getDirectory();d=await d.getDirectoryHandle('Tool Logs');d=await d.getDirectoryHandle(t);const runs=[];for await(const[n]of d.entries())runs.push(n);runs.sort();d=await d.getDirectoryHandle(runs[runs.length-1]);
          const names=[];for await(const[n]of d.entries())names.push(n);names.sort();const out=[];for(const n of names)if(/^p\\d+\\.jsonl$/.test(n)){const f=await(await d.getFileHandle(n)).getFile();for(const l of(await f.text()).split('\\n'))if(l.trim())out.push(JSON.parse(l))}return out}""", t=None) if False else pg.evaluate("""async(t)=>{let d=await navigator.storage.getDirectory();d=await d.getDirectoryHandle('Tool Logs');d=await d.getDirectoryHandle(t);const runs=[];for await(const[n]of d.entries())runs.push(n);runs.sort();d=await d.getDirectoryHandle(runs[runs.length-1]);
          const names=[];for await(const[n]of d.entries())names.push(n);names.sort();const out=[];for(const n of names)if(/^p\\d+\\.jsonl$/.test(n)){const f=await(await d.getFileHandle(n)).getFile();for(const l of(await f.text()).split('\\n'))if(l.trim())out.push(JSON.parse(l))}return out}""", tool)

    check(not errs, 'the page loads without errors', errs)
    check(pg.evaluate("document.title").startswith('Work Tools Fast'), 'the page is called Work Tools Fast', pg.evaluate("document.title"))
    # choose the undo folder once
    wipe('jobs'); wipe('Tool Logs')
    setpick('Tool Logs'); pg.click('#logbtn'); pg.click('#logpanel button.pri'); pg.wait_for_function("()=>/Undo folder: Tool Logs/.test(document.querySelector('#logbtn').textContent)"); pg.wait_for_timeout(300); panel_close()

    # ============ 1. Gather Files: a move is a rename ============
    GF = {'top.txt': blob(60), 'A/a.pdf': blob(300), 'B/a.pdf': blob(310), 'C/a.pdf': blob(320), 'A/deep/b.pdf': blob(330), 'B/b.pdf': blob(340), 'C/solo.pdf': blob(350)}
    def gather_run(root, at, extra=None):
        wipe('jobs'); put(root, GF); pg.wait_for_timeout(60); before = snap(root, True)
        fr = open_tool('gather'); pick(fr, root); fr.select_option(SEC + ' .pre', 'flat'); fr.select_option(SEC + ' .mv', '1')
        if not fr.eval_on_selector(SEC + ' .rm', 'e=>e.checked'): fr.check(SEC + ' .rm')
        fa(fr, at)
        if extra: extra(fr)
        go(fr); return fr, before, snap(root, True)
    fr = open_tool('gather')
    check(fr.eval_on_selector(SEC + ' .fa', 'e=>e.value') == '4', 'the Files at once box starts at 4')
    fa(fr, 99); check(fr.eval_on_selector(SEC + ' .fa', 'e=>e.value') == '8', 'the Files at once box stops at 8')
    fa(fr, 0); check(fr.eval_on_selector(SEC + ' .fa', 'e=>e.value') == '1', 'the Files at once box starts at 1 at the lowest')
    fr1, before, after1 = gather_run('jobs/g1', 1)
    names = {k for k in after1 if not k.endswith('/')}
    check(names == {'top.txt', 'a.pdf', 'a (2).pdf', 'a (3).pdf', 'b.pdf', 'b (2).pdf', 'solo.pdf'} and not [k for k in after1 if k.endswith('/')], 'Gather (1 at a time) moved every file up with (2), (3) for the same names and removed the empty folders', sorted(after1))
    check(sorted(v[0] for v in after1.values()) == sorted(v[0] for v in before.values() if v != 'dir'), 'every file has the same bytes as before (nothing lost, nothing doubled)')
    check(moves(fr1) == 6 and writes(fr1) == [], 'the move was done by renaming: six renames and not one file written', (moves(fr1), writes(fr1)))
    byhash = {v[0]: v[1] for v in before.values() if v != 'dir'}
    check(all(byhash[v[0]] == v[1] for v in after1.values()), 'every file keeps its own date modified')
    ref = {k: v[0] for k, v in after1.items()}
    sm, t = undo_latest(); check(snap('jobs/g1') == {k: v if v == 'dir' else v[0] for k, v in before.items()}, 'Undo puts every file back by renaming it and makes the folders again', sorted(set(snap('jobs/g1')) ^ set(before)))
    fr4, before, after4 = gather_run('jobs/g1', 8)
    check({k: v[0] for k, v in after4.items()} == ref, '8 files at once gives exactly the same result as 1 at a time (same names for the same files)')
    check(moves(fr4) == 6 and writes(fr4) == [], 'with 8 at once it is still six renames and nothing written')
    undo_latest()

    # ============ 2. the old way, when the browser cannot rename ============
    fr, before, _ = None, None, None
    wipe('jobs'); put('jobs/g2', GF); before = snap('jobs/g2')
    fr = open_tool('gather'); pick(fr, 'jobs/g2'); fr.select_option(SEC + ' .pre', 'flat'); fr.select_option(SEC + ' .mv', '1'); fa(fr, 4)
    fr.evaluate("()=>{window.__nomove=1}"); go(fr); s = snap('jobs/g2')
    check({k for k in s if not k.endswith('/')} == {'top.txt', 'a.pdf', 'a (2).pdf', 'a (3).pdf', 'b.pdf', 'b (2).pdf', 'solo.pdf'} and sorted(v for v in s.values() if v != 'dir') == sorted(v for v in before.values() if v != 'dir'), 'a browser that cannot rename: the files are copied and removed, and arrive intact', logtext(fr)[-700:])
    check('cannot move a file by renaming' in logtext(fr) and len(writes(fr)) == 6 and moves(fr) == 1, 'it says so once, and tries renaming only once', (moves(fr), writes(fr)))
    undo_latest()

    # ============ 3. one file cannot be renamed: it stays, the rest move ============
    wipe('jobs'); put('jobs/g3', GF); before = snap('jobs/g3')
    fr = open_tool('gather'); pick(fr, 'jobs/g3'); fr.select_option(SEC + ' .pre', 'flat'); fr.select_option(SEC + ' .mv', '1'); fa(fr, 4)
    fr.evaluate("()=>{window.__refuse=/^solo\\.pdf$/}"); go(fr); s = snap('jobs/g3'); lg = logtext(fr)
    check('C/solo.pdf' in s and s['C/solo.pdf'] == before['C/solo.pdf'] and 'solo.pdf' not in s, 'a file that cannot be renamed stays where it is, untouched', sorted(s))
    check('a (3).pdf' in s and 'b (2).pdf' in s and 'Problem' in lg and 'left where it is' in lg, 'the others were moved and the problem is on the screen', lg[-300:])
    undo_latest()
    check(snap('jobs/g3') == before, 'Undo after that run restores everything')

    # ============ 4. every copy is compared byte for byte; a bad copy is removed ============
    wipe('jobs'); put('jobs/g4', {'x.bin': blob(2000), 'y.bin': blob(2100), 'z/w.bin': blob(500)}); before = snap('jobs/g4')
    fr = open_tool('gather'); pick(fr, 'jobs/g4'); fr.select_option(SEC + ' .pre', 'flat'); fr.select_option(SEC + ' .mv', '0'); fa(fr, 4)
    fr.evaluate("()=>{window.__corrupt=/^w\\.bin$/}"); go(fr); s = snap('jobs/g4'); lg = logtext(fr)
    check('w.bin' not in s and s.get('z/w.bin') == before['z/w.bin'], 'a copy that does not match is removed and the original is left alone', sorted(s))
    check('did not match the original' in lg, 'the screen says the copy did not match', lg[-300:])
    check(s.get('x.bin') == before['x.bin'] and s.get('y.bin') == before['y.bin'], 'the other files are still fine')
    fr.evaluate("()=>{window.__corrupt=null}"); go(fr); s = snap('jobs/g4')
    check(s.get('w.bin') == before['z/w.bin'], 'copying again (nothing damaged) works and the copy is identical')

    # ============ 5. Split into Batches, files, move ============
    SF = {'f%02d.txt' % i: blob(100 + i) for i in range(25)}
    wipe('jobs'); put('jobs/s1', SF); before = snap('jobs/s1')
    fr = open_tool('split'); pick(fr, 'jobs/s1'); fr.select_option(SEC + ' .wh', 'f'); fr.select_option(SEC + ' .by', 'per'); fr.fill(SEC + ' .amt', '10'); fr.fill(SEC + ' .pre', 'Batch_'); fr.select_option(SEC + ' .mv', '1'); fa(fr, 4)
    go(fr); s = snap('jobs/s1'); got = {k.split('/')[1]: v for k, v in s.items() if k.startswith('Batch_') and not k.endswith('/')}
    check(set(k for k in s if k.endswith('/')) == {'Batch_01/', 'Batch_02/', 'Batch_03/'} and got == {k: v for k, v in before.items()}, 'Split (files) made three batch folders and every file arrived with its own bytes', sorted(s)[:8])
    sizes = [sum(1 for k in s if k.startswith('Batch_0%d/' % i) and not k.endswith('/')) for i in (1, 2, 3)]
    check(sizes == [10, 10, 5], 'ten, ten and five files', sizes)
    check(moves(fr) == 25 and writes(fr) == [], 'by renaming: 25 renames, no file written', (moves(fr), writes(fr)))
    undo_latest(); check(snap('jobs/s1') == before, 'Undo puts the 25 files back and removes the batch folders')

    # ============ 6. Split into Batches, folders, move ============
    def make_folders(n=30):
        F = {}
        for i in range(n):
            F['F%02d/a.txt' % i] = blob(120 + i); F['F%02d/b.txt' % i] = blob(130 + i); F['F%02d/sub/c.txt' % i] = blob(140 + i)
        return F
    FF = make_folders(); wipe('jobs'); put('jobs/s2', FF, ['F00/emptysub']); before = snap('jobs/s2')
    fr = open_tool('split'); pick(fr, 'jobs/s2'); fr.select_option(SEC + ' .wh', 'd'); fr.select_option(SEC + ' .by', 'per'); fr.fill(SEC + ' .amt', '10'); fr.fill(SEC + ' .pre', 'Batch_'); fr.select_option(SEC + ' .mv', '1'); fa(fr, 4)
    go(fr); s = snap('jobs/s2')
    exp = {}
    for k, v in before.items():
        i = int(k[1:3]); exp['Batch_%02d/%s' % (i // 10 + 1, k)] = v
    exp.update({'Batch_01/': 'dir', 'Batch_02/': 'dir', 'Batch_03/': 'dir'})
    check(s == exp, 'Split (folders) moved 30 folders, 10 to a batch, with everything inside them, even an empty sub folder', sorted(set(s) ^ set(exp))[:6])
    check(moves(fr) == 90 and writes(fr) == [], 'by renaming: 90 renames, no file written', (moves(fr), writes(fr)))
    ops = journal_ops('File Toolkit Fast - Split into Batches')
    check(sum(1 for o in ops if o.get('o') == 'mv') == 90 and sum(1 for o in ops if o.get('o') == 'rd') == 30 and not [o for o in ops if o.get('o') in ('mvd', 'cpd')], 'the journal has 90 renames and 30 removed folders', {o.get('o') for o in ops})
    sm, t = undo_latest()
    check(snap('jobs/s2') == before, 'Undo puts all 30 folders back, with their files and the empty sub folder', sorted(set(snap('jobs/s2')) ^ set(before))[:6])

    # ============ 7. Split folders: Stop part way, then carry on ============
    wipe('jobs'); put('jobs/s3', FF); before = snap('jobs/s3')
    fr = open_tool('split'); pick(fr, 'jobs/s3'); fr.select_option(SEC + ' .wh', 'd'); fr.select_option(SEC + ' .by', 'per'); fr.fill(SEC + ' .amt', '10'); fr.fill(SEC + ' .pre', 'Batch_'); fr.select_option(SEC + ' .mv', '1'); fa(fr, 4)
    fr.evaluate("()=>{window.__stopAfter=7}"); go(fr); s = snap('jobs/s3')
    left = sorted({k.split('/')[0] for k in s if re.match(r'F\d\d/', k)}); inb = sorted({k.split('/')[1] for k in s if k.startswith('Batch_') and re.match(r'Batch_\d+/F\d\d/', k)})
    check('Stopped' in logtext(fr) and 7 <= len(inb) < 30 and len(left) + len(inb) == 30, 'Stop: the folders already started were finished, then it stopped', (len(inb), len(left)))
    whole = all(all(s.get('Batch_%02d/%s/%s' % (int(f[1:]) // 10 + 1 if False else 0, f, x), '') == '' for x in ()) for f in inb)  # placeholder (checked below)
    full = True
    for f in inb:
        i = [k for k in s if re.match(r'Batch_\d+/%s/' % f, k)]
        full = full and len([k for k in i if k.endswith('.txt')]) == 3
    check(full and not any(re.match(r'F\d\d/', k) and k.split('/')[0] in inb for k in s), 'every folder is either wholly moved or wholly still here', (len(inb), len(left)))
    go(fr); s = snap('jobs/s3')
    folders = {}
    for k in s:
        m = re.match(r'(Batch_\d+)/(F\d\d)/', k)
        if m: folders.setdefault(m.group(2), set()).add(m.group(1))
    check(len(folders) == 30 and all(len(v) == 1 for v in folders.values()) and not any(re.match(r'F\d\d/', k) for k in s), 'carrying on moved the rest: 30 folders, each in one batch, none left behind', (len(folders), [k for k in s if re.match(r'F\d\d/', k)][:3]))
    inner = {re.sub(r'^Batch_\d+/', '', k): v for k, v in s.items() if not k.endswith('/') and k.startswith('Batch_')}
    check(inner == {k: v for k, v in before.items() if v != 'dir'}, 'all 90 files have their own bytes')
    per = [sum(1 for k in s if re.match(r'Batch_%02d/F\d\d/$' % b, k)) for b in (1, 2, 3)]
    check(per == [10, 10, 10], 'ten folders in each batch folder', per)

    # ============ 8. a folder stopped half way (power cut): the rest is moved in ============
    wipe('jobs'); G = {'F%d/%s' % (i, n): blob(90 + i) for i in range(1, 7) for n in ('a.txt', 'b.txt', 'c.txt')}
    keep = {k: v for k, v in G.items() if not k.startswith('F1/')}
    src = {k: v for k, v in keep.items() if not (k.startswith('F2/a.txt'))}
    put('jobs/m1', src); put('jobs/m1', {'Batch_01/F1/' + n: G['F1/' + n] for n in ('a.txt', 'b.txt', 'c.txt')}); put('jobs/m1', {'Batch_01/F2/a.txt': G['F2/a.txt']})
    fr = open_tool('split'); pick(fr, 'jobs/m1'); fr.select_option(SEC + ' .wh', 'd'); fr.select_option(SEC + ' .by', 'per'); fr.fill(SEC + ' .amt', '4'); fr.fill(SEC + ' .pre', 'Batch_'); fr.select_option(SEC + ' .mv', '1'); fa(fr, 2)
    if not fr.eval_on_selector(SEC + ' .co', 'e=>e.checked'): fr.check(SEC + ' .co')
    click(fr, 'pv'); pv = logtext(fr)
    check('stopped half way' in pv, 'the preview says a folder was stopped half way', pv[-400:])
    go(fr); s = snap('jobs/m1'); lg = logtext(fr)
    exp = {}
    for f in range(1, 7):
        b = 1 if f <= 4 else 2
        for n in ('a.txt', 'b.txt', 'c.txt'): exp['Batch_%02d/F%d/%s' % (b, f, n)] = None
    got = {k for k in s if not k.endswith('/')}
    check(got == set(exp), 'the half-moved folder was finished and the others were dealt out', sorted(got ^ set(exp)))
    check(all(s['Batch_%02d/F%d/%s' % (1 if f <= 4 else 2, f, n)] == __import__('hashlib').sha256(G['F%d/%s' % (f, n)]).hexdigest() for f in range(1, 7) for n in ('a.txt', 'b.txt', 'c.txt')), 'every file has its own bytes', lg[-300:])
    check(not any(re.match(r'F\d/', k) for k in s), 'no old folder is left')

    # ============ 9. the same name in both places: nothing is replaced ============
    wipe('jobs'); put('jobs/m2', {'F1/x.txt': b'new-bytes-1', 'F1/y.txt': b'y', 'F2/p.txt': b'p'}); put('jobs/m2', {'Batch_01/F1/x.txt': b'old-bytes-2'})
    fr = open_tool('split'); pick(fr, 'jobs/m2'); fr.select_option(SEC + ' .wh', 'd'); fr.select_option(SEC + ' .by', 'per'); fr.fill(SEC + ' .amt', '4'); fr.fill(SEC + ' .pre', 'Batch_'); fr.select_option(SEC + ' .mv', '1')
    go(fr); s = snap('jobs/m2'); import hashlib; H = lambda b: hashlib.sha256(b).hexdigest()
    check(s.get('Batch_01/F1/x.txt') == H(b'old-bytes-2') and s.get('F1/x.txt') == H(b'new-bytes-1') and s.get('F1/y.txt') == H(b'y'), 'two different folders with the same name: nothing is replaced, nothing is lost', sorted(s))

    # ============ 10. a folder with a file that cannot be renamed is put back whole ============
    wipe('jobs'); put('jobs/m3', {'G1/a.txt': b'a', 'G1/b.txt': b'b', 'G1/c.txt': b'c', 'G2/a.txt': b'a2'}); before = snap('jobs/m3')
    fr = open_tool('split'); pick(fr, 'jobs/m3'); fr.select_option(SEC + ' .wh', 'd'); fr.select_option(SEC + ' .by', 'per'); fr.fill(SEC + ' .amt', '4'); fr.fill(SEC + ' .pre', 'Batch_'); fr.select_option(SEC + ' .mv', '1'); fa(fr, 1)
    fr.evaluate("()=>{window.__refuse=/^b\\.txt$/}"); go(fr); s = snap('jobs/m3'); lg = logtext(fr)
    check(all(s.get('G1/%s.txt' % n) == before['G1/%s.txt' % n] for n in 'abc') and not any(k.startswith('Batch_01/G1') for k in s) and s.get('Batch_01/G2/a.txt') == before['G2/a.txt'], 'a folder with a file that cannot be renamed stays whole; the next folder is moved', sorted(s))
    check('put back' in lg, 'the screen says everything moved so far was put back', lg[-300:])

    # ============ 11. Organizer ============
    OF = {'AB01_x.txt': blob(50), 'AB01_y.txt': blob(60), 'CD02_z.txt': blob(70)}
    wipe('jobs'); put('jobs/o1', OF); before = snap('jobs/o1')
    fr = open_tool('organizer'); pick(fr, 'jobs/o1'); fr.select_option(SEC + ' .md', 'first'); fr.fill(SEC + ' .n', '4'); fr.select_option(SEC + ' .mv', '1'); fa(fr, 4); go(fr); s = snap('jobs/o1')
    check({k: v for k, v in s.items() if not k.endswith('/')} == {'AB01/AB01_x.txt': before['AB01_x.txt'], 'AB01/AB01_y.txt': before['AB01_y.txt'], 'CD02/CD02_z.txt': before['CD02_z.txt']}, 'Organizer moved the files into their folders, intact')
    check(moves(fr) == 3 and writes(fr) == [], 'by renaming: three renames, no file written', (moves(fr), writes(fr)))
    undo_latest(); check(snap('jobs/o1') == before, 'Undo puts the Organizer files back')

    # ============ 12. Copy and Compare: byte for byte ============
    big = bytearray(blob(4194304 + 1000003 // 1)); big = bytes(big)       # one 4 MB block and a tail that is not a multiple of 4
    CC = {'p/q1.bin': blob(3000), 'p/q2.bin': blob(3100), 'big.bin': big, 'r.bin': blob(10)}
    wipe('jobs'); put('jobs/c1', CC); put('jobs/c2', {'keep.bin': blob(77)}); b1 = snap('jobs/c1')
    fr = open_tool('copycmp'); pick(fr, 'jobs/c1'); pick(fr, 'jobs/c2', True); fa(fr, 4)
    check(fr.eval_on_selector(SEC + ' .bb', 'e=>e.checked'), 'the byte-for-byte box starts ticked')
    fr.evaluate("()=>{window.__corrupt=/^q2\\.bin$/}"); go(fr); s = snap('jobs/c2'); lg = logtext(fr)
    check('p/q2.bin' not in s and 'did not match the original' in lg and s.get('big.bin') == b1['big.bin'], 'a damaged copy is caught, removed and reported; the big file (more than one block) is fine', lg[-300:])
    fr.evaluate("()=>{window.__corrupt=null}"); go(fr); s = snap('jobs/c2'); lg = logtext(fr)
    check({k: v for k, v in s.items() if v != 'dir'} == {**{k: v for k, v in b1.items() if v != 'dir'}, 'keep.bin': s['keep.bin']} and 'byte for byte' in lg and ' 0 problems' in lg, 'Copy and Compare copied everything and the check says byte for byte, 0 problems', lg[-300:])
    pg.evaluate(FLIP, {'root': 'jobs/c2', 'a': 'big.bin'}); pg.evaluate(FLIP, {'root': 'jobs/c2', 'a': 'r.bin'})
    click(fr, 'v'); lg = logtext(fr)
    check('big.bin' in lg and 'contents are not the same' in lg and 'r.bin' in lg and '2 problems' in lg, 'Verify only finds a changed last byte (tail of a big file, and a tiny file) that the size cannot show', lg[-400:])
    fr.uncheck(SEC + ' .bb'); click(fr, 'v'); lg = logtext(fr)
    check(' 0 problems' in lg and 'byte for byte' not in lg, 'with the box unticked only the sizes are checked (the old way)', lg[-300:])
    fr.check(SEC + ' .bb')
    check(snap('jobs/c1') == b1, 'the first folder is untouched')

    # ============ 13. the other pages are as they were ============
    check(not errs, 'no page errors during all of this', errs[:3])
    print('\nFAILS:', fails if fails else 'none')
    br.close()
sys.exit(1 if fails else 0)
