"""Tests for the Work Tools page (hubs/programs/Work_Tools_v*.html).
Run from anywhere:  python3 worktools/tests/t_worktools.py       (made-up data only; needs Playwright)

What it proves, on file:// and on http://:
  - the page is up to date with the programs inside it (build_hubs.py --check)
  - three headings with the right counts; every tool opens the right program and the right inner tab
  - the Find box, Open all / Close all, the #tool address, About
  - the padlock: closed on every start, arrows and drag change the order, the order is kept, Reset puts it back
  - the Undo folder button: choose a folder, remembered, the order is also saved in it
  - the phone layout: Menu drawer with the Undo folder and padlock buttons at the bottom
"""
import functools, glob, http.server, json, os, re, subprocess, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PROG = ROOT + '/hubs/programs'
H = json.load(open(ROOT + '/hubs/hubs.json', encoding='utf-8'))['work']

fails = 0
def check(ok, what, extra=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok else ' | ' + str(extra)[:400]))
    if not ok: fails += 1

def newest():
    found = glob.glob(PROG + '/Work_Tools_v*.html')
    key = lambda p: tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
    return max(found, key=key)

def launch(p):
    path = os.environ.get('CHROME_PATH') or ('/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
    kw = {'args': ['--no-sandbox']}
    if path: kw['executable_path'] = path
    return p.chromium.launch(**kw)

r = subprocess.run([sys.executable, ROOT + '/hubs/build_hubs.py', '--check'], capture_output=True, text=True)
check(r.returncode == 0, 'build_hubs.py --check: the pages match the programs inside them', r.stdout + r.stderr)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=PROG))
threading.Thread(target=srv.serve_forever, daemon=True).start()
PORT = srv.server_address[1]
FILE = os.path.basename(newest())
def addr(how, frag=''):
    return (('file://' + PROG + '/' + FILE) if how == 'file' else 'http://127.0.0.1:%d/%s' % (PORT, FILE)) + frag

TOOLS = [t for g in H['groups'] for t in g['tabs']]
for stem in ('EXFO_Tools', 'Folder_Tools', 'File_Tools', 'Bid_Tools'):
    for f in glob.glob(PROG + '/%s_v*.html' % stem):
        check('Carry on an earlier run' not in open(f, encoding='utf-8').read(), os.path.basename(f) + ' is not changed: no carry-on tick in it')
BY_TOP = {top['id']: sum(len(g['tabs']) for g in H['groups'] if g['top'] == top['id']) for top in H['tops']}

def inner(pg, part):
    el = pg.query_selector('iframe[data-part=%s]' % part)
    return el.content_frame() if el else None

def inner_on(pg, t, secs=12):
    """true once the program is shown and the inner tab the tool points at is the selected one"""
    pk = t.get('pick')
    js = '''(p)=>{const l=[...document.querySelectorAll(p.sel)].filter(b=>!p.text||b.textContent.trim()===p.text);return l.length>0&&l[0].classList.contains('on')}'''
    for _ in range(int(secs * 10)):
        try:
            f = inner(pg, t['part'])
            vis = pg.evaluate("(p)=>{const f=document.querySelector('iframe[data-part='+p+']');return !!f&&f.classList.contains('on')}", t['part'])
            if f and vis and (not pk or f.evaluate(js, pk)): return True
        except Exception:
            pass
        pg.wait_for_timeout(100)
    return False

def tool_ids(pg):
    return pg.eval_on_selector_all('#list button.tb', 'els=>els.map(e=>e.dataset.id)')

def heads(pg):
    return pg.eval_on_selector_all('#list button.gh', 'els=>els.map(e=>[e.querySelector(".gn").textContent,e.querySelector(".gc").textContent,e.getAttribute("aria-expanded")])')

OPFS_PICKER = '''() => { window.__picked = 0;
  window.showDirectoryPicker = async function(){ const r = await navigator.storage.getDirectory(); window.__picked++;
    return await r.getDirectoryHandle('Tool Logs', {create:true}); }; }'''

