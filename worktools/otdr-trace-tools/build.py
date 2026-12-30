#!/usr/bin/env python3
"""Builds Work Tools' own OTDR Trace Tools from src/otdr.src.html.  Run:  python3 worktools/otdr-trace-tools/build.py   (needs only Python 3)
This is a copy of otdr-trace-tools/ (2.14) that only Work Tools uses; the other pages keep building from otdr-trace-tools/ and are not affected by anything here.
The PDF reader and zip libraries are the ones kept in ../../file-toolkit/src/vendor/; pdf-lib (to write PDFs) is the one in ../../office-tools/source/lib/."""
import base64, glob, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(ROOT))
VENDOR = os.path.join(REPO, 'file-toolkit', 'src', 'vendor')
with open(os.path.join(ROOT, 'src', 'otdr.src.html'), encoding='utf-8', newline='') as f:
    page = f.read()
ver = re.search(r"const VER='([^']+)'", page).group(1)
libs = ''
PDFLIB = os.path.join(REPO, 'office-tools', 'source', 'lib')   # pdf-lib writes the joined PDFs
for tag, name in (('pl', 'pdf.min.mjs'), ('pw', 'pdf.worker.min.mjs'), ('jz', 'jszip.min.js'), ('pf', 'pdf-lib.min.js')):
    with open(os.path.join(PDFLIB if tag == 'pf' else VENDOR, name), 'rb') as f:
        libs += f'<script type="text/plain" id="{tag}">' + base64.b64encode(f.read()).decode() + '</script>\n'
assert page.count('<!--LIBS-->\n') == 1
IDFMT = os.path.join(REPO, 'brand', 'js', 'idfmt.js')   # the Cable ID formats, shared with Test Times / OTDR Trace Tools
with open(IDFMT, encoding='utf-8', newline='') as f:
    fmt_js = f.read().rstrip() + '\n'
assert page.count('/*IDFMT*/') == 1 and '</script' not in fmt_js
page = page.replace('/*IDFMT*/', fmt_js)
with open(os.path.join(ROOT, 'src', 'info.js'), encoding='utf-8', newline='') as f:      # the "i" explanations
    info_js = f.read().rstrip() + '\n'
assert page.count('/*INFO*/') == 1 and '</script' not in info_js
page = page.replace('/*INFO*/', info_js)
out = os.path.join(ROOT, f'OTDR_Trace_Tools_v{ver}.html')
for old in glob.glob(os.path.join(ROOT, 'OTDR_Trace_Tools_v*.html')):
    os.remove(old)
with open(out, 'w', encoding='utf-8', newline='') as f:
    f.write(page.replace('<!--LIBS-->\n', libs))
print('Built', os.path.basename(out))
