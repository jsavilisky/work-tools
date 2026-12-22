"""Build the tools page (index.html) and the program tables in README.md from the files in this repository.  Version 1.2
Run from the repository folder:  py tools\\make_index.py   (Windows)

index.html is the page at https://jsavilisky.github.io/work-tools/ . Each program is a row: name, then
"Open in browser" (opens in a new tab) beside "Download", then what it does.

The newest version of each program is found from the file names, so a new release never leaves a broken link.

"Open in browser" goes to a permanent address that never carries a version number (for example
open/file-toolkit/).  The page at that address is a full copy of the newest versioned file, so a bookmark keeps
working and the program updates itself behind it.  This script makes those copies and, with --check, proves
each one is identical to the newest versioned file.  (The phone app has its own permanent address,
cable-scan-log/programs/mobile/, kept by make_downloads.py.  The desktop Cable Scan Log sits in
cable-scan-log/programs/ because it reads the template list from the mobile/templates/ folder beside it.)
Run this after tools\\make_downloads.py whenever a program is added or its version changes.
To add a program, add one entry to TOOLS below.

  --check   change nothing; stop with an error if index.html or the README tables are out of date,
            a linked file is missing, or a program and its zip have different versions
"""
import glob
import html
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://jsavilisky.github.io/work-tools/"
PAGE_VERSION = "1.2"

