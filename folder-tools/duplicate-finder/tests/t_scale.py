"""Scale test, built to look like the pile that reported 34,089 sets / 69,553 extra copies: ~105,000 small files.
Set i has 2 + (i % 3) byte-identical copies (names like the user's: plain, "(2)", "(2) (2)", and a typed-over serial in another folder),
plus 2,000 one-byte-different look-alikes, 5,000 unrelated files and 300 empty files. Expectations are worked out from how the files are built.
Usage: python3 t_scale.py [sets=35000]"""
import io, os, sys, tempfile, time, csv, openpyxl
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
HTML = open(os.path.join(HERE, '..', '..', 'programs', 'Duplicate_Finder_v2.2.html'), encoding='utf-8').read()
N = int(sys.argv[1]) if len(sys.argv) > 1 else 35000
NEAR, UNIQ, EMPTY = 2000, 5000, 300
T0 = time.time(); fails = []
def say(*a): print(f'[{time.time() - T0:6.0f}s]', *a, flush=True)
def check(n, ok, extra=''):
    say(('PASS ' if ok else 'FAIL ') + n + ((' | ' + str(extra)[:600]) if (extra and not ok) else ''))
    if not ok: fails.append(n)
size = lambda i: 2000 + (i * 37) % 20000
copies = lambda i: 2 + i % 3
EXP_SETS = N; EXP_EXTRA = sum(copies(i) - 1 for i in range(N)); EXP_WASTE = sum((copies(i) - 1) * size(i) for i in range(N))
EXP_FILES = sum(copies(i) for i in range(N)) + NEAR + UNIQ + EMPTY
say('expected: sets', EXP_SETS, 'extras', EXP_EXTRA, 'waste', EXP_WASTE, 'files', EXP_FILES)
GEN = """async({start,end,kind})=>{const r=await navigator.storage.getDirectory();const root=await r.getDirectoryHandle('SC',{create:true});const cache=new Map();
  const dirOf=async n=>{let d=cache.get(n);if(!d){d=await root.getDirectoryHandle(n,{create:true});cache.set(n,d)}return d};
  const gen=(seed,size,flip)=>{const u=new Uint8Array(size);let x=(Math.imul(seed,2654435761)^0x9e3779b9)|1;for(let i=0;i<size;i+=4){x^=x<<13;x^=x>>>17;x^=x<<5;u[i]=x;if(i+1<size)u[i+1]=x>>>8;if(i+2<size)u[i+2]=x>>>16;if(i+3<size)u[i+3]=x>>>24}if(flip!=null)u[flip]^=1;return u};
  const put=async(dir,name,u)=>{const w=await(await dir.getFileHandle(name,{create:true})).createWritable();await w.write(u);await w.close()};
  const size=i=>2000+(i*37)%20000,F='Acme_SiteA_Plant2_';const jobs=[];
  for(let i=start;i<end;i++){if(kind==='set'){const k=2+i%3,u=gen(i,size(i)),f='f'+(i%200),d=await dirOf(f);
      const names=[F+i+'_connector4.trc',F+i+'_connector4 (2).trc',F+i+'_connector4 (2) (2).trc'];for(let j=0;j<k&&j<3;j++)jobs.push(put(d,names[j],u));
      if(k===4)jobs.push(put(await dirOf('g'+(i%50)),F+i+'4_connector.trc',u))}
    else if(kind==='near'){const u=gen(i,size(i),size(i)>>1),d=await dirOf('f'+(i%200));jobs.push(put(d,F+i+'_connector4 (9).trc',u))}
    else if(kind==='uniq'){const s=3000+i*3,d=await dirOf('u'+(i%20));jobs.push(put(d,'unique_'+i+'.trc',gen(1000000+i,s)))}
    else{const d=await dirOf('e'+(i%5));jobs.push(put(d,'empty_'+i+'.txt',new Uint8Array(0)))}
    if(jobs.length>=16){await Promise.all(jobs.splice(0))}}
  await Promise.all(jobs)}"""
