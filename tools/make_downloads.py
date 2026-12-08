"""Rebuild the downloads folder from the current program files.  Version 1.9
Run from the repository folder:  py tools\\make_downloads.py   (Windows)
Afterwards, update the links in README.md if any version number changed.
"""
import glob
import os
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRIVE = os.path.join(REPO, "file-toolkit", "dist", "thumb-drive", "FileToolkit")
PROGRAMS = os.path.join(DRIVE, "Programs")
OFFICE = os.path.join(REPO, "office-tools", "programs")
FOLDER = os.path.join(REPO, "folder-tools", "programs")
EXFO = os.path.join(REPO, "exfo-tools", "programs")
CABLE = os.path.join(REPO, "cable-scan-log", "programs")
CABLE_MOBILE = os.path.join(CABLE, "mobile")
OTDR = os.path.join(REPO, "otdr-trace-tools")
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


def html_files(folder):
    found = sorted(glob.glob(os.path.join(folder, "*.html")))
    if not found:
        raise SystemExit("No programs found in " + folder)
    return found


def main():
    os.makedirs(os.path.join(OUT, "single"), exist_ok=True)
    for old in glob.glob(os.path.join(OUT, "*.zip")) + glob.glob(os.path.join(OUT, "single", "*.zip")):
        os.remove(old)

    drive = [(p, "FileToolkit/" + os.path.basename(p)) for p in html_files(DRIVE)]
    drive += [(p, "FileToolkit/Programs/" + os.path.basename(p)) for p in html_files(PROGRAMS)]
    # the report and trace tools are their own program, so the drive set carries it too
    drive += [(p, "FileToolkit/Programs/" + os.path.basename(p)) for p in html_files(OTDR)]
    drive.append((None, "FileToolkit/Data/"))
    write_zip(os.path.join(OUT, "File-Toolkit-ThumbDrive_v2.1.zip"), drive)

    all_in_one = os.path.join(REPO, "file-toolkit", "dist", "FileToolkit_v2.1.html")
    write_zip(os.path.join(OUT, "File-Toolkit-AllInOne_v2.1.zip"),
              [(all_in_one, os.path.basename(all_in_one))])

    write_zip(os.path.join(OUT, "Office-Tools_v2.0.zip"),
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
    write_zip(os.path.join(OUT, "Cable-Scan-Log-Mobile_v1.2.zip"), mobile)

    for p in html_files(OFFICE) + html_files(FOLDER) + html_files(EXFO) + html_files(OTDR) + html_files(CABLE) + html_files(CABLE_MOBILE):
        name = os.path.basename(p)
        write_zip(os.path.join(OUT, "single", name[:-5] + ".zip"), [(p, name)])
    print("Downloads rebuilt in", OUT)


if __name__ == "__main__":
    main()
