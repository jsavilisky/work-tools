"""Tests for "Also put a copy in the original folder" in Join PDFs by cable (OTDR Trace Tools 2.16, inside Work Tools 1.4).
Run from anywhere:  python3 worktools/tests/t_origcopy.py        (made-up data only; needs Playwright)
Same set-up as t_undo.py: the real Work Tools page in headless Chromium with a stand-in folder picker (the browser's private file system), real clicks, a snapshot (SHA-256 of every file) before and after.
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
(()=>{const q=FileSystemDirectoryHandle.prototype.queryPermission;FileSystemDirectoryHandle.prototype.queryPermission=async function(...a){if(window.__denyName&&this.name===window.__denyName)return 'prompt';if(localStorage.getItem('__deny')==='1')return 'prompt';return 'granted'};
const r=FileSystemDirectoryHandle.prototype.requestPermission;FileSystemDirectoryHandle.prototype.requestPermission=async function(...a){if(window.__denyName&&this.name===window.__denyName)return 'denied';if(localStorage.getItem('__deny')==='1')return 'denied';return 'granted'};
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
    wipe('ot'); wipe('Tool Logs')
    setpick('Tool Logs'); pg.click('#logbtn'); pg.click('#logpanel button.pri'); pg.wait_for_function("()=>/Undo folder: Tool Logs/.test(document.querySelector('#logbtn').textContent)"); pg.wait_for_timeout(300); panel_close()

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
    def orep(fr): return fr.inner_text('main > div:not([hidden]) .rep')
    def run_join(fr, rx='Finished:|Nothing to join'):
        oclear(fr); fr.click(OSEC + ' .go'); owait(fr, rx)
    def join_runs(): return [i for i, r in enumerate(runs()) if r['t'].startswith('Join PDFs by cable') and r['b'] and not r['b']['d']]
    def joined(s, pre): return sorted(k for k in s if k.startswith(pre) and k.endswith('.pdf') and re.search(r'/39260002\d+-R133-C\d+\.pdf$', k))
    A1, A2, B1 = tpdf(CX, 'connector1', '12/09/2026', '09:00:00 AM', 'A1'), tpdf(CX, 'connector2', '12/09/2026', '09:30:00 AM', 'A2'), tpdf(CY, 'connector1', '12/08/2026', '01:00:00 PM', 'B1')
    BASE = {'d1/a.pdf': A1, 'd1/b.pdf': A2, 'd2/c.pdf': B1}
    def fresh(files=None):
        wipe('ot'); put('ot/src', files or BASE); put('ot/dst', {}, []); return snap('ot')

    # ---- 1. the tick is there, starts ticked, and the cards say what happens
    b0 = fresh(); fr = open_otdr('join'); opick(fr, '.addSrc', 'ot/src'); opick(fr, '.pkDst', 'ot/dst')
    check(fr.eval_on_selector(OSEC + ' .orig', 'e=>e.checked'), 'the tick “Also put a copy in the original folder” starts ticked')
    check('Also put a copy in the original folder' in fr.inner_text(OSEC), 'the tick has its label in the step 2 card')
    t1 = fr.inner_text(OSEC)
    check('never changed, moved or deleted' in t1 and 'never changed or moved' not in t1, 'the first card no longer says the folders are only read', t1[:600])

    # ---- 2. preview: says where each copy goes, changes nothing
    fr.click(OSEC + ' .pv'); owait(fr, 'Preview done')
    rp = orep(fr)
    check(snap('ot') == b0, 'the preview changed nothing')
    check('Original folder' in rp and 'Copies in the original folders' in rp and '2</b> to add' in fr.inner_html('main > div:not([hidden]) .rep'), 'the preview has the Original folder column and the copy counts', rp[:800])
    check('d1' in rp and 'd2' in rp, 'the preview names the folders the copies go to', rp[:800])

    # ---- 3. run: joined PDFs in the folder for the joined PDFs and a copy in the original folder of each cable
    run_join(fr)
    s1 = snap('ot'); dj = joined(s1, 'dst/'); c1 = [k for k in s1 if k.startswith('src/') and re.search(r'39260002\d+-R133-C\d+\.pdf$', k)]
    check(len(dj) == 2, 'two joined PDFs in the folder for the joined PDFs', list(s1))
    check(sorted(c1) == ['src/d1/' + CX + '.pdf', 'src/d2/' + CY + '.pdf'], 'a copy of each is in the folder that holds that cable’s PDFs', c1)
    check(all(s1['dst/' + k.split('/')[-1]] == s1[k] for k in c1), 'each copy is byte for byte the joined PDF')
    check(all(s1[k] == b0[k] for k in b0 if k.startswith('src/') and not k.endswith('/')), 'the original PDFs are untouched')
    check('Original folders: 2 copies added' in olog(fr), 'the log counts the copies', olog(fr))
    i = join_runs(); check(len(i) == 1, 'one Join run is in the undo list', runs())
    if i:
        sm = undo_view(i[0]); li = ' '.join(undo_items())
        check('copy removed' in sm or 'copies removed' in sm, 'the undo check says the copies will be removed', sm)
        check('cannot be undone' not in sm and 'was being written' not in li, 'the check does not claim anything cannot be undone when the run finished normally', [sm, li[:300]])
        check(re.search(r'4 changes will be undone', sm) is not None, 'two joined PDFs and two copies: four changes to undo', sm)
        undo_now(); check(snap('ot') == b0, 'undo removes the joined PDFs and the copies, nothing else', [k for k in set(snap('ot')) ^ set(b0)])
    panel_close()

    # ---- 4. run twice: the joined PDFs found among the source PDFs are not joined again, and the second run changes nothing
    fr = open_otdr('join'); run_join(fr); s1 = snap('ot')
    run_join(fr, 'Nothing to join|Finished:'); s2 = snap('ot')
    check(s2 == s1, 'a second run changes nothing', [k for k in set(s1) ^ set(s2)])
    check('already done' in olog(fr) and 'already there' in olog(fr) or 'there already' in olog(fr), 'the log says the cables are done and the copies are there', olog(fr))
    fr.click(OSEC + ' .pv'); owait(fr, 'Preview done'); rp = orep(fr)
    check('not joined again' in rp or 'not joined again' in olog(fr), 'the preview says the joined PDFs of an earlier run are not joined again', rp[:500])
    check(snap('ot') == s1, 'the preview changed nothing')

    # ---- 5. a new PDF arrives for one cable: the joined PDF and its copy are replaced (an older joined PDF of ours may be)
    put('ot/src', {'d1/new.pdf': tpdf(CX, 'connector3', '12/09/2026', '10:15:00 AM', 'A3')}); s3 = snap('ot')
    fr.click(OSEC + ' .clrSrc'); opick(fr, '.addSrc', 'ot/src')      # the earlier preview is remembered until the folders change
    run_join(fr); s4 = snap('ot')
    check(s4['dst/' + CX + '.pdf'] != s3['dst/' + CX + '.pdf'], 'the joined PDF was made again')
    check(s4['src/d1/' + CX + '.pdf'] == s4['dst/' + CX + '.pdf'], 'and the copy in the original folder is the new one', [k for k in s4 if CX in k])
    check(s4['src/d2/' + CY + '.pdf'] == s3['src/d2/' + CY + '.pdf'], 'the other cable’s copy was not touched')
    check('1 replaced' in olog(fr), 'the log says one copy was replaced', olog(fr))
    i = join_runs()
    if i:
        sm = undo_view(i[0]); li = ' '.join(undo_items()); check('cannot be put back' in li, 'the undo list says a replaced joined PDF cannot be put back', [sm, li[:400]])
        panel_open(); back = [x for x in pg.query_selector_all('#logpanel .runs button') if x.inner_text() == 'Back']
        if back: back[0].click()
    panel_close(); check(snap('ot') == s4, 'looking at that run changed nothing')

    # ---- 6. the folder with most of a cable’s PDFs gets the copy (and a subfolder works)
    b0 = fresh({'d1/a.pdf': A1, 'd2/sub/b.pdf': A2, 'd2/sub/e.pdf': tpdf(CX, 'connector3', '12/09/2026', '10:15:00 AM', 'A3'), 'd3/c.pdf': B1})
    fr = open_otdr('join'); opick(fr, '.addSrc', 'ot/src'); opick(fr, '.pkDst', 'ot/dst'); run_join(fr); s_ = snap('ot')
    check('src/d2/sub/' + CX + '.pdf' in s_ and 'src/d1/' + CX + '.pdf' not in s_, 'the copy goes to d2/sub, which holds two of the three PDFs', [k for k in s_ if CX in k])
    check('src/d3/' + CY + '.pdf' in s_, 'a cable with one PDF gets its copy next to it')
    i = join_runs()
    if i: undo_view(i[0]); undo_now(); check(snap('ot') == b0, 'undo removes the copies (the subfolder it was put in was already there, so it stays)', [k for k in set(snap('ot')) ^ set(b0)])
    panel_close()

    # ---- 7. two folders with the same number: the first folder by name
    b0 = fresh({'d2/a.pdf': A1, 'd1/b.pdf': A2}); fr = open_otdr('join'); opick(fr, '.addSrc', 'ot/src'); opick(fr, '.pkDst', 'ot/dst'); run_join(fr); s_ = snap('ot')
    check('src/d1/' + CX + '.pdf' in s_ and 'src/d2/' + CX + '.pdf' not in s_, 'a tie goes to the first folder in the list', [k for k in s_ if CX in k])

    # ---- 8. a PDF with that name that this program did not make is never replaced
    HAND = tpdf(CX, 'connector1', '12/09/2026', '08:00:00 AM', 'HAND')
    b0 = fresh({'d1/a.pdf': A1, 'd1/b.pdf': A2, 'd2/c.pdf': B1, 'd1/' + CX + '.pdf': HAND}); hand_sha = b0['src/d1/' + CX + '.pdf']
    fr = open_otdr('join'); opick(fr, '.addSrc', 'ot/src'); opick(fr, '.pkDst', 'ot/dst')
    fr.click(OSEC + ' .pv'); owait(fr, 'Preview done'); rp = orep(fr)
    check('Left alone' in rp, 'the preview says that copy is left alone', rp[:600])
    run_join(fr); s_ = snap('ot')
    check(s_['src/d1/' + CX + '.pdf'] == hand_sha, 'the PDF made by hand is byte for byte what it was')
    check('src/d2/' + CY + '.pdf' in s_ and 'dst/' + CX + '.pdf' in s_, 'the other copy and the joined PDFs were still made', list(s_))
    check('left alone' in olog(fr).lower() and 'did not make' in olog(fr), 'the log says it was left alone', olog(fr))

    # ---- 9. the tick off: no copies; later ticked: the cables joined earlier get their copy without being joined again
    b0 = fresh(); fr = open_otdr('join'); opick(fr, '.addSrc', 'ot/src'); opick(fr, '.pkDst', 'ot/dst')
    fr.uncheck(OSEC + ' .orig'); run_join(fr); s_ = snap('ot')
    check(len(joined(s_, 'dst/')) == 2 and not [k for k in s_ if k.startswith('src/') and re.search(r'39260002\d+-R133-C\d+\.pdf$', k)], 'with the tick off only the joined PDFs are made', list(s_))
    sd = {k: v for k, v in s_.items() if k.startswith('dst/')}
    fr.check(OSEC + ' .orig'); run_join(fr); s2 = snap('ot')
    check({k: v for k, v in s2.items() if k.startswith('dst/')} == sd, 'ticking it later does not join anything again')
    check(sorted(k for k in s2 if k.startswith('src/') and re.search(r'39260002\d+-R133-C\d+\.pdf$', k)) == ['src/d1/' + CX + '.pdf', 'src/d2/' + CY + '.pdf'], 'the cables joined earlier got their copy', list(s2))

    # ---- 10. no permission to add files to one folder: no copy there, the join itself still works
    b0 = fresh(); fr = open_otdr('join'); opick(fr, '.addSrc', 'ot/src'); opick(fr, '.pkDst', 'ot/dst')
    fr.evaluate("()=>{window.__denyName='src'}"); run_join(fr); fr.evaluate("()=>{window.__denyName=''}"); s_ = snap('ot')
    check(len(joined(s_, 'dst/')) == 2, 'without permission the joined PDFs are still made', list(s_))
    check(not [k for k in s_ if k.startswith('src/') and re.search(r'39260002\d+-R133-C\d+\.pdf$', k)], 'and no copy is made in that folder', list(s_))
    check('No permission to add files to' in olog(fr), 'the log says there was no permission', olog(fr))
    undo_view(join_runs()[0]) if join_runs() else None; undo_now() if join_runs() else None; panel_close()

    check(not errs, 'no page errors in the whole run', errs)
    br.close()
if fails:
    print('\n%d FAILED:' % len(fails)); [print(' -', f) for f in fails]; sys.exit(1)
print('\nALL PASS')
