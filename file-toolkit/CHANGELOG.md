# Changelog

Version numbers are in the file name of every program, in its page title and header, and in every log it writes. `dist/VERSIONS.txt` lists the exact files of a build. How to bump them is in the README under *Versioning*.

## Release 1.1 (2026-12-01)

- Retired the standalone **PDF Reader / Export** and **PDF Rename by Fields** programs. Both jobs are now in [OTDR Trace Tools v2.0](../otdr-trace-tools/README.md). The old files are in [`retired/`](../retired/README.md).
- The thumb drive download includes OTDR Trace Tools.
- No program changed. The all-in-one (v1.0) still has both PDF tabs.
- Known problem noted: field tick boxes do not appear on the PDF Reader / Export tab.

## Release 1.0 (2026-11-27)

First versioned release. Every program is at **v1.0**.

Before this release the programs had no version numbers and were passed around as `FileToolkit.html`, `Launcher.html` and so on. From 1.0 onwards the version is part of the file name (`SplitIntoBatches_v1.0.html`), so an older and a newer copy can never be mistaken for each other.

### Programs in this release

- **File Toolkit v1.0** (all-in-one, 15 tools as tabs, plus About, Snarky How-To and Settings)
- **Single-tool programs v1.0** (20): Smart Organizer, Folder Name List, No-PDF Check, Flatten Folders, Split into Batches, Bulk Renamer, PDF Reader / Export, PDF Rename by Fields, PDF Collector, Copy and Verify, Compare Two Folders, Merge Folders, Pull by List, Folder Size Report, Empty Folder Cleaner, Excel Match, Duplicate Finder, Inventory Export, Organize by List, Name Pattern Checker
- **Launcher v1.0**
- **Kit Builder v1.0**

Excel Match, Duplicate Finder, Inventory Export, Organize by List and Name Pattern Checker are standalone only. They are waiting to be tested before they are added to the all-in-one.

### What changed in this release

- Version numbers added to all programs (file name, title, header, log header). Kits made with the Kit Builder carry a kit version that you type.
- Build is now one script, `build.py`, from the sources in `src/`. The libraries (pdf.js, JSZip) are vendored with their licences.
- Added `README.md`, `docs/TOOLS.md`, `THIRD_PARTY_NOTICES.md` and a test-data guide.
- Test-data readmes updated to the current tool names.

### History before 1.0 (unversioned builds)

Summarised from the order the work was done. These builds were never numbered.

1. The original single-purpose tools were merged into one tabbed program, with a side panel on the right of every tab holding that tool's how-to, and an About tab.
2. Added the extra file-organization tools: Smart Organizer (replacing the fixed-width organizer), Flatten Folders, No-PDF Check, PDF Collector, Copy and Verify, Compare Two Folders, Merge Folders, Pull by List, Folder Size Report, Empty Folder Cleaner.
3. Added a Settings tab to hide and show tabs and to reorder them. Added test files and folders for every tool.
4. Added Split into Batches and Bulk Renamer (serial number to the front).
5. Added PDF Reader / Export and PDF Rename by Fields, reading fields from the EXFO sample report.
6. Added the choice between the whole folder and only ticked PDFs for both PDF tools.
7. Every real run now downloads a log file. Renamed "Full Test" to "File Toolkit". Fuller how-tos and a Snarky How-To tab.
8. Built the five newer tools as standalone programs (Excel Match, Duplicate Finder, Inventory Export, Organize by List, Name Pattern Checker).
9. Built the Launcher and the Kit Builder.

### Fixes made before 1.0

- A blank page on launch caused by a helper function named `top` clashing with the browser's `window.top`. Renamed.
- "Choose a folder first" appearing after a folder had been chosen, caused by a property named `dir` clashing with the browser's own `dir`. Renamed.
- PDF tools showing no fields when run on the whole folder if the first PDF in the folder was unreadable or not a report. The tools now skip unreadable PDFs and read fields from the first good ones.
- A PDF.js error on closing a document ("doc.destroy is not a function"). Documents are now closed through the loading task.
- Test-data folder for the Smart Organizer renamed in the notes from "Organizer, N=69" to "Smart Organizer, first N characters, N = 69".
