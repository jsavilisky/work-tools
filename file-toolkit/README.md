# File Toolkit

**Just want to download?** Go to the [front page](../README.md).

A set of browser-based tools for sorting, renaming, checking, copying and cleaning up big piles of files and folders, with extra tools for reading EXFO OTDR report PDFs and matching Excel lists. Built for work where one folder can hold thousands of files and a silent mistake is costly.

**Release 1.1** · 21 programs, each one a single `.html` file · no install, no internet, no server · runs from a thumb drive in Chrome or Edge.

---

## Contents

- [What this is](#what-this-is)
- [The programs and their versions](#the-programs-and-their-versions)
- [Quick start](#quick-start)
- [Requirements and browser notes](#requirements-and-browser-notes)
- [How every tool works](#how-every-tool-works)
- [Log files](#log-files)
- [The tools in brief](#the-tools-in-brief)
- [PDF tools and the fields they read](#pdf-tools-and-the-fields-they-read)
- [Excel Match](#excel-match)
- [Launcher](#launcher)
- [Kit Builder](#kit-builder)
- [Versioning](#versioning)
- [Repository layout](#repository-layout)
- [Building from source](#building-from-source)
- [Adding a new tool](#adding-a-new-tool)
- [Testing](#testing)
- [Known limitations](#known-limitations)
- [Troubleshooting](#troubleshooting)
- [Roadmap and what is not built yet](#roadmap-and-what-is-not-built-yet)
- [Before making this repository public](#before-making-this-repository-public)
- [Third-party code and licence](#third-party-code-and-licence)

---

## What this is

Each program does one job (or, in the all-in-one, a tab per job). You open the `.html` file in Chrome or Edge, pick a folder, look at a preview of what would happen, and only then run it. Everything happens inside the browser on your own computer. Nothing is uploaded anywhere.

Design rules that every tool follows:

| Rule | What it means in practice |
|---|---|
| **Preview first** | Every tool that changes anything has a Preview (or Find / Check / Create) step that changes nothing. |
| **Confirm before changing** | Moving, copying, renaming and removing all ask you to confirm, with the file count. |
| **Never overwrite** | A name clash is skipped, or gets `(2)`, `(3)` added. Excel Match always saves a copy; your original workbook is never touched. |
| **Copy is always offered** | Where a tool can move files, it also offers Copy so the originals stay. |
| **Stop button** | Cancels a long job part-way. Whatever already happened stays done, and the log says exactly what. |
| **A log every time** | Every real run downloads a text log: settings used, every file touched, every problem. See [Log files](#log-files). |
| **Works offline from a thumb drive** | Everything the program needs, including the PDF and Excel libraries, is inside the file. |

## The programs and their versions

All programs are at **v1.0** in release 1.1. The standalone PDF Reader / Export and PDF Rename by Fields programs are [retired](../retired/README.md); [OTDR Trace Tools](../otdr-trace-tools/README.md) does both jobs. The version number is in the file name, the page title, the page header and every log the program writes. `dist/VERSIONS.txt` lists the exact files in the current build.

| Program | File (in `dist/thumb-drive/FileToolkit/Programs/`) | Version | What it does | In the all-in-one? |
|---|---|---|---|---|
| **File Toolkit** (all-in-one) | `dist/FileToolkit_v1.0.html` | 1.0 | 15 tools as tabs, plus About, Snarky How-To and Settings | n/a |
| Smart Organizer | `SmartOrganizer_v1.0.html` | 1.0 | Sorts files into folders named from the file name | yes |
| Folder Name List | `FolderNameList_v1.0.html` | 1.0 | Lists subfolder names to a `.txt`, optionally with blank lines between | yes |
| No-PDF Check | `NoPDFCheck_v1.0.html` | 1.0 | Finds subfolders with no PDF, lists them, copies their files out | yes |
| Flatten Folders | `FlattenFolders_v1.0.html` | 1.0 | Pulls every file out of subfolders into one folder | yes |
| Split into Batches | `SplitIntoBatches_v1.0.html` | 1.0 | Splits one big folder into folders of N files (or N folders) | yes |
| Bulk Renamer | `BulkRenamer_v1.0.html` | 1.0 | Serial number to the front, find and replace, add or trim text | yes |
| PDF Reader / Export | tab only (standalone [retired](../retired/README.md)) | 1.0 | Reads fields out of PDFs into Excel or CSV, one row per PDF | yes |
| PDF Rename by Fields | tab only (standalone [retired](../retired/README.md)) | 1.0 | Renames PDFs from fields read inside them, with separators | yes |
| PDF Collector | `PDFCollector_v1.0.html` | 1.0 | Copies all PDFs from many folders into one, skipping duplicates | yes |
| Copy and Verify | `CopyAndVerify_v1.0.html` | 1.0 | Copies a folder tree, then checks every file arrived | yes |
| Compare Two Folders | `CompareTwoFolders_v1.0.html` | 1.0 | Lists what is only in A, only in B, or a different size | yes |
| Merge Folders | `MergeFolders_v1.0.html` | 1.0 | Merges folder A into B without overwriting | yes |
| Pull by List | `PullByList_v1.0.html` | 1.0 | Copies files matching a pasted list of IDs into one folder | yes |
| Folder Size Report | `FolderSizeReport_v1.0.html` | 1.0 | File count and size of every subfolder | yes |
| Empty Folder Cleaner | `EmptyFolderCleaner_v1.0.html` | 1.0 | Finds and removes empty folders | yes |
| Excel Match | `ExcelMatch_v1.0.html` | 1.0 | Matches values between workbooks or inside one sheet and fills or moves data | **standalone only** |
| Duplicate Finder | `DuplicateFinder_v1.0.html` | 1.0 | Finds duplicate files, moves extra copies aside | **standalone only** |
| Inventory Export | `InventoryExport_v1.0.html` | 1.0 | Lists every file with size and date to Excel or CSV | **standalone only** |
| Organize by List | `OrganizeByList_v1.0.html` | 1.0 | Sorts files into folders using a pasted ID list | **standalone only** |
| Name Pattern Checker | `NamePatternChecker_v1.0.html` | 1.0 | Flags names that break length, shape, character and path rules | **standalone only** |
| **Launcher** | `Launcher_v1.0.html` (drive root) | 1.0 | A menu for the programs on your thumb drive; add, remove, group | n/a |
| **Kit Builder** | `KitBuilder_v1.0.html` (drive root) | 1.0 | Builds a new tabbed `.html` kit from programs you choose | n/a |

The five "standalone only" programs were built last and are waiting to be tested before they are added as tabs to the all-in-one.

Full step-by-step instructions for every tool are in [`docs/TOOLS.md`](docs/TOOLS.md). They are also in the side panel of each program.

## Quick start

There are four ways to use it. Pick whichever suits the job.

### 1. The all-in-one

Open `dist/FileToolkit_v1.0.html` in Chrome or Edge. Click a tab, click **Choose folder…**, and follow the panel on the right. The **Settings** tab lets you hide tabs you don't use and put the rest in your preferred order.

### 2. One tool at a time

Open any file from `dist/thumb-drive/FileToolkit/Programs/`. Each one is a complete program with only that tool and its own how-to panel. Smaller and less to look at. For reading or renaming report PDFs, use [OTDR Trace Tools](../otdr-trace-tools/README.md).

### 3. A thumb drive with the Launcher

Copy the whole `dist/thumb-drive/FileToolkit/` folder to the drive, then open `Launcher_v1.0.html` from inside it. The [thumb drive download](../downloads/File-Toolkit-ThumbDrive_v1.1.zip?raw=true) also has OTDR Trace Tools in `Programs`; if you copy the folder from here instead, add it with the Launcher's **Add programs…** button.

```
E:\FileToolkit\
├── Launcher_v1.0.html
├── KitBuilder_v1.0.html
├── Programs\                 all the single-tool programs live here
│   ├── SmartOrganizer_v1.0.html
│   └── ...
└── Data\                     written by the Launcher (launcher.json, launcher-log.txt)
```

Click **Connect to my FileToolkit folder…**, pick that folder and allow the permission. The Launcher lists everything in `Programs`, lets you sort programs into your own groups, and opens each one in its own browser tab. Chrome forgets folder permissions between visits, so you click Connect once each time you open the Launcher.

### 4. Build your own kit

Open `KitBuilder_v1.0.html`, add the programs you want (or an older kit to change it), tick them, rename and reorder the tabs, give the kit a name and version, and save. You get one new `.html` with a tab for each program. See [Kit Builder](#kit-builder).

## Requirements and browser notes

- **Google Chrome or Microsoft Edge**, kept reasonably up to date. The folder tools use the browser's File System Access API (`showDirectoryPicker`), which Firefox and Safari don't support. The PDF tools use a recent build of pdf.js, so if they fail on an older Chrome, update it.
- **Permission prompt:** the browser asks for permission each time you pick a folder. Allow it. The tools can then read the folder and create, copy, rename and remove files inside it.
- **Folders Chrome refuses:** the top of a drive (for example `E:\`) and the Downloads, Documents and Desktop folders themselves. Pick a folder *inside* them. This is a browser rule, not a bug.
- **Opening from a thumb drive** works because the programs run from `file://`. Nothing needs a web server.
- **Windows path limit:** Windows allows 260 characters in a full path. Long folder names (such as 69-character serial names) plus long file names can get close. The [Name Pattern Checker](docs/TOOLS.md#name-pattern-checker) flags long paths before they cause copy errors.
- **Saved settings** (PDF field choices, presets, rename recipes, tab order) are kept in the browser on the computer you used. They do **not** travel with the thumb drive. See the [roadmap](#roadmap-and-what-is-not-built-yet).

## How every tool works

1. Click **Choose folder…** and pick the folder to work on. Tools that compare or copy between two folders ask for a second one.
2. Set the options.
3. Click **Preview** (or Find, Check, Create). Read what it says. Nothing has changed yet.
4. Click the filled button to run it. Confirm when asked.
5. Watch the progress bar and the on-screen log. Click **Stop** to cancel.
6. A log file downloads when the run finishes.

Tools that read or write only a single file (Excel Match, Inventory Export, Kit Builder) use the browser's file picker or Save window instead of a folder.

## Log files

Every time a tool actually changes, copies, renames, removes, saves or exports something it downloads:

```
FileToolkit_<ToolName>_<yyyy-mm-dd>_<hhmmss>.log.txt
```

The log contains the program and version, the tool, the action, the date, the folder(s), every setting as it was on screen, a line for every file touched (`OK`, `FAIL`, `SKIPPED`, `WROTE`, `CLEARED`, and so on) and the messages that were on screen. Previews and plain scans don't make one. Keep the logs: they are your undo list.

The browser saves downloads to its normal Downloads folder. Chrome may ask once whether to allow multiple downloads (for example an export plus its log). Click Allow.

The Launcher and Kit Builder behave differently: the Launcher appends every action to `Data\launcher-log.txt` on the drive, and the Kit Builder downloads a `KitBuilder_<date>_<time>.log.txt` each time it saves a kit.

## The tools in brief

Each entry is a summary. The full steps, examples and warnings are in [`docs/TOOLS.md`](docs/TOOLS.md).

**Organizing**

- **Smart Organizer** sorts the loose files in one folder into new subfolders. Choose how the folder name is made: the first N characters of the file name (N = 69 reproduces the original PowerShell script), the last N characters (ignoring the extension), the text before the first chosen character, or the text after the last chosen character. Move or Copy. Trailing spaces and dots are trimmed from folder names because Windows won't allow them. Only files directly in the chosen folder are used.
- **Organize by List** does the same job from a pasted list: just an ID, or an ID and a folder name (two columns pasted from Excel work). Match at the start of the name or anywhere in it. If several IDs match one file, the longest wins.
- **Split into Batches** divides a folder into `Batch_01`, `Batch_02`, … by files per folder or by number of folders, dealing files out by name or by date. 2,345 files at 1,000 per folder gives 1,000, 1,000 and 345.
- **Flatten Folders** is the reverse of the organizer. Clashing names keep both (`(2)`, `(3)`) or skip. Empty folders left behind can be cleaned up automatically.
- **Pull by List** copies only the files matching pasted IDs (by file name, folder name, or both) into one new folder and reports IDs that matched nothing. Matching is "contains", so use full IDs.
- **Merge Folders** copies everything from folder A into folder B, keeping subfolders, without overwriting. Same name and same size is left alone; same name and different size keeps both or skips.
- **PDF Collector** copies every PDF from many folders into one `PDF` folder. Same name and size counts as a duplicate and is skipped.

**Checking and reporting**

- **Folder Name List** writes the subfolder names to a `.txt` (name of your choice), optionally with a blank line between each, or copies them for pasting into Excel.
- **No-PDF Check** lists subfolders that contain no PDF (optionally looking one level deeper), saves `NoPDF.txt`, and can copy those folders' files into a `NoPDF` folder.
- **Folder Size Report** gives the file count and size of each subfolder, sortable, with CSV download and copy-to-Excel.
- **Compare Two Folders** lists files only in A, only in B, or the same name with a different size.
- **Copy and Verify** copies a tree and then checks every file by name and size. *Verify only* rechecks an earlier copy.
- **Duplicate Finder** finds duplicates by size and contents (SHA-256), by name and size, or by size only. You choose which copy stays. The extras are *moved into a Duplicates folder*, never deleted.
- **Inventory Export** lists every file with folder, name, type, size and date modified to Excel or CSV, optionally filtered by file type.
- **Name Pattern Checker** flags names that break your rules: exact length, starts with, contains, or the shape of an example name (letters match letters, digits match digits), plus characters Windows doesn't allow, trailing spaces or dots, double spaces and over-long paths. It changes nothing.
- **Empty Folder Cleaner** finds folders with no files anywhere inside and removes them on request. Removed folders skip the Recycle Bin, but they were empty.

**Renaming**

- **Bulk Renamer** has four modes. *Move the serial number to the front*: paste one example serial number and the tool learns its shape, so `Cable A12 test SN000123_trace1.pdf` becomes `SN000123_Cable A12 test_trace1.pdf`. *Find and replace*, *add text to the start or end*, and *remove characters from the start or end* are the other three. A new name that is already used, or that two files would share, is skipped and listed in red. The extension is never changed.
- **PDF Rename by Fields** renames PDFs from fields read inside them. See below.

## PDF tools and the fields they read

These are now tabs in the all-in-one only. [OTDR Trace Tools](../otdr-trace-tools/README.md) does the same jobs and is the one being updated.

The two PDF tools, **PDF Reader / Export** and **PDF Rename by Fields**, read text out of the PDFs with pdf.js and parse it. The parser is written for the **EXFO OTDR report layout** (developed against an FTBx-730C report). It needs every PDF to share that layout, with real text rather than scanned images. PDFs in subfolders named by cable ID are expected, but not required.

Both tools ask **Which PDFs**:

- **The whole folder**: every PDF in the folder and its subfolders.
- **Only the PDFs I tick**: a filterable list. Type part of a cable ID to narrow it, tick the ones you want, or use *Tick all shown*.

When you click **Find fields**, the tool reads the first few PDFs (skipping any that can't be read or don't look like a report) and lists every field it can find.

### PDF Reader / Export

Tick the fields you want, *Preview first rows*, choose Excel (`.xlsx`) or CSV, and export one row per PDF. Your last ticked fields are remembered, and you can save and load named presets. A progress bar and Stop button run alongside, and PDFs that can't be read are listed in red and skipped. Everything is exported as text so long cable IDs keep every digit.

### PDF Rename by Fields

Pick a field for each *spot* in the new name, and a separator after each spot (`_`, `-`, a space, or anything you type). A live example shows what the first PDF would be called. Add or remove spots. Choose how dates look (`2026-11-05` or `11-5-2026`), what to do when a chosen field is empty (skip that file, or leave that spot out), and what to do when the new name is already used (skip, or add `(2)`, `(3)`). Save patterns as recipes. For example, Cable ID, Fiber ID and Job ID joined with dashes turns the sample report into `4026009841536-Connector7-Freebird.pdf`. Characters Windows doesn't allow, such as `/` and `:`, become a dash.

### Fields found on the sample report (55)

| Group | Fields |
|---|---|
| Where it came from | Subfolder (cable ID), PDF file name |
| General information | File name, Test date, Test time, Customer, Company, Cable ID, Fiber ID, Job ID, Comments |
| Result | Wavelength, Result (Pass/Fail) |
| Locations | Location: Location, Operator, Model, Serial number, Calibration date |
| Results | Span length, Average loss, Injection level, Span loss, Average splice loss, Span ORL, Maximum splice loss |
| Marker summary | A-B LSA attenuation, A-B average loss, A-B LSA loss, 4-point Event Loss, A-B ORL, Maximum reflectance |
| Markers | Marker a / A / B / b: position (m) and value (dB) |
| Pass/fail thresholds | Splice loss (dB), Connector loss (dB), Span ORL (dB) |
| Test parameters | Wavelength (nm), Range (m), Pulse (ns), Duration (s) |
| Test settings | IOR, Backscatter (dB), Helix factor (%), Splice loss detection threshold (dB), Reflectance detection threshold (dB), End-of-fiber detection threshold (dB) |
| Event table | Event count, Event table (all rows, joined with ` ; `) |
| Document | Pages |

Notes: Location A and Location B are read as one value per row, so a value only in B would appear after A's. Dates are read as month/day/year. Fields that a particular report does not contain simply come out empty.

## Excel Match

Excel Match works on `.xlsx` and `.xlsm` workbooks and **always saves a copy** named `<original>_matched.xlsx`. It does not open or change the original. There are two modes.

**Between two workbooks.** Look each value from workbook 2 up in workbook 1 and copy a column across. Example: for each value in workbook 2 column A, search workbook 1 column AJ, and if found, write workbook 1 column B into workbook 2 column B. You choose each file, each sheet and each column (type a column letter such as `AJ`), and whether to write `NOT FOUND` when nothing matches.

**Inside one sheet.** Match a long column against a shorter list on the same sheet and bring the matching rows up onto the same row. Example: match column A against column C, then move C and D onto the matching A row, optionally removing the originals.

Both modes share these behaviours:

- Header rows to skip is configurable. Spaces at the ends and capital letters are ignored when matching (each can be switched off).
- If the same ID appears twice, the first one found wins. Rows that matched nothing stay where they are.
- A cell that already holds something is kept and reported, unless you choose *Overwrite*.
- Cell formatting in the workbook is preserved. Values written by the tool are saved as text.
- Old `.xls` files are not supported. Close the workbook in Excel before running.
- The workbook's calculation chain is dropped from the saved copy so Excel rebuilds it, rather than complaining about cells that changed.

## Launcher

A small menu program for a thumb drive.

- **Connect** to the drive's `FileToolkit` folder. The Launcher creates `Programs/` and `Data/` inside it.
- Every `.html` file in `Programs/` is listed, including files you drop in with Explorer. The name shown comes from the program's page title, which includes its version.
- **Add programs…** copies chosen `.html` files into `Programs/`. A file with the same name gets `(2)` instead of replacing the old one.
- **Groups** are your own, for example "Folder tools". Move programs between groups with the menu on each row; ▲ ▼ change the order; **Rename** changes only the displayed name.
- **Remove** moves the file to `Programs/_removed/`. It is never deleted. To bring it back, add it again from that folder.
- **Open** opens the program in its own tab. The links are relative, so they only work while the Launcher sits in the same folder as `Programs/`. The Launcher warns you if it doesn't.
- Layout is saved in `Data/launcher.json`, and every action is appended to `Data/launcher-log.txt`.

## Kit Builder

Builds one new `.html` file with a tab per program.

1. **Add programs or a kit…** and pick one or more `.html` files.
2. Tick the ones to keep, rename the tabs, and order them with ▲ ▼.
3. Set the kit title, the **kit version**, and the file name. The suggested file name follows the title and version (`FieldKit_v2.1.html`).
4. **Save kit…** opens the Windows Save window so you choose where it goes, for example straight onto the drive. A log of what went in downloads alongside.

To change a kit later, add the old kit file back in. Its programs are pulled apart and listed individually, so you can drop some, add others and save a new kit. The old file is never changed.

How a kit works: each program is stored inside the kit as base64 in a `<script type="text/plain" data-prog>` block and loaded into its own `<iframe srcdoc>` the first time you open its tab. Folder pickers, exports and downloads work the same as in the standalone program. A kit that includes several of the PDF tools carries a copy of the PDF library for each, so it gets large.

## Versioning

Every program shows its version number in four places: the file name (`SplitIntoBatches_v1.0.html`), the browser tab title, the page header, and the first lines of every log it writes. Kits show the kit version you typed.

Where the numbers live: the `VERSIONS` and `RELEASE` constants at the top of [`build.py`](build.py).

When something changes:

1. Bump the version of every program you changed in `build.py`. Use `VERSIONS_TOOLS` to give a single tool its own number.
2. Bump `RELEASE`.
3. Add an entry to [`CHANGELOG.md`](CHANGELOG.md).
4. Run `python3 build.py`.

Because the version is part of the file name, a new build never overwrites an old one by accident. **On a thumb drive, delete or Remove the old version** or both will sit side by side. The Launcher groups programs by file name, so a renamed (newer) file arrives as a new, ungrouped entry. Regroup it and Remove the old one.

## Repository layout

```
.
├── README.md
├── CHANGELOG.md
├── THIRD_PARTY_NOTICES.md
├── build.py                 builds everything in dist/ (Python 3, nothing else needed)
├── dist/                    the finished programs; open these
│   ├── VERSIONS.txt
│   ├── FileToolkit_v1.0.html            the all-in-one
│   └── thumb-drive/FileToolkit/         copy this folder to a drive
│       ├── Launcher_v1.0.html
│       ├── KitBuilder_v1.0.html
│       ├── Programs/                    the 18 single-tool programs
│       └── Data/
├── src/
│   ├── toolkit.src.html     source for all 20 tools (one file; see below)
│   ├── launcher.src.html
│   ├── kitbuilder.src.html
│   ├── kit.tpl.html         template for the kits Kit Builder writes
│   ├── common.css           shared look for Launcher and Kit Builder
│   └── vendor/              pdf.js and JSZip, plus their licences
├── docs/
│   └── TOOLS.md             step-by-step reference for every tool
└── test-data/
    ├── README.md
    ├── FileToolkit_TestData.zip
    └── FileToolkit_NewTools_TestData.zip
```

## Building from source

Python 3 is the only requirement. The libraries are in `src/vendor/`.

```
python3 build.py
```

This rebuilds all of `dist/`. `build.py` does these things:

- Fills the version placeholders (`__VER__`, `__PROG__`) in `src/toolkit.src.html`.
- For the all-in-one, embeds the PDF and Excel libraries and writes `FileToolkit_v<version>.html`.
- For each single-tool program, inserts `window.ONLY='<tool id>'` before the main script. That one line makes the toolkit code show only that tool, hide the tab bar, and put the tool's name and version in the header.
- Embeds the libraries a program needs: the all-in-one gets pdf.js, its worker and JSZip; Excel Match and Inventory Export get JSZip only; the other single programs get none.
- Builds the Launcher and Kit Builder (the Kit Builder carries the kit template inside itself as base64).

The libraries are embedded as base64 in `<script type="text/plain">` blocks and turned into blob URLs at run time, which is how pdf.js and its worker load from a plain `file://` page without a server.

## Adding a new tool

All 20 tools live in `src/toolkit.src.html`, which is written compactly. To add one:

1. Write `function mytool(el){ ... }`. The helpers are all in the same file:
   - `mk(el, optionsHTML, buttonsHTML, {actionName: fn})` builds the folder picker, options, buttons, progress bar and log. Buttons use `data-a="actionName"`. Pass `1` as a fifth argument for tools that need a second folder.
   - `log(el, text, 'ok'|'bad')` writes to the on-screen log. `run(el, items, fn)` loops with progress, Stop and per-item logging. `note(el, text)` adds a line to the log file.
   - `tree(dir)`, `ents(dir)`, `copy(handle, dir, name)`, `uniq(dir, name, renameIfTaken)`, `clean(name)` are the file helpers.
   - A tool that does real work sets `el.real=1` (this happens automatically through `run` and `note`), which makes the log file download when the action finishes.
2. Register it in the `T` object with a `name`, `fn` and `help` (HTML for the side panel).
3. For the all-in-one, add its key to the `TOOLS` array. Leave it out to keep it standalone.
4. Add a row to the `TOOLS` list in `build.py` (id, display name, file base name, libraries 0/1/2).
5. Bump versions, update `CHANGELOG.md` and this README, then run `python3 build.py`.

The `docs/TOOLS.md` file is generated from the same `help` text that the side panels show.

## Testing

`test-data/` has two zips of throw-away files and folders, one folder per tool, each with a README that says what to expect. [`test-data/README.md`](test-data/README.md) maps each folder to the tool it tests. Unzip a fresh copy before repeating a test, because most tools change what is in the folder.

**What has been tested so far.** Each program was run in a headless Chromium browser against fixture folders, using the browser's private file system standing in for Chrome's folder picker. This exercised the real tool code end to end. The Excel and CSV outputs were opened and checked with Python. It has **not** yet been confirmed on a real Windows Chrome with the real folder picker.

| Tested | Notes |
|---|---|
| Smart Organizer | all four naming modes |
| Folder Name List | spaced and plain, custom file name, save to folder |
| No-PDF Check | shallow and deep, save list, copy files |
| Flatten Folders | keep-both naming, empty-folder cleanup |
| Split into Batches | 2,345 files by 1,000 and by 10 folders |
| Bulk Renamer | serial number to front, including skipped clashes. The find/replace, add and trim modes only had their on-screen switching checked |
| PDF Reader / Export | real sample report: field list, preview, CSV and Excel export, unreadable PDFs skipped |
| PDF Rename by Fields | real sample report: preview, rename, numbering of clashes, unreadable PDFs skipped |
| PDF Collector, Merge Folders, Pull by List | run on fixtures |
| Copy and Verify, Compare Two Folders | run on fixtures |
| Folder Size Report, Empty Folder Cleaner | run on fixtures |
| Excel Match | both modes; saved workbooks opened and checked with Python (not in desktop Excel) |
| Duplicate Finder, Inventory Export, Organize by List, Name Pattern Checker | run on fixtures |
| Launcher | connect, add, groups, reorder, rename, remove, reconnect |
| Kit Builder | build a kit, open it, add it back with another program, save again |
| Scope picker, log downloads, version numbers | across the PDF tools and a sample of the others |

Not tested: the **Copy list** button (needs the clipboard), very large real-world folders (tens of thousands of files), and anything on a real thumb drive.

## Known limitations

- **PDF Reader / Export tab:** the field tick boxes do not appear after **Find fields**. **Select all** still works. To pick fields one by one, use [OTDR Trace Tools](../otdr-trace-tools/README.md).
- **PDF layout:** the parser expects the EXFO OTDR report layout. Another layout will give missing or wrong fields. The first field found wins when a label appears twice.
- **Scanned PDFs** (images of text) have nothing to read.
- **Excel:** `.xlsx` and `.xlsm` only; values written as text; the copy is saved to Downloads, not in place.
- **Moving files** is a copy followed by a delete (or a native rename where the browser allows it), so very large files take longer.
- **Duplicate content check** reads every file that shares a size with another. Files over 256 MB are compared by size plus the first and last 4 MB.
- **Settings don't travel with the drive** (see roadmap).
- **No undo.** The logs say what changed, but nothing reverses it for you. Use Copy and test on a copy first.
- **Browser-only:** needs Chrome or Edge, and the browser's folder rules apply.
- **Kit programs share nothing.** Settings that a program keeps in the browser may not be shared between a kit and the standalone copy.

## Troubleshooting

| Problem | What to do |
|---|---|
| "This browser can't work with folders" | Open the file in Chrome or Edge. |
| The folder won't open or is refused | Pick a folder *inside* Downloads/Documents/Desktop, or inside the drive, not the top of it. |
| "Choose a folder first" | Click **Choose folder…** on the tool you're using. Each tool and each tab remembers its own folder. |
| Chrome asks about downloading multiple files | Click Allow. That is the log arriving next to an export. |
| PDF tools show no fields or fail | Update Chrome. Check the PDFs share the EXFO layout and aren't scanned images. Try *Only the PDFs I tick* with one you know opens. |
| A PDF is listed in red | It couldn't be read (damaged or not a real PDF). It is skipped and the rest carry on. |
| Launcher "Open" does nothing | Launcher must sit in the same folder as `Programs/`. Connect again to rescan. |
| A program is missing from the Launcher | Click Connect again. It rescans `Programs/`. |
| Two versions of a program on the drive | Remove the older one from the Launcher. |
| Excel Match output looks wrong | Check the header-row count and the column letters, and use Preview first. |

## Roadmap and what is not built yet

- **Settings and presets on the drive.** Presets, recipes, field choices and tab order currently live in each computer's browser. The plan is a settings file in the drive's `FileToolkit\` folder that you connect once per session, plus export and import buttons.
- **Splitting the all-in-one into bundles.** A proposed grouping by purpose: *Folders* (Smart Organizer, Organize by List, Split into Batches, Flatten, Merge, Pull by List, PDF Collector, Empty Folder Cleaner, No-PDF Check), *Check and Compare* (Folder Name List, Folder Size Report, Compare, Copy and Verify, Duplicate Finder, Name Pattern Checker, Inventory Export) and *Names and Data* (Bulk Renamer, PDF Rename by Fields, PDF Reader / Export, Excel Match). The Launcher and Kit Builder are the tools to make them with.
- **Joining the five standalone programs to the all-in-one** once they have been tested.
- **Choosing the download file name before each export**, and an optional Save window for logs.
- **Keeping Launcher groups across version bumps**, which today are lost because the file name changes.

## Before making this repository public

The test data includes the real sample OTDR report the PDF tools were developed against. It names a real customer, company and job. The sample PDF appears in `test-data/FileToolkit_TestData.zip` (the `10_PDF_Reader` and `14_PDF_Rename` folders). If this repository ever stops being private, replace those PDFs with a sanitised one. Also choose a licence: none has been chosen, so the code is currently all rights reserved.

## Third-party code and licence

The PDF tools embed **pdf.js** (Apache-2.0) and the Excel tools embed **JSZip** (used under its MIT option). Their licences are in `src/vendor/licenses/` and summarised in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

No licence has been chosen for the File Toolkit's own code.
