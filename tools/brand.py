#!/usr/bin/env python3
"""brand.py v1.1 - keeps the Tabby Technologies look the same in every program.

The look lives in brand/ (css/base.css, css/<family>.css, the logo svg files).
Each program source carries up to three marked regions that this script rewrites:

    /*tt:css*/ ... /*/tt:css*/            the shared styles  (inside a <style> or a .css file)
    /*tt:js*/ ... /*/tt:js*/              the Refresh button and question box helpers (inside a <script>); every program
                                         except the Cable Scan Logs also gets js/ext.js (Look button, file names, column order, drop areas)
    <!--tt:logo--> ... <!--/tt:logo-->     the logo tile shown in the header
    <!--tt:icon--> ... <!--/tt:icon-->     the browser-tab icon (programs other than the Cable Scan Logs also get the light/dark lines here)

The two Cable Scan Logs (family 'csl') are left exactly as they were: no ext.js, no ext.css, no dark.css, no theme lines.

    python3 tools/brand.py apply    rewrite the regions in every registered source file
    python3 tools/brand.py check    exit 1 if any source or newest built program is out of date
Run it from anywhere. Needs only Python 3."""
import base64, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = ROOT + '/brand'

# (path, family, regions)  - edited by hand when a program is added
SOURCES = [
    ('file-toolkit/src/toolkit.src.html', 'teal', 'css js logo icon'),
    ('worktools/file-toolkit/src/toolkit.src.html', 'teal', 'css js logo icon'),
    ('file-toolkit/src/launcher.src.html', 'teal', 'css logo icon'),
    ('otdr-trace-tools/src/otdr.src.html', 'teal', 'css js logo icon'),
    ('worktools/otdr-trace-tools/src/otdr.src.html', 'teal', 'css js logo icon'),
    ('test-times/src/times.src.html', 'teal', 'css js logo icon'),
    ('bid-calculator/src/bid.src.html', 'teal', 'css js logo icon'),
    ('trace-pdf/src/app.src.html', 'teal', 'css js logo icon'),
    ('folder-tools/duplicate-finder/src/style.css', 'teal', 'css'),
    ('folder-tools/duplicate-finder/src/app.js', None, 'js'),
    ('folder-tools/duplicate-finder/src/dup.tpl.html', None, 'logo icon'),
    ('office-tools/source/src/common.css', 'office', 'css'),
    ('office-tools/source/src/common.js', None, 'js'),
    ('office-tools/source/build.js', None, 'logo icon'),
    ('hubs/src/shell.src.html', 'teal', 'css js logo icon'),
    ('hubs/src/shell_work.src.html', 'teal', 'css js logo icon'),
    ('hubs/src/shell_workfast.src.html', 'teal', 'css js logo icon'),
]
# hand-edited programs: the newest version of each (the glob picks the highest vX.Y)
HAND = [
    ('folder-tools/programs/Date_Folder_Creator_v*.html', 'teal', 'css js logo icon'),
    ('worktools/date-folder-creator/Date_Folder_Creator_v*.html', 'teal', 'css js logo icon'),
    ('exfo-tools/programs/EXFO_Exchange_Job_Builder_v*.html', 'exfo', 'css js logo icon'),
    ('cable-scan-log/programs/Cable_Scan_Log_v*.html', 'csl', 'css js logo icon'),
    ('cable-scan-log/programs/mobile/Cable_Scan_Log_Mobile_v*.html', 'csl', 'css js logo'),
]
# built programs: only checked, never edited here (the build scripts carry the regions through)
BUILT = [
    ('file-toolkit/dist/FileToolkit_v*.html', 'teal', 'css js logo icon'),
    ('worktools/file-toolkit/dist/FileToolkit_v*.html', 'teal', 'css js logo icon'),
    ('otdr-trace-tools/OTDR_Trace_Tools_v*.html', 'teal', 'css js logo icon'),
    ('worktools/otdr-trace-tools/OTDR_Trace_Tools_v*.html', 'teal', 'css js logo icon'),
    ('test-times/Test_Times_by_Fiber_Count_v*.html', 'teal', 'css js logo icon'),
    ('bid-calculator/Job_Bid_Calculator_v*.html', 'teal', 'css js logo icon'),
    ('trace-pdf/Trace_to_PDF_v*.html', 'teal', 'css js logo icon'),
    ('folder-tools/programs/Duplicate_Finder_v*.html', 'teal', 'css js logo icon'),
    ('office-tools/programs/*_v*.html', 'office', 'css js logo icon'),
    ('hubs/programs/*_v*.html', 'teal', 'css js logo icon'),
]

def rd(p): return open(p, encoding='utf-8').read()

def vkey(p):
    m = re.search(r'_v(\d+(?:\.\d+)*)\.html$', p)
    return tuple(int(x) for x in m.group(1).split('.')) if m else (0,)

def newest(pattern):
    """newest version of each program that the glob matches (programs are told apart by the text before _v)"""
    best = {}
    for p in glob.glob(os.path.join(ROOT, pattern)):
        k = re.sub(r'_v\d+(?:\.\d+)*\.html$', '', os.path.basename(p))
        if k not in best or vkey(p) > vkey(best[k]): best[k] = p
    return sorted(best.values())

