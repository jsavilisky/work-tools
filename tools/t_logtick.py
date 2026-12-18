#!/usr/bin/env python3
"""t_logtick.py - the "Save a log file" tick (Round 16): in every program that saves a log, the tick is there, starts ticked,
can be unticked (no log is saved then), and the choice is remembered. Uses made-up folders in the browser's private file store only.
    python3 tools/t_logtick.py"""
import glob, os, re, sys, tempfile
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def newest(pat):
    fs = glob.glob(os.path.join(ROOT, pat))
    return sorted(fs, key=lambda p: tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.')))[-1]
fails = []
def check(what, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:500]), flush=True)
    if not ok: fails.append(what)
TMP = tempfile.mkdtemp()

PUT = """async({root,files})=>{const r=await navigator.storage.getDirectory();try{await r.removeEntry(root.split('/')[0],{recursive:true})}catch(e){}
let d=r;for(const s of root.split('/'))d=await d.getDirectoryHandle(s,{create:true});
for(const[p,t]of Object.entries(files)){const parts=p.split('/');let cur=d;for(const s of parts.slice(0,-1))cur=await cur.getDirectoryHandle(s,{create:true});const w=await(await cur.getFileHandle(parts[parts.length-1],{create:true})).createWritable();await w.write(t);await w.close()}}"""
LS = """async(root)=>{const out=[];let d=await navigator.storage.getDirectory();try{for(const s of root.split('/'))d=await d.getDirectoryHandle(s)}catch(e){return out}
const w=async(dd,p)=>{for await(const[n,h]of dd.entries()){out.push(p+n+(h.kind=='directory'?'/':''));if(h.kind=='directory')await w(h,p+n+'/')}};await w(d,'');return out.sort()}"""
PICK = "window.showDirectoryPicker=async()=>{const n=window.__pick;let d=await navigator.storage.getDirectory();for(const s of n.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d}"

def logs(downloads, n0): return [d.suggested_filename for d in downloads[n0:] if d.suggested_filename.endswith('.log.txt')]
def xlsx(downloads, n0): return [d.suggested_filename for d in downloads[n0:] if d.suggested_filename.startswith('Skipped_files')]

