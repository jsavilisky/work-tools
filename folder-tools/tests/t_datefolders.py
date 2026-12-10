"""Tests for Date Folder Creator. Runs the real program in headless Chromium with a stand-in folder picker
(the browser's private file system), then compares the folders it made with an independent Python
re-implementation of the rules.   Usage:  python3 t_datefolders.py [path-to-program.html]
Needs: python3, playwright (with its Chromium). Set CHROME_PATH to use a specific browser."""
import datetime as dt, itertools, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'programs', 'Date_Folder_Creator_v2.2.html')
HTML = open(PROG, encoding='utf-8').read()
MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
fails = []

def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + ((' | ' + str(extra)) if (extra and not ok) else ''))
    if not ok: fails.append(name)

# ---------- independent reference (plain datetime, written separately from the program) ----------
def ref(levels, start, end, ws, cut, month_fmt=None):
    """levels like 'ymwd'. ws = week start day, 0=Sunday..6=Saturday. Returns the set of folder paths."""
    out = set(); one = dt.timedelta(days=1)
    period = 'm' if 'm' in levels else ('y' if 'y' in levels else None)
    whole = not (cut and period)
    d = start
    while d <= end:
        back = ((d.isoweekday() % 7) - ws) % 7          # isoweekday%7: Sunday=0
        w0 = d - dt.timedelta(days=back); w1 = w0 + dt.timedelta(days=6)
        base = d; a, b = w0, w1
        if 'w' in levels:
            if whole: base = w0
            else:
                ps = d.replace(day=1) if period == 'm' else d.replace(month=1, day=1)
                nm = d.replace(day=28) + dt.timedelta(days=4); pe = (nm - dt.timedelta(days=nm.day)) if period == 'm' else d.replace(month=12, day=31)
                a = max(a, ps); b = min(b, pe)
        p = []
        if 'y' in levels: p.append(str(base.year))
        if 'm' in levels: p.append(month_fmt(base) if month_fmt else f'{base.year} {MON[base.month-1]}')
        if 'w' in levels: p.append(f'{a:%Y-%m-%d} to {b:%Y-%m-%d}')
        if 'd' in levels: p.append(f'{d.year}-{d.month}-{d.day}')
        for i in range(1, len(p) + 1): out.add('/'.join(p[:i]))
        d += one
    return out

LS = """async()=>{const out=[];const walk=async(d,p)=>{for await(const[n,h]of d.entries()){out.push(p+n+(h.kind=='directory'?'/':''));if(h.kind=='directory')await walk(h,p+n+'/')}};
const r=await(await navigator.storage.getDirectory()).getDirectoryHandle('work',{create:true});await walk(r,'');return out.sort()}"""
RESET = """async()=>{const r=await navigator.storage.getDirectory();await r.removeEntry('work',{recursive:true}).catch(()=>{});await r.getDirectoryHandle('work',{create:true})}"""
SETUI = """(o)=>{const f=(id,v)=>{const e=document.getElementById(id);if(e.type=='checkbox')e.checked=v;else e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))};
for(const k of 'ymwd')f('lv-'+k,o.levels.includes(k));f('d1',o.d1);f('d2',o.d2);f('ws',String(o.ws));f('cut',o.cut?'cut':'whole');
const DEF={y:'yyyy',m:'yyyy MMM',w:'yyyy-MM-dd',d:'yyyy-M-d'};f('join',o.join!==undefined?o.join:' to ');
for(const[k,v]of Object.entries(Object.assign({},DEF,o.pats||{}))){if(['yyyy','yy'].includes(v)||[...document.getElementById('sel-'+k).options].some(x=>x.value==v)){f('sel-'+k,v)}else{f('sel-'+k,'custom');f('txt-'+k,v)}}
}"""

