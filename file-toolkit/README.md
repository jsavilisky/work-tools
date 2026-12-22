# File Toolkit

**Just want to download?** Go to the [front page](../README.md). File Toolkit's tabs are in **Folder Tools** and **File Tools**, and the **File Toolkit thumb drive** set still holds the whole program. **Where to get it now:** Folder Tools (eight tabs) and File Tools (Excel Match). It is no longer listed on its own on the tools page. The file stays in this folder and the old web address still opens the newest version.

A browser-based tool for sorting, renaming, checking, copying and cleaning up big piles of files and folders, and for matching Excel lists. Built for work where one folder can hold thousands of files and a silent mistake is costly.

**Release 2.12** · one program with nine tool tabs, plus the Launcher · single `.html` files · no install, no internet, no server · runs from a thumb drive in Chrome or Edge.

Reading and renaming OTDR reports and traces is done by [OTDR Trace Tools](../otdr-trace-tools/README.md).

---

## Contents

- [What is new in 2.8](#what-is-new-in-28)
- [What was new in 2.7](#what-was-new-in-27)
- [What was new in 2.6](#what-was-new-in-26)
- [What was new in 2.5](#what-was-new-in-25)
- [What was new in 2.4](#what-was-new-in-24)
- [What was new in 2.3](#what-was-new-in-23)
- [The programs and their versions](#the-programs-and-their-versions)
- [What is in each tab](#what-is-in-each-tab)
- [What changed in 2.0](#what-changed-in-20)
- [Quick start](#quick-start)
- [Requirements and browser notes](#requirements-and-browser-notes)
- [How every tool works](#how-every-tool-works)
- [Log files](#log-files)
- [Launcher](#launcher)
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

## What is new in 2.8

- **An "i" next to every setting and every result.** Press it and a small box explains it in plain words; Esc, a tap outside or a second tap closes it. The step-by-step panel on the right stays. Every setting on every tab has one (Organizer, Gather Files, Copy and Compare, Folder Report, Folder Check, Bulk Renamer, Split into Batches, Duplicate Finder, Excel Match and Settings), and so does every heading in the saved-preview lists.
- **Launcher 1.5:** nothing you will notice (it carries the same shared code).
- Tested by the existing tests, with a check that nothing on any tab is left without an "i", and the new `tools/t_info.py` (desktop, phone and dark). **Retired:** 2.7 and Launcher 1.4 are in [`retired/`](../retired/README.md).

## What was new in 2.7

- **Leave out the columns you do not need.** Every column in the **Columns…** box (beside **Download preview** on every tab that saves a preview, and beside the Folder Report and Folder Check saves) has a tick box. Untick a column and it is left out of the saved Excel, CSV or text file. The button says how many are left out (for example *Columns… (1 left out)*), the choice is remembered, and at least one column always stays. **Standard columns** (it was *Standard order*) ticks everything and puts the columns back in the first order. In this program the results are log lines and a saved preview, so the choice changes the saved file only.
- **Launcher 1.4:** nothing you will notice (it carries the same shared code).
- No tab has two separate result sections, so none of the tabs here got result tabs. The programs that do (Excel Cleanup, Test Time Averages, Duplicate Finder, OTDR Trace Tools) have them, and the two hubs that carry those programs show them.

Tested by `tests/t_round5.py` (a Bulk Renamer preview saved as CSV, Excel and text with a column left out, the button's label, the new order together with a left-out column, remembered after reopening the page, **Standard columns**, and that no file was renamed), plus `tests/t_toolkit.py`, `tests/t_refresh.py`, `tests/t_round2.py`, `tests/t_round3.py` and `tests/t_round4.py` again with no failures.

## What was new in 2.6

- **Bulk Renamer: Find and replace by pattern.** A new choice under *What to do* for names whose shape stays the same, such as a cable ID. In **Find**, `#` is any one digit and `@` any one letter; in **Replace with**, each `#` or `@` is filled with the next digit or letter that was found. Find `R###C####` and Replace with `R###-C####` renames `R131C0026_trace.sor` to `R131-C0026_trace.sor`. The file ending is never changed. Use the same number of `#` and `@` in both boxes (a mismatch is stopped with a plain message). Instructions with examples are shown above the boxes.
- **Advanced options** (a tick box under the pattern boxes): *Only a complete ID* (leave a match alone when it is stuck to more letters or digits), *Use regular expressions* (Find becomes a regular expression and Replace with may use `$1`, `$2`) and a **legend of every command**.
- Files that do not match are skipped like any other skipped file, with the reason *the pattern “…” is not in the name*, and the choice from 2.5 (leave them, or put them in a Skipped folder) applies.
- **Launcher 1.3** was unchanged.

Tested by `tests/t_round4.py` (the example above, match case, mismatched counts, `@`, only a complete ID, regular expressions, the legend), plus `tests/t_toolkit.py`, `tests/t_refresh.py`, `tests/t_round2.py` and `tests/t_round3.py` again with no failures.

## What was new in 2.5

- **Drag to sort the columns.** In the **Columns…** box (every program that has one) you can now drag a column to where you want it. A mouse can grab anywhere on the row; on a touch screen use the dots (⋮⋮) at the left of the row. The up and down arrows are still there. The list scrolls by itself when you drag near its top or bottom.
- **You decide what happens to skipped files.** Wherever a program skips a file (a name clash, an identical copy, a file with no usable ID, a file that changed while it was working) there is now a **Files the program skips** choice: **Leave them where they are**, or **Put them in a folder** (named **Skipped** by default, inside the destination; you can rename it and the name is remembered). Either way you get an Excel log (`Skipped_files_{stamp}.xlsx`, with a name box) with a row for every skipped file: its name, the folder it was in, why it was skipped, what was done, and where it is now, plus an *About this run* sheet. With **Leave**, nothing in your folders changes and the log downloads. With **Put them in a folder**, each file is copied there (keeping its subfolder path), checked byte for byte, and only then removed from where it was; the log is saved in that folder. Programs and modes that only copy (Copy and Compare, or Copy mode) copy the skipped file and the original stays. Files are never deleted.
  - **Organizer, Gather Files, Split into Batches, Bulk Renamer, Copy and Compare, Duplicate Finder:** the choice sits under *Settings* on each tab. The reason is specific (for example *a file named “X” is already in the folder “Y”*, or *the file changed after the comparison*). The old “Unsorted” choice in Organizer is part of this now.
  - **Excel Match:** no file is moved, so there is no folder choice. Cells that were kept because they already held something are listed in an Excel log (cell, workbook, why, what was done).
  - A folder called **Skipped** (or the name you chose) is not searched again by Gather Files, Duplicate Finder or the Dupes tab.
- **Launcher 1.3:** nothing you will notice (it carries the same shared code).

Tested by `tests/t_round3.py` (every tab that skips files: leave, put in a folder, copy only, a custom folder name, the log's rows, that the Skipped folder is not read again, and the Columns drag with mouse and touch), plus `tests/t_toolkit.py`, `tests/t_refresh.py` and `tests/t_round2.py` again with no failures. A real drag on a touch screen, and a real folder dragged in from Windows, cannot be tried in the test browser: try both on your computer.

## What was new in 2.4

- **Look: light and dark.** A **Look** button in the header (next to the other buttons) cycles **Auto** (follows the computer's own light or dark setting), **Light** and **Dark**. Your choice is remembered. Printed labels and PDFs stay white.
- **Name every download.** Each download has a name box with a standard name you can change; it is remembered. `{date}` (2026-12-14), `{time}` (1350) and `{stamp}` (20261214_135001) are filled in when you save; **Use the standard name** puts it back. This is for downloads only; files written into a folder you chose keep their own names.
- **Choose the column order, and leave out the ones you do not need.** A **Columns…** button beside Download / Save lets you move columns up or down and untick the ones you do not want in the Excel, CSV and text files it saves. It is remembered; **Standard columns** puts everything back.
- **Browse or drop.** Wherever a program asks for a file or a folder you can click the button or drag the file or folder onto the box.
- **Every tab that saves a preview or a log** has a name box for each file (the preview and the `.log.txt`), and the Columns button for the preview. The standard names are the same as before, so nothing changes until you type a name.
- **Launcher 1.2:** the Look button and the dark look. Nothing else changed.

Tested by `tests/t_toolkit.py` (name boxes, column order, the folder drop and the dark look added) and `tests/t_refresh.py`. A real folder dragged in from Windows cannot be tried in the test browser, so a folder in the browser's private file store is dropped instead; try a real one on your computer.

## What was new in 2.3

- **A Refresh button on every tab.** It sits at the top right of the tab, next to the tab's name, and starts **only that tab** over: its folders, options, preview and messages go back to how they were when you opened it. Say the Organizer is in the middle of a job and you press Refresh on Excel Match: the Organizer is not touched. If the tab you refresh is working, it asks first, and then stops that job. Files already moved or copied stay where they are.
- **The Tabby Technologies look.** One look for every program in this repository (the slate header with the cat logo, teal buttons, the cream version badge). Nothing about how the tools work changed.
- **A permanent web address:** [`open/file-toolkit/`](https://jsavilisky.github.io/work-tools/open/file-toolkit/) on the project's web page. It has no version number, so a bookmark keeps working when the program is updated.
- **Launcher 1.1:** the same look. Nothing else changed.

Tested by [`tests/t_refresh.py`](tests/t_refresh.py): all 11 tabs have the button; refreshing one tab leaves the others alone; a busy tab asks first (Esc and Cancel change nothing) and *Stop and refresh* stops the job, with the files already moved staying moved.

## The programs and their versions

| Program | File | Version | What it does |
|---|---|---|---|
| **File Toolkit** | [`dist/FileToolkit_v2.12.html`](dist/FileToolkit_v2.12.html) (also in the thumb-drive `Programs/` folder) | 2.12 | Nine tool tabs, plus About and Settings |
| **Launcher** | `dist/thumb-drive/FileToolkit/Launcher_v1.6.html` | 1.5 | A menu for the programs on your thumb drive; add, remove, group |

The version number is in the file name, the page title, the page header and every log the program writes. `dist/VERSIONS.txt` lists the exact files in the current build. The single-tool programs, older versions of File Toolkit and Kit Builder are in [`retired/`](../retired/README.md).

## What is in each tab

| Tab | Jobs in it | Replaces |
|---|---|---|
| **Organizer** | Folders named from the first or last N characters, from the text before or after a character, or from a pasted list of IDs | Smart Organizer, Organize by List |
| **Gather Files** | Flatten folders; collect all PDFs; pull the files on a list | Flatten Folders, PDF Collector, Pull by List |
| **Copy and Compare** | Preview a copy; copy and verify; verify only; compare two folders and download the differences | Copy and Verify, Merge Folders, Compare Two Folders |
| **Folder Report** | Folder names to a `.txt`; folder sizes; every file to Excel or CSV | Folder Name List, Folder Size Report, Inventory Export |
| **Folder Check** | Folders with no PDF; empty folders; names that break your rules | No-PDF Check, Empty Folder Cleaner, Name Pattern Checker |
| **Bulk Renamer** | Serial number to the front; find and replace; find and replace by pattern (`R###C####` → `R###-C####`); add text; remove characters | Bulk Renamer |
| **Split into Batches** | Folders of N files or N folders, or deal out the folders inside a folder into batch folders | Split into Batches |
| **Duplicate Finder** | Find files that are identical byte for byte and move the extras aside; or **compare two folders** and copy the files that are only in one of them (folder 1's, folder 2's or both, as you choose) into a third folder; save the list | Duplicate Finder |
| **Excel Match** | Between two workbooks, or inside one sheet | Excel Match |

Full step-by-step instructions are in [`docs/TOOLS.md`](docs/TOOLS.md). They are also in the side panel of each tab.

**Still to be tried on real files:** Excel Match, and three jobs inside other tabs: sorting by a pasted list, the list of every file and the name rules. These came from programs that were never added to File Toolkit 1.0 because they were waiting to be tested.

## What changed in 2.2

- **Better progress bar on every tool:** what it is doing, "x of y", the percent and about how long is left. It works while folders are being read too, and **Stop** works at any point. The screen is kept awake.
- **Save the preview as Excel, CSV or text** on every tab that shows a preview or a result list. The file holds every row.
- **Duplicate Finder** compares every byte (same size, SHA-256 of the whole file, then byte for byte). The two rough modes were removed. A `.pdf`, a `.trc` and a `.sor` with the same information are different files.
- **Duplicate Finder, compare two folders** (new in 2.10): set **Task** to *Compare two folders and copy what is not in both*, choose folder 1, folder 2 and a folder for the copies (three separate folders), click **Compare the folders** (read only), then choose **Copy which files** and click **Copy the files that are not in both**. A file is *in both* when a file with exactly the same bytes is in the other folder, whatever its name. Folder 1 has 1, 2, 3 and folder 2 has 2, 3, 4: 1 and 4 are copied. Each file keeps its folder path; a name already used by a different file gets `(2)`; the originals are never touched; each copy is checked byte for byte. **Copy which files** (new in 2.11) is **Both** to start with (the files only in folder 1 and the files only in folder 2), or *Only the files that are only in folder 1*, or *Only the files that are only in folder 2*. It only limits the copy: the lists always show everything, the files you did not choose are marked *Not copied* and a later copy with the other choice copies them, and the choice is not remembered. The same task and choice are in the [Duplicate Finder program](../folder-tools/duplicate-finder/README.md) (2.9).

## What changed in 2.0

The tools were combined without dropping a job. These behaviours are different on purpose:

| Where | Before | Now |
|---|---|---|
| Copying a folder | Copy and Verify replaced a file that had the same name and a different size | Keeps both (adds `(2)`) or skips, your choice. Only a completely empty file is filled in |
| Collecting PDFs | Same name and size counted as a duplicate | Skipped only if the contents are identical, byte for byte |
| Choosing another folder | Earlier scan results stayed, and the action button still worked on them | Earlier results are cleared; scan again |
| Removing empty folders | Removed what the scan had listed | Looks again first, and leaves a folder that has received a file |
| Excel Match, inside one sheet | No log file was written | Writes the log |
| Skipping the tool's own output folder (`PDF`, `NoPDF`, `Duplicates`) | Capital letters had to match | Capital letters don't matter |
| Tab order and hidden tabs | Saved from 1.0 | Start at the default; set them again in **Settings** |

## Quick start

### 1. Just the program

Open `FileToolkit_v2.12.html` in Chrome or Edge. Click a tab, click **Choose folder…**, and follow the panel on the right. The **Settings** tab lets you hide tabs you don't use and put the rest in your preferred order.

### 2. A thumb drive with the Launcher

Download the [thumb drive set](../downloads/File-Toolkit-ThumbDrive_v2.12.zip?raw=true), unzip it and copy the `FileToolkit` folder to the drive. Then open `Launcher_v1.6.html` from inside it.

```
E:\FileToolkit\
├── Launcher_v1.6.html
├── Programs\
│   ├── FileToolkit_v2.12.html
│   └── OTDR_Trace_Tools_v2.4.html
└── Data\                     written by the Launcher (launcher.json, launcher-log.txt)
```

If you copy `dist/thumb-drive/FileToolkit/` from this repository instead, it holds only File Toolkit; add other programs with the Launcher's **Add programs…** button.

Click **Connect to my FileToolkit folder…**, pick that folder and allow the permission. The Launcher lists everything in `Programs`, lets you sort programs into your own groups, and opens each one in its own browser tab. Chrome forgets folder permissions between visits, so you click Connect once each time you open the Launcher.

**Updating a drive that has the old programs:** copy the new files over, then use **Remove** in the Launcher on each old program.

## Requirements and browser notes

- **Google Chrome or Microsoft Edge**, kept reasonably up to date. The folder tools use the browser's File System Access API (`showDirectoryPicker`), which Firefox and Safari don't support.
- **Permission prompt:** the browser asks for permission each time you pick a folder. Allow it. The tool can then read the folder and create, copy, rename and remove files inside it.
- **Folders Chrome refuses:** the top of a drive (for example `E:\`) and the Downloads, Documents and Desktop folders themselves. Pick a folder *inside* them. This is a browser rule, not a bug.
- **Opening from a thumb drive** works because the program runs from `file://`. Nothing needs a web server.
- **Windows path limit:** Windows allows 260 characters in a full path. Long folder names (such as 69-character serial names) plus long file names can get close. [Folder Check](docs/TOOLS.md#folder-check) flags long paths before they cause copy errors.
- **Saved settings** (tab order, hidden tabs) are kept in the browser on the computer you used. They do **not** travel with the thumb drive. See the [roadmap](#roadmap-and-what-is-not-built-yet).

## How every tool works

1. Click **Choose folder…** and pick the folder to work on. Copy and Compare asks for a second one; Excel Match asks for workbooks.
2. Set the options. In Organizer, Gather Files, Folder Report and Folder Check, pick the job first; the options and buttons change to match.
3. Click **Preview** (or Find, Check, Show, Create). Read what it says. Nothing has changed yet.
4. Click the button that does the job. Confirm if asked.
5. Watch the progress bar: it says what it is doing ("Moving file 1,204 of 6,000"), the percent and about how long is left. Click **Stop** to cancel. The screen is kept awake while a tool works.
6. To keep a list, choose **Excel, CSV or Text** under **Save the preview as** and click **Download preview**. The file has every row, not only the lines shown on screen. It changes nothing in your folders.
7. A log file downloads when a run that changed something finishes.

Design rules:

| Rule | What it means in practice |
|---|---|
| **Preview first** | Tools that change files have a step that changes nothing. |
| **Confirm before changing** | Moving, renaming and removing ask you to confirm, with the count. So do most copy jobs. |
| **No overwriting files that have contents** | A moved or copied file whose name is taken is skipped, or gets `(2)`, `(3)` added. Copy and Compare fills in a completely empty file of the same name. Saving a name list replaces a text file with the same name. Excel Match always saves a copy; your original workbook is never touched. |
| **Copy is offered** | Where a tool can move files, it also offers Copy so the originals stay. |
| **Stop button** | Cancels a long job part-way. Whatever already happened stays done, and the log says what. |
| **Works offline** | Everything the program needs, including the Excel library, is inside the file. |

## Log files

Every time a tool actually changes, copies, renames, removes, saves or exports something it downloads:

```
FileToolkit_<Tab>_<yyyy-mm-dd>_<hhmmss>.log.txt
```

The log contains the program and version, the tab, the action, the date, the folder(s), the settings shown on screen, a line for each file touched or problem found, and the messages that were on screen. **Verify only**, **Compare both folders**, **Create report** and **Check names** also save one, as a record of the result. Previews and the other searches don't. Keep the logs: they are your undo list.

**To turn the log off,** untick **Save a log file** above the log's file name. It starts ticked, the choice is remembered on this computer, and it applies to every tab. The Excel list of skipped files has its own tick, **Save a skipped-files log**.

The browser saves downloads to its normal Downloads folder. Chrome may ask once whether to allow multiple downloads (for example an export plus its log). Click Allow.

The Launcher behaves differently: it appends every action to `Data\launcher-log.txt` on the drive.

## Launcher

A small menu program for a thumb drive.

- **Connect** to the drive's `FileToolkit` folder. The Launcher creates `Programs/` and `Data/` inside it.
- Every `.html` file in `Programs/` is listed, including files you drop in with Explorer. The name shown comes from the program's page title, which includes its version.
- **Add programs…** copies chosen `.html` files into `Programs/`. A file with the same name gets `(2)` instead of replacing the old one.
- **Groups** are your own, for example "Folder tools". Move programs between groups with the menu on each row; ▲ ▼ change the order; **Rename** changes only the displayed name.
- **Remove** moves the file to `Programs/_removed/`. It is never deleted. To bring it back, add it again from that folder.
- **Open** opens the program in its own tab. The links are relative, so they only work while the Launcher sits in the same folder as `Programs/`. The Launcher warns you if it doesn't.
- Layout is saved in `Data/launcher.json`, and every action is appended to `Data/launcher-log.txt`.

## Versioning

Every program shows its version number in four places: the file name (`FileToolkit_v2.12.html`), the browser tab title, the page header, and its logs.

Where the numbers live: the `VERSIONS` and `RELEASE` constants at the top of [`build.py`](build.py).

When something changes:

1. Bump the version of every program you changed in `build.py`.
2. Bump `RELEASE`.
3. Add an entry to [`CHANGELOG.md`](CHANGELOG.md).
4. Run `python3 build.py`.
5. Run `python3 tools/brand.py apply` if the look changed, then `python3 tools/make_downloads.py` and `python3 tools/make_index.py` from the repository folder. They find the new version numbers from the file names and update the zips, the web page, the permanent web address and the front page.

Because the version is part of the file name, a new build never overwrites an old one on a drive. **Remove the old version** or both will sit side by side. The Launcher groups programs by file name, so a newer file arrives as a new, ungrouped entry.

## Repository layout

```
file-toolkit/
├── README.md
├── CHANGELOG.md
├── THIRD_PARTY_NOTICES.md
├── build.py                 builds everything in dist/ (Python 3, nothing else needed)
├── dist/                    the finished programs; open these
│   ├── VERSIONS.txt
│   ├── FileToolkit_v2.12.html
│   └── thumb-drive/FileToolkit/         copy this folder to a drive
│       ├── Launcher_v1.6.html
│       ├── Programs/FileToolkit_v2.12.html
│       └── Data/
├── src/
│   ├── toolkit.src.html     source for File Toolkit (the tabs)
│   ├── shared.js            progress bar and Save-as, used by every tab
│   ├── dupes.js             the Duplicate Finder tab and its byte-for-byte engine
│   ├── compare.js           the compare-two-folders engine (also used by the Duplicate Finder program)
│   ├── launcher.src.html
│   ├── common.css           look of the Launcher
│   └── vendor/              JSZip and pdf.js, plus their licences
├── docs/
│   └── TOOLS.md             step-by-step reference, one section per tab
├── tests/
│   ├── t_toolkit.py         browser test: progress, Stop, saved previews, Duplicate Finder
│   ├── t_two.py             browser test: Duplicate Finder, compare two folders
│   └── t_which.py           browser test: Duplicate Finder, "Copy which files"
└── test-data/
    ├── README.md
    ├── FileToolkit_TestData.zip
    └── FileToolkit_NewTools_TestData.zip
```

`src/vendor/` also holds pdf.js, which the [OTDR Trace Tools build](../otdr-trace-tools/README.md) reads from here.

## Building from source

Python 3 is the only requirement.

```
python3 build.py
```

This rebuilds all of `dist/`. It fills the version placeholders (`__VER__`, `__PROG__`) in `src/toolkit.src.html`, puts `src/shared.js` and `src/dupes.js` in where the `/*SHARED*/` and `/*DUPES*/` marks are, embeds JSZip, writes File Toolkit (and a second copy into the thumb-drive folder), and builds the Launcher.

The library is embedded as base64 in a `<script type="text/plain">` block and turned into a blob URL at run time, so it works from a plain `file://` page without a server.

## Adding a new tool

All tabs live in `src/toolkit.src.html`, which is written compactly. To add one:

1. Write `function mytool(el){ ... }`. The helpers are all in the same file:
   - `mk(el, optionsHTML, buttonsHTML, {actionName: fn})` builds the folder picker, options, buttons, progress bar and log. Buttons use `data-a="actionName"`. Pass `1` as a fifth argument for a second folder, and two folder headings as a sixth.
   - `jobs(el)` makes one tab do several jobs: give the menu the class `job`, and put `data-job="value"` on the options and buttons that belong to each choice.
   - `log(el, text, 'ok'|'bad')` writes to the on-screen log. `run(el, items, fn, quiet, 'Moving file')` loops with the progress text, Stop and per-item logging. `note(el, text)` adds a line to the log file.
   - Progress for your own loops: `await tickStep(el, i, n, 'Checking file')` inside a loop (updates the bar, honours Stop, lets the page repaint). The folder helpers (`walk`, `ents`, `tree`, `gather`) already report progress and obey Stop.
   - Previews: `setPrev(el, 'Preview', ['Column', …], rows)` with **all** the rows turns on **Save the preview as** for the tab. `noPrev(el)` hides it (`clr(el)` does that for you).
   - `tree(dir)`, `ents(dir)`, `copy(handle, dir, name)`, `uniq(dir, name, renameIfTaken)`, `clean(name)` are the file helpers.
   - Set `el.onfolder` to clear saved results when another folder is chosen.
   - The log file downloads when an action called `run` or `note`.
2. Register it in the `T` object with a `name` and `fn`, and add its how-to to `HELP`. The tab appears in the order the objects are listed.
3. Bump versions, update `CHANGELOG.md` and this README, then run `python3 build.py`.

`docs/TOOLS.md` repeats the `HELP` text. Update it when the help changes.

## Testing

`test-data/` has two zips of throw-away files and folders, one folder per job, each with a note that says what to expect. [`test-data/README.md`](test-data/README.md) maps each folder to its tab. Unzip a fresh copy before repeating a test, because most tools change what is in the folder.

**What has been tested for 2.7.** `tests/t_round5.py` checks the Columns tick boxes on a saved Bulk Renamer preview (CSV, Excel and text), and the older tests were run again with no failures.

**What has been tested for 2.5.** `tests/t_round3.py` checks the new Columns drag and the skipped-files choice on every tab that moves, copies or renames files, and the older tests were run again with no failures.

**What has been tested for 2.4.** [`tests/t_refresh.py`](tests/t_refresh.py) checks the Refresh buttons (see *What was new in 2.3*), and `tests/t_toolkit.py` was run again on 2.3 with no failures.

**What has been tested for 2.2.** [`tests/t_toolkit.py`](tests/t_toolkit.py) drives every tab in headless Chromium: the progress text, percent and time left, Stop (the job stops, what was done stays done, the buttons come back), and each saved preview as Excel, CSV and text, checked row for row (Excel opened with openpyxl). The Duplicate Finder tab was checked on identical, one-byte-different, same-name-different-bytes and different-format files, on the piece-by-piece path for big files, on moving, and on Stop.

**What was tested for 2.1.** In a headless Chromium browser, with the browser's private file system standing in for Chrome's folder picker:

- Each old single-tool program and the matching job in File Toolkit 2.1 were run on the same files and options, and the results compared: files and folders afterwards, previews, reports, exports and whether a log was written. They matched, apart from the intended changes listed above.
- The intended changes were checked on their own.
- The shipped test folders for the organizer, reports, checks, splitting, renaming preview, gathering, copying, duplicates and inventory gave the results their notes describe.

It has **not** been confirmed on a real Windows Chrome with the real folder picker, on very large real folders (tens of thousands of files) or on a real thumb drive. The **Copy list** and **Copy table** buttons were clicked, but what reaches the Windows clipboard was not checked.

## Known limitations

- **Excel:** `.xlsx` and `.xlsm` only; values written as text; the copy is saved to Downloads, not in place.
- **Moving files** is a copy followed by a delete (or a native rename where the browser allows it), so very large files take longer.
- **Copy and Compare** checks files by name and size, not byte by byte.
- **Duplicate Finder** reads every file that shares a size with another in full, and then reads the extra copies a second time for the byte-for-byte check, so a huge folder takes a while. It always compares every byte, whatever the size.
- **Saved previews** are built in memory. A list of several hundred thousand rows works but takes a moment to write.
- **Settings don't travel with the drive** (see roadmap).
- **No undo.** The logs say what changed, but nothing reverses it for you. Use Copy and test on a copy first.
- **Browser-only:** needs Chrome or Edge, and the browser's folder rules apply.

## Troubleshooting

| Problem | What to do |
|---|---|
| "This browser can't work with folders" | Open the file in Chrome or Edge. |
| The folder won't open or is refused | Pick a folder *inside* Downloads/Documents/Desktop, or inside the drive, not the top of it. |
| "Choose a folder first" | Click **Choose folder…** on the tab you're using. Each tab remembers its own folder. |
| A button you expect is missing | Check the job chosen in the first menu of the tab. |
| Chrome asks about downloading multiple files | Click Allow. That is the log arriving next to an export. |
| Launcher "Open" does nothing | Launcher must sit in the same folder as `Programs/`. Connect again to rescan. |
| A program is missing from the Launcher | Click Connect again. It rescans `Programs/`. |
| Two versions of a program on the drive | Remove the older one from the Launcher. |
| Excel Match output looks wrong | Check the header-row count and the column letters, and use Preview first. |

## Roadmap and what is not built yet

- **Settings on the drive.** Tab order and hidden tabs live in each computer's browser. The plan is a settings file in the drive's `FileToolkit\` folder that you connect once per session, plus export and import buttons.
- **Splitting File Toolkit into bundles** by purpose, if the one program gets too big.
- **Choosing the download file name before each export**, and an optional Save window for logs.
- **Keeping Launcher groups across version bumps**, which today are lost because the file name changes.

## Before making this repository public

The test data includes a real OTDR report. It names a real customer, company and job. The sample PDF appears in `test-data/FileToolkit_TestData.zip` (the `10_PDF_Reader` and `14_PDF_Rename` folders). If this repository ever stops being private, replace those PDFs with a sanitised one. Also choose a licence: none has been chosen, so the code is currently all rights reserved.

## Third-party code and licence

File Toolkit embeds **JSZip** (used under its MIT option). **pdf.js** (Apache-2.0) is kept here for OTDR Trace Tools. Their licences are in `src/vendor/licenses/` and summarised in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

No licence has been chosen for the File Toolkit's own code.