def page(p, html, name, init=PICK):
    b = p.chromium.launch(); ctx = b.new_context(accept_downloads=True, viewport={'width': 1280, 'height': 900}); pg = ctx.new_page()
    pg.errs, pg.downloads = [], []
    pg.on('pageerror', lambda e: pg.errs.append(str(e))); pg.on('console', lambda m: pg.errs.append(m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: d.accept()); pg.on('download', lambda d: pg.downloads.append(d))
    pg.route('http://localhost/' + name, lambda r: r.fulfill(body=html, content_type='text/html'))
    pg.add_init_script(init)
    pg.goto('http://localhost/' + name); pg.wait_for_timeout(500)
    return b, pg

def ticks(scope):
    return scope.locator('label.tt-logon', has_text='Save a log file'), scope.locator('label.tt-logon', has_text='Save a skipped-files log')

with sync_playwright() as p:
    # ================= OTDR Trace Tools: Sort by ID (log + skipped-files log) =================
    f = newest('otdr-trace-tools/OTDR_Trace_Tools_v*.html'); html = open(f, encoding='utf-8').read(); print('--', os.path.basename(f))
    MAKE = """async(name)=>{const r=await navigator.storage.getDirectory();try{await r.removeEntry(name,{recursive:true})}catch(e){}const d=await r.getDirectoryHandle(name,{create:true});
      const put=async(p,t)=>{const ps=p.split('/');let c=d;for(const s of ps.slice(0,-1))c=await c.getDirectoryHandle(s,{create:true});const w=await(await c.getFileHandle(ps[ps.length-1],{create:true})).createWritable();await w.write(t);await w.close()};
      await put('a/39260002224-R133-C0022_1.sor','not a real trace 1');await put('a/junk.sor','junk')}"""
    b, pg = page(p, html, 'otdr.html', "window.showDirectoryPicker=async()=>{let d=await navigator.storage.getDirectory();return d.getDirectoryHandle('lt1',{create:true})}")
    def panel(): return pg.locator('main > div:visible section').first
    def start():
        pg.evaluate(MAKE, 'lt1'); pg.reload(); pg.wait_for_timeout(500)
        panel().locator('.pkSrc').click(); pg.wait_for_function("()=>document.querySelector('main > div:not([hidden]) .srcName').textContent==='lt1'")
        panel().locator('.same').click(); pg.wait_for_timeout(100); panel().locator('.mode').select_option('copy')
        panel().locator('.tt-skip select').select_option('put')
    def go():
        n0 = len(pg.downloads); panel().locator('.go').click()
        pg.wait_for_function("()=>/Finished:/.test(document.querySelector('main > div:not([hidden]) .log').innerText)", timeout=60000); pg.wait_for_timeout(500); return n0
    def skipped_in_folder(): return [x for x in pg.evaluate(LS, 'lt1') if x.startswith('Skipped/') and x.endswith('.xlsx')]
    start(); lt, st = ticks(panel())
    check('OTDR: both ticks are there (log file, skipped-files log) with an "i" button', lt.count() == 1 and st.count() == 1 and lt.locator('.tt-i').count() == 1 and st.locator('.tt-i').count() == 1, (lt.count(), st.count()))
    check('OTDR: both start ticked', lt.locator('input').is_checked() and st.locator('input').is_checked())
    n0 = go()
    check('OTDR: ticked -> the log file downloads', len(logs(pg.downloads, n0)) == 1, [d.suggested_filename for d in pg.downloads[n0:]])
    check('OTDR: ticked -> the skipped-files log is saved in the Skipped folder', len(skipped_in_folder()) == 1, pg.evaluate(LS, 'lt1'))
    # untick the log file only
    start(); lt, st = ticks(panel()); lt.locator('input').uncheck()
    check('OTDR: unticking hides the log file name box', not panel().locator('.nmrow .tt-name').first.locator('label:not(.tt-logon)').first.is_visible())
    n0 = go()
    check('OTDR: log file unticked -> no log file downloads', logs(pg.downloads, n0) == [], logs(pg.downloads, n0))
    check('OTDR: log file unticked -> the skipped-files log is still saved', len(skipped_in_folder()) == 1)
    check('OTDR: nothing else went wrong (files still copied)', '39260002224-R133-C0022/39260002224-R133-C0022_1.sor' in pg.evaluate(LS, 'lt1'))
    # the choice is remembered, and other tools in the program follow it
    pg.reload(); pg.wait_for_timeout(500)
    lt, st = ticks(panel())
    check('OTDR: after a reload the log file tick is still unticked and the skipped-files tick still ticked', not lt.locator('input').is_checked() and st.locator('input').is_checked())
    pg.locator('#tabs button').nth(1).click(); pg.wait_for_timeout(200); lt2, _ = ticks(panel())
    check('OTDR: another tool in the program shows the same (unticked) choice', not lt2.locator('input').is_checked())
    pg.locator('#tabs button').nth(0).click(); pg.wait_for_timeout(200)
    # untick the skipped-files log as well
    start(); lt, st = ticks(panel()); st.locator('input').uncheck()
    note = panel().locator('.tt-skipnote').inner_text()
    check('OTDR: the box under the skipped-files choice says the log is switched off', 'switched off' in note and 'is saved in that folder' not in note, note)
    n0 = go()
    check('OTDR: skipped-files log unticked -> none saved in the folder, none downloaded', skipped_in_folder() == [] and xlsx(pg.downloads, n0) == [], (skipped_in_folder(), xlsx(pg.downloads, n0)))
    check('OTDR: the message on the screen says it was not saved and still counts the skipped file', 'not saved (you switched it off)' in panel().locator('.log').inner_text() and '1 file skipped' in panel().locator('.log').inner_text(), panel().locator('.log').inner_text()[-300:])
    check('OTDR: no page errors', not pg.errs, pg.errs)
    # both ticked again -> back to normal
    start(); lt, st = ticks(panel()); st.locator('input').check(); lt.locator('input').check()
    n0 = go()
    check('OTDR: ticked again -> log file and skipped-files log are back', len(logs(pg.downloads, n0)) == 1 and len(skipped_in_folder()) == 1)
    b.close()

    # ================= Date Folder Creator =================
    f = newest('folder-tools/programs/Date_Folder_Creator_v*.html'); html = open(f, encoding='utf-8').read(); print('--', os.path.basename(f))
    b, pg = page(p, html, 'dfc.html', PICK)
    def dfc_make(blocker=False):
        pg.evaluate(PUT, {'root': 'lt2', 'files': ({'2026': 'a file where a folder is wanted'} if blocker else {'x.txt': 'x'})})
        pg.evaluate("()=>window.__pick='lt2'")
        for k, v in (('lv-y', True), ('lv-m', False), ('lv-w', False), ('lv-d', True)):
            pg.evaluate("([id,v])=>{const e=document.getElementById(id);e.checked=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}", [k, v])
        for k, v in (('d1', '2026-11-09'), ('d2', '2026-11-10')):
            pg.evaluate("([id,v])=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}", [k, v])
        pg.click('#pick'); pg.wait_for_timeout(200)
        n0 = len(pg.downloads); pg.click('#go')
        pg.wait_for_function("busy===false&&/Finished\\./.test(document.querySelector('#log').textContent)", timeout=60000); pg.wait_for_timeout(800); return n0
    lt, st = ticks(pg)
    check('Date Folder Creator: both ticks are there with an "i" button, both ticked', lt.count() == 1 and st.count() == 1 and lt.locator('.tt-i').count() == 1 and lt.locator('input').is_checked() and st.locator('input').is_checked(), (lt.count(), st.count()))
    n0 = dfc_make()
    check('Date Folder Creator: ticked -> the log file downloads', len(logs(pg.downloads, n0)) == 1, [d.suggested_filename for d in pg.downloads[n0:]])
    lt, st = ticks(pg); lt.locator('input').uncheck()
    n0 = dfc_make()
    check('Date Folder Creator: unticked -> no log file, folders still made', logs(pg.downloads, n0) == [] and '2026/' in pg.evaluate(LS, 'lt2'), (logs(pg.downloads, n0), pg.evaluate(LS, 'lt2')))
    pg.reload(); pg.wait_for_timeout(400); lt, st = ticks(pg)
    check('Date Folder Creator: the unticked choice is remembered after a reload', not lt.locator('input').is_checked())
    n0 = dfc_make(blocker=True)
    check('Date Folder Creator: a folder that cannot be made -> skipped-files log downloads (ticked)', len(xlsx(pg.downloads, n0)) == 1, [d.suggested_filename for d in pg.downloads[n0:]])
    lt, st = ticks(pg); st.locator('input').uncheck()
    n0 = dfc_make(blocker=True)
    check('Date Folder Creator: skipped-files log unticked -> no Excel download, message says so', xlsx(pg.downloads, n0) == [] and 'not saved (you switched it off)' in pg.inner_text('#log'), (xlsx(pg.downloads, n0), pg.inner_text('#log')[-300:]))
    check('Date Folder Creator: no page errors', not pg.errs, pg.errs)
    b.close()

    # ================= Duplicate Finder =================
    f = newest('folder-tools/programs/Duplicate_Finder_v*.html'); html = open(f, encoding='utf-8').read(); print('--', os.path.basename(f))
    b, pg = page(p, html, 'dup.html', PICK)
    def dup_run():
        pg.evaluate(PUT, {'root': 'lt3', 'files': {'one.pdf': 'same bytes here', 'two/copy.pdf': 'same bytes here', 'other.pdf': 'different'}})
        pg.evaluate("()=>window.__pick='lt3'"); pg.click('.pick'); pg.wait_for_function("()=>document.querySelector('.dirName').textContent==='lt3'")
        pg.click('.go'); pg.wait_for_timeout(300); pg.wait_for_function("()=>[...document.querySelectorAll('button[data-act]')].every(b=>!b.disabled)", timeout=60000); pg.wait_for_timeout(200)
        n0 = len(pg.downloads); pg.click('.mv'); pg.wait_for_timeout(500)
        pg.wait_for_function("()=>[...document.querySelectorAll('button[data-act]')].every(b=>!b.disabled)", timeout=60000); pg.wait_for_timeout(800); return n0
    lt, st = ticks(pg)
    check('Duplicate Finder: the log tick is there with an "i" button and starts ticked', lt.count() == 1 and lt.locator('.tt-i').count() == 1 and lt.locator('input').is_checked(), lt.count())
    n0 = dup_run()
    check('Duplicate Finder: ticked -> the log file downloads after the move', len(logs(pg.downloads, n0)) == 1, [d.suggested_filename for d in pg.downloads[n0:]])
    lt, st = ticks(pg); lt.locator('input').uncheck()
    n0 = dup_run()
    check('Duplicate Finder: unticked -> no log file, the extra copy is still moved', logs(pg.downloads, n0) == [] and any(x.startswith('Duplicates/') for x in pg.evaluate(LS, 'lt3')), (logs(pg.downloads, n0), pg.evaluate(LS, 'lt3')))
    pg.reload(); pg.wait_for_timeout(400); lt, st = ticks(pg)
    check('Duplicate Finder: the unticked choice is remembered after a reload', not lt.locator('input').is_checked())
    check('Duplicate Finder: no page errors', not pg.errs, pg.errs)
    b.close()

    # ================= File Toolkit (Gather tab) =================
    f = newest('file-toolkit/dist/FileToolkit_v*.html'); html = open(f, encoding='utf-8').read(); print('--', os.path.basename(f))
    b, pg = page(p, html, 'ft.html', PICK)
    SEC = 'section:not([hidden])'
    def ft_run():
        pg.evaluate(PUT, {'root': 'lt4', 'files': {'a/one.pdf': 'one', 'b/two.pdf': 'two', 'three.pdf': 'three'}})
        pg.click('#tabs button[data-t="gather"]'); pg.wait_for_timeout(100)
        pg.evaluate("()=>window.__pick='lt4'"); pg.click(f'{SEC} .pk'); pg.wait_for_function("()=>document.querySelector('section:not([hidden]) .path').textContent==='lt4'")
        n0 = len(pg.downloads); pg.click(f'{SEC} [data-a="go"]'); pg.wait_for_timeout(300)
        pg.wait_for_function("()=>[...document.querySelectorAll('section:not([hidden]) [data-a]')].every(b=>!b.disabled)", timeout=60000); pg.wait_for_timeout(800); return n0
    pg.click('#tabs button[data-t="gather"]'); pg.wait_for_timeout(100)
    lt, st = ticks(pg.locator(SEC))
    check('File Toolkit: the log tick is there with an "i" button and starts ticked', lt.count() == 1 and lt.locator('.tt-i').count() == 1 and lt.locator('input').is_checked(), lt.count())
    n0 = ft_run()
    check('File Toolkit: ticked -> the log file downloads', len(logs(pg.downloads, n0)) == 1, [d.suggested_filename for d in pg.downloads[n0:]])
    lt, st = ticks(pg.locator(SEC)); lt.locator('input').uncheck()
    n0 = ft_run()
    check('File Toolkit: unticked -> no log file, the files are still gathered', logs(pg.downloads, n0) == [] and sorted(x for x in pg.evaluate(LS, 'lt4') if x.endswith('.pdf') and '/' not in x) == ['one.pdf', 'three.pdf', 'two.pdf'], (logs(pg.downloads, n0), pg.evaluate(LS, 'lt4')))
    other = [i for i in range(pg.locator('#tabs button').count()) if pg.locator('#tabs button').nth(i).get_attribute('data-t') != 'gather'][0]
    pg.locator('#tabs button').nth(other).click(); pg.wait_for_timeout(200)
    lt2, _ = ticks(pg.locator(SEC))
    check('File Toolkit: another tool shows the same (unticked) choice', lt2.count() == 1 and not lt2.locator('input').is_checked(), lt2.count())
    pg.reload(); pg.wait_for_timeout(500); pg.click('#tabs button[data-t="gather"]'); pg.wait_for_timeout(100); lt, st = ticks(pg.locator(SEC))
    check('File Toolkit: remembered after a reload', not lt.locator('input').is_checked())
    check('File Toolkit: no page errors', not pg.errs, pg.errs)
    b.close()

    # ================= Office tools: the tick that was already there is now remembered =================
    for g in ['List_Compare', 'Excel_Cleanup', 'Workbook_Merge_and_Split', 'PDF_Merge_and_Split', 'Label_Maker', 'Test_Time_Averages']:
        f = newest('office-tools/programs/%s_v*.html' % g); html = open(f, encoding='utf-8').read()
        b, pg = page(p, html, 'o.html', '')
        c = pg.locator('#autoLog').first
        check('%s: the log tick starts ticked' % g, c.is_checked())
        SET = "(on)=>{const e=document.querySelector('#autoLog');e.checked=on;e.dispatchEvent(new Event('change',{bubbles:true}))}"
        if c.is_visible(): c.uncheck()
        else: pg.evaluate(SET, False)    # the tick sits on a screen that is not showing at the start
        pg.reload(); pg.wait_for_timeout(400)
        check('%s: unticked choice remembered after a reload' % g, not pg.locator('#autoLog').first.is_checked())
        if pg.locator('#autoLog').first.is_visible(): pg.locator('#autoLog').first.check()
        else: pg.evaluate(SET, True)
        pg.reload(); pg.wait_for_timeout(400)
        check('%s: ticked again is remembered too' % g, pg.locator('#autoLog').first.is_checked())
        check('%s: no page errors' % g, not pg.errs, pg.errs)
        b.close()

    # ================= PDF Merge and Split: the log inside a zip of parts follows the tick =================
    import zipfile
    f = newest('office-tools/programs/PDF_Merge_and_Split_v*.html'); html = open(f, encoding='utf-8').read()
    b, pg = page(p, html, 'o.html', '')
    ZIP = """()=>{MRES={files:[{name:'packet_part1.pdf',bytes:new Uint8Array([37,80,68,70])},{name:'packet_part2.pdf',bytes:new Uint8Array([37,80,68,70])}],log:new RunLog('PDF Merge and Split','x')};document.getElementById('mDl').click()}"""
    def zip_names(chk):
        pg.evaluate("(on)=>{const e=document.querySelector('#autoLog');e.checked=on}", chk)
        with pg.expect_download(timeout=20000) as d: pg.evaluate(ZIP)
        path = os.path.join(TMP, 'z%s.zip' % chk); d.value.save_as(path); return zipfile.ZipFile(path).namelist()
    check('PDF Merge and Split: tick on -> the zip of parts holds _merge_log.txt', '_merge_log.txt' in zip_names(True))
    check('PDF Merge and Split: tick off -> the zip of parts holds only the PDFs', sorted(zip_names(False)) == ['packet_part1.pdf', 'packet_part2.pdf'])
    check('PDF Merge and Split: no page errors', not pg.errs, pg.errs)
    b.close()

print('\nFAILED: %d' % len(fails) if fails else '\nALL PASS')
sys.exit(1 if fails else 0)
