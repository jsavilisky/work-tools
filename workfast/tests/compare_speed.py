"""Times Gather Files (600 files in 60 folders) and Split into Batches (100 folders of 20 files, 25 folders to a batch) in Work Tools and in
Work Tools Fast, twice each, on made-up files in the browser's private file system.  Run: python3 workfast/tests/compare_speed.py   (needs Playwright)
These are not real-drive numbers: this file system has no virus scanner and no slow disk.  Time a real job in both pages for the real answer."""
import functools, glob, http.server, os, re, sys, threading, time, json
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PROG=ROOT+'/hubs/programs'
def newest(prefix):
    f=glob.glob(PROG+'/'+prefix+'_v*.html'); return os.path.basename(max(f,key=lambda p:tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$',p).group(1).split('.'))))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=PROG)); threading.Thread(target=srv.serve_forever,daemon=True).start()
base='http://127.0.0.1:%d/'%srv.server_address[1]
PAGES={'Work Tools':newest('Work_Tools'),'Work Tools Fast':newest('Work_Tools_Fast')}
INIT="""window.__pick='Tool Logs';
window.showDirectoryPicker=async function(o){let d=await navigator.storage.getDirectory();for(const s of window.__pick.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d};
FileSystemDirectoryHandle.prototype.queryPermission=async function(){return 'granted'};FileSystemDirectoryHandle.prototype.requestPermission=async function(){return 'granted'};"""
GEN="""async({root,spec})=>{const r=await navigator.storage.getDirectory();let d=r;for(const s of root.split('/'))d=await d.getDirectoryHandle(s,{create:true});
const buf=new Uint8Array(65536);
for(const[p,n]of spec){const parts=p.split('/');let cur=d;for(const s of parts.slice(0,-1))cur=await cur.getDirectoryHandle(s,{create:true});const fh=await cur.getFileHandle(parts[parts.length-1],{create:true});const w=await fh.createWritable();
 const u=new Uint8Array(n);for(let o=0;o<n;o+=65536){crypto.getRandomValues(buf);u.set(buf.subarray(0,Math.min(65536,n-o)),o)}await w.write(u);await w.close()}}"""
WIPE="""async(root)=>{let d=await navigator.storage.getDirectory();const parts=root.split('/');for(const s of parts.slice(0,-1))d=await d.getDirectoryHandle(s,{create:true});try{await d.removeEntry(parts[parts.length-1],{recursive:true})}catch{}}"""
COUNT="""async(root)=>{let d=await navigator.storage.getDirectory();for(const s of root.split('/'))d=await d.getDirectoryHandle(s);let f=0,dd=0;const w=async(x)=>{for await(const[n,h]of x.entries()){if(h.kind=='file')f++;else{dd++;await w(h)}}};await w(d);return[f,dd]}"""
def run(label, file, case):
    with sync_playwright() as p:
        br=p.chromium.launch(args=['--no-sandbox']); ctx=br.new_context(viewport={'width':1366,'height':900}); pg=ctx.new_page(); pg.set_default_timeout(300000)
        pg.on('dialog', lambda d: d.accept()); pg.add_init_script(INIT); pg.goto(base+file); pg.wait_for_timeout(500)
        SEC='section:not([hidden])'
        def setpick(n):
            for f in pg.frames:
                try: f.evaluate('(n)=>{window.__pick=n}',n)
                except Exception: pass
        def frame():
            for _ in range(100):
                el=pg.query_selector('iframe[data-part=ft]')
                if el:
                    f=el.content_frame()
                    if f and f.evaluate("()=>!!document.querySelector('section:not([hidden]) .pk')"): return f
                pg.wait_for_timeout(100)
        def open_tool(t):
            pg.click('#openall'); pg.click('#list button.tb[data-id=%s]'%t); pg.wait_for_timeout(500); fr=frame(); return fr
        def pick(fr,name):
            setpick(name); fr.click(SEC+' .pk'); fr.wait_for_function("(t)=>document.querySelector('section:not([hidden]) .path').textContent===t",arg=name.split('/')[-1])
        def idle(fr): fr.wait_for_timeout(200); fr.wait_for_function("()=>[...document.querySelectorAll('section:not([hidden]) [data-a]')].every(b=>!b.disabled)",timeout=3000000); fr.wait_for_timeout(300)
        pg.evaluate(WIPE,'jobs'); pg.evaluate(WIPE,'Tool Logs')
        setpick('Tool Logs'); pg.click('#logbtn'); pg.click('#logpanel button.pri'); pg.wait_for_function("()=>/Undo folder: Tool Logs/.test(document.querySelector('#logbtn').textContent)"); pg.wait_for_timeout(300); pg.keyboard.press('Escape')
        out={}
        if case=='gather':
            spec=[('g/D%02d/f%03d.dat'%(i//10,i),60000+(i*977)%90000) for i in range(600)]
            pg.evaluate(GEN,{'root':'jobs','spec':[('g/'+s[0][2:],s[1]) for s in spec]})
            fr=open_tool('gather'); pick(fr,'jobs/g'); fr.select_option(SEC+' .pre','flat'); fr.select_option(SEC+' .mv','1')
            if not fr.eval_on_selector(SEC+' .rm','e=>e.checked'): fr.check(SEC+' .rm')
            n0=pg.evaluate(COUNT,'jobs/g'); t=time.time(); fr.click(SEC+' [data-a="go"]'); fr.wait_for_timeout(150); idle(fr); out['sec']=time.time()-t
            out['files']=n0[0]; out['after']=pg.evaluate(COUNT,'jobs/g')
        else:
            spec=[('s/F%03d/f%02d.dat'%(i,j),20000+(i*31+j*17)%20000) for i in range(100) for j in range(20)]
            pg.evaluate(GEN,{'root':'jobs','spec':spec})
            fr=open_tool('split'); pick(fr,'jobs/s'); fr.select_option(SEC+' .wh','d'); fr.select_option(SEC+' .by','per'); fr.fill(SEC+' .amt','25'); fr.fill(SEC+' .pre','Batch_'); fr.select_option(SEC+' .mv','1')
            n0=pg.evaluate(COUNT,'jobs/s'); t=time.time(); fr.click(SEC+' [data-a="go"]'); fr.wait_for_timeout(150); idle(fr); out['sec']=time.time()-t
            out['files']=n0[0]; out['after']=pg.evaluate(COUNT,'jobs/s')
        br.close(); return out
res={}
for rep in range(2):
    for case in ('gather','split'):
        for label,file in PAGES.items():
            r=run(label,file,case); print(case,label,rep,json.dumps(r),flush=True); res.setdefault((case,label),[]).append(r['sec'])
print()
for (case,label),v in res.items(): print('%-8s %-20s %s  avg %.1f s'%(case,label,[round(x,1) for x in v],sum(v)/len(v)))
