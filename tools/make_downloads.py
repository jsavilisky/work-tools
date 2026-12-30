"""Rebuild the downloads folder from the current program files, and keep the phone app's fixed address in step.  Version 2.7
Run from the repository folder:  py tools\\make_downloads.py   (Windows)
Afterwards, update the links in README.md if any version number changed.

The phone app is opened from one address that never changes (the folder cable-scan-log/programs/mobile/).
That works because programs/mobile/index.html is a copy of the newest Cable_Scan_Log_Mobile_v*.html.  Every run:
  1. copies the newest phone page to index.html,
  2. sets the version and a content stamp in sw.js, so phones see that sw.js changed and fetch the new page.
A program that a combined page (EXFO Tools, Folder Tools, File Tools, Bid Tools) has taken over gets no download of its own any more
(see UNLISTED in make_index.py).  Its file is still in the two full sets where it was, and in its combined page.
Other options:
  --fixed-only   do only that, build no zips
  --check        change nothing; stop with an error if the fixed address is out of step with the newest page
"""
import glob
import hashlib
import os
import re
import sys
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRIVE = os.path.join(REPO, "file-toolkit", "dist", "thumb-drive", "FileToolkit")
PROGRAMS = os.path.join(DRIVE, "Programs")
OFFICE = os.path.join(REPO, "office-tools", "programs")
HUBS = os.path.join(REPO, "hubs", "programs")
CABLE = os.path.join(REPO, "cable-scan-log", "programs")
CABLE_MOBILE = os.path.join(CABLE, "mobile")
OTDR = os.path.join(REPO, "otdr-trace-tools")
TIMES = os.path.join(REPO, "test-times")
OUT = os.path.join(REPO, "downloads")
STAMP = (2026, 1, 1, 0, 0, 0)  # fixed, so unchanged programs give identical zips


def write_zip(target, items):
    """items: list of (source file or None for an empty folder, name inside the zip)."""
    with zipfile.ZipFile(target, "w") as z:
        for source, name in items:
            info = zipfile.ZipInfo(name, STAMP)
            info.create_system = 3
            if source is None:
                info.external_attr = (0o40755 << 16) | 0x10
                z.writestr(info, b"")
                continue
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            with open(source, "rb") as f:
                z.writestr(info, f.read())


def vtuple(v):
    return tuple(int(x) for x in v.split("."))


def newest_version(folder, pattern):
    """highest version number in the names of the files matching pattern, e.g. ('FileToolkit_v*.html')"""
    found = []
    for p in glob.glob(os.path.join(folder, pattern)):
        m = re.search(r"_v(\d+(?:\.\d+)*)\.[A-Za-z]+$", os.path.basename(p))
        if m:
            found.append((vtuple(m.group(1)), m.group(1)))
    if not found:
        raise SystemExit("Nothing found for %s in %s" % (pattern, folder))
    return max(found)[1]


def release_number():
    """the File Toolkit bundle number, from file-toolkit/dist/VERSIONS.txt ("File Toolkit release 2.3")"""
    with open(os.path.join(REPO, "file-toolkit", "dist", "VERSIONS.txt"), encoding="utf-8") as f:
        m = re.search(r"release (\d+(?:\.\d+)*)", f.read())
    if not m:
        raise SystemExit("file-toolkit/dist/VERSIONS.txt has no release number")
    return m.group(1)


def html_files(folder):
    found = sorted(glob.glob(os.path.join(folder, "*.html")))
    if not found:
        raise SystemExit("No programs found in " + folder)
    return found


PHONE_PAGE = re.compile(r"Cable_Scan_Log_Mobile_v(\d+(?:\.\d+)*)\.html$")


def newest_phone_page():
    """(version text, path) of the highest Cable_Scan_Log_Mobile_v*.html"""
    found = []
    for p in glob.glob(os.path.join(CABLE_MOBILE, "*.html")):
        m = PHONE_PAGE.search(os.path.basename(p))
        if m:
            found.append((tuple(int(x) for x in m.group(1).split(".")), m.group(1), p))
    if not found:
        raise SystemExit("No Cable_Scan_Log_Mobile_v*.html found in " + CABLE_MOBILE)
    found.sort()
    return found[-1][1], found[-1][2]


