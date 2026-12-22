#!/usr/bin/env python3
"""Builds Job Bid Calculator from src/bid.src.html.  Run:  python3 build.py   (needs only Python 3)
The version is the VER in the source.  Only the file of that version is written: an earlier version that was built before stays where it is,
so two versions can be on the tools page at the same time (move one to ../retired/ when it is no longer wanted).
The Cable ID formats are the shared ones in ../brand/js/idfmt.js.  The PDF writer (pdf-lib, for the bid sheet) is the one in ../office-tools/source/lib/ and is only
put in when the source has the <!--LIBS--> line."""
import base64, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
PDFLIB = os.path.join(ROOT, '..', 'office-tools', 'source', 'lib')
with open(os.path.join(ROOT, 'src', 'bid.src.html'), encoding='utf-8', newline='') as f:
    page = f.read()
ver = re.search(r"const VER='([^']+)'", page).group(1)
assert page.count('<title>Job Bid Calculator v' + ver + '</title>') == 1 and ('<span class="ver">v' + ver + '</span>') in page, 'the version in the title and the header must match VER'
if '<!--LIBS-->\n' in page:
    with open(os.path.join(PDFLIB, 'pdf-lib.min.js'), 'rb') as f:
        libs = '<script type="text/plain" id="pf">' + base64.b64encode(f.read()).decode() + '</script>\n'
    page = page.replace('<!--LIBS-->\n', libs)
IDFMT = os.path.join(ROOT, '..', 'brand', 'js', 'idfmt.js')
with open(IDFMT, encoding='utf-8', newline='') as f:
    fmt_js = f.read().rstrip() + '\n'
assert page.count('/*IDFMT*/') == 1 and '</script' not in fmt_js
page = page.replace('/*IDFMT*/', fmt_js)
out = os.path.join(ROOT, f'Job_Bid_Calculator_v{ver}.html')
with open(out, 'w', encoding='utf-8', newline='') as f:
    f.write(page)
print('Built', os.path.basename(out))