def strip_css(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    return '\n'.join(l.rstrip() for l in s.splitlines() if l.strip())

def strip_js(s):
    s = re.sub(r'^/\*.*?\*/\n', '', s, count=1, flags=re.S)   # the file's own title comment
    return s.strip()

def plain(family):
    """True for every program except the Cable Scan Logs (family None = a source file that only carries js, logo or icon)"""
    return family != 'csl'

def split_selectors(sel):
    out, depth, cur = [], 0, ''
    for ch in sel:
        if ch in '([': depth += 1
        if ch in ')]': depth -= 1
        if ch == ',' and depth == 0: out.append(cur.strip()); cur = ''
        else: cur += ch
    out.append(cur.strip())
    return [x for x in out if x]

def dark_rules(src):
    """dark.css has one rule per line. Each becomes a rule for data-theme=dark and one for 'Auto' with a dark computer."""
    fixed, dk, auto = [], [], []
    for line in strip_css(src).splitlines():
        if line.startswith('@raw '): fixed.append(line[5:]); continue
        if '{' not in line or not line.endswith('}'): raise ValueError('dark.css: one complete rule per line: ' + line)
        sel, body = line.split('{', 1)
        sels = split_selectors(sel)
        def pre(x, base): return base if x == ':root' else base + ' ' + x
        dk.append(','.join(pre(x, ':root[data-theme=dark]') for x in sels) + '{' + body)
        auto.append(','.join(pre(x, ':root:not([data-theme=light])') for x in sels) + '{' + body)
    return '\n'.join(fixed + dk + ['@media(prefers-color-scheme:dark){'] + auto + ['}'])

def css_block(family):
    s = strip_css(rd(B + '/css/base.css'))
    if family: s += '\n' + strip_css(rd(B + '/css/%s.css' % family))
    if plain(family):
        s += '\n' + strip_css(rd(B + '/css/ext.css')) + '\n' + dark_rules(rd(B + '/css/dark.css'))
    return s

def logo_svg():
    return rd(B + '/tabby-tile-header.svg').strip().replace('<svg ', '<svg class="tt-logo" ', 1)

PREPAINT = ('<meta name="color-scheme" content="light dark">'
            '<script>try{var t=JSON.parse(localStorage.getItem("tt.theme"));if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}catch(e){}</script>')

def icon_link(family):
    b = base64.b64encode(rd(B + '/tabby-tile.svg').strip().encode()).decode()
    s = '<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,' + b + '">'
    return s + PREPAINT if plain(family) else s

def js_block(family):
    s = strip_js(rd(B + '/js/tt.js'))
    if plain(family): s += '\n' + strip_js(rd(B + '/js/ext.js'))
    return s

def region(kind, family):
    if kind == 'css': return ('/*tt:css*/', '/*/tt:css*/', '\n' + css_block(family) + '\n')
    if kind == 'js': return ('/*tt:js*/', '/*/tt:js*/', '\n' + js_block(family) + '\n')
    if kind == 'logo': return ('<!--tt:logo-->', '<!--/tt:logo-->', logo_svg())
    if kind == 'icon': return ('<!--tt:icon-->', '<!--/tt:icon-->', icon_link(family))
    raise ValueError(kind)

def swap(text, kind, family):
    a, z, body = region(kind, family)
    i, j = text.find(a), text.find(z)
    if i < 0 or j < i: return None
    return text[:i + len(a)] + body + text[j:]

def paths(entries, hand):
    out = []
    for pat, fam, kinds in entries:
        for p in (newest(pat) if hand else [os.path.join(ROOT, pat)]):
            out.append((p, fam, kinds.split()))
    return out

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'check'
    if cmd not in ('apply', 'check'): sys.exit(__doc__)
    bad = 0; changed = 0
    work = paths(SOURCES, False) + paths(HAND, True)
    for p, fam, kinds in work:
        rel = os.path.relpath(p, ROOT)
        if not os.path.exists(p): print('MISSING', rel); bad += 1; continue
        t = rd(p); n = t
        for k in kinds:
            r = swap(n, k, fam)
            if r is None: print('NO MARKER', k, 'in', rel); bad += 1
            else: n = r
        if n != t:
            if cmd == 'apply': open(p, 'w', encoding='utf-8', newline='').write(n); changed += 1; print('updated', rel)
            else: print('OUT OF DATE', rel); bad += 1
    if cmd == 'check':
        for p, fam, kinds in paths(BUILT, True):
            t = rd(p); rel = os.path.relpath(p, ROOT)
            for k in kinds:
                r = swap(t, k, fam)
                if r is None: print('NO MARKER', k, 'in', rel); bad += 1
                elif r != t: print('OUT OF DATE', k, 'in', rel); bad += 1
    if cmd == 'apply': print('%d file(s) updated.' % changed)
    else: print('brand check:', 'OK' if not bad else '%d problem(s)' % bad)
    sys.exit(1 if bad else 0)

if __name__ == '__main__': main()