with sync_playwright() as p:
    b = launch(p)
    for how in ('file', 'http'):
        tag = '[Work Tools %s] ' % how
        ctx = b.new_context(viewport={'width': 1366, 'height': 800})
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.add_init_script('(' + OPFS_PICKER + ')()')
        pg.goto(addr(how)); pg.wait_for_timeout(600)

        # ---- the list on the left
        check(pg.inner_text('header h1').startswith('Work Tools') and ('v' + H['version']) in pg.inner_text('header h1'), tag + 'the title and version show in the header')
        hs = heads(pg)
        check([h[0] for h in hs] == [t['name'] for t in H['tops']], tag + 'three headings in order', hs)
        check([int(h[1]) for h in hs] == [BY_TOP[t['id']] for t in H['tops']], tag + 'each heading shows how many tools it holds', hs)
        check(len(TOOLS) == len(set(t['id'] for t in TOOLS)) == 25, tag + '25 tools, every id different', len(TOOLS))
        check(sum(1 for h in hs if h[2] == 'true') == 1, tag + 'one heading is open to begin with', hs)
        pg.click('#openall'); pg.wait_for_timeout(100)
        check(sorted(tool_ids(pg)) == sorted(t['id'] for t in TOOLS), tag + 'Open all shows every tool once')
        pg.click('#closeall'); pg.wait_for_timeout(100)
        check(tool_ids(pg) == [] and all(h[2] == 'false' for h in heads(pg)), tag + 'Close all folds every heading')
        pg.click('#openall')

        # ---- every tool opens its program and inner tab
        bad = []
        for t in TOOLS:
            pg.click('#list button.tb[data-id=%s]' % t['id'])
            if not inner_on(pg, t): bad.append(t['id'])
            elif pg.evaluate('location.hash') != '#' + t['id']: bad.append(t['id'] + ' (address)')
            elif pg.evaluate("document.querySelector('#list button.tb.on')&&document.querySelector('#list button.tb.on').dataset.id") != t['id']: bad.append(t['id'] + ' (dot)')
        check(not bad, tag + 'every one of the 25 tools opens the right program and inner tab', bad)
        frames_now = pg.eval_on_selector_all('#stage iframe', 'els=>els.map(e=>e.dataset.part)')
        check(sorted(frames_now) == sorted(H['parts'].keys()), tag + 'ten programs, each loaded once (File Toolkit and List Compare are shared by two headings)', frames_now)
        check(pg.evaluate('(()=>{const t=document.querySelector("iframe[data-part=ft]").contentDocument;return !!t.querySelector("#hub-hide")})()'), tag + 'the program\'s own title bar and tab row are hidden')

        # ---- Split into Batches is the one with "Carry on an earlier run" (File Toolkit 2.14 in Work Tools only)
        pg.click('#list button.tb[data-id=split]'); inner_on(pg, [t for t in TOOLS if t['id'] == 'split'][0])
        has_tick = inner(pg, 'ft').evaluate("()=>{const l=[...document.querySelectorAll('section:not([hidden]) label')].find(l=>l.textContent.trim().startsWith('Carry on an earlier run'));return !!l&&l.querySelector('input').checked}")
        check(has_tick, tag + 'Split into Batches has the tick "Carry on an earlier run", ticked')
        jb = inner(pg, 'ft').evaluate("()=>{const r=document.querySelector('section:not([hidden]) .jrow');return r?{on:r.querySelector('.jr').checked,txt:r.querySelector('.jrs').textContent,btn:r.querySelector('.jrb').textContent}:null}")
        check(jb and jb['on'] and 'No undo folder is chosen yet' in jb['txt'] and jb['btn'] == 'Choose undo folder…', tag + 'the tool reaches the page\'s undo journal: tick “Keep an undo journal” ticked, no folder chosen yet', jb)
        check(inner(pg, 'ft').evaluate("()=>document.title") .startswith('File Toolkit v2.14'), tag + 'the File Toolkit inside is 2.14', inner(pg, 'ft').evaluate("()=>document.title"))

        # ---- work in a tool is still there after looking at another tool
        pg.click('#list button.tb[data-id=lists]'); inner_on(pg, [t for t in TOOLS if t['id'] == 'lists'][0])
        lc = inner(pg, 'lc')
        ta = lc.query_selector('textarea')
        if ta:
            ta.fill('keep-me-123')
            pg.click('#list button.tb[data-id=cleanup]'); pg.wait_for_timeout(200)
            pg.click('#list button.tb[data-id=lists]'); pg.wait_for_timeout(200)
            check(inner(pg, 'lc').query_selector('textarea').input_value() == 'keep-me-123', tag + 'what you typed in a tool is still there after another tool')
        else:
            check(False, tag + 'could not find a text box to test with')

        # ---- Find
        pg.fill('#find', 'split'); pg.wait_for_timeout(100)
        ids = tool_ids(pg)
        check(set(ids) == {'split', 'wbook', 'pdf'} and len(ids) == 3, tag + 'Find "split" lists exactly the three tools with split in the name', ids)
        pg.click('#list button.tb[data-id=split]'); pg.wait_for_timeout(300)
        check(inner_on(pg, [t for t in TOOLS if t['id'] == 'split'][0]), tag + 'a tool found with Find opens')
        pg.fill('#find', 'zzzz'); pg.wait_for_timeout(100)
        check(pg.query_selector('#list .nomatch') is not None, tag + 'Find with no match says so')
        pg.fill('#find', ''); pg.wait_for_timeout(100)
        check(len(heads(pg)) == 3, tag + 'clearing Find brings the headings back')

        # ---- About
        pg.click('header button.ab'); pg.wait_for_timeout(200)
        rows = pg.eval_on_selector_all('#about tbody tr, #about table tr', 'els=>els.length')
        check(pg.query_selector('#about') is not None and pg.is_visible('#about'), tag + 'About opens')
        check(pg.eval_on_selector_all('#about td button', 'els=>els.length') == 25, tag + 'About lists all 25 tools')
        txt = pg.inner_text('#about')
        check('FileToolkit' not in txt and re.search(r'File Toolkit \d+\.\d+', txt) is not None, tag + 'About shows the program versions', txt[:200])

        # ---- the address opens a tool
        pg2 = ctx.new_page(); pg2.goto(addr(how, '#dates')); pg2.wait_for_timeout(500)
        check(inner_on(pg2, [t for t in TOOLS if t['id'] == 'dates'][0]) and pg2.eval_on_selector('#list button.tb.on', 'e=>e.dataset.id') == 'dates', tag + '#dates opens Date Folder Creator')
        check([h[2] for h in heads(pg2)][1] == 'true', tag + 'the heading of the opened tool is open')
        pg2.close()

        check(not errs, tag + 'no errors in the console', errs)
        ctx.close()

    # ================= the padlock and the order (one context so the browser keeps what it saved)
    for how in ('file', 'http'):
        tag = '[Work Tools %s] ' % how
        ctx = b.new_context(viewport={'width': 1366, 'height': 800})
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script('(' + OPFS_PICKER + ')()')
        pg.goto(addr(how)); pg.wait_for_timeout(500)
        check(pg.query_selector('#list .ctl') is None, tag + 'locked at the start: no arrows or grips')
        check(pg.get_attribute('#lock', 'aria-pressed') == 'false', tag + 'the padlock says locked')
        pg.click('#lock'); pg.wait_for_timeout(150)
        check(pg.get_attribute('#lock', 'aria-pressed') == 'true' and pg.query_selector('#list .ctl') is not None, tag + 'the padlock unlocks: arrows and grips appear')
        check(not pg.is_hidden('#arr'), tag + 'a short note tells how to arrange')
        check(all(h[2] == 'true' for h in heads(pg)), tag + 'every heading opens so everything can be arranged')
        before = tool_ids(pg)
        # move "Join PDFs by cable" down one with its arrow
        pg.click('#list .trow:has(button[data-id=join]) .ctl button[aria-label$="down"]'); pg.wait_for_timeout(150)
        after = tool_ids(pg)
        check(after.index('join') == before.index('join') + 1 and after.index('read') == before.index('read') - 1, tag + 'the down arrow moves a tool one place', after[:6])
        # move a section up with its arrow: "Job builder" above "OTDR traces"
        secs = lambda: pg.eval_on_selector_all('#list .slab', 'els=>els.map(e=>e.textContent)')
        s0 = secs()
        pg.click('#list .srow:has(.slab:text-is("Job builder")) .ctl button[aria-label$="up"]'); pg.wait_for_timeout(150)
        s1 = secs()
        check(s1[0] == 'Job builder' and s1[1] == 'OTDR traces', tag + 'the up arrow moves a section', s1[:3])
        # move the File Tools heading to the top
        pg.click('#list .grow:has(.gn:text-is("File Tools")) .ctl button[aria-label$="up"]'); pg.wait_for_timeout(100)
        pg.click('#list .grow:has(.gn:text-is("File Tools")) .ctl button[aria-label$="up"]'); pg.wait_for_timeout(100)
        check([h[0] for h in heads(pg)][0] == 'File Tools', tag + 'a heading can be moved', heads(pg))
        # drag: move "Columns" above "Jobs" by dragging the row
        pg.drag_and_drop('#list .trow:has(button[data-id=columns])', '#list .trow:has(button[data-id=jobs])', target_position={'x': 60, 'y': 4}); pg.wait_for_timeout(200)
        ids = tool_ids(pg)
        check(ids.index('columns') < ids.index('jobs'), tag + 'dragging a row puts it before another in the same section', ids)
        # not between sections: dropping onto another section's tool does nothing
        pg.drag_and_drop('#list .trow:has(button[data-id=howto])', '#list .trow:has(button[data-id=sort])', target_position={'x': 60, 'y': 4}); pg.wait_for_timeout(200)
        ids2 = tool_ids(pg)
        check(ids2 == ids, tag + 'a tool cannot be dragged into another section', ids2)
        # lock again and reload: the order is kept, the lock is closed
        pg.click('#lock'); pg.wait_for_timeout(100)
        check(pg.query_selector('#list .ctl') is None, tag + 'locking hides the arrows again')
        pg.reload(); pg.wait_for_timeout(500)
        check([h[0] for h in heads(pg)][0] == 'File Tools', tag + 'after reopening the page the order is kept')
        check(pg.query_selector('#list .ctl') is None and pg.get_attribute('#lock', 'aria-pressed') == 'false', tag + 'after reopening the page the lock is closed again')
        pg.click('#openall'); pg.wait_for_timeout(100)
        ids3 = tool_ids(pg)
        check(ids3.index('columns') < ids3.index('jobs') and ids3.index('join') > ids3.index('read'), tag + 'the order of the tools is kept too', ids3)
        # Reset
        pg.click('#lock'); pg.wait_for_timeout(100)
        pg.click('#reset'); pg.wait_for_timeout(200)
        pg.click('.tt-ask .o'); pg.wait_for_timeout(300)
        pg.click('#lock'); pg.wait_for_timeout(100)
        pg.click('#openall'); pg.wait_for_timeout(100)
        check([h[0] for h in heads(pg)] == [t['name'] for t in H['tops']] and tool_ids(pg) == [t['id'] for t in TOOLS], tag + 'Reset puts everything back in the original order')
        check(not errs, tag + 'no errors in the console', errs)
        ctx.close()

    # ================= the undo folder button
    ctx = b.new_context(viewport={'width': 1366, 'height': 800})
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script('(' + OPFS_PICKER + ')()')
    pg.goto(addr('http')); pg.wait_for_timeout(500)
    check('not chosen' in pg.inner_text('#logbtn'), '[undo folder] starts as "not chosen"')
    pg.click('#logbtn'); pg.wait_for_timeout(150)
    check(pg.is_visible('#logpanel') and pg.is_visible('#logpanel >> text=Choose folder'), '[undo folder] the panel offers Choose folder')
    pg.click('#logpanel >> text=Choose folder'); pg.wait_for_timeout(500)
    check('Tool Logs' in pg.inner_text('#logbtn') and 'ok' in (pg.get_attribute('#logbtn', 'class') or ''), '[undo folder] the button shows the chosen folder in green', pg.inner_text('#logbtn'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    check(pg.is_hidden('#logpanel'), '[undo folder] Esc closes the panel')
    # arrange, then see the settings file in the folder
    pg.click('#lock'); pg.click('#list .trow:has(button[data-id=join]) .ctl button[aria-label$="down"]'); pg.wait_for_timeout(500)
    has = pg.evaluate('''async()=>{const r=await navigator.storage.getDirectory();const d=await r.getDirectoryHandle('Tool Logs');try{const f=await d.getFileHandle('Work Tools settings.json');return JSON.parse(await (await f.getFile()).text())}catch(e){return null}}''')
    check(bool(has) and bool(has.get('order', {}).get('tabs')), '[undo folder] your order is also saved as a small file in the folder', has)
    # clear what this browser remembers, reload: the folder is remembered and gives the order back
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(900)
    check('Tool Logs' in pg.inner_text('#logbtn'), '[undo folder] the folder is remembered after reopening the page', pg.inner_text('#logbtn'))
    pg.click('#openall'); pg.wait_for_timeout(100)
    ids = tool_ids(pg)
    check(ids.index('join') > ids.index('read'), '[undo folder] the order comes back from the folder when this browser has forgotten it', ids)
    check(not errs, '[undo folder] no errors in the console', errs)
    ctx.close()

    # ================= phone
    ctx = b.new_context(viewport={'width': 390, 'height': 844})
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script('(' + OPFS_PICKER + ')()')
    pg.goto(addr('http')); pg.wait_for_timeout(600)
    check(not pg.is_visible('#side') or pg.evaluate("document.querySelector('#side').getBoundingClientRect().right<=0"), '[phone] the list is hidden until Menu is pressed')
    check(not pg.is_visible('#logbtn') and not pg.is_visible('#lock'), '[phone] the Undo folder and padlock buttons are not in the header')
    pg.click('#menu'); pg.wait_for_timeout(350)
    check(pg.evaluate("document.querySelector('#side').getBoundingClientRect().left>=0"), '[phone] Menu opens the list')
    pg.fill('#find', 'gather'); pg.wait_for_timeout(100)
    pg.click('#list button.tb[data-id=gather]'); pg.wait_for_timeout(600)
    check(pg.evaluate("document.querySelector('#side').getBoundingClientRect().right<=0"), '[phone] picking a tool closes the menu')
    check(pg.evaluate('location.hash') == '#gather', '[phone] the tool that was picked is open', pg.evaluate('location.hash'))
    pg.click('#menu'); pg.wait_for_timeout(350)
    foot_ok = pg.is_visible('#logbtn2') and pg.is_visible('#lock2')
    check(foot_ok, '[phone] the Undo folder and Arrange buttons sit at the bottom of the menu')
    pg.click('#lock2'); pg.wait_for_timeout(150)
    check(pg.get_attribute('#lock2', 'aria-pressed') == 'true', '[phone] the padlock in the menu unlocks the order')
    pg.click('#logbtn2'); pg.wait_for_timeout(300)
    check(pg.is_visible('#logpanel'), '[phone] the Undo folder button opens its panel')
    ov = pg.evaluate("(()=>{const r=document.querySelector('#logpanel').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth})()")
    check(ov, '[phone] the panel fits on the screen')
    check(pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), '[phone] the page does not scroll sideways')
    check(not errs, '[phone] no errors in the console', errs)
    ctx.close()
    b.close()

print('\n%d check(s) failed' % fails if fails else '\nall checks passed')
sys.exit(1 if fails else 0)
