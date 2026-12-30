#!/usr/bin/env python3
"""build_hubs.py v1.1 - builds the combined pages (EXFO Tools, Folder Tools, File Tools, Bid Tools, Work Tools).

Each combined page is one .html file: a small page with a row of tabs, and the existing programs inside it.
The programs are not rewritten.  Each one is copied in as it is (the newest version found in its folder),
with a few lines of style added that hide its own title bar and tab row, because the page has its own.

    python3 hubs/build_hubs.py             build every page into hubs/programs/
    python3 hubs/build_hubs.py --check     change nothing; exit 1 if a page is out of date
    python3 hubs/build_hubs.py --relock    accept a change that keeps the same page version (only before a release)

What is inside a page is recorded in hubs/parts.lock.json.  If a program inside a page changed (or the page
itself did) and the page's version in hubs.json is still the same, the build stops and asks for a new
version number.  Needs only Python 3."""
import hashlib, json, os, re, sys
sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import brand  # noqa: E402  (newest(), the same way brand.py finds the newest program)

MANIFEST = HERE + '/hubs.json'
SHELL = HERE + '/src/shell.src.html'
LOCK = HERE + '/parts.lock.json'
OUT = HERE + '/programs'

def rd(p): return open(p, encoding='utf-8').read()
def sha(s): return hashlib.sha256(s.encode('utf-8')).hexdigest()[:16]

def js_string(s):
    """a JavaScript string literal that is safe inside a <script> element"""
    return json.dumps(s).replace('</', '<\\/').replace('<!--', '<\\!--')

def part_file(pattern):
    found = brand.newest(pattern)
    if len(found) != 1: sys.exit('ERROR: %r matches %d programs, expected 1' % (pattern, len(found)))
    return found[0]

def version_of(path):
    m = re.search(r'_v(\d+(?:\.\d+)*)\.html$', path)
    return m.group(1) if m else '?'

def prepare_part(key, spec):
    path = part_file(spec['glob'])
    html = rd(path)
    for old, new in spec.get('patch', []):
        if html.count(old) != 1: sys.exit('ERROR: %s: patch text %r found %d times (expected 1)' % (os.path.basename(path), old, html.count(old)))
        html = html.replace(old, new)
    style = '<style id="hub-hide">' + spec['css'] + '</style>'
    if html.count('</head>') != 1: sys.exit('ERROR: %s has no single </head>' % os.path.basename(path))
    html = html.replace('</head>', style + '</head>')
    return path, html

def build(hub_id, hub, lock):
    parts, scripts, meta, cfg_parts = {}, ['<script>var PARTS={};</script>'], [], {}
    lock_parts = {}
    glue = None
    if 'glue' in hub:   # a small script this page needs before its programs start (only some pages have one)
        glue = rd(ROOT + '/' + hub['glue'])
        scripts.append('<script>' + glue.replace('</', '<\\/') + '</script>')
    for key, spec in hub['parts'].items():
        path, html = prepare_part(key, spec)
        parts[key] = html
        ver = version_of(path)
        cfg_parts[key] = {'name': spec['name'], 'version': ver}
        lock_parts[key] = {'file': os.path.basename(path), 'sha': sha(html)}
        meta.append('%s %s' % (spec['name'], ver))
        scripts.append('<script>PARTS[%s]=%s;</script>' % (js_string(key), js_string(html)))
    cfg = {'title': hub['title'], 'version': hub['version'], 'sub': hub['sub'], 'groups': hub['groups'], 'parts': cfg_parts}
    if 'about' in hub: cfg['about'] = hub['about']
    if 'tops' in hub:   # a page with headings above the sections (Work Tools): every section names the heading it belongs to
        cfg['tops'] = hub['tops']
        top_ids = [t['id'] for t in hub['tops']]
        for g in hub['groups']:
            if g.get('top') not in top_ids: sys.exit('ERROR: %s: section %r has no valid "top"' % (hub_id, g['name']))
    for g in hub['groups']:
        for t in g['tabs']:
            if t['part'] not in hub['parts']: sys.exit('ERROR: tab %r uses unknown part %r' % (t['id'], t['part']))
    ids = [t['id'] for g in hub['groups'] for t in g['tabs']]
    if len(set(ids)) != len(ids) or 'about' in ids: sys.exit('ERROR: %s: tab ids must be unique and not "about"' % hub_id)
    shell = rd(ROOT + '/' + hub['shell'] if 'shell' in hub else SHELL)   # most pages use the tab-row shell; a page can name its own
    rep = {'@@TITLE@@': hub['title'], '@@VER@@': hub['version'], '@@SUB@@': hub['sub'], '@@HUBID@@': hub_id,
           '@@PARTSMETA@@': '; '.join(meta),
           '@@CFG@@': json.dumps(cfg).replace('</', '<\\/'),
           '@@PARTSCRIPTS@@': '\n'.join(scripts)}
    out = shell
    for k, v in rep.items(): out = out.replace(k, v)
    if '@@' in re.sub(r'<script>PARTS\[.*?</script>', '', out, flags=re.S): sys.exit('ERROR: a placeholder was left in the page')
    name = '%s_v%s.html' % (hub['file'], hub['version'])
    lk = {'version': hub['version'], 'shell': sha(shell), 'tabs': sha(json.dumps(hub['groups'], sort_keys=True)), 'parts': lock_parts}
    if glue is not None: lk['glue'] = sha(glue)
    if 'tops' in hub: lk['tops'] = sha(json.dumps(hub['tops'], sort_keys=True))
    return name, out, lk

def main():
    args = sys.argv[1:]
    check, relock = '--check' in args, '--relock' in args
    manifest = json.loads(rd(MANIFEST))
    old = json.loads(rd(LOCK)) if os.path.exists(LOCK) else {}
    new_lock, bad = {}, 0
    os.makedirs(OUT, exist_ok=True)
    for hub_id, hub in manifest.items():
        name, text, lk = build(hub_id, hub, old)
        new_lock[hub_id] = lk
        prev = old.get(hub_id)
        if prev and prev['version'] == lk['version'] and prev != lk and not relock:
            print('STOP: %s changed (a program inside it, the tabs or the page itself) but its version is still %s.' % (hub['title'], lk['version']))
            print('      Raise "version" for %s in hubs/hubs.json, then build again.' % hub_id)
            bad += 1; continue
        path = OUT + '/' + name
        if check:
            if not os.path.exists(path) or rd(path) != text: print('OUT OF DATE', os.path.relpath(path, ROOT)); bad += 1
            continue
        open(path, 'w', encoding='utf-8', newline='\n').write(text)
        print('built %s  (%d KB)' % (os.path.relpath(path, ROOT), len(text.encode('utf-8')) // 1024))
        # an older version of the same page moves to retired/hubs/ (unless hubs.json lists it under "keep")
        for f in os.listdir(OUT):
            m = re.match(r'^(.*)_v(\d+(?:\.\d+)*)\.html$', f)
            if m and m.group(1) == hub['file'] and f != name and m.group(2) not in hub.get('keep', []):   # "keep": versions that stay in place next to the newest (the first version of Bid Tools)
                os.makedirs(ROOT + '/retired/hubs', exist_ok=True)
                os.replace(OUT + '/' + f, ROOT + '/retired/hubs/' + f); print('  retired', f)
    if bad: sys.exit(1)
    if check: print('hubs check: OK'); return
    open(LOCK, 'w', encoding='utf-8', newline='\n').write(json.dumps(new_lock, indent=1, sort_keys=True) + '\n')

if __name__ == '__main__': main()
