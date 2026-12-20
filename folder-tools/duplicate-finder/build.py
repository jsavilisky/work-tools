#!/usr/bin/env python3
"""Builds DuplicateFinder_v<VERSION>.html (one self-contained file). Run:  python3 build.py
Needs only Python 3. The zip library (for the Excel list) is shared with File Toolkit: ../../file-toolkit/src/vendor/."""
import base64, os
ROOT = os.path.dirname(os.path.abspath(__file__)); SRC = ROOT + '/src'; DIST = os.path.abspath(ROOT + '/../programs')
VERSION = '2.8'   # bump this when the program changes, then rebuild
rd = lambda p: open(p, encoding='utf-8').read()
h = rd(SRC + '/dup.tpl.html')
h = h.replace('/*CSS*/', rd(SRC + '/style.css') + '\n.res .card{margin-bottom:12px}.res .rep{margin-top:8px}.res table.wide td,.res table.wide th{white-space:normal;max-width:none;overflow:visible;text-overflow:clip;word-break:break-word}.res table.wide td:nth-child(1),.res table.wide th:nth-child(1),.res table.wide td:nth-child(2),.res table.wide th:nth-child(2),.res table.wide td:nth-child(5),.res table.wide th:nth-child(5),.res table.wide td:nth-child(6),.res table.wide th:nth-child(6){white-space:nowrap}.res table.wide td:nth-child(3){min-width:70px}')
h = h.replace('/*JZ*/', base64.b64encode(open(ROOT + '/../../file-toolkit/src/vendor/jszip.min.js', 'rb').read()).decode())
h = h.replace('/*CORE*/', rd(SRC + '/core.js') + '\n' + rd(ROOT + '/../../file-toolkit/src/compare.js')).replace('/*APP*/', rd(SRC + '/app.js') + '\n' + rd(SRC + '/info.js')).replace('__VER__', VERSION)
os.makedirs(DIST, exist_ok=True)
for old in os.listdir(DIST):
    if old.startswith('Duplicate_Finder_v') and old.endswith('.html'): os.remove(f'{DIST}/{old}')
out = f'{DIST}/Duplicate_Finder_v{VERSION}.html'
open(out, 'w', encoding='utf-8').write(h)
print('Built', out, round(len(h) / 1048576, 2), 'MB')