# web: the versioned program file (a pattern, newest version wins).  fixed: the permanent address it is copied to.
# zip: the download.
# extra: optional second download, as (label, pattern).
TOOLS = [
    dict(name="EXFO Tools",
         web="hubs/programs/EXFO_Tools_v*.html",
         fixed="open/exfo-tools/",
         zip="downloads/single/EXFO_Tools_v*.zip",
         desc="All in one page: sort, join, read and rename OTDR traces and PDFs, make a PDF from each trace file, build the EXFO Exchange job file, and check a folder against a list."),
    dict(name="Folder Tools",
         web="hubs/programs/Folder_Tools_v*.html",
         fixed="open/folder-tools/",
         zip="downloads/single/Folder_Tools_v*.zip",
         desc="All in one page: organize, gather, copy and compare, rename, split, report on and check folders, find byte-for-byte duplicates, and make date folders."),
    dict(name="File Tools",
         web="hubs/programs/File_Tools_v*.html",
         fixed="open/file-tools/",
         zip="downloads/single/File_Tools_v*.zip",
         desc="All in one page: Excel Match, compare two lists, Excel Cleanup, workbook and PDF merge and split, and Label Maker."),
    dict(name="File Toolkit",
         web="file-toolkit/dist/FileToolkit_v*.html",
         fixed="open/file-toolkit/",
         zip="downloads/File-Toolkit-AllInOne_v*.zip",
         desc="Organize, copy, check, rename and match files and folders, as tabs in one program. Every tab that shows a preview can save it as Excel, CSV or text."),
    dict(name="OTDR Trace Tools",
         web="otdr-trace-tools/OTDR_Trace_Tools_v*.html",
         fixed="open/otdr-trace-tools/",
         zip="downloads/single/OTDR_Trace_Tools_v*.zip",
         desc="Sort .sor, .trc and PDF reports by cable ID, join a cable's PDFs into one file, read their fields into Excel or CSV, and rename them."),
    dict(name="Test Times by Fiber Count",
         web="test-times/Test_Times_by_Fiber_Count_v*.html",
         fixed="open/test-times/",
         zip="downloads/single/Test_Times_by_Fiber_Count_v*.zip",
         desc="Read the test PDFs and see how long a cable takes, by fiber count: the time to do a cable, the minutes per connector and the time from one cable to the next. One test unit or all. Saves Excel, CSV, text or PDF."),
    dict(name="Job Bid Calculator",
         web="bid-calculator/Job_Bid_Calculator_v*.html",
         fixed="open/job-bid-calculator/",
         zip="downloads/single/Job_Bid_Calculator_v*.zip",
         desc="Turn the Test Times memory file into hours and days for a bid: a rate table by fiber count, and a job calculator with breaks, lunch, setup, tear down and plus-or-minus percent boxes. The working is shown so you can check it by hand. Version 1.1 added a big Start here button, saving and reopening a bid (it keeps the rates the bid was made with), a PDF or Excel bid sheet, and a company settings file. Version 1.2 says how many cables the rate table really uses and warns when that is a small part of them."),
    # kept on the page next to the newest version until you say to remove it (see retired/README.md for how a version is retired)
    dict(name="Job Bid Calculator, first version",
         web="bid-calculator/Job_Bid_Calculator_v1.0.html",
         fixed="open/job-bid-calculator-1-0/",
         zip="downloads/single/Job_Bid_Calculator_v1.0.zip",
         desc="Round 1 of the Job Bid Calculator, kept here beside the newest version until you say to remove it: the rate table by fiber count and the job calculator, without saving a bid or the bid sheet."),
    dict(name="Trace to PDF",
         web="trace-pdf/Trace_to_PDF_v*.html",
         fixed="open/trace-to-pdf/",
         zip="downloads/single/Trace_to_PDF_v*.zip",
         desc="Make a PDF report from every .sor and .trc trace file in a folder, saved next to the trace file. Laid out like the report the EXFO instrument makes (without the EXFO logo): the graph, event table, Pass or Fail and the test details."),
    dict(name="EXFO Exchange Job Builder",
         web="exfo-tools/programs/EXFO_Exchange_Job_Builder_v*.html",
         fixed="open/exfo-job-builder/",
         zip="downloads/single/EXFO_Exchange_Job_Builder_v*.zip",
         desc="Build the job file EXFO Exchange imports: jobs, cables, connectors, fibers and test types. Saves Excel and CSV."),
    dict(name="List Compare",
         web="office-tools/programs/List_Compare_v*.html",
         fixed="open/list-compare/",
         zip="downloads/single/List_Compare_v*.zip",
         desc="Compare two lists, or check a list of IDs against the files in a folder."),
    dict(name="Excel Cleanup",
         web="office-tools/programs/Excel_Cleanup_v*.html",
         fixed="open/excel-cleanup/",
         zip="downloads/single/Excel_Cleanup_v*.zip",
         desc="Trim, fix case, remove duplicates, and split or combine columns."),
    dict(name="Workbook Merge and Split",
         web="office-tools/programs/Workbook_Merge_and_Split_v*.html",
         fixed="open/workbook-merge-split/",
         zip="downloads/single/Workbook_Merge_and_Split_v*.zip",
         desc="Combine many workbooks into one, or cut one sheet into many files."),
    dict(name="PDF Merge and Split",
         web="office-tools/programs/PDF_Merge_and_Split_v*.html",
         fixed="open/pdf-merge-split/",
         zip="downloads/single/PDF_Merge_and_Split_v*.zip",
         desc="Join PDFs into packets, or cut one apart by page."),
    dict(name="Label Maker",
         web="office-tools/programs/Label_Maker_v*.html",
         fixed="open/label-maker/",
         zip="downloads/single/Label_Maker_v*.zip",
         desc="Print labels with barcodes or QR codes from an Excel list, on label sheets, label rolls or plain paper."),
    dict(name="Date Folder Creator",
         web="folder-tools/programs/Date_Folder_Creator_v*.html",
         fixed="open/date-folder-creator/",
         zip="downloads/single/Date_Folder_Creator_v*.zip",
         desc="Make year, month, week and day folders for a date range, in any mix."),
    dict(name="Duplicate Finder",
         web="folder-tools/programs/Duplicate_Finder_v*.html",
         fixed="open/duplicate-finder/",
         zip="downloads/single/Duplicate_Finder_v*.zip",
         desc="Find files that are identical byte for byte, save the list, and set the extras aside. A .pdf, a .trc and a .sor with the same information count as different files."),
    dict(name="Cable Scan Log",
         web="cable-scan-log/programs/Cable_Scan_Log_v*.html",
         fixed="cable-scan-log/programs/",
         zip="downloads/single/Cable_Scan_Log_v*.zip",
         desc="Barcode-scanner log for cables worked on (cable ID, S/N, fiber length and count) on one shared computer. Saves Excel or CSV, imports the CSV files others send, and can send the log by email."),
    dict(name="Cable Scan Log Mobile",
         web="cable-scan-log/programs/mobile/",  # fixed address, never changes
         web_version="cable-scan-log/programs/mobile/Cable_Scan_Log_Mobile_v*.html",
         zip="downloads/single/Cable_Scan_Log_Mobile_v*.zip",
         extra=("Folder version with the templates", "downloads/Cable-Scan-Log-Mobile_v*.zip"),
         desc="The same log for iPhone and Android. Works with no signal once it has been opened. Add it to the Home screen before the first scan."),
]

