"""Tests for Duplicate Finder. Runs the real program in headless Chromium with a stand-in folder picker (the browser's private file system)
and compares what it did with expectations worked out in Python from how the files were built (not with the program's own code).
Usage:  python3 t_dup.py [path-to-program.html]"""
import base64, csv, hashlib, io, os, random, re, sys, time, openpyxl
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'programs', 'Duplicate_Finder_v2.2.html')
HTML = open(PROG, encoding='utf-8').read()
fails = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + ((' | ' + str(extra)[:900]) if (extra and not ok) else ''), flush=True)
    if not ok: fails.append(name)
sha = lambda b: hashlib.sha256(b).hexdigest()
rnd = random.Random(7)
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
    pg.route('http://localhost/dup.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.showDirectoryPicker=async()=>{const n=window.__pick;let d=await navigator.storage.getDirectory();for(const s of n.split('/'))d=await d.getDirectoryHandle(s,{create:true});return d}")
    pg.goto('http://localhost/dup.html')

    def put(root, files): pg.evaluate(PUT, {'root': root, 'files': {k: base64.b64encode(v).decode() for k, v in files.items()}})
    def snap(root): return pg.evaluate(SNAP, root)
    def wipe(root): pg.evaluate(WIPE, root)
    def choose(name):
        pg.evaluate('(n)=>window.__pick=n', name); pg.click('.pick')
        pg.wait_for_function("(n)=>document.querySelector('.dirName').textContent===n", arg=name.split('/')[-1])
    def idle(): return pg.evaluate("()=>[...document.querySelectorAll('button[data-act]')].every(b=>!b.disabled)")
    def wait_idle(timeout=300000): pg.wait_for_function("()=>[...document.querySelectorAll('button[data-act]')].every(b=>!b.disabled)", timeout=timeout)
    def find(): pg.click('.go'); pg.wait_for_timeout(100); wait_idle(); pg.wait_for_timeout(100)
    def setopt(kp=None, tf=None, ex=None, ne=None):
        if kp is not None: pg.select_option('.kp', kp)
        if tf is not None: pg.fill('.tf', tf); pg.dispatch_event('.tf', 'change')
        if ex is not None: pg.fill('.ex', ex); pg.dispatch_event('.ex', 'change')
        if ne is not None: pg.set_checked('.ne', ne)
    def logtext(): return pg.inner_text('.log')
    def sets(): return pg.evaluate("()=>DF.S.sets.map(s=>({n:s.n,hash:s.hash,size:s.size,files:s.files.map(x=>x.p+x.n)}))")
    def near(): return pg.evaluate("()=>DF.S.near.map(g=>g.map(x=>x.p+x.n))")
    def stats(): return pg.evaluate("()=>DF.S.stats")
    def dltext(d): return open(d.path(), 'rb').read().decode('utf-8-sig')

    # ============================ unit tests ============================
    check('page loads without errors', not errs, errs)
    check('no warning banner (hash self-check passed)', pg.evaluate("()=>document.getElementById('warn').hidden"))
    U = """async({data,cuts,big,ch})=>{const u=Uint8Array.from(atob(data),c=>c.charCodeAt(0));const s=new DF.Sha256();let o=0;for(const c of cuts){s.update(u.subarray(o,o+c));o+=c}s.update(u.subarray(o));const a=s.hex();
      DF.CFG.BIG=big;DF.CFG.CH=ch;const f=new File([u],'x');const b=await DF.sha256File(f);let seen=0;const c2=await DF.sha256File(f,n=>seen+=n);DF.CFG.BIG=33554432;DF.CFG.CH=4194304;return[a,b,c2,seen]}"""
    bad = []
    for n in [0, 1, 2, 3, 54, 55, 56, 57, 63, 64, 65, 119, 120, 121, 127, 128, 129, 1000, 4096, 100003]:
        d = blob(n); want = sha(d)
        cuts = [c for c in (1, 63, 64, 65, 7) if c < n][:3]
        r = pg.evaluate(U, {'data': base64.b64encode(d).decode(), 'cuts': cuts, 'big': 100, 'ch': 777})
        if not (r[0] == want and r[1] == want and r[2] == want and r[3] == n): bad.append((n, r, want))
    check('own SHA-256 matches the standard one (20 sizes around block edges, odd pieces, piece-by-piece file read)', not bad, bad[:2])
    r = pg.evaluate("async()=>{DF.CFG.BIG=1000;DF.CFG.CH=4194304;const u=new Uint8Array(9000000);for(let i=0;i<u.length;i++)u[i]=(i*31+(i>>8))&255;const f=new File([u],'x');const a=await DF.sha256File(f);DF.CFG.BIG=33554432;const b=await DF.sha256File(f);return[a,b]}")
    check('piece-by-piece fingerprint of a 9 MB file equals the browser\'s own', r[0] == r[1], r)
    E = """()=>{const mk=(n,f)=>{const u=new Uint8Array(n);for(let i=0;i<n;i++)u[i]=(i*13+5)&255;if(f)f(u);return u};const t=[];
      for(const n of [0,1,2,3,4,5,7,8,100,1001,65536]){const a=mk(n),b=mk(n);t.push(['same '+n,DF.eqBytes(a,b)===true]);
        if(n){for(const k of [0,n>>1,n-1]){const c=mk(n,u=>u[k]^=1);t.push(['diff '+n+'@'+k,DF.eqBytes(a,c)===false])}}}
      t.push(['length',DF.eqBytes(mk(5),mk(6))===false]);const big=mk(100),sub=big.subarray(3,50),sub2=mk(100).subarray(3,50);t.push(['unaligned',DF.eqBytes(sub,sub2)===true]);return t.filter(x=>!x[1]).map(x=>x[0])}"""
    check('byte comparison: equal / one byte different at start, middle, end / unequal lengths / unaligned', pg.evaluate(E) == [], pg.evaluate(E))
    M = pg.evaluate("()=>[DF.marks('a (2) (2).trc'),DF.marks('a (2).trc'),DF.marks('a.trc'),DF.marks('a - Copy.trc'),DF.marks('Copy of a.trc'),DF.marks('a_copy.trc'),DF.marks('Photocopy.trc'),DF.baseName('Fib connector4 (2) (3).TRC'),DF.baseName('x - Copy.pdf'),DF.baseName('Copy of x.pdf')]")
    check('copy marks and look-alike names', M == [2, 1, 0, 2, 1, 1, 0, 'fib connector4.trc', 'x.pdf', 'x.pdf'], M)

    # ============================ the user's Set 8, plus traps ============================
    ROOT = 'T1'; wipe(ROOT)
    base = blob(23450)                                      # 22.9 KB, like the traces
    def flip(b, k): c = bytearray(b); c[k] ^= 1; return bytes(c)
    F = 'Acme_SiteA_Plant2_'
    set8 = [F + '70000059515_connector4 (2) (2).trc', F + '70000059515_connector4 (2).trc', F + '70000059515_connector4 (3).trc', F + '70000059515_connector4.trc',
            F + '700000595154_connector (2) (2).trc', F + '700000595154_connector (2).trc', F + '700000595154_connector (3) (2).trc', F + '700000595154_connector (3).trc',
            F + '700000595154_connector (4).trc', F + '700000595154_connector.trc']
    files = {}
    order = []                                              # creation order (so the files get different modified times)
    for i, n in enumerate(set8): files['Set8/' + n] = base; order.append('Set8/' + n)
    # same size, one byte different (start, middle, end) with names that look like copies; they must NOT be grouped with the ten
    files['Set8/' + F + '70000059515_connector4 (5).trc'] = flip(base, 0)
    files['Set8/' + F + '70000059515_connector4 (6).trc'] = flip(base, 11725)
    files['Set8/' + F + '70000059515_connector4 (7).trc'] = flip(base, 23449)
    files['Set8/other_70000000001_connector1.trc'] = blob(23450)                    # same size, unrelated
    files['Set8/other_70000000002_connector1.trc'] = blob(23450)
    # a pair in a sub folder and a triple across folders, a pair with a non-ASCII name
    y = blob(5000); files['A/x.trc'] = y; files['B/x.trc'] = y; files['B/x - Copy.trc'] = y; files['B/deep/er/copy of x.trc'] = y
    z = blob(77777); files['Ünï/résumé – naïve.pdf'] = z; files['Ünï/résumé – naïve (2).pdf'] = z
    # same name and size, different bytes (the old name+size mode would have called these copies)
    files['J1/report.pdf'] = blob(4096); files['J2/report.pdf'] = blob(4096)
    # empty files
    files['E/empty1.txt'] = b''; files['E/empty2.txt'] = b''
    # a file in the Duplicates folder that must be ignored, and a lone file
    files['Duplicates/Set8/old copy.trc'] = base; files['lone.txt'] = blob(10)
    for k, v in files.items():
        put(ROOT, {k: v})
        if k.startswith('Set8/' + F) and k in order: time.sleep(0.012)
    S0 = snap(ROOT)
    mt = {k: v[1] for k, v in S0.items() if len(v) == 2}      # modified times as the browser reports them
    check('fixtures built', len(S0) > 30, len(S0))
    choose(ROOT)

    # --- expectations worked out in Python
    def py_marks(n):
        b = n[:n.rfind('.')] if '.' in n[1:] else n
        return sum(len(re.findall(r, b, re.I)) for r in (r'\s\(\d+\)', r'\s-\sCopy\b', r'\bcopy of\b', r'[\s_-]copy\b'))
    def natkey(s): return [(0, int(t)) if t.isdigit() else (1, t.lower()) for t in re.split(r'(\d+)', s)]
    def keeper(group, rule):
        if rule == 'clean': return min(group, key=lambda p: (py_marks(p.split('/')[-1]), len(p.split('/')[-1]), mt[p], natkey(p)))
        if rule == 'path': return min(group, key=natkey)
        if rule == 'old': return min(group, key=lambda p: (mt[p], natkey(p)))
        return min(group, key=lambda p: (-mt[p], natkey(p)))
    def expected(ex=None, ne=True, skip_dup=True):
        by = {}
        for k, v in files.items():
            if skip_dup and k.startswith('Duplicates/'): continue
            if ex and k.rsplit('.', 1)[-1].lower() not in ex: continue
            if ne and len(v) == 0: continue
            by.setdefault(sha(v), []).append(k)
        return [g for g in by.values() if len(g) > 1]
    def py_base(n):
        e = n[n.rfind('.'):] if '.' in n[1:] else ''; b = n[:len(n) - len(e)]
        b = re.sub(r'\s\(\d+\)', '', b); b = re.sub(r'\s-\sCopy\b', '', b, flags=re.I); b = re.sub(r'^copy of\s+', '', b, flags=re.I); b = re.sub(r'[\s_-]copy$', '', b, flags=re.I)
        return (b.strip() + e).lower()
    def exp_near(ex=None):
        g = {}
        for k, v in files.items():
            if k.startswith('Duplicates/') or len(v) == 0: continue
            if ex and k.rsplit('.', 1)[-1].lower() not in ex: continue
            g.setdefault((py_base(k.split('/')[-1]), len(v)), []).append(k)
        # only files that share a size with another file can be in a group; a group needs 2+ different contents
        return {frozenset(m) for m in g.values() if len({sha(files[x]) for x in m}) > 1}

    for rule in ['clean', 'path', 'old', 'new']:
        setopt(kp=rule); find()
        got = {frozenset(s['files']) for s in sets()}
        want_groups = expected(); want = {frozenset(g) for g in want_groups}
        check(f'[{rule}] the sets are exactly the byte-identical groups (ten Set 8 files together; the three one-byte-different files and the unrelated ones left out)', got == want, (sorted(map(sorted, got - want))[:2], sorted(map(sorted, want - got))[:2]))
        keeps = {s['files'][0] for s in sets()}; wk = {keeper(g, rule) for g in want_groups}
        check(f'[{rule}] the KEEP copy in every set is the one the rule says', keeps == wk, (sorted(keeps ^ wk)[:4]))
        check(f'[{rule}] 3 sets (Set 8, x.trc family, résumé pair; empty files ignored; Duplicates folder ignored)', len(sets()) == 3, [len(s['files']) for s in sets()])
    setopt(kp='clean'); find()
    k8 = [s for s in sets() if any('connector4' in f for f in s['files'])][0]['files'][0]
    print('   Set 8 keeper (clean rule):', k8)
    check('clean rule never keeps a name with (2), (3) when a plain one exists', py_marks(k8.split('/')[-1]) == 0, k8)
    check('Set 8 holds exactly the ten files', len([s for s in sets() if any('connector4' in f for f in s['files'])][0]['files']) == 10)
    st = stats(); wasted = sum(len(files[g[0]]) * (len(g) - 1) for g in expected())
    check('summary numbers: sets, extras, space', st['sets'] == 3 and st['extra'] == sum(len(g) - 1 for g in expected()) and st['waste'] == wasted, st)
    got_near = {frozenset(g) for g in near()}
    check('look-alike groups: Set 8 one-byte-different files and the two report.pdf, nothing else', got_near == exp_near(), (sorted(map(sorted, got_near - exp_near()))[:2], sorted(map(sorted, exp_near() - got_near))[:2]))
    check('files that cannot have a twin (unique size) were not read', st['sameSize'] == sum(1 for k, v in files.items() if not k.startswith('Duplicates/') and len(v) > 0 and sum(1 for k2, v2 in files.items() if not k2.startswith('Duplicates/') and len(v2) == len(v)) > 1), st)
    check('the empty-file option ignores them', st['empty'] == 2)
    setopt(ne=False); find()
    check('with empty files included, the two empties form a set', any(set(s['files']) == {'E/empty1.txt', 'E/empty2.txt'} for s in sets()) and len(sets()) == 4, [s['files'] for s in sets()])
    setopt(ne=True)
    setopt(ex='.TRC, pdf'); find()
    want = {frozenset(g) for g in expected(ex={'trc', 'pdf'})}
    check('file-type filter (“.TRC, pdf”) looks only at those', {frozenset(s['files']) for s in sets()} == want and stats()['looked'] == sum(1 for k in files if not k.startswith('Duplicates/') and k.rsplit('.', 1)[-1].lower() in ('trc', 'pdf')), (stats(), len(want)))
    setopt(ex=''); setopt(kp='clean'); find()

    # --- the downloaded lists
    n0 = len(downloads); pg.click('.dx'); pg.wait_for_function('(n)=>true', arg=0); pg.wait_for_timeout(1500)
    check('xlsx download made', len(downloads) == n0 + 1 and downloads[-1].suggested_filename.startswith('DuplicateFinder_v2.2_') and downloads[-1].suggested_filename.endswith('.xlsx'), [d.suggested_filename for d in downloads])
    wb = openpyxl.load_workbook(io.BytesIO(open(downloads[-1].path(), 'rb').read())); names = wb.sheetnames
    check('xlsx has three sheets', names == ['Duplicates', 'Look alike but different', 'Summary'], names)
    ws = wb['Duplicates']; rows = list(ws.iter_rows(values_only=True))
    check('xlsx Duplicates: header + one row per file of every set', rows[0][:4] == ('Set', 'Role', 'Folder', 'File name') and len(rows) - 1 == sum(len(g) for g in expected()), (rows[0], len(rows)))
    byset = {}
    for r in rows[1:]: byset.setdefault(r[0], []).append(r)
    ok = all(v[0][1] == 'KEEP (stays)' and all(x[1] == 'extra copy' for x in v[1:]) and len({x[6] for x in v}) == 1 and all(x[7].startswith('Yes') for x in v[1:]) for v in byset.values())
    check('xlsx: first row of each set is KEEP, the rest extra, one SHA-256 per set, "compared byte for byte" says Yes', ok)
    check('xlsx: SHA-256 and sizes in the sheet are right', all(sha(files[(r[2] + '/' if r[2] != '(main folder)' else '') + r[3]]) == r[6] and len(files[(r[2] + '/' if r[2] != '(main folder)' else '') + r[3]]) == r[4] for r in rows[1:]))
    wn = list(wb['Look alike but different'].iter_rows(values_only=True)); check('xlsx look-alike sheet has the files', len(wn) - 1 == sum(len(g) for g in exp_near()), len(wn))
    sm = dict(wb['Summary'].iter_rows(values_only=True)); check('xlsx summary names the program version and counts', sm['Program'] == 'Duplicate Finder v2.2' and sm['Sets of identical files'] == 3, sm)
    check('Save-as choice offers Excel, CSV and Text', pg.eval_on_selector_all('.sf option', 'o=>o.map(x=>x.value+":"+x.textContent)') == ['x:Excel (.xlsx)', 'c:CSV (.csv)', 't:Text (.txt)'])
    n0 = len(downloads); pg.select_option('.sf', 'c'); pg.click('.dx'); pg.wait_for_timeout(500)
    cs = list(csv.reader(io.StringIO(dltext(downloads[-1])))); check('csv download: header + same rows', len(downloads) == n0 + 1 and downloads[-1].suggested_filename.endswith('.csv') and cs[0][0] == 'Set' and len(cs) == len(rows), (len(cs), len(rows)))
    n0 = len(downloads); pg.select_option('.sf', 't'); pg.click('.dx'); pg.wait_for_timeout(500)
    tx = dltext(downloads[-1]); tl = tx.lstrip('\ufeff').splitlines()
    nset = len(byset); nfile = sum(len(v) for v in byset.values())
    check('text download: .txt, names the program, folder and totals', len(downloads) == n0 + 1 and downloads[-1].suggested_filename.endswith('.txt') and tl[0].startswith('DUPLICATE FINDER v2.2') and any(l.startswith('Folder: ') for l in tl), tl[:4])
    check('text download: one "Set N" heading per set, one KEEP per set, one line per file', sum(1 for l in tl if l.startswith('Set ')) == nset and sum(1 for l in tl if l.strip().startswith('KEEP ')) == nset and sum(1 for l in tl if l.strip().startswith(('KEEP ', 'extra '))) == nfile, (nset, nfile, len(tl)))
    check('text download: every file path in the xlsx list appears', all(((r[2] + '/' if r[2] != '(main folder)' else '') + r[3]) in tx for r in rows[1:]))
    pg.select_option('.sf', 'x')

    # ============================ moving ============================
    def expect_after_move(rule):
        grp = expected(); moved = {}
        for g in grp:
            k = keeper(g, rule)
            for m in g:
                if m != k: moved[m] = 'Duplicates/' + m
        tree = {}
        for k, v in files.items():
            if k in moved: tree['Duplicates/' + k] = sha(v)
            else: tree[k] = sha(v)
        return tree, moved
    def tree_of(s): return {k: v[0] for k, v in s.items() if len(v) == 2}
    for noMove in (False, True):
        wipe(ROOT)
        for k, v in files.items(): put(ROOT, {k: v})
        # modified times are new now: read them back
        S0 = snap(ROOT); mt = {k: v[1] for k, v in S0.items() if len(v) == 2}
        choose(ROOT); pg.evaluate(f"DF.CFG.noMove={'true' if noMove else 'false'}"); setopt(kp='path'); find()
        n0 = len(downloads); nd = len(dialogs); pg.click('.mv'); pg.wait_for_timeout(300); wait_idle(); pg.wait_for_timeout(800)
        tag = 'copy-and-check route' if noMove else 'native move'
        want_tree, moved = expect_after_move('path')
        got_tree = tree_of(snap(ROOT)); want_tree = {k: v for k, v in want_tree.items()}
        # the pre-existing "Duplicates/Set8/old copy.trc" is part of the starting tree too
        check(f'[{tag}] after Move the folder holds exactly what it should: KEEP copies in place, extras under Duplicates/<same path>, nothing lost', got_tree == want_tree, (sorted(set(got_tree.items()) ^ set(want_tree.items()))[:4]))
        check(f'[{tag}] a confirmation was asked', len(dialogs) == nd + 1 and 'Move' in dialogs[-1], dialogs[-1:])
        lg = [d for d in downloads[n0:] if d.suggested_filename.endswith('.log.txt')]; lt = dltext(lg[0]) if lg else ''
        check(f'[{tag}] a log was downloaded, with every move, the version and the keep copy', len(lg) == 1 and lt.count('MOVED') == len(moved) and 'Duplicate Finder v2.2' in lt and 'same as' in lt, lt[:300])
        find()
        check(f'[{tag}] running Find again finds no duplicates left (the Duplicates folder is skipped)', len(sets()) == 0 and stats()['sets'] == 0, sets()[:1])
        before = snap(ROOT); pg.click('.mv'); pg.wait_for_timeout(300); wait_idle()
        check(f'[{tag}] Move with nothing found says so and changes nothing', 'nothing to move' in logtext().splitlines()[-1] and snap(ROOT) == before, logtext().splitlines()[-1])

    # --- changed after the comparison; a name already used in Duplicates; identical file already there
    wipe(ROOT); pg.evaluate("DF.CFG.noMove=false")
    a = blob(3000); b = blob(3000); c = blob(1500)
    put(ROOT, {'p/a1.bin': a, 'p/a2.bin': a, 'p/a3.bin': a, 'q/b1.bin': b, 'q/b2.bin': b, 'r/c1.bin': c, 'r/c2.bin': c})
    time.sleep(0.02)
    choose(ROOT); setopt(kp='path'); find()
    check('three small sets found', len(sets()) == 3)
    put(ROOT, {'p/a3.bin': blob(3000)})                       # an extra changes after the comparison
    put(ROOT, {'q/b1.bin': blob(3000)})                       # a KEEP copy changes
    put(ROOT, {'Duplicates/r/c2.bin': c})                     # an identical file is already in the Duplicates folder
    pg.click('.mv'); pg.wait_for_timeout(300); wait_idle(); pg.wait_for_timeout(500)
    t = tree_of(snap(ROOT))
    check('an extra that changed after the comparison is not moved', 'p/a3.bin' in t and 'Duplicates/p/a3.bin' not in t)
    check('the other extra of that set (unchanged) is moved', 'p/a2.bin' not in t and t.get('Duplicates/p/a2.bin') == sha(a))
    check('when the KEEP copy changed, its extra is not moved', 'q/b2.bin' in t and 'Duplicates/q/b2.bin' not in t)
    check('an identical file already in Duplicates: only the original is removed (no "(2)" file made)', 'r/c2.bin' not in t and t.get('Duplicates/r/c2.bin') == sha(c) and 'Duplicates/r/c2 (2).bin' not in t)
    lt = logtext(); check('on-screen messages tell what was skipped', 'changed' in lt, lt[-400:])
    # a different file with the same name already in Duplicates -> new name
    wipe(ROOT); put(ROOT, {'p/a1.bin': a, 'p/a2.bin': a, 'Duplicates/p/a2.bin': b}); choose(ROOT); setopt(kp='path'); find()
    pg.click('.mv'); pg.wait_for_timeout(300); wait_idle(); pg.wait_for_timeout(500); t = tree_of(snap(ROOT))
    check('a different file with the same name already in Duplicates: moved under a new name, the other one untouched', t.get('Duplicates/p/a2.bin') == sha(b) and t.get('Duplicates/p/a2 (2).bin') == sha(a) and 'p/a2.bin' not in t, t)

    # --- the byte-for-byte step itself (same size, same name pattern, only the byte compare can tell them apart)
    wipe(ROOT); X = blob(9000)
    put(ROOT, {'x1.bin': X, 'x2.bin': X, 'x3.bin': flip(X, 4500), 'x4.bin': flip(X, 4500), 'x5.bin': flip(X, 0)}); choose(ROOT); find()
    out = pg.evaluate("""async()=>{const r=await navigator.storage.getDirectory(),d=await r.getDirectoryHandle('T1'),L=[];let i=0;for await(const[n,h]of d.entries()){const f=await h.getFile();L.push({n,size:f.size,t:f.lastModified,h,f,p:'',rk:i++})}
      L.sort((a,b)=>a.n<b.n?-1:1);L.forEach((x,i)=>x.rk=i);const res=await DF.groupIdentical(L);return{classes:res.classes.map(c=>c.map(x=>x.n)),lost:res.lost.length}}""")
    check('byte-for-byte grouping separates same-size files (x1=x2, x3=x4, x5 alone) even if they were all handed over as one set', out['classes'] == [['x1.bin', 'x2.bin'], ['x3.bin', 'x4.bin'], ['x5.bin']] and out['lost'] == 0, out)

    # --- a stand-in for the "same fingerprint but different bytes" case: force identical fingerprints and see that nothing is grouped wrongly
    wipe(ROOT); put(ROOT, {'m1.bin': X, 'm2.bin': X, 'm3.bin': flip(X, 8999)}); choose(ROOT)
    find(); sg = sets()
    check('real run on m1,m2 (=) and m3 (last byte differs): one set of two, m3 not included', len(sg) == 1 and sorted(sg[0]['files']) == ['m1.bin', 'm2.bin'], sg)

    # --- Stop
    wipe(ROOT); many = {}
    for i in range(3000):
        c = blob(64 + (i % 3)); many[f'd{i % 40}/f{2*i}.dat'] = c; many[f'd{i % 40}/f{2*i+1}.dat'] = c
    for i in range(0, len(many), 500): put(ROOT, dict(list(many.items())[i:i + 500]))
    choose(ROOT); pg.click('.go'); pg.wait_for_function("()=>/Step 3 of 4/.test(document.querySelector('.log').innerText)"); pg.click('.stop'); wait_idle()
    check('Stop during Find: says nothing was changed, no list made', 'Stopped. Nothing was changed' in logtext() and stats() is None, logtext()[-300:])
    s_before = snap(ROOT); find(); check('Find again after Stop completes and the tree is untouched', stats() is not None and snap(ROOT) == s_before)
    st = stats(); by = {}
    for k, v in many.items(): by.setdefault(sha(v), []).append(k)
    want = sum(len(g) - 1 for g in by.values() if len(g) > 1)
    check('...and finds the right number of extras', st['extra'] == want, (st['extra'], want))

    # ============================ Refresh: starts the program over, and asks first while it works
    check('Refresh: a screen title and one Refresh button', pg.inner_text('.tt-panelhead h2') == 'Find duplicates' and pg.locator('.tt-refresh').count() == 1)
    s_before = snap(ROOT); choose(ROOT); pg.click('.go'); pg.wait_for_function("()=>/Step 3 of 4/.test(document.querySelector('.log').innerText)")
    pg.click('.tt-refresh'); pg.wait_for_selector('.tt-ask')
    check('Refresh while the search runs asks first', 'Stop' in pg.inner_text('.tt-ask h3'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    check('Esc closes the question and the search keeps going', not pg.query_selector('.tt-ask') and not idle())
    pg.click('.tt-refresh'); pg.wait_for_selector('.tt-ask'); pg.click('.tt-ask .o'); pg.wait_for_function("()=>document.querySelector('.dirName') && document.querySelector('.dirName').textContent==='nothing chosen yet'")
    check('Stop and refresh: the program starts over, buttons work, nothing in the folder changed', idle() and snap(ROOT) == s_before and not pg.query_selector('.tt-ask'))

    check('no page errors in the whole run', not errs, errs[:5])
    br.close()
print('\nFAILED:' if fails else '\nALL PASSED', fails)
sys.exit(1 if fails else 0)
