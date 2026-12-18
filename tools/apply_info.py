#!/usr/bin/env python3
"""apply_info.py - puts the "i" explanation texts into the two programs that are edited by hand (they have no build step):
    Date Folder Creator   <- folder-tools/info/date_folder_creator.js
    EXFO Exchange Job Builder <- exfo-tools/info/job_builder.js
The texts sit between /*tt:info*/ and /*/tt:info*/ in a <script> just before </body>. Run it again after editing a text file:
    python3 tools/apply_info.py          writes the newest version of each program
    python3 tools/apply_info.py --check  changes nothing; exit 1 if a program is out of date
The other programs take their texts (src/info.js) when they are built."""
import glob, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAIRS = [('folder-tools/programs/Date_Folder_Creator_v*.html', 'folder-tools/info/date_folder_creator.js'),
         ('exfo-tools/programs/EXFO_Exchange_Job_Builder_v*.html', 'exfo-tools/info/job_builder.js')]
A, Z = '<script id="tt-info">/*tt:info*/', '/*/tt:info*/</script>'
def vkey(p): return tuple(int(x) for x in re.search(r'_v([\d.]+)\.html$', p).group(1).split('.'))
def rd(p): return open(p, encoding='utf-8', newline='').read()
bad = 0
for pat, src in PAIRS:
    f = sorted(glob.glob(os.path.join(ROOT, pat)), key=vkey)[-1]
    h = rd(f); txt = rd(os.path.join(ROOT, src)).strip() + '\n'
    block = A + '\n' + txt + Z
    i = h.find(A)
    if i >= 0:
        j = h.index(Z, i) + len(Z); new = h[:i] + block + h[j:]
    else:
        assert h.count('</body>') == 1
        new = h.replace('</body>', block + '</body>')
    if 'Date_Folder_Creator' in f:       # the folder name style of each level gets an i (the text is in .lab)
        new = new.replace('<b>${label} folder</b>', '<b class="lab">${label} folder</b>')
    if new != h:
        if '--check' in sys.argv: print('OUT OF DATE', os.path.relpath(f, ROOT)); bad += 1
        else: open(f, 'w', encoding='utf-8', newline='').write(new); print('updated', os.path.relpath(f, ROOT))
sys.exit(1 if bad else 0)