SETS = [
    dict(name="File Toolkit thumb drive",
         zip="downloads/File-Toolkit-ThumbDrive_v*.zip",
         desc="The Launcher menu, File Toolkit and OTDR Trace Tools, ready to copy to a drive."),
    dict(name="Office tools",
         zip="downloads/Office-Tools_v*.zip",
         desc="List Compare, Excel Cleanup, Workbook Merge and Split, PDF Merge and Split, Label Maker, and Test Time Averages."),
]

# Fiber color code, in order (blue, orange, green, brown, slate, white, red, black, yellow, violet, rose, aqua).
# Each row gets the next color on its left edge, like fibers in a 12-fiber ribbon.
FIBER = ["#1f6fd1", "#f28c28", "#2e9e4f", "#8b5a2b", "#708090", "#f4f4f4",
         "#d6322b", "#1b1b1b", "#f2c811", "#8a4fbf", "#f08ca8", "#2bc4c4"]

VER = re.compile(r"_v(\d+(?:\.\d+)*)\.[A-Za-z]+$")


def newest(pattern):
    """(version text, path relative to the repository) of the highest version matching the pattern"""
    found = []
    for p in glob.glob(os.path.join(REPO, pattern)):
        m = VER.search(os.path.basename(p))
        if m:
            found.append((tuple(int(x) for x in m.group(1).split(".")), m.group(1), p))
    if not found:
        raise SystemExit("Nothing found for " + pattern)
    found.sort()
    return found[-1][1], os.path.relpath(found[-1][2], REPO).replace(os.sep, "/")


def resolve():
    """Fill in versions and paths. Returns (tools, sets, problems)."""
    problems, tools, sets = [], [], []
    for t in TOOLS:
        zver, zpath = newest(t["zip"])
        wver, wpath = newest(t.get("web_version", t["web"]))
        if t.get("fixed"):
            web = t["fixed"]
        elif t["web"].endswith("/"):
            web = t["web"]
        else:
            problems.append("%s has no permanent address (add fixed=...)" % t["name"])
            web = wpath
        if wver != zver:
            problems.append("%s: program is v%s but its zip is v%s" % (t["name"], wver, zver))
        r = dict(name=t["name"], ver=wver, web=web, zip=zpath, desc=t["desc"], extra=None,
                 copy=(wpath, t["fixed"] + "index.html") if t.get("fixed") else None)
        if t.get("extra"):
            ever, epath = newest(t["extra"][1])
            if ever != wver:
                problems.append("%s: program is v%s but %s is v%s" % (t["name"], wver, t["extra"][0], ever))
            r["extra"] = (t["extra"][0], epath)
        tools.append(r)
    for s in SETS:
        ver, path = newest(s["zip"])
        sets.append(dict(name=s["name"], ver=ver, zip=path, desc=s["desc"]))
    return tools, sets, problems


def exists_problems(tools, sets):
    out = []
    for r in tools:
        for rel in (r["web"], r["zip"]) + ((r["extra"][1],) if r["extra"] else ()):
            target = os.path.join(REPO, rel)
            if rel.endswith("/"):
                target = os.path.join(target, "index.html")
            if not os.path.isfile(target):
                out.append("missing: " + rel)
    for s in sets:
        if not os.path.isfile(os.path.join(REPO, s["zip"])):
            out.append("missing: " + s["zip"])
    return out


def read_bytes(path):
    try:
        with open(path, "rb") as f:
            return f.read()
    except IOError:
        return None


def copy_problems(tools):
    """the permanent-address pages that are missing or differ from the newest versioned file"""
    out = []
    for r in tools:
        if r["copy"]:
            src, dest = r["copy"]
            if read_bytes(os.path.join(REPO, dest)) != read_bytes(os.path.join(REPO, src)):
                out.append("%s is not a copy of %s (run tools/make_index.py)" % (dest, os.path.basename(src)))
    return out


