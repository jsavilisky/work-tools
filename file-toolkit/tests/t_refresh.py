"""Tests for the Refresh button in File Toolkit: it rebuilds only the tab you are on, and asks before it stops a job that is running.
Runs the real program in headless Chromium with a stand-in folder picker (the browser's private file system).
Usage:  python3 t_refresh.py [path-to-FileToolkit.html]"""
import base64, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist', 'FileToolkit_v2.11.html')
HTML = open(PROG, encoding='utf-8').read()
fails = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + ((' | ' + str(extra)[:600]) if (extra and not ok) else ''), flush=True)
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

with sync_playwright() as p:
    br = p.chromium.launch(); ctx = br.new_context(accept_downloads=True); pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs, dialogs = [], []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('dialog', lambda d: (dialogs.append(d.message), d.accept()))
    pg.route('http://localhost/ft.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("""window.showDirectoryPicker=async()=>{const n=window.__pick;let d=await navigator.storage.getDirectory();for(const s of n.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d}""")
    pg.goto('http://localhost/ft.html')
    def gen(root, n, dirs=0, ext='.pdf', size=10): pg.evaluate(GEN, {'root': root, 'n': n, 'dirs': dirs, 'ext': ext, 'size': size})
    def wipe(root): pg.evaluate(WIPE, root)
    def snap(root): return pg.evaluate(SNAP, root)
    SEC = 'section:not([hidden])'
    def tab(i): pg.click(f'#tabs button[data-t="{i}"]'); pg.wait_for_timeout(60)
    def choose(name):
        pg.evaluate('(n)=>window.__pick=n', name); pg.click(f'{SEC} .pk')
        pg.wait_for_function("(n)=>document.querySelector('section:not([hidden]) .path').textContent===n", arg=name.split('/')[-1])
    def refresh(): pg.click('.view:not([hidden]) .tt-refresh') if pg.query_selector('.view') else pg.click('div:not([hidden]) > .tt-panelhead .tt-refresh')
    def path(sec=SEC): return pg.inner_text(f'{sec} .path')

    # ---- every tab has a Refresh button in a panel head that shows the tab name
    tabs = pg.evaluate("()=>[...document.querySelectorAll('#tabs button')].map(b=>b.dataset.t)")
    ok = True; seen = []
    for t in tabs:
        tab(t)
        vis = pg.evaluate("()=>[...document.querySelectorAll('#main > div')].filter(d=>!d.hidden).map(d=>[d.querySelector('.tt-panelhead h2').textContent,!!d.querySelector('.tt-panelhead .tt-refresh')])")
        seen.append(vis); ok = ok and len(vis) == 1 and vis[0][1]
    check('every tab (%d) shows its own name and a Refresh button, and only one at a time' % len(tabs), ok, seen)

    # ---- one tab is reset, the others are left alone
    wipe('R1'); gen('R1', 12)
    tab('organizer'); choose('R1'); pg.select_option(f'{SEC} .mv', index=1)
    pg.fill(f'{SEC} .n', '7')
    pg.click(f'{SEC} [data-a="pv"]'); pg.wait_for_function("()=>document.querySelector('section:not([hidden]) .log').innerText.length>10"); pg.wait_for_timeout(300)
    check('Organizer: before Refresh it has a folder, a log and a preview', path() == 'R1' and len(pg.inner_text(f'{SEC} .log')) > 10 and pg.is_visible(f'{SEC} .pvbar'), (path(), pg.inner_text(f'{SEC} .log')[:200], pg.is_visible(f'{SEC} .pvbar')))
    tab('gather'); choose('R1')
    tab('organizer')
    pg.click('#main > div:not([hidden]) .tt-refresh'); pg.wait_for_timeout(200)
    check('Organizer after Refresh: folder cleared', path() == 'No folder chosen', path())
    check('Organizer after Refresh: log cleared and preview list hidden', pg.inner_text(f'{SEC} .log').strip() == '' and not pg.is_visible(f'{SEC} .pvbar'))
    check('Organizer after Refresh: the settings are back to their starting choices', pg.input_value(f'{SEC} .n') == '69' and pg.input_value(f'{SEC} .mv') == '1', (pg.input_value(f'{SEC} .n'), pg.input_value(f'{SEC} .mv')))
    check('no confirmation box appeared (the tab was idle)', not pg.query_selector('.tt-ask'))
    tab('gather')
    check('Gather (another tab) still has its folder after Organizer was refreshed', path() == 'R1', path())

    # ---- a tab that is working asks first
    wipe('R2'); gen('R2', 3000, dirs=6)
    tab('gather'); pg.click('#main > div:not([hidden]) .tt-refresh'); pg.wait_for_timeout(150)
    tab('gather'); choose('R2')
    pg.click(f'{SEC} [data-a="go"]')
    pg.wait_for_function("()=>/Moving file [\\d,]+ of 3,000/.test(document.querySelector('section:not([hidden]) .stat').textContent)")
    pg.click('#main > div:not([hidden]) .tt-refresh'); pg.wait_for_selector('.tt-ask')
    check('Refresh while a job runs asks first', 'Stop' in pg.inner_text('.tt-ask h3'), pg.inner_text('.tt-ask'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    check('Esc closes the question and the job keeps going', not pg.query_selector('.tt-ask') and path() == 'R2' and pg.evaluate("()=>[...document.querySelectorAll('section:not([hidden]) [data-a]')].some(b=>b.disabled)"))
    pg.click('#main > div:not([hidden]) .tt-refresh'); pg.wait_for_selector('.tt-ask'); pg.click('.tt-ask .c'); pg.wait_for_timeout(100)
    check('Cancel leaves the tab as it was', not pg.query_selector('.tt-ask') and path() == 'R2')
    pg.click('#main > div:not([hidden]) .tt-refresh'); pg.wait_for_selector('.tt-ask'); pg.click('.tt-ask .o')
    pg.wait_for_function("()=>!document.querySelector('.tt-ask')"); pg.wait_for_function("()=>document.querySelector('section:not([hidden]) .path').textContent==='No folder chosen'")
    ok_idle = pg.evaluate("()=>[...document.querySelectorAll('section:not([hidden]) [data-a]')].every(b=>!b.disabled)")
    s = snap('R2'); moved = len([k for k in s if '/' not in k and k.endswith('.pdf')])
    check('Stop and refresh: the tab starts over, with working buttons', ok_idle)
    pg.wait_for_timeout(500)
    s2 = snap('R2'); moved2 = len([k for k in s2 if '/' not in k and k.endswith('.pdf')])
    check('Stop and refresh: the job really stopped (nothing more was moved) and what was done stays done', moved2 == moved and 0 < moved < 3000, (moved, moved2))
    check('no page errors', not errs, errs)
    br.close()
print('\n%d failed' % len(fails) if fails else '\nALL PASS'); sys.exit(1 if fails else 0)