# near-miss files are the copies of set i with one byte flipped, for the first NEAR sets that have a plain name (every set has one)
with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), accept_downloads=True, args=['--enable-precise-memory-info']); pg = ctx.new_page(); pg.set_default_timeout(0)
    errs, downloads = [], []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None); pg.on('dialog', lambda d: d.accept()); pg.on('download', lambda d: downloads.append(d))
    pg.route('http://localhost/dup.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.showDirectoryPicker=async()=>{const n=window.__pick;let d=await navigator.storage.getDirectory();for(const s of n.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d}")
    pg.goto('http://localhost/dup.html')
    for kind, total in (('set', N), ('near', NEAR), ('uniq', UNIQ), ('empty', EMPTY)):
        for a in range(0, total, 2500):
            pg.evaluate(GEN, {'start': a, 'end': min(total, a + 2500), 'kind': kind})
        say('made', kind)
    walk = pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory(),d=await r.getDirectoryHandle('SC');let n=0;const w=async dd=>{for await(const[k,h]of dd.entries()){if(h.kind=='directory')await w(h);else n++}};await w(d);return n}""")
    check('all files made', walk == EXP_FILES, (walk, EXP_FILES))
    heap = lambda: round(pg.evaluate('performance.memory.usedJSHeapSize') / 1048576)
    pg.evaluate("n=>window.__pick=n", 'SC'); pg.click('.pick'); pg.wait_for_function("()=>document.querySelector('.dirName').textContent==='SC'")
    def wait(label, every=30):
        t = time.time(); last = ''
        while not pg.evaluate("()=>[...document.querySelectorAll('button[data-act]')].every(b=>!b.disabled)"):
            time.sleep(1)
            if time.time() - t > every and int(time.time() - t) % every == 0:
                s = pg.inner_text('.stat')
                if s != last: say(f'  {label}: {s} | heap {heap()} MB'); last = s
        return time.time() - t
    pg.click('.go'); dt = wait('find'); say(f'FIND took {dt:.0f} s, heap now {heap()} MB')
    st = pg.evaluate("()=>DF.S.stats")
    check('sets', st['sets'] == EXP_SETS, st); check('extra copies', st['extra'] == EXP_EXTRA, (st['extra'], EXP_EXTRA)); check('space', st['waste'] == EXP_WASTE, (st['waste'], EXP_WASTE))
    check('look-alike groups = the one-byte-different files', st['near'] == NEAR, st['near'])
    check('empty files ignored', st['empty'] == EMPTY, st['empty']); check('no problems', st['problems'] == 0, st['problems'])
    kp = pg.evaluate("()=>DF.S.sets.every(s=>DF.marks(s.files[0].n)===0)"); check('every KEEP has a clean name', kp)
    say('log tail:', pg.inner_text('.log').splitlines()[-3:])
    t = time.time(); n0 = len(downloads); pg.click('.dx')
    while len(downloads) == n0 and time.time() - t < 600: pg.wait_for_timeout(500)   # (time.sleep would not let the test driver see the download)
    say(f'xlsx ready in {time.time() - t:.0f} s'); wb = openpyxl.load_workbook(io.BytesIO(open(downloads[-1].path(), 'rb').read()), read_only=True)
    rows = sum(1 for _ in wb['Duplicates'].iter_rows(values_only=True)) - 1; check('xlsx rows = every file in every set', rows == EXP_EXTRA + EXP_SETS, rows)
    pg.click('.mv'); dt = wait('move'); say(f'MOVE took {dt:.0f} s, heap {heap()} MB')
    left = pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory(),d=await r.getDirectoryHandle('SC');let n=0,m=0;const w=async(dd,inDup)=>{for await(const[k,h]of dd.entries()){if(h.kind=='directory')await w(h,inDup||k==='Duplicates');else if(inDup)m++;else n++}};await w(d,false);return[n,m]}""")
    check('Move: extras are in Duplicates, the rest stays', left[1] == EXP_EXTRA and left[0] == EXP_FILES - EXP_EXTRA, left)
    lg = [d for d in downloads if d.suggested_filename.endswith('.log.txt')]; lt = open(lg[-1].path(), 'rb').read().decode('utf-8-sig')
    check('log has one MOVED line per extra copy', lt.count('\r\nMOVED ') == EXP_EXTRA, lt.count('\r\nMOVED '))
    pg.click('.go'); dt = wait('find again'); st2 = pg.evaluate("()=>DF.S.stats"); say(f'second FIND took {dt:.0f} s')
    check('second Find: no duplicates left', st2['sets'] == 0, st2)
    check('no page errors', not errs, errs[:3]); ctx.close()
say('FAILED' if fails else 'ALL PASSED', fails); sys.exit(1 if fails else 0)