def fixed_address(check_only=False):
    """Make programs/mobile/index.html and sw.js match the newest phone page (or, with check_only, just report)."""
    version, page = newest_phone_page()
    with open(page, "rb") as f:
        data = f.read()
    stamp = hashlib.sha256(data).hexdigest()[:8]
    index = os.path.join(CABLE_MOBILE, "index.html")
    sw_path = os.path.join(CABLE_MOBILE, "sw.js")
    with open(sw_path, "rb") as f:
        sw = f.read().decode("utf-8")
    new_sw = sw
    for pattern, text in ((r"var CACHE='csl-mobile-v[0-9.]+';", "var CACHE='csl-mobile-v%s';" % version),
                          (r"var BUILD='[0-9a-f]{8}';", "var BUILD='%s';" % stamp)):
        if len(re.findall(pattern, new_sw)) != 1:
            raise SystemExit("sw.js: could not find the line to update: " + pattern)
        new_sw = re.sub(pattern, text, new_sw)
    with open(os.path.join(CABLE_MOBILE, "manifest.webmanifest"), encoding="utf-8") as f:
        manifest = f.read()
    problems = []
    if not re.search(r'"start_url":\s*"\./"', manifest):
        problems.append("manifest.webmanifest: start_url is not \"./\" (the fixed address)")
    try:
        with open(index, "rb") as f:
            same = f.read() == data
    except IOError:
        same = False
    if not same:
        problems.append("index.html is not a copy of " + os.path.basename(page))
    if new_sw != sw:
        problems.append("sw.js does not carry version %s and stamp %s" % (version, stamp))
    if check_only:
        if problems:
            raise SystemExit("Fixed address is out of step:\n  " + "\n  ".join(problems) + "\nRun: py tools\\make_downloads.py --fixed-only")
        print("Fixed address OK: index.html = %s (version %s, stamp %s)" % (os.path.basename(page), version, stamp))
        return version
    with open(index, "wb") as f:
        f.write(data)
    with open(sw_path, "wb") as f:
        f.write(new_sw.encode("utf-8"))
    print("Fixed address: index.html = %s (version %s, stamp %s)" % (os.path.basename(page), version, stamp))
    return version


def main():
    if "--check" in sys.argv:
        fixed_address(check_only=True)
        return
    version = fixed_address()
    if "--fixed-only" in sys.argv:
        return
    os.makedirs(os.path.join(OUT, "single"), exist_ok=True)
    for old in glob.glob(os.path.join(OUT, "*.zip")) + glob.glob(os.path.join(OUT, "single", "*.zip")):
        os.remove(old)

    drive = [(p, "FileToolkit/" + os.path.basename(p)) for p in html_files(DRIVE)]
    drive += [(p, "FileToolkit/Programs/" + os.path.basename(p)) for p in html_files(PROGRAMS)]
    # the report and trace tools are their own program, so the drive set carries it too
    drive += [(p, "FileToolkit/Programs/" + os.path.basename(p)) for p in html_files(OTDR)]
    drive.append((None, "FileToolkit/Data/"))
    write_zip(os.path.join(OUT, "File-Toolkit-ThumbDrive_v%s.zip" % release_number()), drive)

    # the office set carries the highest version among its programs
    write_zip(os.path.join(OUT, "Office-Tools_v%s.zip" % newest_version(OFFICE, "*_v*.html")),
              [(p, "OfficeTools/" + os.path.basename(p)) for p in html_files(OFFICE)])

    # the phone version: the page, its install files and the templates folder, kept in the same layout
    mobile = []
    for root, _dirs, names in os.walk(CABLE_MOBILE):
        for n in sorted(names):
            full = os.path.join(root, n)
            mobile.append((full, "CableScanLogMobile/" + os.path.relpath(full, CABLE_MOBILE).replace(os.sep, "/")))
    mobile.sort(key=lambda x: x[1])
    if not mobile:
        raise SystemExit("No programs found in " + CABLE_MOBILE)
    write_zip(os.path.join(OUT, "Cable-Scan-Log-Mobile_v%s.zip" % version), mobile)

    # one download for each program on the tools page: the six combined pages (Work Tools Fast, Work, EXFO, Folder, File and Bid Tools), Test Times by Fiber Count, the Cable Scan Log.
    # Test Time Averages is in the Office tools set and keeps its own download; the five office programs that File Tools holds do not.
    office_own = [p for p in html_files(OFFICE) if os.path.basename(p).startswith("Test_Time_Averages_")]
    for p in html_files(HUBS) + office_own + html_files(TIMES) + html_files(CABLE) + html_files(CABLE_MOBILE):
        name = os.path.basename(p)
        if name == "index.html":
            continue  # the fixed-address copy of the phone app; its own versioned file already has a download
        write_zip(os.path.join(OUT, "single", name[:-5] + ".zip"), [(p, name)])
    print("Downloads rebuilt in", OUT)


if __name__ == "__main__":
    main()
