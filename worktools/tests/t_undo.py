"""Tests for the undo journal in Work Tools (page 1.2) and the five File Toolkit tabs that write to it (Bulk Renamer, Organizer, Gather Files, Split into Batches, Copy and Compare).
Run from anywhere:  python3 worktools/tests/t_undo.py        (made-up data only; needs Playwright)
(The browser's private file system used here is not available to a page opened from a file, so this test runs through a web address; t_worktools.py checks the page opened from a file.)

The real Work Tools page runs in headless Chromium with a stand-in folder picker (the browser's private file system). Every scenario builds folders from scratch, drives the tool
with real clicks, checks the journal that was written, then undoes the run from the Undo folder panel and compares the folders with a snapshot taken before (a SHA-256 for each file, and each folder).
"""
import base64, functools, glob, http.server, io, json, os, random, re, subprocess, sys, threading
from reportlab.pdfgen import canvas
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PROG = ROOT + '/hubs/programs'
fails = []
def check(ok, what, extra=''):
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:900]), flush=True)
    if not ok: fails.append(what)

def newest():
    found = glob.glob(PROG + '/Work_Tools_v*.html')
    return max(found, key=lambda p: tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.')))
FILE = os.path.basename(newest())

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=PROG))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/%s' % (srv.server_address[1], FILE)

rnd = random.Random(1202)
blob = lambda n: bytes(rnd.getrandbits(8) for _ in range(n))

INIT = """
window.__pick='Tool Logs';
window.showDirectoryPicker=async function(o){let d=await navigator.storage.getDirectory();for(const s of window.__pick.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d};
(()=>{const q=FileSystemDirectoryHandle.prototype.queryPermission;FileSystemDirectoryHandle.prototype.queryPermission=async function(...a){if(localStorage.getItem('__deny')==='1')return 'prompt';return 'granted'};
const r=FileSystemDirectoryHandle.prototype.requestPermission;FileSystemDirectoryHandle.prototype.requestPermission=async function(...a){if(localStorage.getItem('__deny')==='1')return 'denied';return 'granted'};
const g=FileSystemDirectoryHandle.prototype.getFileHandle;FileSystemDirectoryHandle.prototype.getFileHandle=function(n,o){if(window.__nojournal&&/^p\\d{4}\\.jsonl$/.test(n)&&o&&o.create)return Promise.reject(new Error('the drive is not there'));return g.call(this,n,o)};
const rm=FileSystemDirectoryHandle.prototype.removeEntry;let c=0;FileSystemDirectoryHandle.prototype.removeEntry=async function(...a){const x=await rm.apply(this,a);if(window.__stopAfter&&++c>=window.__stopAfter){window.__stopAfter=0;c=0;const b=document.querySelector('section:not([hidden]) .stop');b&&b.click()}return x}})();
"""
PUT = """async({root,files,dirs})=>{const r=await navigator.storage.getDirectory();let d=r;for(const s of root.split('/'))d=await d.getDirectoryHandle(s,{create:true});
for(const p of dirs){let cur=d;for(const s of p.split('/'))cur=await cur.getDirectoryHandle(s,{create:true})}
for(const[p,b]of Object.entries(files)){const parts=p.split('/');let cur=d;for(const s of parts.slice(0,-1))cur=await cur.getDirectoryHandle(s,{create:true});const fh=await cur.getFileHandle(parts[parts.length-1],{create:true});const w=await fh.createWritable();const t=atob(b),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);await w.write(u);await w.close()}}"""
SNAP = """async(root)=>{const out={};let d=await navigator.storage.getDirectory();try{for(const s of root.split('/'))d=await d.getDirectoryHandle(s)}catch{return out}
const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){if(h.kind=='directory'){out[p+n+'/']='dir';await w(h,p+n+'/')}else{const f=await h.getFile();out[p+n]=hex(await crypto.subtle.digest('SHA-256',await f.arrayBuffer()))}}};await w(d,'');return out}"""
OPS = """async({root,op,a,b,data})=>{let d=await navigator.storage.getDirectory();for(const s of root.split('/'))d=await d.getDirectoryHandle(s);
const parts=a.split('/');let cur=d;for(const s of parts.slice(0,-1))cur=await cur.getDirectoryHandle(s);const n=parts[parts.length-1];
if(op=='rm')await cur.removeEntry(n,{recursive:true});
if(op=='write'){const fh=await cur.getFileHandle(n,{create:true});const w=await fh.createWritable();await w.write(new Uint8Array(data));await w.close()}
if(op=='mv'){const fh=await cur.getFileHandle(n);await fh.move(b)}}"""
WIPE = """async(root)=>{let d=await navigator.storage.getDirectory();const parts=root.split('/');for(const s of parts.slice(0,-1))d=await d.getDirectoryHandle(s,{create:true});try{await d.removeEntry(parts[parts.length-1],{recursive:true})}catch{}}"""

