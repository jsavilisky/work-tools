#!/usr/bin/env python3
"""Builds Test Times by Fiber Count from src/times.src.html.  Run:  python3 build.py   (needs only Python 3)
The PDF reader is the one kept in ../file-toolkit/src/vendor/; pdf-lib (to write the PDF report) is the one in ../office-tools/source/lib/."""
import base64, glob, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(ROOT, '..', 'file-toolkit', 'src', 'vendor')
PDFLIB = os.path.join(ROOT, '..', 'office-tools', 'source', 'lib')
with open(os.path.join(ROOT, 'src', 'times.src.html'), encoding='utf-8', newline='') as f:
    page = f.read()
ver = re.search(r"const VER='([^']+)'", page).group(1)
libs = ''
for tag, folder, name in (('pl', VENDOR, 'pdf.min.mjs'), ('pw', VENDOR, 'pdf.worker.min.mjs'), ('pf', PDFLIB, 'pdf-lib.min.js')):
    with open(os.path.join(folder, name), 'rb') as f:
        libs += f'<script type="text/plain" id="{tag}">' + base64.b64encode(f.read()).decode() + '</script>\n'
assert page.count('<!--LIBS-->\n') == 1
IDFMT = os.path.join(ROOT, '..', 'brand', 'js', 'idfmt.js')   # the Cable ID formats, shared with Test Times / OTDR Trace Tools
with open(IDFMT, encoding='utf-8', newline='') as f:
    fmt_js = f.read().rstrip() + '\n'
assert page.count('/*IDFMT*/') == 1 and '</script' not in fmt_js
page = page.replace('/*IDFMT*/', fmt_js)
out = os.path.join(ROOT, f'Test_Times_by_Fiber_Count_v{ver}.html')
for old in glob.glob(os.path.join(ROOT, 'Test_Times_by_Fiber_Count_v*.html')):
    os.remove(old)
with open(out, 'w', encoding='utf-8', newline='') as f:
    f.write(page.replace('<!--LIBS-->\n', libs))
print('Built', os.path.basename(out))