def write_copies(tools):
    """make every permanent-address page an exact copy of the newest versioned file"""
    for r in tools:
        if r["copy"]:
            src, dest = r["copy"]
            data = read_bytes(os.path.join(REPO, src))
            if read_bytes(os.path.join(REPO, dest)) != data:
                os.makedirs(os.path.dirname(os.path.join(REPO, dest)), exist_ok=True)
                with open(os.path.join(REPO, dest), "wb") as f:
                    f.write(data)
                print("  permanent address: %s = %s" % (dest, os.path.basename(src)))


# ---------------------------------------------------------------- the web page
ICONS = """<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
<symbol id="i-open" viewBox="0 0 20 20"><path d="M11 3h6v6M17 3l-8 8M8 5H5a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2v-3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></symbol>
<symbol id="i-down" viewBox="0 0 20 20"><path d="M10 3v10M6 9l4 4 4-4M4 17h12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></symbol>
</svg>"""

CSS = """
:root{--bg:#f2f5f5;--panel:#fff;--ink:#12262e;--mute:#566972;--line:#d5dee1;--line-strong:#8aa0a8;
--accent:#0a5c73;--accent-ink:#fff;--accent-hover:#08485a;--tint:#e6eff1;--focus:#0a5c73}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0e181c;--panel:#15242a;--ink:#e7f0f2;--mute:#9db2ba;--line:#27393f;--line-strong:#4a6670;
--accent:#5cc3de;--accent-ink:#06242c;--accent-hover:#7bd0e6;--tint:#1d3037;--focus:#7bd0e6}}
:root[data-theme="dark"]{--bg:#0e181c;--panel:#15242a;--ink:#e7f0f2;--mute:#9db2ba;--line:#27393f;--line-strong:#4a6670;
--accent:#5cc3de;--accent-ink:#06242c;--accent-hover:#7bd0e6;--tint:#1d3037;--focus:#7bd0e6}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Segoe UI Variable Text","Segoe UI",system-ui,-apple-system,Roboto,"Helvetica Neue",Arial,sans-serif}
a{color:inherit}
.wrap{max-width:1120px;margin:0 auto;padding:40px 16px 56px}
h1{margin:0 0 8px;font-size:clamp(2rem,4.5vw,2.75rem);line-height:1.1;font-weight:650;letter-spacing:-.015em}
.lede{margin:0 0 32px;max-width:62ch;color:var(--mute);font-size:1.0625rem}
h2{margin:40px 0 12px;font-size:1.25rem;line-height:1.3;font-weight:650}
.sr{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
table{width:100%;border-collapse:collapse;table-layout:fixed;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden}
caption{text-align:left}
th{padding:12px 16px;text-align:left;font-size:.875rem;font-weight:600;color:var(--mute);border-bottom:1px solid var(--line)}
td{padding:16px;vertical-align:top;border-bottom:1px solid var(--line)}
tbody tr:last-child td{border-bottom:0}
col.c1{width:25%}col.c2{width:32%}col.c3{width:43%}
td.name{position:relative;padding-left:26px}
td.name::before{content:"";position:absolute;left:0;top:0;bottom:0;width:8px;background:var(--fib);box-shadow:inset 0 0 0 1px rgba(128,128,128,.35)}
.name a{font-size:1.0625rem;font-weight:650;text-decoration:none}
.name a:hover{text-decoration:underline;text-underline-offset:3px}
.name .t{font-size:1.0625rem;font-weight:650}
.ver{display:block;margin-top:2px;font-size:.875rem;color:var(--mute);font-variant-numeric:tabular-nums}
.act div{display:flex;flex-wrap:wrap;gap:8px;align-items:flex-start}
.act .alt{flex-basis:100%;font-size:.875rem;color:var(--mute);text-underline-offset:3px}
.btn{display:inline-flex;align-items:center;gap:8px;min-height:40px;padding:0 14px;border-radius:8px;font-size:.9375rem;font-weight:600;line-height:1.2;text-decoration:none;border:1.5px solid transparent;cursor:pointer}
.btn svg{width:18px;height:18px;flex:none}
.btn.open{background:var(--accent);color:var(--accent-ink)}
.btn.open:hover{background:var(--accent-hover)}
.btn.dl{background:transparent;color:var(--ink);border-color:var(--line-strong)}
.btn.dl:hover{background:var(--tint)}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.desc{font-size:.9688rem;max-width:62ch}
.phone{display:flex;gap:24px;align-items:center;flex-wrap:wrap;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:20px}
.phone img{width:150px;height:150px;border-radius:6px;background:#fff;padding:6px;flex:none}
.phone p{margin:0 0 8px;max-width:56ch}
.phone .addr{font-weight:600;overflow-wrap:anywhere}
.foot{margin-top:40px;padding-top:16px;border-top:1px solid var(--line);color:var(--mute);font-size:.875rem}
.foot p{margin:0 0 6px}
.foot a{text-underline-offset:3px}
@media (max-width:760px){
 .wrap{padding-top:28px}
 table,thead,tbody,tr,th,td{display:block}
 thead{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
 table{background:transparent;border:0;border-radius:0}
 tbody tr{position:relative;margin-bottom:12px;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden;padding:4px 0 8px}
 tbody tr:last-child{margin-bottom:0}
 td,tbody tr:last-child td{border:0;padding:8px 16px 8px 26px}
 td.name{position:static;padding-top:12px}
 .btn{min-height:44px}
 .phone{padding:16px}
}
"""