with sync_playwright() as p:
    kw = {'executable_path': os.environ['CHROME_PATH']} if os.environ.get('CHROME_PATH') else {}
    b = p.chromium.launch(**kw); ctx = b.new_context(accept_downloads=True); pg = ctx.new_page()
    errs = []; dialogs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('dialog', lambda d: (dialogs.append(d.message), d.accept()))
    pg.route('http://localhost/dfc.html', lambda r: r.fulfill(body=HTML, content_type='text/html'))
    pg.add_init_script("window.showDirectoryPicker=async()=>(await navigator.storage.getDirectory()).getDirectoryHandle('work',{create:true})")
    pg.goto('http://localhost/dfc.html')

    def ui(levels, d1, d2, ws=1, cut=True, pats=None, join=None):
        pg.evaluate(SETUI, {'levels': levels, 'd1': d1, 'd2': d2, 'ws': ws, 'cut': cut, 'pats': pats or {}, **({'join': join} if join is not None else {})})
    def tree():
        return [x for x in pg.evaluate(LS)]
    def dirs():
        return {x.rstrip('/') for x in tree() if x.endswith('/')}
    def run_create(expect_dl=True):
        pg.click('#pick')
        with pg.expect_download(timeout=60000) as d:
            pg.click('#go')
        pg.wait_for_function("busy===false&&/created/.test(document.querySelector('#sum').textContent)", timeout=60000)
        path = d.value.path(); return d.value.suggested_filename, open(path, encoding='utf-8-sig', newline='').read()
    D = lambda s: dt.date.fromisoformat(s)

    # ---- page basics
    check('title has version', pg.title() == 'Date Folder Creator v2.2', pg.title())
    check('header has version', 'v2.2' in pg.inner_text('header'))
    check('no page errors on load', not errs, errs)

    # ---- hand-checked case A: all four levels, week crossing a month end, split
    pg.evaluate(RESET); ui('ymwd', '2026-11-29', '2026-12-02')
    check('first-folder example shows the stated styles', pg.inner_text('#eg') == 'First folder: 2026 / 2026 Nov / 2026-11-23 to 2026-11-29 / 2026-11-29', pg.inner_text('#eg'))
    name, log = run_create()
    got = dirs()
    want = {'2026','2026/2026 Nov','2026/2026 Nov/2026-11-23 to 2026-11-29','2026/2026 Nov/2026-11-23 to 2026-11-29/2026-11-29',
            '2026/2026 Nov/2026-11-30 to 2026-11-30','2026/2026 Nov/2026-11-30 to 2026-11-30/2026-11-30',
            '2026/2026 Dec','2026/2026 Dec/2026-12-01 to 2026-12-06','2026/2026 Dec/2026-12-01 to 2026-12-06/2026-12-1','2026/2026 Dec/2026-12-01 to 2026-12-06/2026-12-2'}
    check('A: year/month/week/day, split at month end', got == want, (got ^ want))
    check('A: no files created', all(x.endswith('/') for x in tree()))
    check('log file name', re.fullmatch(r'DateFolderCreator_\d{4}-\d\d-\d\d_\d{6}\.log\.txt', name) is not None, name)
    check('log header', log.startswith('DATE FOLDER CREATOR v2.2') and 'Levels: Year > Month > Week > Day' in log and 'Date range: 2026-11-29 to 2026-12-02 (4 days)' in log and 'Weeks start on: Monday' in log, log[:400])
    check('log uses Windows line endings so Notepad shows lines', '\r\n' in log and '\n' not in log.replace('\r\n', ''))
    check('log lists every folder', log.count('CREATED  ') == 10 and 'Finished. 10 created, 0 already there, 0 failed.' in log, log[-300:])

    # ---- B: same, keep whole week
    pg.evaluate(RESET); ui('ymwd', '2026-11-29', '2026-12-02', cut=False); run_create()
    want = {'2026','2026/2026 Nov','2026/2026 Nov/2026-11-23 to 2026-11-29','2026/2026 Nov/2026-11-23 to 2026-11-29/2026-11-29',
            '2026/2026 Nov/2026-11-30 to 2026-12-06','2026/2026 Nov/2026-11-30 to 2026-12-06/2026-11-30','2026/2026 Nov/2026-11-30 to 2026-12-06/2026-12-1','2026/2026 Nov/2026-11-30 to 2026-12-06/2026-12-2'}
    check('B: whole week kept under the month it starts in', dirs() == want, dirs() ^ want)

    # ---- C..G hand-checked simple mixes
    pg.evaluate(RESET); ui('ymd', '2026-11-29', '2026-12-02'); run_create()
    check('C: year, month, day', dirs() == {'2026','2026/2026 Nov','2026/2026 Nov/2026-11-29','2026/2026 Nov/2026-11-30','2026/2026 Dec','2026/2026 Dec/2026-12-1','2026/2026 Dec/2026-12-2'}, dirs())
    pg.evaluate(RESET); ui('wd', '2026-11-29', '2026-12-02'); run_create()
    check('D: week, day only (weeks never cut)', dirs() == {'2026-11-23 to 2026-11-29','2026-11-23 to 2026-11-29/2026-11-29','2026-11-30 to 2026-12-06','2026-11-30 to 2026-12-06/2026-11-30','2026-11-30 to 2026-12-06/2026-12-1','2026-11-30 to 2026-12-06/2026-12-2'}, dirs())
    pg.evaluate(RESET); ui('d', '2026-11-29', '2026-12-02'); run_create()
    check('E: day only', dirs() == {'2026-11-29','2026-11-30','2026-12-1','2026-12-2'}, dirs())
    pg.evaluate(RESET); ui('y', '2026-12-30', '2027-01-02'); run_create()
    check('F: year only', dirs() == {'2026', '2027'}, dirs())
    pg.evaluate(RESET); ui('yw', '2026-12-28', '2027-01-03'); run_create()
    check('G: year + week splits at year end', dirs() == {'2026','2026/2026-12-28 to 2026-12-31','2027','2027/2027-01-01 to 2027-01-03'}, dirs())
    pg.evaluate(RESET); ui('yw', '2026-12-28', '2027-01-03', cut=False); run_create()
    check('G2: year + week kept whole', dirs() == {'2026','2026/2026-12-28 to 2027-01-03'}, dirs())
    pg.evaluate(RESET); ui('mw', '2026-11-11', '2026-11-12'); run_create()
    check('H: range inside one week keeps the full week name', dirs() == {'2026 Nov','2026 Nov/2026-11-09 to 2026-11-15'}, dirs())

    # ---- every level mix x split/whole x week start day, against the independent reference
    ranges = [('2026-11-29', '2027-01-05'), ('2024-02-20', '2024-03-12'), ('2026-12-28', '2027-01-10')]
    n = 0; bad = []
    for r in range(1, 16):
        lv = ''.join(c for c, bit in zip('ymwd', (8, 4, 2, 1)) if r & bit)
        for cut, ws, (a, z) in itertools.product((True, False), (1, 0, 6), ranges):
            pg.evaluate(RESET); ui(lv, a, z, ws=ws, cut=cut); run_create(); n += 1
            if dirs() != ref(lv, D(a), D(z), ws, cut): bad.append((lv, cut, ws, a, z))
    check(f'all {n} level/split/week-start/range combinations match the independent reference', not bad, bad[:3])

    # ---- formats
    pg.evaluate(RESET); ui('md', '2026-11-09', '2026-11-10', pats={'m': 'yyyy-MM MMM', 'd': 'dd ddd'}); run_create()
    check('formats: presets', dirs() == {'2026-11 Nov','2026-11 Nov/09 Mon','2026-11 Nov/10 Tue'}, dirs())
    pg.evaluate(RESET); ui('md', '2026-03-03', '2026-03-03', pats={'m': 'MMMM yyyy', 'd': '[Day] d, dddd'}); run_create()
    check('formats: custom pattern with [literal text]', dirs() == {'March 2026','March 2026/Day 3, Tuesday'}, dirs())
    pg.evaluate(RESET); ui('m', '2026-11-09', '2026-11-09', pats={'m': 'yyyy/MM: MMM'}); run_create()
    check('formats: characters Windows rejects become dashes', dirs() == {'2026-11- Nov'}, dirs())
    pg.evaluate(RESET); ui('w', '2026-11-09', '2026-11-09', pats={'w': 'MMM d'}, join=' - '); run_create()
    check('formats: week date style and joiner', dirs() == {'Nov 9 - Nov 15'}, dirs())
    pg.evaluate(RESET); ui('wd', '2026-11-08', '2026-11-08', ws=0, pats={'d': 'yyyy-MM-dd'}); run_create()
    check('week starting Sunday', dirs() == {'2026-11-08 to 2026-11-14','2026-11-08 to 2026-11-14/2026-11-08'}, dirs())
    pg.evaluate(RESET); ui('d', '2024-02-28', '2024-03-01', pats={'d': 'yyyy-MM-dd'}); run_create()
    check('leap day exists in 2024', dirs() == {'2024-02-28','2024-02-29','2024-03-01'}, dirs())

    # ---- existing folders are left alone, files block a name, nothing is deleted
    pg.evaluate(RESET)
    pg.evaluate("""async()=>{const r=await(await navigator.storage.getDirectory()).getDirectoryHandle('work',{create:true});const y=await r.getDirectoryHandle('2026',{create:true});const m=await y.getDirectoryHandle('2026 Nov',{create:true});
      const f=await m.getFileHandle('keep.txt',{create:true});const w=await f.createWritable();await w.write('mine');await w.close()}""")
    ui('ymd', '2026-11-29', '2026-12-01'); pg.click('#pick'); pg.click('#pv'); pg.wait_for_function("document.querySelector('#sum').textContent.includes('already there')")
    check('preview counts existing folders', '2 already there' in pg.inner_text('#sum') and '(already there)' in pg.inner_text('#tree'), pg.inner_text('#sum'))
    check('preview made nothing', len(tree()) == 3, tree())
    name, log = run_create()
    check('existing folders are logged EXISTS and kept', 'EXISTS   2026\r\n' in log and 'EXISTS   2026/2026 Nov\r\n' in log and 'Finished. 4 created, 2 already there, 0 failed.' in log, log[-500:])
    check('existing file inside kept untouched', '2026/2026 Nov/keep.txt' in tree())
    check('the rest was created', {'2026/2026 Nov/2026-11-29','2026/2026 Nov/2026-11-30','2026/2026 Dec','2026/2026 Dec/2026-12-1'} <= dirs())
    n_before = len(tree()); dialogs.clear(); pg.click('#go'); pg.wait_for_timeout(600)
    check('running again with everything present says so and makes nothing', 'already there' in pg.inner_text('#msg') and len(tree()) == n_before and not dialogs, (pg.inner_text('#msg'), dialogs))
    pg.evaluate(RESET)
    pg.evaluate("""async()=>{const r=await(await navigator.storage.getDirectory()).getDirectoryHandle('work',{create:true});const f=await r.getFileHandle('2026',{create:true})}""")
    ui('yd', '2026-11-09', '2026-11-10'); pg.click('#pick'); pg.click('#pv'); pg.wait_for_function("document.querySelector('#msg').textContent.includes('file')")
    check('warns when a file already uses a folder name', 'used by a file' in pg.inner_text('#msg'), pg.inner_text('#msg'))
    name, log = run_create()
    check('a name taken by a file is FAILED and its folders skipped, nothing deleted', 'FAILED   2026  (a file with this name is already there' in log and '0 created, 0 already there, 1 failed, 2 skipped' in log and tree() == ['2026'], (log[-400:], tree()))

    # ---- warnings and limits
    pg.evaluate(RESET); ui('m', '2026-11-01', '2027-12-31', pats={'m': 'MMM'}); pg.click('#pv'); pg.wait_for_function("document.querySelector('#msg').textContent.length>0")
    check('warns when different years would share a folder name', 'shared by different dates' in pg.inner_text('#msg'), pg.inner_text('#msg'))
    ui('d', '2026-11-01', '2026-11-05', pats={'d': 'yyyy-M-d'}); ui('d', '2000-01-01', '2100-01-01'); pg.click('#pv'); pg.wait_for_timeout(400)
    check('too long a range is refused', 'The most this program does' in pg.inner_text('#msg'), pg.inner_text('#msg'))
    ui('ymwd', '2026-11-05', '2026-11-01'); pg.click('#pv'); pg.wait_for_timeout(300)
    check('last day before first day is refused', 'before the first day' in pg.inner_text('#msg'), pg.inner_text('#msg'))
    ui('', '2026-11-01', '2026-11-05')
    check('no level ticked: buttons off and a message', pg.is_disabled('#go') and pg.is_disabled('#pv') and 'at least one level' in pg.inner_text('#eg'))
    ui('d', '2026-11-01', '2026-11-05', pats={'d': 'yyyy-M-d'}); pg.evaluate("()=>{const e=document.getElementById('sel-d');e.value='custom';e.dispatchEvent(new Event('input',{bubbles:true}));const t=document.getElementById('txt-d');t.value='';t.dispatchEvent(new Event('input',{bubbles:true}))}")
    check('empty custom pattern gives a clear message', 'Type a Day pattern' in pg.inner_text('#eg'), pg.inner_text('#eg'))
    ui('d', '2026-11-01', '2026-11-05', pats={'d': 'yyyy-M-d'})

    # ---- choosing a folder is required, and the preview works without one
    pg2 = ctx.new_page(); pg2.route('http://localhost/dfc.html', lambda r: r.fulfill(body=HTML, content_type='text/html')); pg2.goto('http://localhost/dfc.html')
    pg2.click('#pv'); pg2.wait_for_function("document.querySelector('#tree').textContent.length>0")
    check('preview works with no folder chosen', 'Choose a folder to see which already exist' in pg2.inner_text('#sum'), pg2.inner_text('#sum'))
    pg2.click('#go'); pg2.wait_for_timeout(300)
    check('create with no folder chosen says so', 'Choose a folder first' in pg2.inner_text('#msg'))
    pg2.close()

    # ---- remembered choices
    pg.evaluate(RESET); ui('md', '2026-11-09', '2026-11-09', pats={'m': 'yyyy-MM'})
    pg.reload(); pg.wait_for_selector('#lv-y')
    check('choices are remembered after reload', pg.evaluate("[...'ymwd'].map(k=>document.getElementById('lv-'+k).checked).join()") == 'false,true,false,true' and pg.input_value('#sel-m') == 'yyyy-MM')

    # ---- save the preview as Excel / CSV / text (the WHOLE list, not only the lines shown on screen)
    import csv, io, zipfile, openpyxl
    def save_prev(fmt):
        pg.select_option('#sf', fmt)
        with pg.expect_download(timeout=60000) as dd: pg.click('#svb')
        return dd.value.suggested_filename, open(dd.value.path(), 'rb').read()
    pg.evaluate(RESET); ui('ymwd', '2026-11-29', '2026-12-02'); run_create(); made_before = dirs()
    ui('ymwd', '2026-11-29', '2026-12-04'); pg.click('#pv'); pg.wait_for_function("!document.querySelector('#svbar').hidden")
    want_all = ref('ymwd', D('2026-11-29'), D('2026-12-04'), 1, True)
    check('Save-as choice offers Excel, CSV and Text', pg.eval_on_selector_all('#sf option', "o=>o.map(x=>x.value+':'+x.textContent)") == ['x:Excel (.xlsx)', 'c:CSV (.csv)', 't:Text (.txt)'])
    fn, raw = save_prev('x')
    check('preview xlsx: name and a valid zip', re.fullmatch(r'DateFolderCreator_v2\.2_preview_\d{4}-\d\d-\d\d_\d{6}\.xlsx', fn) is not None and zipfile.ZipFile(io.BytesIO(raw)).testzip() is None, fn)
    wb = openpyxl.load_workbook(io.BytesIO(raw)); ws = wb['Preview']; rows = list(ws.iter_rows(values_only=True))
    check('preview xlsx: sheets Preview and Summary, header row bold, frozen, filter on', wb.sheetnames == ['Preview', 'Summary'] and ws['A1'].font.b and ws.freeze_panes == 'A2' and ws.auto_filter.ref is not None, (wb.sheetnames, ws.freeze_panes))
    check('preview xlsx: one row per folder, same folders the program would make', rows[0][:4] == ('Level', 'Folder name', 'Path (inside the chosen folder)', 'Status') and {r[2] for r in rows[1:]} == want_all and len(rows) - 1 == len(want_all), (len(rows), len(want_all)))
    st = {r[2]: r[3] for r in rows[1:]}
    check('preview xlsx: status says Already there for folders made earlier and Will be made for the rest', all(st[x] == 'Already there' for x in made_before) and all(st[x] == 'Will be made' for x in want_all - made_before) and len(made_before) == 10, (len(made_before), sum(v == 'Already there' for v in st.values())))
    check('preview xlsx: Level column is Year/Month/Week/Day by depth', all(r[0] == ['Year', 'Month', 'Week', 'Day'][r[2].count('/')] for r in rows[1:]))
    sm = dict(wb['Summary'].iter_rows(values_only=True)); check('preview xlsx: summary has version, counts, levels', sm['Program'] == 'Date Folder Creator v2.2' and sm['Folders planned'] == len(want_all) and sm['Already there'] == 10 and sm['New folders'] == len(want_all) - 10 and sm['Levels'] == 'Year > Month > Week > Day', sm)
    fn, raw = save_prev('c'); cs = list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))
    check('preview csv: .csv, header + same rows', fn.endswith('.csv') and cs[0][0] == 'Level' and {r[2] for r in cs[1:]} == want_all and len(cs) == len(rows), (fn, len(cs)))
    fn, raw = save_prev('t'); tl = raw.decode('utf-8-sig').split('\r\n')
    check('preview text: .txt, says it is a preview, names the program and the totals', fn.endswith('.txt') and tl[0].startswith('DATE FOLDER CREATOR v2.2') and 'preview' in tl[0] and f'Folders planned: {len(want_all)} (10 already there)' in tl, tl[:8])
    body = [l for l in tl[7:] if l.strip()]
    check('preview text: one indented line per folder, "already there" marked', len(body) == len(want_all) and sum('(already there)' in l for l in body) == 10 and body[0].startswith('2026   (already there)') and body[1].startswith('  2026 Nov'), (len(body), len(want_all), body[:3]))
    # a big preview: the screen shows 600 lines, the saved list has all of them
    ui('ymwd', '2020-01-01', '2031-12-31'); pg.click('#pv'); pg.wait_for_function("document.querySelector('#tree').textContent.includes('more folders')", timeout=60000)
    big = ref('ymwd', D('2020-01-01'), D('2031-12-31'), 1, True)
    fn, raw = save_prev('c'); cs = list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))
    check(f'big preview: screen is cut at 600 lines but the saved list has all {len(big):,} folders', len(big) > 600 and len(cs) - 1 == len(big) and {r[2] for r in cs[1:]} == big, (len(cs), len(big)))
    fn, raw = save_prev('x'); wb = openpyxl.load_workbook(io.BytesIO(raw)); check('big preview xlsx has them all too', wb['Preview'].max_row - 1 == len(big), wb['Preview'].max_row)
    ui('d', '2026-11-01', '2026-11-05', pats={'d': 'yyyy-M-d'}); pg.click('#pv'); pg.wait_for_timeout(400)
    ui('', '2026-11-01', '2026-11-05'); pg.click('#svb'); pg.wait_for_timeout(300)
    ui('d', '2026-11-01', '2026-11-05', pats={'d': 'yyyy-M-d'})

    # ---- Stop button
    pg.evaluate(RESET); ui('ymwd', '2020-01-01', '2031-12-31'); pg.click('#pick')
    with pg.expect_download(timeout=90000) as d:
        pg.click('#go'); pg.wait_for_function("document.querySelector('#pg').value>40&&!document.querySelector('#pgrow').hidden", timeout=30000); stat = pg.inner_text('#stat'); pg.click('#stop')
    pg.wait_for_function("busy===false&&/created/.test(document.querySelector('#sum').textContent)", timeout=60000)
    slog = open(d.value.path(), encoding='utf-8-sig').read(); made = slog.count('CREATED  ')
    check('Stop ends the run part-way and the log says so', 'STOPPED by the user' in slog and 0 < made < 5000, (made, slog[-200:]))
    check('what was made before Stop is on disk', len(dirs()) >= made)
    check('progress text shows count, percent and time left while running', re.fullmatch(r'[\d,]+ of [\d,]+ folders · \d+% · about \d+ (s|min) left', stat) is not None, stat)
    check('after the run the progress text ends at its last count', re.fullmatch(r'[\d,]+ of [\d,]+ folders · \d+%.*', pg.inner_text('#stat')) is not None, pg.inner_text('#stat'))

    # ---- Refresh: starts the program over; asks first while folders are being made
    check('Refresh: screen title and one Refresh button', pg.inner_text('#ttHead h2') == 'Create date folders' and pg.locator('.tt-refresh').count() == 1)
    pg.evaluate('window.__m=1'); pg.click('.tt-refresh'); pg.wait_for_function("()=>window.__m===undefined"); pg.wait_for_timeout(300)
    check('Refresh when idle: the program starts over, with no question', not pg.query_selector('.tt-ask') and 'No folder chosen' in pg.inner_text('#path'), pg.inner_text('#path'))
    ui('ymwd', '2026-01-01', '2036-12-31'); pg.click('#pick'); pg.wait_for_function("document.querySelector('#path').textContent!=='No folder chosen. You can still look at a preview.'")
    pg.click('#go'); pg.wait_for_function("busy===true")
    pg.click('.tt-refresh'); pg.wait_for_selector('.tt-ask')
    check('Refresh while folders are being made asks first', 'Stop' in pg.inner_text('.tt-ask h3'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    check('Esc closes the question and the job keeps going', not pg.query_selector('.tt-ask') and pg.evaluate('busy') is True)
    pg.click('.tt-refresh'); pg.wait_for_selector('.tt-ask'); pg.click('.tt-ask .o'); pg.wait_for_function("()=>document.querySelector('#path') && document.querySelector('#path').textContent.startsWith('No folder chosen')")
    check('Stop and refresh: the program starts over and is ready to use', pg.evaluate('busy') is False and not pg.query_selector('.tt-ask') and not pg.is_disabled('#pv'))

    check('no page errors in the whole run', not errs, errs)
    b.close()
print('\nFAILED: ' + ', '.join(fails) if fails else '\nALL TESTS PASSED'); sys.exit(1 if fails else 0)
