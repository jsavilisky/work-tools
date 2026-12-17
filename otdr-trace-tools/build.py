#!/usr/bin/env python3
"""Builds OTDR Trace Tools from src/otdr.src.html.  Run:  python3 build.py   (needs only Python 3)
The PDF reader and zip libraries are the ones kept in ../file-toolkit/src/vendor/; pdf-lib (to write PDFs) is the one in ../office-tools/source/lib/."""
import base64, glob, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(ROOT, '..', 'file-toolkit', 'src', 'vendor')
with open(os.path.join(ROOT, 'src', 'otdr.src.html'), encoding='utf-8', newline='') as f:
    page = f.read()
ver = re.search(r"const VER='([^']+)'", page).group(1)
libs = ''
PDFLIB = os.path.join(ROOT, '..', 'office-tools', 'source', 'lib')   # pdf-lib writes the joined PDFs
for tag, name in (('pl', 'pdf.min.mjs'), ('pw', 'pdf.worker.min.mjs'), ('jz', 'jszip.min.js'), ('pf', 'pdf-lib.min.js')):
    with open(os.path.join(PDFLIB if tag == 'pf' else VENDOR, name), 'rb') as f:
        libs += f'<script type="text/plain" id="{tag}">' + base64.b64encode(f.read()).decode() + '</script>\n'
assert page.count('<!--LIBS-->\n') == 1
out = os.path.join(ROOT, f'OTDR_Trace_Tools_v{ver}.html')
for old in glob.glob(os.path.join(ROOT, 'OTDR_Trace_Tools_v*.html')):
    os.remove(old)
with open(out, 'w', encoding='utf-8', newline='') as f:
    f.write(page.replace('<!--LIBS-->\n', libs))
print('Built', os.path.basename(out))
