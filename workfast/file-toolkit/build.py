#!/usr/bin/env python3
"""Builds Work Tools Fast's own File Toolkit into dist/.  Run from anywhere:  python3 workfast/file-toolkit/build.py
Needs only Python 3.

This is a copy of worktools/file-toolkit/ (2.15) that only Work Tools Fast uses, with three changes: a move is one rename, every copy is
compared byte for byte, and several files are worked on at once.  Work Tools, EXFO Tools, Folder Tools, File Tools and the stand-alone File
Toolkit keep building from their own folders and are not affected by anything here.  The zip library (vendor/jszip) is read from
file-toolkit/src/vendor/.  No Launcher and no thumb-drive folder are made here."""
import base64, os, shutil
ROOT = os.path.dirname(os.path.abspath(__file__)); SRC = ROOT + '/src'; DIST = ROOT + '/dist'
REPO = os.path.dirname(os.path.dirname(ROOT))
# ---- version number: bump it when you change the program, then rebuild ----
VERSION = '3.0'
def rd(p): return open(p, encoding='utf-8').read()
def lib(i, f): return f'<script type="text/plain" id="{i}">' + base64.b64encode(open(f, 'rb').read()).decode() + '</script>\n'
shutil.rmtree(DIST, ignore_errors=True)
v = VERSION
h = (rd(SRC + '/toolkit.src.html').replace('/*SHARED*/', rd(SRC + '/shared.js')).replace('/*DUPES*/', rd(SRC + '/compare.js') + '\n' + rd(SRC + '/dupes.js'))
     .replace('/*PATTERN*/', rd(REPO + '/brand/js/pattern.js')).replace('/*INFO*/', rd(SRC + '/info.js')).replace('__VER__', v).replace('__PROG__', 'File Toolkit Fast'))
h = h.replace('<title>File Toolkit</title>', f'<title>File Toolkit v{v}</title>').replace('<h1>File Toolkit</h1>', f'<h1>File Toolkit <span class="ver">v{v}</span></h1>')
i = h.index('<!--/tt:icon-->'); j = h.index('<script>', i); h = h[:j] + lib('jz', REPO + '/file-toolkit/src/vendor/jszip.min.js') + h[j:]
os.makedirs(DIST, exist_ok=True)
open(f'{DIST}/FileToolkit_v{v}.html', 'w', encoding='utf-8').write(h)
print('Built dist/FileToolkit_v%s.html' % v)
