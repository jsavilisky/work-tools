"""Shared helpers for the browser smoke tests.

Environment variables:
  CHROME_PATH  path to a Chrome/Chromium executable (default: Playwright's own browser, or /usr/bin/google-chrome if present)
"""
import os
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROGRAMS = os.path.abspath(os.path.join(HERE, '..', 'programs'))
os.chdir(HERE)  # test scripts use paths relative to the tests folder (data/...)


def url(name):
    """the newest built version of the program: url('List_Compare_v2.1.html') and url('List_Compare.html') both give it"""
    import glob, re
    stem = re.sub(r'(_v\d+(\.\d+)*)?\.html$', '', name)
    found = glob.glob(os.path.join(PROGRAMS, stem + '_v*.html'))
    key = lambda p: tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
    return 'file://' + (max(found, key=key) if found else os.path.join(PROGRAMS, name))


def launch(p):
    path = os.environ.get('CHROME_PATH') or ('/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
    kw = {'args': ['--no-sandbox']}
    if path:
        kw['executable_path'] = path
    b = p.chromium.launch(**kw)
    if os.environ.get('TT_MISS'):
        _collect_missing(b)
    return b


COLLECT = '''setInterval(()=>{try{if(typeof TT==='undefined'||!TT.info)return;window.__seen=window.__seen||new Set();window.__pend=window.__pend||new Map();const now=Date.now(),cur=new Set(TT.info.missing(true));for(const x of cur){if(__seen.has(x))continue;if(!__pend.has(x))__pend.set(x,now);else if(now-__pend.get(x)>900){__seen.add(x);console.log('__MISS__'+location.pathname.split('/').pop()+'|'+x)}}for(const k of [...__pend.keys()])if(!cur.has(k))__pend.delete(k)}catch(e){}},300)'''


def _collect_missing(browser):
    """TT_MISS=<file>: every label / heading / table heading that shows up without an "i" is appended to that file (used to write the "i" texts)"""
    out = os.environ['TT_MISS']
    orig_ctx, orig_page = browser.new_context, browser.new_page

    def hook(pg):
        pg.on('console', lambda m: open(out, 'a', encoding='utf-8').write(m.text[8:] + '\n') if m.text.startswith('__MISS__') else None)

    def new_context(*a, **k):
        c = orig_ctx(*a, **k)
        c.add_init_script(COLLECT)
        c.on('page', hook)
        return c

    def new_page(*a, **k):
        pg = orig_page(*a, **k)
        pg.add_init_script(COLLECT)
        hook(pg)
        return pg
    browser.new_context, browser.new_page = new_context, new_page
