#!/usr/bin/env python3
"""Builds every program into dist/. Run from the repo root:  python3 build.py
Needs only Python 3. The PDF/Excel libraries are vendored in src/vendor/."""
import base64, os, shutil, sys
ROOT = os.path.dirname(os.path.abspath(__file__)); SRC = ROOT + '/src'; DIST = ROOT + '/dist'
# ---- version numbers: bump the number of whatever you changed, then rebuild ----
RELEASE = '1.0'   # the number on the whole bundle; bump it whenever any program changes
VERSIONS = {'FileToolkit': '1.0', 'Launcher': '1.0', 'KitBuilder': '1.0'}
DEFAULT_TOOL_VERSION = '1.0'
VERSIONS_TOOLS = {}   # e.g. {'splitbatches': '1.1'} to give one tool its own number
# id, display name, file base name, libraries (0 none, 1 PDF+Excel libraries, 2 Excel library only)
TOOLS = [('smart','Smart Organizer','SmartOrganizer',0),('flist','Folder Name List','FolderNameList',0),('nopdf','No-PDF Check','NoPDFCheck',0),
 ('flat','Flatten Folders','FlattenFolders',0),('split','Split into Batches','SplitIntoBatches',0),('rename','Bulk Renamer','BulkRenamer',0),
 ('pdfread','PDF Reader / Export','PDFReaderExport',1),('pdfname','PDF Rename by Fields','PDFRenameByFields',1),('pdfcol','PDF Collector','PDFCollector',0),
 ('cv','Copy and Verify','CopyAndVerify',0),('cmp','Compare Two Folders','CompareTwoFolders',0),('merge','Merge Folders','MergeFolders',0),
 ('pull','Pull by List','PullByList',0),('size','Folder Size Report','FolderSizeReport',0),('empty','Empty Folder Cleaner','EmptyFolderCleaner',0),
 ('xlmatch','Excel Match','ExcelMatch',2),('dupes','Duplicate Finder','DuplicateFinder',0),('inv','Inventory Export','InventoryExport',2),
 ('orglist','Organize by List','OrganizeByList',0),('namechk','Name Pattern Checker','NamePatternChecker',0)]
def rd(p): return open(p, encoding='utf-8').read()
def lib(i, f): return f'<script type="text/plain" id="{i}">' + base64.b64encode(open(f'{SRC}/vendor/{f}', 'rb').read()).decode() + '</script>\n'
PL, PW, JZ = lib('pl','pdf.min.mjs'), lib('pw','pdf.worker.min.mjs'), lib('jz','jszip.min.js')
def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w', encoding='utf-8').write(text)
shutil.rmtree(DIST, ignore_errors=True)
tk = rd(SRC + '/toolkit.src.html'); css = rd(SRC + '/common.css'); out = []
# all-in-one toolkit
v = VERSIONS['FileToolkit']; h = tk.replace('__VER__', v).replace('__PROG__', 'File Toolkit')
h = h.replace('<title>File Toolkit</title>', f'<title>File Toolkit v{v}</title>').replace('<h1>File Toolkit</h1>', f'<h1>File Toolkit <span class="ver">v{v}</span></h1>')
h = h.replace('<script>', PL + PW + JZ + '<script>', 1); put(f'{DIST}/FileToolkit_v{v}.html', h); out.append(f'FileToolkit_v{v}.html')
# single-tool programs, laid out as a ready-to-copy thumb-drive folder
D = DIST + '/thumb-drive/FileToolkit'
for k, name, base, libs in TOOLS:
    v = VERSIONS_TOOLS.get(base.lower(), DEFAULT_TOOL_VERSION); h = tk.replace('__VER__', v).replace('__PROG__', name)
    h = h.replace('<title>File Toolkit</title>', f'<title>{name} v{v}</title>')
    pre = {0: '', 1: PL + PW + JZ, 2: JZ}[libs] + f"<script>window.ONLY='{k}'</script>\n"
    h = h.replace('<script>', pre + '<script>', 1); put(f'{D}/Programs/{base}_v{v}.html', h); out.append(f'{base}_v{v}.html')
# launcher and kit builder
v = VERSIONS['Launcher']; put(f'{D}/Launcher_v{v}.html', rd(SRC + '/launcher.src.html').replace('/*CSS*/', css).replace('__VER__', v)); out.append(f'Launcher_v{v}.html')
v = VERSIONS['KitBuilder']; kit = base64.b64encode(rd(SRC + '/kit.tpl.html').encode()).decode()
put(f'{D}/KitBuilder_v{v}.html', rd(SRC + '/kitbuilder.src.html').replace('/*CSS*/', css).replace('/*KIT64*/', f"const KIT64='{kit}';").replace('__VER__', v)); out.append(f'KitBuilder_v{v}.html')
put(D + '/Data/.gitkeep', '')
put(DIST + '/VERSIONS.txt', f'File Toolkit release {RELEASE}\nPrograms and their current versions (built by build.py)\n\n' + '\n'.join(sorted(out)) + '\n')
print('Built', len(out), 'programs into dist/'); [print('  ', o) for o in out]
