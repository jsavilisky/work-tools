"""Tests for "Copy which files" in the "Compare two folders" task of the Duplicate Finder tab of File Toolkit (Round 20): copy only the files that are only in folder 1,
only the files that are only in folder 2, or both. Runs the real program in headless Chromium with a stand-in folder picker (the browser's private file system) and compares
what it did with expectations worked out in Python from how the files were built (not with the program's own code). All data is made up here from scratch.
Usage:  python3 t_which.py [path-to-FileToolkit.html]"""
import base64, hashlib, io, os, random, re, sys, openpyxl
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist', 'FileToolkit_v2.12.html')
HTML = open(PROG, encoding='utf-8').read()
fails = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + ((' | ' + str(extra)[:900]) if (extra and not ok) else ''), flush=True)
    if not ok: fails.append(name)
sha = lambda b: hashlib.sha256(b).hexdigest()
rnd = random.Random(20)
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
    pg.route('http://localhost/ft.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.showDirectoryPicker=async(o)=>{const n=window.__pick;let d=await navigator.storage.getDirectory();for(const s of n.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d};")
    pg.goto('http://localhost/ft.html')

    SEC = 'section:not([hidden])'
    def put(root, files): pg.evaluate(PUT, {'root': root, 'files': {k: base64.b64encode(v).decode() for k, v in files.items()}})
    def snap(root): return pg.evaluate(SNAP, root)
    def wipe(root): pg.evaluate(WIPE, root)
    def pick(n, name):
        pg.evaluate('(n)=>window.__pick=n', name); pg.click(f"{SEC} .pk{'' if n == 1 else n}"); pg.wait_for_timeout(150)
    def pick_ok(n, name):
        pick(n, name); pg.wait_for_function("([n,t])=>document.querySelector('section:not([hidden]) .path'+(n==1?'':n)).textContent===t", arg=[n, name.split('/')[-1]])
    def wait_idle(timeout=300000): pg.wait_for_timeout(150); pg.wait_for_function("()=>[...document.querySelectorAll('section:not([hidden]) [data-a]')].every(b=>!b.disabled)", timeout=timeout)
    def compare(): pg.click(f'{SEC} [data-a="c2"]'); pg.wait_for_timeout(100); wait_idle(); pg.wait_for_timeout(100)
    def copy(): pg.click(f'{SEC} [data-a="k2"]'); pg.wait_for_timeout(100); wait_idle(); pg.wait_for_timeout(200)
    def logtext(): return pg.inner_text(f'{SEC} .log')
    def res_text(): return pg.inner_text(f'{SEC} .res2')
    def files_in(root): return {k: v[0] for k, v in snap(root).items() if v[0] != 'dir'}
    def sheets(d):
        wb = openpyxl.load_workbook(io.BytesIO(open(d.path(), 'rb').read())); return {ws.title: [[c for c in r] for r in ws.iter_rows(values_only=True)] for ws in wb}
    def dltext(d): return open(d.path(), 'rb').read().decode('utf-8-sig')
    def take_download(fn):
        with pg.expect_download() as di: fn()
        return di.value
    def preview(fmt='x'):
        pg.select_option(f'{SEC} .pvf', fmt); return take_download(lambda: pg.click(f'{SEC} .pvb'))
    def which(v): pg.select_option(f'{SEC} .cw', v)

    # ============================ the screen ============================
    check('page loads without errors', not errs, errs)
    pg.click('#tabs button[data-t="dupes"]'); pg.wait_for_timeout(100)
    check('"Copy which files" is not shown for the one-folder task', not pg.is_visible(f'{SEC} .cw'))
    pg.select_option(f'{SEC} .dmode', 'two')
    check('"Copy which files" is shown next to the copy button', pg.is_visible(f'{SEC} .cw') and pg.evaluate("()=>document.querySelector('section:not([hidden]) .cw').closest('label').nextElementSibling===document.querySelector('section:not([hidden]) [data-a=k2]')"))
    check('the label says "Copy which files"', pg.evaluate("()=>document.querySelector('section:not([hidden]) .cw').closest('label').firstChild.textContent.trim()") == 'Copy which files')
    opts = pg.evaluate("()=>[...document.querySelectorAll('section:not([hidden]) .cw option')].map(o=>[o.value,o.textContent])")
    check('there are three choices: both, only folder 1, only folder 2', [o[0] for o in opts] == ['both', '1', '2'] and 'folder 1' in opts[1][1] and 'folder 2' in opts[2][1] and 'Both' in opts[0][1], opts)
    check('it starts on Both', pg.input_value(f'{SEC} .cw') == 'both')
    which('2'); pg.reload(); pg.click('#tabs button[data-t="dupes"]'); pg.wait_for_timeout(200)
    check('the choice is NOT remembered: after a reload it starts on Both again (the task itself is remembered)', pg.input_value(f'{SEC} .dmode') == 'two' and pg.input_value(f'{SEC} .cw') == 'both', pg.input_value(f'{SEC} .cw'))
    pg.wait_for_function("()=>document.querySelectorAll('.tt-i').length>3"); pg.wait_for_timeout(300)
    check('"Copy which files" has an "i" explanation and no setting is left without one', pg.evaluate("()=>document.querySelector('section:not([hidden]) .cwl .tt-i')!==null")
          and pg.evaluate("()=>TT.info.missing(true).length") == 0, pg.evaluate("()=>JSON.stringify(TT.info.missing(true))"))

    # ============================ made-up folders ============================
    X = {k: blob(700 + 31 * i) for i, k in enumerate('1 2 3 4 5 6'.split())}
    A = {'1.bin': X['1'], '2.bin': X['2'], 'sub/a_only.bin': X['3'], 'clash.txt': b'text from folder 1', 'tail.dat': X['5']}
    B = {'2.bin': X['2'], 'renamed5.dat': X['5'], '4.bin': X['4'], 'deep/b_only.bin': X['6'], 'clash.txt': b'TEXT FROM FOLDER 2!!'}
    o1 = {'1.bin', 'sub/a_only.bin', 'clash.txt'}; o2 = {'4.bin', 'deep/b_only.bin', 'clash.txt'}      # worked out by hand from the bytes above
    for r in ('t3/a', 't3/b', 't3/dest'): wipe(r)
    put('t3/a', A); put('t3/b', B); put('t3/dest', {})
    snapA0, snapB0 = snap('t3/a'), snap('t3/b')
    def reset_dest(): wipe('t3/dest'); put('t3/dest', {})
    pick_ok(1, 't3/a'); pick_ok(2, 't3/b'); pick_ok(3, 't3/dest')
    compare()
    check('the comparison finds what is only in each folder', '3 files only in folder 1, 3 files only in folder 2' in res_text() and 'Only in folder 1 (3)' in res_text() and 'Only in folder 2 (3)' in res_text(), res_text()[:300])

    # ---- only the files that are only in folder 1 ----
    which('1'); dialogs.clear(); n0 = len(downloads); copy()
    check('the question before copying names folder 1 and says folder 2 is not copied', dialogs and 'only in folder 1 (“a”)' in dialogs[-1] and 'only in folder 2 and the files that are in both folders are not copied' in dialogs[-1] and '3 files' in dialogs[-1] and 'or only in folder 2' not in dialogs[-1], dialogs)
    got = files_in('t3/dest')
    check('exactly the files only in folder 1 were copied, with their folder path and the right bytes', set(got) == o1 and all(got[k] == sha(A[k]) for k in o1), sorted(got))
    check('folders 1 and 2 are exactly as before', snap('t3/a') == snapA0 and snap('t3/b') == snapB0)
    lg = logtext()
    check('the log says which files were chosen, how many were copied and that folder 2 was left alone', 'Copy which files: Only the files that are only in folder 1.' in lg and '3 files copied into' in lg and '3 files that are only in folder 2 were left alone, as you chose.' in lg, lg[-700:])
    lf = [x for x in downloads[n0:] if x.suggested_filename.endswith('.log.txt')]
    lt = dltext(lf[0]) if lf else ''
    check('the log file says which files were chosen and has a COPIED line for each file of folder 1 only', 'Copy which files: Only the files that are only in folder 1' in lt and lt.count('COPIED ') == 3 and 'folder 2: 4.bin' not in lt, lt[:600])
    check('the comparison lists are untouched: both sides are still shown with the same counts', 'Only in folder 1 (3)' in res_text() and 'Only in folder 2 (3)' in res_text())
    S = sheets(preview('x'))
    w1 = [r[8] for r in S['Only in folder 1'][1:]]; w2 = [r[8] for r in S['Only in folder 2'][1:]]
    check('the saved list says folder 1 files were copied and folder 2 files were not, and why', all((x or '').startswith('Copied to') for x in w1) and all((x or '').startswith('Not copied: you chose to copy only the files that are only in folder 1') for x in w2), (w1, w2))

    # ---- then the other side, without comparing again ----
    which('2'); dialogs.clear(); copy()
    got = files_in('t3/dest')
    want = o1 | {'4.bin', 'deep/b_only.bin', 'clash (2).txt'}
    check('the files only in folder 2 were added; the same name with different bytes got (2) and nothing was overwritten', set(got) == want and got['clash.txt'] == sha(A['clash.txt']) and got['clash (2).txt'] == sha(B['clash.txt']), sorted(got))
    check('the question named folder 2 and counted only its 3 files', dialogs and 'only in folder 2 (“b”)' in dialogs[-1] and '3 files' in dialogs[-1] and 'only in folder 1 and the files that are in both folders are not copied' in dialogs[-1], dialogs)
    check('the log names the choice and says 3 files were copied', 'Copy which files: Only the files that are only in folder 2.' in logtext() and '3 files copied into' in logtext())
    S = sheets(preview('x'))
    check('now every file in the saved list says it was copied', all((r[8] or '').startswith('Copied to') for k in ('Only in folder 1', 'Only in folder 2') for r in S[k][1:]), [r[8] for k in ('Only in folder 1', 'Only in folder 2') for r in S[k][1:]])

    # ---- both, when everything was copied ----
    which('both'); dialogs.clear(); pg.click(f'{SEC} [data-a="k2"]'); wait_idle()
    check('Both with everything already copied says nothing is left and asks nothing', 'Nothing left to copy' in logtext() and not dialogs, (logtext()[-200:], dialogs))

    # ---- both from the start gives the same folder as the two one-sided copies ----
    done_dest = files_in('t3/dest'); reset_dest(); compare(); which('both'); dialogs.clear(); copy()
    check('Both copies the files only in folder 1 and only in folder 2: the same folder as copying the two sides one after the other', files_in('t3/dest') == done_dest and 'or only in folder 2' in dialogs[-1], (sorted(files_in('t3/dest')), dialogs))

    # ---- folder 2 first, then folder 1 ----
    reset_dest(); compare(); which('2'); copy()
    check('only folder 2 first: just its 3 files are copied', set(files_in('t3/dest')) == o2, sorted(files_in('t3/dest')))
    which('1'); copy()
    got = files_in('t3/dest')
    check('folder 1 after folder 2: the clash gets the number on the folder 1 file now (the name is taken), nothing is overwritten', set(got) == {'1.bin', 'sub/a_only.bin', 'clash (2).txt', '4.bin', 'deep/b_only.bin', 'clash.txt'} and got['clash.txt'] == sha(B['clash.txt']) and got['clash (2).txt'] == sha(A['clash.txt']), sorted(got))

    # ---- a chosen side with nothing in it ----
    for r in ('t3/c', 't3/d'): wipe(r)
    C = {'a.bin': X['1'], 'only_c.bin': X['2']}; Dd = {'a.bin': X['1']}
    put('t3/c', C); put('t3/d', Dd); reset_dest()
    pick_ok(1, 't3/c'); pick_ok(2, 't3/d'); compare(); which('2'); dialogs.clear(); pg.click(f'{SEC} [data-a="k2"]'); wait_idle()
    check('only folder 2 when nothing is only in folder 2: it says so, explains the 1 file left, asks nothing and copies nothing', 'Nothing to copy: no file is only in folder 2.' in logtext() and 'The 1 file only in folder 1 is not copied because of your choice' in logtext() and not dialogs and files_in('t3/dest') == {}, (logtext()[-400:], dialogs))
    which('1'); dialogs.clear(); copy()
    check('only folder 1 copies its file', set(files_in('t3/dest')) == {'only_c.bin'})
    which('both'); compare(); dialogs.clear(); pg.click(f'{SEC} [data-a="k2"]'); wait_idle()
    check('after comparing again, Both says the file is already there', 'identical file was already there' in logtext() or 'Nothing left to copy' in logtext() or '0 files copied' in logtext(), logtext()[-300:])

    # ---- phone width ----
    which('both')
    pg.set_viewport_size({'width': 390, 'height': 800}); pg.wait_for_timeout(250)
    m = pg.evaluate("()=>{const s=document.querySelector('section:not([hidden]) .cw').getBoundingClientRect();return{sw:document.documentElement.scrollWidth,right:Math.round(s.right),w:Math.round(s.width)}}")
    check('on a phone the drop-down fits the screen and the page is not wider than it', m['sw'] <= 391 and m['right'] <= 391, m)
    if os.environ.get('SHOTS'):
        pg.screenshot(path=os.environ['SHOTS'] + '/tk_which_phone.png', full_page=True)
        pg.set_viewport_size({'width': 1280, 'height': 900}); pg.screenshot(path=os.environ['SHOTS'] + '/tk_which_desktop.png', full_page=True)
    pg.set_viewport_size({'width': 1280, 'height': 900})

    check('no page errors', not errs, errs)
    for r in ('t3/a', 't3/b', 't3/c', 't3/d', 't3/dest'): wipe(r)
    br.close()

print('\nFAILED: %d' % len(fails) if fails else '\nALL PASS')
sys.exit(1 if fails else 0)
