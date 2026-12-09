"""Big files: three 300 MB files (over the old 256 MB limit): A, an exact copy B, and C = A with ONE byte changed in the middle (outside the first and last 4 MB).
The old Duplicate Finder fingerprinted only the first and last 4 MB of such files, so it would have called all three identical."""
import os, sys, tempfile, time, io, json
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
HTML = open(os.path.join(HERE, '..', '..', 'programs', 'Duplicate_Finder_v2.1.html'), encoding='utf-8').read()
MB = int(sys.argv[1]) if len(sys.argv) > 1 else 300
fails = []
def check(n, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + n + ((' | ' + str(extra)[:600]) if (extra and not ok) else ''), flush=True)
    if not ok: fails.append(n)
with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), accept_downloads=True); pg = ctx.new_page(); pg.set_default_timeout(0)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('dialog', lambda d: d.accept())
    pg.route('http://localhost/dup.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.showDirectoryPicker=async()=>{const n=window.__pick;let d=await navigator.storage.getDirectory();for(const s of n.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d}")
    pg.goto('http://localhost/dup.html')
    made = pg.evaluate("""async(MB)=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle('BIG',{create:true});
      const mk=async(name,flipAt)=>{const w=await(await d.getFileHandle(name,{create:true})).createWritable();const CH=1<<20;let x=123456789;
        for(let m=0;m<MB;m++){const u=new Uint8Array(CH);for(let i=0;i<CH;i+=4){x^=x<<13;x^=x>>>17;x^=x<<5;u[i]=x;u[i+1]=x>>>8;u[i+2]=x>>>16;u[i+3]=x>>>24}
          if(flipAt!=null&&Math.floor(flipAt/CH)===m)u[flipAt%CH]^=1;await w.write(u)}await w.close()};
      await mk('A.bin');await mk('B.bin');await mk('C.bin',Math.floor(MB/2)*(1<<20)+12345);
      const sizes={};for await(const[n,h]of d.entries())sizes[n]=(await h.getFile()).size;return sizes}""", MB)
    print('made', made, flush=True)
    pg.evaluate("n=>window.__pick=n", 'BIG'); pg.click('.pick'); pg.wait_for_timeout(300)
    t0 = time.time(); pg.click('.go'); pg.wait_for_timeout(300); pg.wait_for_function("()=>[...document.querySelectorAll('button[data-act]')].every(b=>!b.disabled)"); dt = time.time() - t0
    sets = pg.evaluate("()=>DF.S.sets.map(s=>({files:s.files.map(x=>x.n),hash:s.hash}))"); st = pg.evaluate("()=>DF.S.stats")
    print('find took %.1f s for %d MB x3 (fingerprint + compare), log:' % (dt, MB), pg.inner_text('.log').splitlines()[-4:], flush=True)
    check('A and B are one set; C (one byte different, in the middle) is NOT in it', len(sets) == 1 and sorted(sets[0]['files']) == ['A.bin', 'B.bin'], sets)
    nat = pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory(),d=await r.getDirectoryHandle('BIG');const o={};for(const n of ['A.bin','C.bin']){const f=await(await d.getFileHandle(n)).getFile();o[n]=[...new Uint8Array(await crypto.subtle.digest('SHA-256',await f.arrayBuffer()))].map(x=>x.toString(16).padStart(2,'0')).join('')}return o}""")
    check("the whole-file fingerprint of A equals the browser's own SHA-256 of the whole file", sets and sets[0]['hash'] == nat['A.bin'], (sets[0]['hash'] if sets else None, nat))
    check('A and C really have different whole-file fingerprints', nat['A.bin'] != nat['C.bin'])
    # what the old program would have done: first 4 MB + last 4 MB only
    old = pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory(),d=await r.getDirectoryHandle('BIG');const o={};for(const n of ['A.bin','C.bin']){const f=await(await d.getFileHandle(n)).getFile(),s=f.size;const b=await new Blob([f.slice(0,4194304),f.slice(s-4194304)]).arrayBuffer();o[n]=[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('')}return o}""")
    check('(for the record) the old 4 MB + 4 MB shortcut could NOT tell A from C', old['A.bin'] == old['C.bin'], old)
    # move works on big files too
    pg.click('.mv'); pg.wait_for_timeout(500); pg.wait_for_function("()=>[...document.querySelectorAll('button[data-act]')].every(b=>!b.disabled)"); pg.wait_for_timeout(500)
    left = pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory(),d=await r.getDirectoryHandle('BIG');const o=[];for await(const[n,h]of d.entries())o.push(n+(h.kind=='directory'?'/':''));const dd=await d.getDirectoryHandle('Duplicates');for await(const[n,h]of dd.entries())o.push('Duplicates/'+n);return o.sort()}""")
    check('Move: A stays, C stays (different), B goes to Duplicates', left == ['A.bin', 'C.bin', 'Duplicates/', 'Duplicates/B.bin'], left)
    check('no page errors', not errs, errs[:3])
    ctx.close()
print('FAILED' if fails else 'ALL PASSED', fails); sys.exit(1 if fails else 0)
