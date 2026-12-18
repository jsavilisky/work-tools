#!/usr/bin/env python3
"""Builds the two Trace to PDF programs from src/.  Run:  python3 trace-pdf/build.py   (needs only Python 3)
   Trace_to_PDF_v1.0.html            my own clean layout
   Trace_to_PDF_EXFO_Look_v1.0.html  the layout of the EXFO instrument's own PDF report (without the EXFO logo)
Both read .sor and .trc files and save a PDF next to each one.  The page is src/app.src.html (the shared Tabby look is rewritten into it
by tools/brand.py); the program is src/app.js; the trace reader is src/reader.js on top of the OTDR reader that OTDR Trace Tools carries;
the PDF layouts are src/pdfmake.js.  Libraries: pdf.js is the one in ../file-toolkit/src/vendor/, pdf-lib the one in ../office-tools/source/lib/."""
import base64, glob, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(ROOT, '..', 'file-toolkit', 'src', 'vendor')
PDFLIB = os.path.join(ROOT, '..', 'office-tools', 'source', 'lib')
# file name, title shown in the program, version, layout.  Change the version here when a program changes.
PROGRAMS = [
    ('Trace_to_PDF', 'Trace to PDF', '1.0', 'clean'),
    ('Trace_to_PDF_EXFO_Look', 'Trace to PDF (EXFO Look)', '1.0', 'exfo'),
]

def rd(*p):
    with open(os.path.join(ROOT, *p), encoding='utf-8', newline='') as f:
        return f.read()

page = rd('src', 'app.src.html')
libs = ''
for tag, folder, name in (('pl', VENDOR, 'pdf.min.mjs'), ('pw', VENDOR, 'pdf.worker.min.mjs'), ('pf', PDFLIB, 'pdf-lib.min.js')):
    with open(os.path.join(folder, name), 'rb') as f:
        libs += f'<script type="text/plain" id="{tag}">' + base64.b64encode(f.read()).decode() + '</script>\n'
assert page.count('<!--LIBS-->\n') == 1

# the OTDR reader: the block between "const OTDR=(()=>{" and "return api})();" of OTDR Trace Tools
otdr_src = rd('..', 'otdr-trace-tools', 'src', 'otdr.src.html')
a = otdr_src.index('const OTDR=(()=>{')
z = otdr_src.index('return api})();', a) + len('return api})();')
otdr = otdr_src[a:z]
parts = {'/*OTDR*/': otdr + '\n', '/*READER*/': rd('src', 'reader.js').rstrip() + '\n', '/*PDFMAKE*/': rd('src', 'pdfmake.js').rstrip() + '\n',
         '/*INFO*/': rd('src', 'info.js').rstrip() + '\n', '/*APP*/': rd('src', 'app.js').rstrip() + '\n'}
for k, v in parts.items():
    assert page.count(k + '\n') == 1 and '</script' not in v, k
    page = page.replace(k + '\n', v)
assert page.count('/*tt:js*/') == 1

for fname, title, ver, style in PROGRAMS:
    out = os.path.join(ROOT, f'{fname}_v{ver}.html')
    for old in glob.glob(os.path.join(ROOT, fname + '_v*.html')):
        os.remove(old)
    html = page.replace('<!--LIBS-->\n', libs).replace('%%TITLE%%', title).replace('%%VER%%', ver).replace('%%STYLE%%', style)
    assert '%%' not in html
    with open(out, 'w', encoding='utf-8', newline='') as f:
        f.write(html)
    print('Built', os.path.basename(out))