def e(s):
    return html.escape(s, quote=True)


def web_page(tools, sets):
    rows = []
    for i, r in enumerate(tools):
        fib = FIBER[i % len(FIBER)]
        new_tab = '<span class="sr"> (opens in a new tab)</span>'
        extra = ""
        if r["extra"]:
            extra = '<a class="alt" href="%s" download>%s</a>' % (e(r["extra"][1]), e(r["extra"][0]))
        rows.append(
            '<tr style="--fib:%s"><td class="name"><a href="%s" target="_blank" rel="noopener">%s%s</a>'
            '<span class="ver">Version %s</span></td>'
            '<td class="act"><div><a class="btn open" href="%s" target="_blank" rel="noopener">'
            '<svg aria-hidden="true"><use href="#i-open"/></svg>Open in browser%s</a>'
            '<a class="btn dl" href="%s" download><svg aria-hidden="true"><use href="#i-down"/></svg>Download</a>%s</div></td>'
            '<td class="desc">%s</td></tr>'
            % (fib, e(r["web"]), e(r["name"]), new_tab, e(r["ver"]), e(r["web"]), new_tab, e(r["zip"]), extra, e(r["desc"])))
    set_rows = []
    for i, s in enumerate(sets):
        fib = FIBER[(len(tools) + i) % len(FIBER)]
        set_rows.append(
            '<tr style="--fib:%s"><td class="name"><span class="t">%s</span><span class="ver">Version %s</span></td>'
            '<td class="act"><div><a class="btn dl" href="%s" download><svg aria-hidden="true"><use href="#i-down"/></svg>Download</a></div></td>'
            '<td class="desc">%s</td></tr>' % (fib, e(s["name"]), e(s["ver"]), e(s["zip"]), e(s["desc"])))
    head = ('<colgroup><col class="c1"><col class="c2"><col class="c3"></colgroup>'
            '<thead><tr><th scope="col">Program</th><th scope="col">Open or download</th><th scope="col">What it does</th></tr></thead>')
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="data:,">
<title>Work Tools</title>
<meta name="description" content="Programs for file, Excel, PDF and fiber test work. Open each one in your browser or download it.">
<style>%(css)s</style>
</head>
<body>
%(icons)s
<div class="wrap">
<header>
<h1>Work Tools</h1>
<p class="lede">Open a program right in your browser, or download it to keep. Everything runs on your own computer, and the files you pick are never uploaded. The folder programs need Chrome or Edge. The Open links keep the same address when a program is updated, so you can bookmark them.</p>
</header>
<main>
<section aria-labelledby="h-programs">
<h2 id="h-programs">Programs</h2>
<table>%(head)s<tbody>
%(rows)s
</tbody></table>
</section>
<section aria-labelledby="h-sets">
<h2 id="h-sets">Download a full set</h2>
<table>%(head)s<tbody>
%(set_rows)s
</tbody></table>
</section>
<section aria-labelledby="h-phone">
<h2 id="h-phone">Cable Scan Log on a phone</h2>
<div class="phone">
<img src="cable-scan-log/qr/Cable_Scan_Log_QR.png" alt="QR code for the Cable Scan Log phone address" width="150" height="150">
<div>
<p>Point the phone's camera at the code, or open this address on an iPhone, iPad or Android phone:</p>
<p class="addr">jsavilisky.github.io/work-tools/cable-scan-log/programs/mobile/</p>
<p>The address stays the same when the app is updated. Open it once with a signal and the phone keeps a copy that works with no signal.</p>
</div>
</div>
</section>
</main>
<footer class="foot">
<p>Instructions, test notes and older versions are in the <a href="https://github.com/jsavilisky/work-tools" target="_blank" rel="noopener">GitHub repository<span class="sr"> (opens in a new tab)</span></a>.</p>
<p>Page version %(ver)s. Built by tools/make_index.py.</p>
</footer>
</div>
</body>
</html>
""" % dict(css=CSS, icons=ICONS, head=head, rows="\n".join(rows), set_rows="\n".join(set_rows), ver=PAGE_VERSION)


# ---------------------------------------------------------------- the README tables
def readme_blocks(tools, sets):
    prog = ["| Program | Open or download | What it does |", "|---|---|---|"]
    for r in tools:
        links = "[Open in browser](%s) &nbsp; [Download](%s?raw=true)" % (SITE + r["web"], r["zip"])
        if r["extra"]:
            links += "<br>[%s](%s?raw=true)" % (r["extra"][0], r["extra"][1])
        prog.append("| **%s**<br>Version %s | %s | %s |" % (r["name"], r["ver"], links, r["desc"]))
    setb = ["| Full set | Download | What you get |", "|---|---|---|"]
    for s in sets:
        setb.append("| **%s**<br>Version %s | [Download](%s?raw=true) | %s |" % (s["name"], s["ver"], s["zip"], s["desc"]))
    return {"tools-table": "\n".join(prog), "tools-sets": "\n".join(setb)}


def patch_readme(text, blocks):
    for key, body in blocks.items():
        pat = re.compile(r"(<!-- %s:start -->\n).*?(\n<!-- %s:end -->)" % (key, key), re.S)
        if not pat.search(text):
            raise SystemExit("README.md has no <!-- %s:start --> ... <!-- %s:end --> markers" % (key, key))
        text = pat.sub(lambda m: m.group(1) + body + m.group(2), text)
    return text


def main():
    check = "--check" in sys.argv[1:]
    tools, sets, problems = resolve()
    if not check:
        write_copies(tools)
    problems += exists_problems(tools, sets)
    problems += copy_problems(tools)
    page = web_page(tools, sets)
    readme_path = os.path.join(REPO, "README.md")
    with open(readme_path, encoding="utf-8", newline="") as f:
        old_readme = f.read()
    new_readme = patch_readme(old_readme, readme_blocks(tools, sets))
    index_path = os.path.join(REPO, "index.html")
    old_page = ""
    if os.path.isfile(index_path):
        with open(index_path, encoding="utf-8", newline="") as f:
            old_page = f.read()
    if check:
        if old_page != page:
            problems.append("index.html is out of date (run tools/make_index.py)")
        if old_readme != new_readme:
            problems.append("README.md tables are out of date (run tools/make_index.py)")
        if problems:
            raise SystemExit("\n".join(problems))
        print("OK: index.html and the README tables match %d programs and %d full sets" % (len(tools), len(sets)))
        return
    if problems:
        print("Check these:\n  " + "\n  ".join(problems))
    with open(index_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    with open(readme_path, "w", encoding="utf-8", newline="") as f:
        f.write(new_readme)
    print("Wrote index.html and the README tables for %d programs and %d full sets" % (len(tools), len(sets)))
    for r in tools:
        print("  %-28s v%-5s %s" % (r["name"], r["ver"], r["web"]))


if __name__ == "__main__":
    main()
