#!/usr/bin/env python3
"""Builds every program into dist/. Run from the repo root:  python3 build.py
Needs only Python 3. The libraries are vendored in src/vendor/."""
import base64, os, shutil
ROOT = os.path.dirname(os.path.abspath(__file__)); SRC = ROOT + '/src'; DIST = ROOT + '/dist'
# ---- version numbers: bump the number of whatever you changed, then rebuild ----
RELEASE = '2.12'   # the number on the whole bundle; bump it whenever any program changes
VERSIONS = {'FileToolkit': '2.12', 'Launcher': '1.6'}
def rd(p): return open(p, encoding='utf-8').read()
def lib(i, f): return f'<script type="text/plain" id="{i}">' + base64.b64encode(open(f'{SRC}/vendor/{f}', 'rb').read()).decode() + '</script>\n'
def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w', encoding='utf-8').write(text)
shutil.rmtree(DIST, ignore_errors=True)
out = []
# File Toolkit: one program, one tab per tool. It needs only the zip library (for Excel files).
# shared.js (progress bar, Save-as for the previews) and compare.js + dupes.js (the Duplicate Finder tab; compare.js is the two-folder engine shared with the Duplicate Finder program) are put into the page where the /*SHARED*/ and /*DUPES*/ marks are.
v = VERSIONS['FileToolkit']; h = rd(SRC + '/toolkit.src.html').replace('/*SHARED*/', rd(SRC + '/shared.js')).replace('/*DUPES*/', rd(SRC + '/compare.js') + '\n' + rd(SRC + '/dupes.js')).replace('/*PATTERN*/', rd(ROOT + '/../brand/js/pattern.js')).replace('/*INFO*/', rd(SRC + '/info.js')).replace('__VER__', v).replace('__PROG__', 'File Toolkit')
h = h.replace('<title>File Toolkit</title>', f'<title>File Toolkit v{v}</title>').replace('<h1>File Toolkit</h1>', f'<h1>File Toolkit <span class="ver">v{v}</span></h1>')
i = h.index('<!--/tt:icon-->'); j = h.index('<script>', i); h = h[:j] + lib('jz', 'jszip.min.js') + h[j:]; put(f'{DIST}/FileToolkit_v{v}.html', h); out.append(f'FileToolkit_v{v}.html')
# the ready-to-copy thumb-drive folder: the Launcher, with File Toolkit in Programs
D = DIST + '/thumb-drive/FileToolkit'
put(f'{D}/Programs/FileToolkit_v{v}.html', h)
v = VERSIONS['Launcher']; put(f'{D}/Launcher_v{v}.html', rd(SRC + '/launcher.src.html').replace('/*CSS*/', rd(SRC + '/common.css')).replace('__VER__', v)); out.append(f'Launcher_v{v}.html')
put(D + '/Data/.gitkeep', '')
put(DIST + '/VERSIONS.txt', f'File Toolkit release {RELEASE}\nPrograms and their current versions (built by build.py)\n\n' + '\n'.join(sorted(out)) + '\n')
print('Built', len(out), 'programs into dist/'); [print('  ', o) for o in out]