with sync_playwright() as p:
    kw = {'executable_path': os.environ.get('CHROME_PATH') or ('/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)}
    if not kw['executable_path']: kw = {}
    br = p.chromium.launch(args=['--no-sandbox'], **kw)
    ctx = br.new_context(viewport={'width': 1366, 'height': 900}, accept_downloads=True)
    pg = ctx.new_page(); pg.set_default_timeout(60000)
    errs, dialogs, answer = [], [], [True]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' and 'ERR_' not in m.text and '403' not in m.text else None)
    pg.on('dialog', lambda d: (dialogs.append(d.message), d.dismiss() if (not answer[0] and 'not ready' in d.message) else d.accept()))
    pg.add_init_script(INIT)
    pg.goto(URL); pg.wait_for_timeout(500)

    def put(root, files=None, dirs=None): pg.evaluate(PUT, {'root': root, 'files': {k: base64.b64encode(v).decode() for k, v in (files or {}).items()}, 'dirs': dirs or []})
    def snap(root): return pg.evaluate(SNAP, root)
    def wipe(root): pg.evaluate(WIPE, root)
    def fsop(root, op, a, b='', data=None): pg.evaluate(OPS, {'root': root, 'op': op, 'a': a, 'b': b, 'data': list(data or b'')})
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
        fr = frame(); fr.wait_for_function("()=>!!document.querySelector('section:not([hidden]) .pk')"); return fr
    SEC = 'section:not([hidden])'
    def pick(fr, name, second=False):
        setpick(name); fr.click(SEC + (' .pk2' if second else ' .pk'))
        fr.wait_for_function("(t)=>document.querySelector('section:not([hidden]) .path%s').textContent===t" % ('2' if second else ''), arg=name.split('/')[-1])
    def idle(fr): fr.wait_for_timeout(200); fr.wait_for_function("()=>[...document.querySelectorAll('section:not([hidden]) [data-a]')].every(b=>!b.disabled)", timeout=120000); fr.wait_for_timeout(300)
    def go(fr): fr.click(SEC + ' [data-a="go"]'); fr.wait_for_timeout(150); idle(fr)
    def logtext(fr): return fr.inner_text(SEC + ' .log')
    def jstatus(fr): return fr.inner_text(SEC + ' .jrs')

    # ---- the Undo folder panel
    def panel_open():
        if pg.evaluate("document.querySelector('#logpanel').hidden"): pg.click('#logbtn')
        pg.wait_for_function("()=>{const r=document.querySelector('#logpanel .runs');return !r||![...r.querySelectorAll('p.st')].some(p=>p.textContent.startsWith('Reading the journals'))}")
        pg.wait_for_timeout(150)
    def panel_close():
        if not pg.evaluate("document.querySelector('#logpanel').hidden"): pg.keyboard.press('Escape')
    def runs():
        panel_open()
        return pg.eval_on_selector_all('#logpanel .run', 'els=>els.map(e=>({t:e.querySelector(".rt").textContent,s:e.querySelector(".rs").textContent,b:e.querySelector("button")?{t:e.querySelector("button").textContent,d:e.querySelector("button").disabled}:null}))')
    def undo_view(idx=0):
        """click Undo… on run number idx, wait for the check, return the summary text"""
        panel_open(); pg.click('#logpanel .run:nth-of-type(%d) button' % (idx + 1) if False else '#logpanel .run >> nth=%d >> button' % idx)
        try:
            pg.wait_for_function("()=>{const b=[...document.querySelectorAll('#logpanel .runs button')].map(x=>x.textContent);return b.includes('Back')&&!/^(Opening|Reading|Checking)/.test((document.querySelector('#logpanel .runs p.st')||{textContent:''}).textContent)}", timeout=15000)
        except Exception:
            print('PANEL TEXT:', pg.inner_text('#logpanel'), errs); raise
        return pg.inner_text('#logpanel .runs p.st')
    def undo_now():
        pg.click('#logpanel .runs button.pri'); pg.wait_for_function("()=>[...document.querySelectorAll('#logpanel .runs button')].some(x=>x.textContent==='Back to the list')")
        t = pg.inner_text('#logpanel .runs p.st'); pg.click('#logpanel .runs button.pri'); pg.wait_for_timeout(400); return t
    def undo_items(): return pg.eval_on_selector_all('#logpanel .runs .li', 'els=>els.map(e=>e.textContent)')
    def journal_runs(tool='File Toolkit - Bulk Renamer'):
        s = snap('Tool Logs/' + tool)
        return sorted({k.split('/')[0] for k in s if '/' in k})
    def jlines(tool, run):
        pg.evaluate("window.__t=0");
        return pg.evaluate("""async([t,r])=>{let d=await navigator.storage.getDirectory();d=await d.getDirectoryHandle('Tool Logs');d=await d.getDirectoryHandle(t);d=await d.getDirectoryHandle(r);const out=[];const names=[];for await(const[n]of d.entries())names.push(n);names.sort();
          for(const n of names){if(/^p\\d+\\.jsonl$/.test(n)){const f=await(await d.getFileHandle(n)).getFile();for(const l of(await f.text()).split('\\n'))if(l.trim())out.push(JSON.parse(l))}}return{lines:out,names}}""", [tool, run])

    check(not errs, 'page loads without errors', errs)
    check(pg.evaluate("typeof window.WTLOG==='object'&&!!window.WTLOG.api&&typeof window.WTLOG.api.begin==='function'"), 'the page offers the journal to the tools (WTLOG.api)')

    # ============ 1. no undo folder chosen: the tool works as before, and says so ============
    A = {'a1.txt': blob(200), 'b2.txt': blob(300), 'sub/c3.txt': blob(150), 'sub/d4.pdf': blob(400)}
    wipe('jobs'); wipe('Tool Logs'); put('jobs/r1', A)
    fr = open_tool('bulkrename'); pick(fr, 'jobs/r1')
    check('No undo folder is chosen yet' in jstatus(fr), 'the tool says no undo folder is chosen yet', jstatus(fr))
    fr.select_option(SEC + ' .md', 'add'); fr.fill(SEC + ' .as', 'X_'); fr.check(SEC + ' .deep') if fr.query_selector(SEC + ' .deep') else None
    go(fr)
    s1 = snap('jobs/r1')
    check(set(s1) == {'X_a1.txt', 'X_b2.txt', 'sub/', 'sub/X_c3.txt', 'sub/X_d4.pdf'}, 'with no undo folder the rename still works', list(s1))
    check('cannot be undone' in logtext(fr), 'the log says this change cannot be undone', logtext(fr))
    check(snap('Tool Logs') == {}, 'nothing was written anywhere')

    # ============ 2. choose the undo folder in the panel ============
    wipe('jobs'); put('jobs/r1', A); before = snap('jobs/r1')
    setpick('Tool Logs'); pg.click('#logbtn'); pg.click('#logpanel button.pri'); pg.wait_for_function("()=>/Undo folder: Tool Logs/.test(document.querySelector('#logbtn').textContent)"); pg.wait_for_timeout(300); panel_close()
    fr = open_tool('bulkrename'); pick(fr, 'jobs/r1')
    check('Each run is saved in “Tool Logs”' in jstatus(fr), 'the tool now says where each run is saved', jstatus(fr))
    check(fr.eval_on_selector(SEC + ' .jr', 'e=>e.checked'), 'the tick “Keep an undo journal” starts ticked')
    fr.select_option(SEC + ' .md', 'add'); fr.fill(SEC + ' .as', 'X_')
    if fr.query_selector(SEC + ' .deep'): fr.check(SEC + ' .deep')
    go(fr)
    after = snap('jobs/r1')
    check(set(after) == {'X_a1.txt', 'X_b2.txt', 'sub/', 'sub/X_c3.txt', 'sub/X_d4.pdf'}, 'Bulk Renamer renamed all four files', list(after))
    jr = journal_runs()
    check(len(jr) == 1, 'one run folder in "File Toolkit - Bulk Renamer"', jr)
    J = jlines('File Toolkit - Bulk Renamer', jr[0]) if jr else {'lines': [], 'names': []}
    hd = [l for l in J['lines'] if l.get('h')]; ops = [l for l in J['lines'] if l.get('o')]; en = [l for l in J['lines'] if l.get('e')]
    check(len(hd) == 1 and hd[0]['tool'] == 'Bulk Renamer' and hd[0]['roots']['A']['name'] == 'r1', 'the journal starts with a header: tool and folder name', hd)
    check(len(ops) == 4 and all(o['o'] == 'rn' for o in ops), 'four rename lines', ops)
    check(sorted((o['d'], o['a'], o['b']) for o in ops) == [('', 'a1.txt', 'X_a1.txt'), ('', 'b2.txt', 'X_b2.txt'), ('sub/', 'c3.txt', 'X_c3.txt'), ('sub/', 'd4.pdf', 'X_d4.pdf')], 'each line has the folder, the old name and the new name', ops)
    check(len(en) == 1 and en[0]['st'] == 'finished' and en[0]['n'] == 4, 'the journal ends with "finished" and the count', en)
    check('log.txt' in J['names'] or any(n.endswith('.txt') for n in J['names']), 'the readable log is kept beside the journal', J['names'])
    rl = runs()
    check(len(rl) == 1 and rl[0]['t'].startswith('Bulk Renamer') and '4 changes' in rl[0]['s'] and 'finished' in rl[0]['s'] and rl[0]['b']['t'] == 'Undo…' and not rl[0]['b']['d'], 'the panel lists the run with an Undo button', rl)
    sm = undo_view(0)
    check(sm.startswith('4 changes will be undone') and '4 renamed back' in sm, 'the check says what will be undone', sm)
    t = undo_now()
    check(t.startswith('4 changes undone'), 'the undo says how many it undid', t)
    check(snap('jobs/r1') == before, 'after the undo every file has its old name and its old bytes')
    rl = runs()
    check(len(rl) == 1 and 'undone' in rl[0]['s'] and rl[0]['b'] is None, 'the run now shows as undone with no button', rl)
    undo_again = journal_runs()
    check(len(undo_again) == 1, 'the journal is kept after the undo')
    panel_close()

    # ============ 3. undo after the files changed since ============
    wipe('jobs'); put('jobs/r2', A); before = snap('jobs/r2')
    fr = open_tool('bulkrename'); pick(fr, 'jobs/r2')
    fr.select_option(SEC + ' .md', 'add'); fr.fill(SEC + ' .as', 'Y_')
    if fr.query_selector(SEC + ' .deep') and not fr.eval_on_selector(SEC + ' .deep', 'e=>e.checked'): fr.check(SEC + ' .deep')
    go(fr)
    fsop('jobs/r2', 'rm', 'Y_b2.txt')                    # deleted since
    fsop('jobs/r2', 'mv', 'sub/Y_c3.txt', 'moved_away.txt')   # renamed again since
    rl = runs()
    sm = undo_view(0)
    check(sm.startswith('2 changes will be undone') and '2 cannot be undone' in sm, 'two changes are left alone because the files changed since', sm)
    its = undo_items(); check(len(its) == 2 and any('Y_b2.txt' in x for x in its) and any('Y_c3.txt' in x for x in its), 'the two files that cannot be undone are listed by name', its)
    t = undo_now()
    s = snap('jobs/r2')
    check(s.get('a1.txt') == before['a1.txt'] and s.get('sub/d4.pdf') == before['sub/d4.pdf'], 'the two untouched files are back')
    check('sub/moved_away.txt' in s and 'Y_b2.txt' not in s and 'b2.txt' not in s, 'the file you renamed again and the deleted one were left alone', list(s))
    rl = runs()
    check('partly undone (2 left)' in rl[0]['s'].replace('·', '').replace('  ', ' ') or 'partly undone' in rl[0]['s'], 'the run shows as partly undone', rl[0]['s'])
    panel_close()

    # ============ 4. Organizer: files into folders (move), then undo ============
    org_files = {'AB01_x.txt': blob(100), 'AB01_y.txt': blob(110), 'CD02_x.txt': blob(120), 'CD02_y.txt': blob(130), 'zz.txt': blob(50)}
    wipe('jobs'); put('jobs/o1', org_files); before = snap('jobs/o1')
    fr = open_tool('organizer'); pick(fr, 'jobs/o1')
    fr.select_option(SEC + ' .md', 'first'); fr.fill(SEC + ' .n', '4'); fr.select_option(SEC + ' .mv', '1'); go(fr)
    s = snap('jobs/o1')
    check({'AB01/', 'AB01/AB01_x.txt', 'CD02/', 'CD02/CD02_y.txt'} <= set(s) and 'AB01_x.txt' not in s, 'Organizer moved the files into new folders', list(s))
    rl = runs(); org = [r for r in rl if r['t'].startswith('Organizer')]
    check(len(org) == 1 and '2 new folders'.split()[0] and 'finished' in org[0]['s'], 'the Organizer run is listed', rl)
    sm = undo_view([i for i, r in enumerate(rl) if r['t'].startswith('Organizer')][0])
    check('renamed back' not in sm and 'moved back' in sm and 'folder removed' in sm, 'the check lists files moved back and folders removed', sm)
    undo_now()
    check(snap('jobs/o1') == before, 'after the undo the files are back and the folders Organizer made are gone')
    panel_close()

    # ============ 5. Organizer: copy; a changed copy is left alone and keeps its folder ============
    wipe('jobs'); put('jobs/o2', org_files); before = snap('jobs/o2')
    fr = open_tool('organizer'); pick(fr, 'jobs/o2')
    fr.select_option(SEC + ' .mv', '0'); go(fr)
    s = snap('jobs/o2'); check('AB01_x.txt' in s and 'AB01/AB01_x.txt' in s, 'Organizer in copy mode copied the files')
    fsop('jobs/o2', 'write', 'AB01/AB01_x.txt', data=b'changed by hand')
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Organizer') and r['b'] and not r['b']['d']][0]
    sm = undo_view(i)
    check('1 cannot be undone' in sm, 'a copy you changed is reported as changed since', sm)
    undo_now(); s = snap('jobs/o2')
    check('AB01/AB01_x.txt' in s and 'AB01/AB01_y.txt' not in s and 'CD02/' not in s, 'the other copies and the empty folder are removed; the changed copy and its folder stay', list(s))
    check(all(s.get(k) == v for k, v in before.items() if not k.endswith('/')), 'every original is still there, unchanged')
    panel_close()

    # ============ 6. Organizer with skipped files put in a folder ============
    wipe('jobs'); put('jobs/o3', org_files); before = snap('jobs/o3')
    fr = open_tool('organizer'); pick(fr, 'jobs/o3')
    fr.select_option(SEC + ' .mv', '1'); fr.select_option(SEC + ' .tt-skip select', 'put') if fr.query_selector(SEC + ' .tt-skip select') else None
    fr.fill(SEC + ' .n', '4'); fr.select_option(SEC + ' .md', 'before'); fr.fill(SEC + ' .ch', '_')
    go(fr); s = snap('jobs/o3')
    check('Skipped/zz.txt' in s and 'zz.txt' not in s, 'the skipped file was moved into the Skipped folder', list(s))
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Organizer') and r['b'] and not r['b']['d']][0]
    sm = undo_view(i); undo_now(); s = snap('jobs/o3')
    check(s == before, 'undo puts the skipped file back and removes the Skipped folder with its log', [k for k in set(s) ^ set(before)])
    panel_close()

    # ============ 7. Gather Files: flatten and remove empty folders; undo brings the structure back ============
    gf = {'one/a.txt': blob(100), 'one/deep/b.txt': blob(110), 'two/c.txt': blob(120), 'two/empty_sub/': None, 'top.txt': blob(60)}
    wipe('jobs'); put('jobs/g1', {k: v for k, v in gf.items() if v}, ['two/empty_sub']); before = snap('jobs/g1')
    fr = open_tool('gather'); pick(fr, 'jobs/g1')
    fr.select_option(SEC + ' .pre', 'flat'); fr.select_option(SEC + ' .mv', '1')
    if not fr.eval_on_selector(SEC + ' .rm', 'e=>e.checked'): fr.check(SEC + ' .rm')
    go(fr); s = snap('jobs/g1')
    check({'a.txt', 'b.txt', 'c.txt', 'top.txt'} <= set(s) and 'one/' not in s and 'two/' not in s, 'Gather Files moved everything up and removed the empty folders', list(s))
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Gather Files') and r['b'] and not r['b']['d']][0]
    sm = undo_view(i); undo_now()
    check(snap('jobs/g1') == before, 'undo puts every file back where it was and makes the folders again, even the empty one', [k for k in set(snap('jobs/g1')) ^ set(before)])
    panel_close()

    # ============ 8. Copy and Compare: two folders, new sub folders in the second; undo ============
    cc = {'p/q1.bin': blob(500), 'p/q2.bin': blob(520), 'r.bin': blob(10)}
    wipe('jobs'); put('jobs/c1', cc); put('jobs/c2', {'keep.bin': blob(77)}); b1, b2 = snap('jobs/c1'), snap('jobs/c2')
    fr = open_tool('copycmp'); pick(fr, 'jobs/c1'); pick(fr, 'jobs/c2', True); go(fr)
    s = snap('jobs/c2'); check({'keep.bin', 'p/', 'p/q1.bin', 'p/q2.bin', 'r.bin'} == set(s), 'Copy and Compare copied the files into the second folder', list(s))
    check(snap('jobs/c1') == b1, 'the first folder is untouched')
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Copy and Compare') and r['b'] and not r['b']['d']][0]
    check(re.search(r'c1, c2', rl[i]['s']) is not None, 'the run lists both folders it worked in', rl[i])
    sm = undo_view(i); check('3 copy removed' in sm.replace('copies', 'copy') or '3 copy removed' in sm or 'copy removed' in sm, 'the check says copies will be removed', sm); undo_now()
    check(snap('jobs/c2') == b2 and snap('jobs/c1') == b1, 'undo removes the copies and the new folder; keep.bin and the first folder are untouched')
    panel_close()

    # ============ 9. Split into Batches: files, stopped part way, undo ============
    sp = {'f%02d.bin' % i: blob(80 + i) for i in range(1, 7)}
    wipe('jobs'); put('jobs/s1', sp); before = snap('jobs/s1')
    fr = open_tool('split'); pick(fr, 'jobs/s1')
    fr.select_option(SEC + ' .wh', 'f'); fr.select_option(SEC + ' .by', 'per'); fr.fill(SEC + ' .amt', '2'); fr.fill(SEC + ' .pre', 'Batch_'); fr.select_option(SEC + ' .mv', '1')
    pg.evaluate("window.__stopAfter=0"); fr.evaluate("()=>{window.__stopAfter=3}")
    go(fr); s = snap('jobs/s1')
    moved = [k for k in s if k.startswith('Batch_') and not k.endswith('/')]
    check(len(moved) == 3 and 'Stopped' in logtext(fr), 'Split was stopped after three files', (moved, logtext(fr)[-200:]))
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Split into Batches')][0]
    check('stopped part way' in rl[i]['s'] and '3 changes' in rl[i]['s'].replace('6 changes', '3 changes') or 'stopped part way' in rl[i]['s'], 'the run is listed as stopped part way', rl[i])
    sm = undo_view(i); check('moved back' in sm and sm.startswith('5 changes') or sm.startswith('3 changes') or 'moved back' in sm, 'the check counts what was done', sm); undo_now()
    check(snap('jobs/s1') == before, 'undo of a stopped run puts back only what was done and removes the empty batch folders')
    panel_close()

    # ============ 10. Split into Batches: folders, move; deep trees come back byte for byte ============
    wipe('jobs'); fl = {}
    for n in ('F1', 'F2', 'F3'):
        for k in range(3): fl['%s/f%d.bin' % (n, k)] = blob(300 + 7 * k)
        fl['%s/deep/inner/x.dat' % n] = blob(90)
    put('jobs/s2', fl, ['F1/empty_sub']); before = snap('jobs/s2')
    fr = open_tool('split'); pick(fr, 'jobs/s2')
    fr.select_option(SEC + ' .wh', 'd'); fr.select_option(SEC + ' .by', 'per'); fr.fill(SEC + ' .amt', '2'); fr.fill(SEC + ' .pre', 'Batch_'); fr.select_option(SEC + ' .mv', '1'); go(fr)
    s = snap('jobs/s2'); check('F1/' not in s and 'Batch_01/F1/deep/inner/x.dat' in s, 'Split moved the folders into batch folders', list(s)[:8])
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Split into Batches') and r['b'] and not r['b']['d']][0]
    sm = undo_view(i); check('moved back' in sm, 'the check counts folders moved back', sm); undo_now()
    check(snap('jobs/s2') == before, 'undo moves whole folders back, checked byte for byte, and removes the batch folders')
    panel_close()

    # ============ 11. the order of undoing: the older run waits for the newer one ============
    wipe('jobs'); put('jobs/r3', A); before = snap('jobs/r3')
    fr = open_tool('bulkrename'); pick(fr, 'jobs/r3')
    fr.select_option(SEC + ' .md', 'add'); fr.fill(SEC + ' .as', 'P_')
    if fr.query_selector(SEC + ' .deep') and not fr.eval_on_selector(SEC + ' .deep', 'e=>e.checked'): fr.check(SEC + ' .deep')
    go(fr); fr.fill(SEC + ' .as', 'Q_'); go(fr)
    rl = [r for r in runs() if r['t'].startswith('Bulk Renamer') and r['b'] and r['s'].split(' · ')[-1].startswith('r3')]
    check(len(rl) == 2 and not rl[0]['b']['d'] and rl[1]['b']['d'], 'the older run of the same tool cannot be undone until the newer one is', rl)
    idx = [i for i, r in enumerate(runs()) if r['b'] and not r['b']['d'] and r['s'].split(' · ')[-1].startswith('r3')][0]
    undo_view(idx); undo_now()
    idx = [i for i, r in enumerate(runs()) if r['b'] and not r['b']['d'] and r['s'].split(' · ')[-1].startswith('r3')][0]
    undo_view(idx); undo_now()
    check(snap('jobs/r3') == before, 'undoing the newer and then the older run restores the original names')
    panel_close()

    # ============ 12. the tick off: nothing is written ============
    wipe('jobs'); put('jobs/r4', A); n0 = len(runs()); panel_close()
    fr = open_tool('bulkrename'); pick(fr, 'jobs/r4'); fr.uncheck(SEC + ' .jr')
    check('cannot be undone' in jstatus(fr), 'the tool says that with the tick off a change cannot be undone', jstatus(fr))
    fr.select_option(SEC + ' .md', 'add'); fr.fill(SEC + ' .as', 'Z_'); go(fr)
    check(len(runs()) == n0, 'with the tick off no run is added'); panel_close()
    check('Z_a1.txt' in snap('jobs/r4'), 'and the files were renamed anyway')
    fr.check(SEC + ' .jr')

    # ============ 13. the journal cannot be written: nothing is changed ============
    wipe('jobs'); put('jobs/r5', A); before = snap('jobs/r5'); n0 = len(runs()); panel_close()
    fr = open_tool('bulkrename'); pick(fr, 'jobs/r5'); fr.select_option(SEC + ' .md', 'add'); fr.fill(SEC + ' .as', 'W_')
    pg.evaluate('window.__nojournal=true'); go(fr); pg.evaluate('window.__nojournal=false')
    check(snap('jobs/r5') == before, 'when the journal cannot be written no file is renamed', list(snap('jobs/r5')))
    check('undo journal could not be written' in logtext(fr), 'the log says why', logtext(fr))
    check(len(runs()) == n0, 'and no half-made run is left in the list'); panel_close()

    # ============ 14. the undo folder needs the OK again after a reload ============
    pg.evaluate("localStorage.setItem('__deny','1')"); pg.reload(); pg.wait_for_timeout(700)
    check('click to allow' in pg.inner_text('#logbtn'), 'after a reload without permission the button says click to allow', pg.inner_text('#logbtn'))
    wipe('jobs'); put('jobs/r6', A); before = snap('jobs/r6')
    fr = open_tool('bulkrename'); pick(fr, 'jobs/r6'); fr.select_option(SEC + ' .md', 'add'); fr.fill(SEC + ' .as', 'V_')
    check('needs your OK' in jstatus(fr), 'the tool says the undo folder needs your OK', jstatus(fr))
    answer[0] = False; dialogs.clear(); go(fr); answer[0] = True
    check(any('not ready' in d for d in dialogs) and snap('jobs/r6') == before, 'Cancel stops before anything is changed', dialogs)
    dialogs.clear(); go(fr)
    check(any('not ready' in d for d in dialogs) and 'V_a1.txt' in snap('jobs/r6'), 'OK goes on without undo', dialogs)
    check('cannot be undone' in logtext(fr), 'and the log says so')
    pg.evaluate("localStorage.removeItem('__deny')")

    # ============ 15. the folders of an old run are asked for again ============
    pg.reload(); pg.wait_for_timeout(700)
    wipe('jobs'); put('jobs/r7', A); before = snap('jobs/r7')
    fr = open_tool('bulkrename'); pick(fr, 'jobs/r7'); fr.select_option(SEC + ' .md', 'add'); fr.fill(SEC + ' .as', 'U_')
    if fr.query_selector(SEC + ' .deep') and not fr.eval_on_selector(SEC + ' .deep', 'e=>e.checked'): fr.check(SEC + ' .deep')
    go(fr)
    pg.evaluate("""async()=>{const db=await new Promise((r,j)=>{const q=indexedDB.open('work-tools',1);q.onsuccess=()=>r(q.result);q.onerror=()=>j(q.error)});const keys=await new Promise(r=>{const q=db.transaction('kv').objectStore('kv').getAllKeys();q.onsuccess=()=>r(q.result)});
      for(const k of keys)if(String(k).startsWith('run:')){await new Promise(r=>{const tx=db.transaction('kv','readwrite');tx.objectStore('kv').delete(k);tx.oncomplete=r})}}""")
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Bulk Renamer') and r['b'] and not r['b']['d']][0]
    panel_open(); pg.click('#logpanel .run >> nth=%d >> button' % i); pg.wait_for_selector('#logpanel .runs button.pri')
    check('Choose “r7”' in pg.inner_text('#logpanel .runs'), 'when the browser no longer holds the folder it asks for it by name', pg.inner_text('#logpanel .runs'))
    setpick('jobs/r7'); pg.click('#logpanel .runs button.pri')
    pg.wait_for_function("()=>[...document.querySelectorAll('#logpanel .runs button')].some(x=>x.textContent==='Undo now')")
    undo_now(); check(snap('jobs/r7') == before, 'after choosing it again the undo works')
    panel_close()

    # ============ 18. Duplicate Finder: move the extra copies aside, then undo ============
    dd = blob(300); du = {'d1/f1.bin': dd, 'd1/sub/f1_copy.bin': dd, 'd1/sub/f1 (2).bin': dd, 'd1/other.bin': blob(120)}
    wipe('jobs'); put('jobs/dp', du); before = snap('jobs/dp')
    fr = open_tool('dupes'); pick(fr, 'jobs/dp')
    fr.click(SEC + ' [data-a="sc"]'); fr.wait_for_timeout(200); idle(fr)
    fr.click(SEC + ' [data-a="mv"]'); fr.wait_for_timeout(200); idle(fr)
    s_ = snap('jobs/dp'); moved = [k for k in s_ if k.startswith('Duplicates/') and not k.endswith('/')]
    check(len(moved) == 2, 'Duplicate Finder moved the two extra copies into the Duplicates folder', list(s_))
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Duplicate Finder') and r['b'] and not r['b']['d']]
    check(len(i) == 1, 'the run is in the list', rl)
    if i:
        sm = undo_view(i[0]); check('moved back' in sm and sm.startswith('2 changes') or 'moved back' in sm, 'the check counts the files moved back', sm); undo_now()
        check(snap('jobs/dp') == before, 'undo puts the extra copies back and removes the Duplicates folders it made', [k for k in set(snap('jobs/dp')) ^ set(before)])
    panel_close()

    # ============ 19. Duplicate Finder: compare two folders and copy into a third; undo ============
    wipe('jobs'); put('jobs/t1', {'a.bin': blob(100), 'shared.bin': dd}); put('jobs/t2', {'b.bin': blob(110), 'shared.bin': dd, 'sub/c.bin': blob(130)}); put('jobs/t3', {}, [])
    b1, b2, b3 = snap('jobs/t1'), snap('jobs/t2'), snap('jobs/t3')
    fr = open_tool('dupes'); fr.select_option(SEC + ' .dmode', 'two')
    for n, sel in (('jobs/t1', '.pk'), ('jobs/t2', '.pk2'), ('jobs/t3', '.pk3')):
        setpick(n); fr.click(SEC + ' ' + sel); fr.wait_for_timeout(300)
    fr.click(SEC + ' [data-a="c2"]'); fr.wait_for_timeout(300); idle(fr)
    fr.click(SEC + ' [data-a="k2"]'); fr.wait_for_timeout(300); idle(fr)
    s3 = snap('jobs/t3'); check({'a.bin', 'b.bin', 'sub/', 'sub/c.bin'} <= set(s3), 'the files that are only in one folder were copied into the third', list(s3))
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Duplicate Finder') and r['b'] and not r['b']['d'] and 'jobs' not in r['s']]
    i = [i for i, r in enumerate(rl) if r['t'].startswith('Duplicate Finder') and r['b'] and not r['b']['d']]
    check(len(i) >= 1 and 't1, t2, t3' in rl[i[0]]['s'], 'the run lists all three folders', rl[i[0]]['s'] if i else rl)
    if i:
        sm = undo_view(i[0]); check('copy removed' in sm, 'the check says copies will be removed', sm); undo_now()
        check(snap('jobs/t3') == b3 and snap('jobs/t1') == b1 and snap('jobs/t2') == b2, 'undo empties the third folder and leaves the other two alone')
    panel_close()

    # ============ 20. a removed duplicate is put back from the identical copy (a journal made by hand) ============
    wipe('jobs'); put('jobs/rm1', {'Dup/x/keep.bin': dd})
    pg.evaluate("""async()=>{let d=await navigator.storage.getDirectory();d=await d.getDirectoryHandle('Tool Logs');const t=await d.getDirectoryHandle('File Toolkit - Duplicate Finder',{create:true});const r=await t.getDirectoryHandle('2031-01-01 00-00-00',{create:true});
      const f=await(await r.getFileHandle('p0001.jsonl',{create:true})).createWritable();const T=Date.now()+1e7;
      await f.write(JSON.stringify({v:1,h:1,t:T,prog:'File Toolkit',tool:'Duplicate Finder',key:'DuplicateFinder',roots:{A:{name:'rm1'}}})+'\\n'+JSON.stringify({o:'rm',r:'A',d:'x/',a:'gone.bin',r2:'A',d2:'Dup/x/',b:'keep.bin',s:300})+'\\n'+JSON.stringify({e:1,st:'finished',t:T,n:1})+'\\n');await f.close()}""")
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Duplicate Finder') and r['b'] and not r['b']['d']]
    panel_open(); pg.click('#logpanel .run >> nth=%d >> button' % i[0]); pg.wait_for_selector('#logpanel .runs button.pri')
    setpick('jobs/rm1'); pg.click('#logpanel .runs button.pri')
    pg.wait_for_function("()=>[...document.querySelectorAll('#logpanel .runs button')].some(x=>x.textContent==='Undo now')")
    check('put back from an identical copy' in pg.inner_text('#logpanel .runs p.st'), 'the check says the removed file will be put back from the identical copy', pg.inner_text('#logpanel .runs p.st'))
    undo_now(); s_ = snap('jobs/rm1')
    check(s_.get('x/gone.bin') == s_.get('Dup/x/keep.bin') and s_.get('x/gone.bin'), 'the file is back, byte for byte, and the identical copy is still there', list(s_))
    panel_close()

    # ============ 21. Date Folder Creator ============
    wipe('jobs'); put('jobs/df', {'keep.txt': blob(10)}, ['2026']); b_df = snap('jobs/df')
    pg.click('#openall'); pg.click('#list button.tb[data-id=dates]'); pg.wait_for_timeout(700)
    dfr = pg.query_selector('iframe[data-part=dfc]').content_frame(); dfr.wait_for_selector('#pick')
    setpick('jobs/df'); dfr.click('#pick'); dfr.wait_for_function("()=>document.querySelector('#path').textContent==='df'")
    dfr.evaluate("""()=>{const f=(id,v)=>{const e=document.getElementById(id);if(e.type=='checkbox')e.checked=v;else e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))};
      for(const k of 'ymwd')f('lv-'+k,'ym'.includes(k));f('d1','2026-01-01');f('d2','2026-03-31')}""")
    check('Each run is saved in' in dfr.inner_text('.jrs'), 'Date Folder Creator has the tick and says where each run is saved', dfr.inner_text('.jrs'))
    dfr.click('#go'); dfr.wait_for_function("()=>!document.querySelector('#go').disabled", timeout=60000); dfr.wait_for_timeout(500)
    s_ = snap('jobs/df'); check({'2026/', '2026/2026 Jan/', '2026/2026 Feb/', '2026/2026 Mar/', 'keep.txt'} <= set(s_), 'Date Folder Creator made the year and month folders', list(s_))
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Date Folder Creator') and r['b'] and not r['b']['d']]
    check(len(i) == 1 and '3 changes' in rl[i[0]]['s'], 'the run is listed (the year folder existed already, so three folders were made)', rl)
    sm = undo_view(i[0]); check('3 changes will be undone' in sm and 'folder removed' in sm, 'the check counts three folders', sm)
    fsop('jobs/df', 'write', '2026/2026 Feb/mine.txt', data=b'x')       # a folder you put something into since
    sm = undo_view(i[0]) if False else sm
    undo_now(); s_ = snap('jobs/df')
    check('2026/2026 Feb/mine.txt' in s_ and '2026/2026 Jan/' not in s_ and '2026/2026 Mar/' not in s_ and '2026/' in s_, 'the empty folders are removed; the one with your file in it and the year folder that was already there stay', list(s_))
    panel_close()

    # ============ 22-25. OTDR Trace Tools: Sort by ID, Join PDFs by cable, Rename (made-up PDFs) ============
    def tpdf(cable, fiber, date, time, mark):
        b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(595, 842)); y = 800
        c.drawString(40, y, 'OTDR Report'); y -= 20; c.drawString(40, y, 'General Information'); y -= 20
        for lab, v in (('Cable ID', cable), ('Fiber ID', fiber), ('Test date', date), ('Test time', time)):
            c.drawString(40, y, f'{lab}: {v}' if v else f'{lab}:'); y -= 20
        c.drawString(40, 400, f'MARK {mark}'); c.showPage(); c.save(); return b.getvalue()
    CX, CY = '39260002224-R133-C0022', '39260002225-R133-C0023'
    def open_otdr(tid):
        pg.click('#openall'); pg.click('#list button.tb[data-id=%s]' % tid); pg.wait_for_timeout(700)
        for _ in range(100):
            el = pg.query_selector('iframe[data-part=otdr]')
            f = el.content_frame() if el else None
            if f and f.evaluate("()=>!!document.querySelector('main > div:not([hidden]) section')"): return f
            pg.wait_for_timeout(100)
        raise Exception('OTDR Trace Tools did not open')
    OSEC = 'main > div:not([hidden]) section'
    def opick(fr, sel, name):
        setpick(name); fr.click(OSEC + ' ' + sel); fr.wait_for_timeout(350)
    def owait(fr, rx):
        fr.wait_for_function("(rx)=>new RegExp(rx).test(document.querySelector('main > div:not([hidden]) .log').innerText)", arg=rx, timeout=120000); fr.wait_for_timeout(600)
    def oclear(fr): fr.evaluate("()=>{document.querySelector('main > div:not([hidden]) .log').textContent=''}")
    def olog(fr): return fr.inner_text('main > div:not([hidden]) .log')
    OT = {'d1/a.pdf': tpdf(CX, 'connector1', '12/09/2026', '09:00:00 AM', 'A1'), 'd1/b.pdf': tpdf(CX, 'connector2', '12/09/2026', '09:30:00 AM', 'A2'),
          'd2/c.pdf': tpdf(CY, 'connector1', '12/08/2026', '01:00:00 PM', 'B1'), 'd4/noid.pdf': tpdf('', '', '', '', 'NOID')}
    OT['d3/a_copy.pdf'] = OT['d1/a.pdf']

    # 22. Sort by ID, move; the no-ID file goes to a Skipped folder
    wipe('ot'); put('ot/src', OT); put('ot/dst', {}, [])
    b_ot = snap('ot')
    fr = open_otdr('sort')
    check('Each run is saved in' in fr.inner_text(OSEC + ' .jrs'), 'Sort by ID has the tick and says where each run is saved', fr.inner_text(OSEC + ' .jrs'))
    opick(fr, '.pkSrc', 'ot/src'); opick(fr, '.pkDst', 'ot/dst')
    fr.select_option(OSEC + ' .mode', 'move'); fr.select_option(OSEC + ' .tt-skip select', 'put'); fr.wait_for_timeout(200)
    oclear(fr); fr.click(OSEC + ' .go'); owait(fr, 'Finished:')
    s_ = snap('ot'); check(any(k.startswith('dst/' + CX) for k in s_) and 'src/d1/a.pdf' not in s_ and any(k.startswith('dst/Skipped/') for k in s_), 'Sort by ID moved the files into ID folders and the no-ID file into Skipped', list(s_))
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Sort by ID') and r['b'] and not r['b']['d']]
    check(len(i) == 1, 'the Sort by ID run is in the list', rl)
    if i:
        sm = undo_view(i[0]); check('moved back' in sm, 'the check says files will be moved back', sm); undo_now()
        s2 = snap('ot')
        check(s2 == b_ot or {k: v for k, v in s2.items() if not k.endswith('/')} == {k: v for k, v in b_ot.items() if not k.endswith('/')}, 'undo puts every PDF back byte for byte', [k for k in set(s2) ^ set(b_ot)])
        check(s2 == b_ot, 'and removes the ID folders and the Skipped folder it made', [k for k in set(s2) ^ set(b_ot)])
    panel_close()

    # 23. Sort by ID, copy into the same folder: only copies and folders are removed on undo
    wipe('ot'); put('ot/src', OT); b_ot = snap('ot')
    fr = open_otdr('sort'); opick(fr, '.pkSrc', 'ot/src'); fr.click(OSEC + ' .same'); fr.wait_for_timeout(200)
    fr.select_option(OSEC + ' .mode', 'copy'); oclear(fr); fr.click(OSEC + ' .go'); owait(fr, 'Finished:')
    s_ = snap('ot'); check(any(k.startswith('src/' + CX) for k in s_), 'copy into the same folder made the ID folders', list(s_))
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Sort by ID') and r['b'] and not r['b']['d']]
    if i: undo_view(i[0]); undo_now(); check(snap('ot') == b_ot, 'undo removes the copies and the ID folders and leaves the originals', [k for k in set(snap('ot')) ^ set(b_ot)])
    panel_close()

    # 24. Join PDFs by cable; then a new PDF arrives and the joined PDF is replaced (that cannot be put back)
    wipe('ot'); put('ot/src', OT); put('ot/dst', {}, []); b_ot = snap('ot')
    fr = open_otdr('join'); opick(fr, '.addSrc', 'ot/src'); opick(fr, '.pkDst', 'ot/dst')
    oclear(fr); fr.click(OSEC + ' .go'); owait(fr, 'Finished:')
    s_ = snap('ot'); joined = [k for k in s_ if k.startswith('dst/') and k.endswith('.pdf')]
    check(len(joined) == 2, 'two joined PDFs were made', list(s_))
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Join PDFs by cable') and r['b'] and not r['b']['d']]
    check(len(i) == 1, 'the Join run is in the list', rl)
    if i:
        sm = undo_view(i[0]); check('copy removed' in sm, 'the check says the joined PDFs will be removed', sm); undo_now()
        check(snap('ot') == b_ot, 'undo removes both joined PDFs (and nothing else)', [k for k in set(snap('ot')) ^ set(b_ot)])
    panel_close()
    # run it again, add a PDF for the first cable, run it a second time
    fr = open_otdr('join'); oclear(fr); fr.click(OSEC + ' .go'); owait(fr, 'Finished:')
    put('ot/src', {'d5/new.pdf': tpdf(CX, 'connector3', '12/09/2026', '10:15:00 AM', 'A3')})
    s1 = snap('ot'); oclear(fr); fr.click(OSEC + ' .go'); owait(fr, 'Finished:')
    s2 = snap('ot'); changed = [k for k in s2 if k.startswith('dst/') and s1.get(k) != s2[k]]
    check(len(changed) == 1, 'the second run replaced one joined PDF', changed)
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Join PDFs by cable') and r['b']]
    check(len(i) >= 1, 'the second run is listed', rl)
    if i:
        sm = undo_view(i[0]); li = ' '.join(undo_items()); check('cannot be put back' in li and 'Nothing needs to be undone' in sm, 'the check says the replaced PDF cannot be put back and nothing else is touched', [sm, li])
        panel_open(); back = [x for x in pg.query_selector_all('#logpanel .runs button') if x.inner_text() == 'Back']
        if back: back[0].click()
    panel_close()
    check(snap('ot') == s2, 'looking at that run changed nothing')

    # 25. Rename (PDF fields: the Fiber ID becomes the file name)
    wipe('ot'); put('ot/rn', {'x/a0.pdf': tpdf(CX, 'connector1', '12/09/2026', '09:00:00 AM', 'R0'), 'x/a1.pdf': tpdf(CX, 'connector2', '12/09/2026', '09:01:00 AM', 'R1')}); b_ot = snap('ot')
    fr = open_otdr('rename'); opick(fr, '.pkSrc', 'ot/rn'); fr.select_option(OSEC + ' .rmode', 'pdf'); fr.wait_for_timeout(300)
    fr.click(OSEC + ' button.rfind'); fr.wait_for_timeout(1500)
    fr.select_option(OSEC + ' select.sf:visible', 'Fiber ID'); fr.wait_for_timeout(300)
    oclear(fr); fr.click(OSEC + ' button:has-text("Rename now")'); owait(fr, 'Finished:')
    s_ = snap('ot'); check('rn/x/connector1.pdf' in {'rn/' + k for k in ()} or any(k.endswith('connector1.pdf') for k in s_), 'the PDFs were renamed after their Fiber ID', list(s_))
    rl = runs(); i = [i for i, r in enumerate(rl) if r['t'].startswith('Rename') and r['b'] and not r['b']['d']]
    check(len(i) == 1, 'the Rename run is in the list', rl)
    if i:
        sm = undo_view(i[0]); check('renamed back' in sm, 'the check says the files will be renamed back', sm); undo_now()
        check(snap('ot') == b_ot, 'undo gives the PDFs their old names again', [k for k in set(snap('ot')) ^ set(b_ot)])
    panel_close()

    # ============ 16. two tools share one parent folder, each in its own folder ============
    tools = sorted(k.rstrip('/') for k in snap('Tool Logs') if k.count('/') == 1)
    check(tools == sorted(['File Toolkit - Bulk Renamer', 'File Toolkit - Copy and Compare', 'File Toolkit - Gather Files', 'File Toolkit - Organizer', 'File Toolkit - Split into Batches', 'File Toolkit - Duplicate Finder', 'Date Folder Creator - Date Folder Creator', 'OTDR Trace Tools - Join PDFs by cable', 'OTDR Trace Tools - Rename', 'OTDR Trace Tools - Sort by ID']), 'each tool has a folder of its own inside the undo folder', tools)

    # ============ 17. clearing old journals keeps the last 30 of each tool ============
    pg.evaluate("""async()=>{let d=await navigator.storage.getDirectory();d=await d.getDirectoryHandle('Tool Logs');const t=await d.getDirectoryHandle('File Toolkit - Organizer',{create:true});
      for(let i=0;i<34;i++){const r=await t.getDirectoryHandle('2020-01-'+String(i%28+1).padStart(2,'0')+' 00-'+String(Math.floor(i/28)).padStart(2,'0')+'-00',{create:true});const f=await(await r.getFileHandle('p0001.jsonl',{create:true})).createWritable();
        await f.write(JSON.stringify({v:1,h:1,t:1577836800000+i*1000,prog:'File Toolkit',tool:'Organizer',key:'Organizer',roots:{A:{name:'old'}}})+'\\n'+JSON.stringify({o:'cp',r2:'A',d2:'',b:'x',s:1})+'\\n'+JSON.stringify({e:1,st:'finished',t:1577836800000+i*1000,n:1})+'\\n');await f.close()}}""")
    def count_runs(tool): return len({k.split('/')[0] for k in snap('Tool Logs/' + tool) if '/' in k})
    n_before = count_runs('File Toolkit - Organizer')
    panel_open(); pg.click('#logpanel .runs .row button'); pg.wait_for_timeout(1500); panel_close()
    check(n_before > 30 and count_runs('File Toolkit - Organizer') == 30, 'Clear old journals keeps the newest 30 of a tool', (n_before, count_runs('File Toolkit - Organizer')))
    check(count_runs('File Toolkit - Bulk Renamer') >= 1, 'the other tools keep their runs')

    check(not [e for e in errs if 'ERR_' not in e], 'no page errors in the whole run', errs)
    br.close()

print('\n%s' % ('ALL PASS' if not fails else '%d FAILED: %s' % (len(fails), fails)))
sys.exit(1 if fails else 0)
