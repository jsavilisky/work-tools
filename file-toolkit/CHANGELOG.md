# Changelog

Version numbers are in the file name of every program, in its page title and header, and in every log it writes. `dist/VERSIONS.txt` lists the exact files of a build. How to bump them is in the README under *Versioning*.

## Release 2.12 (2026-12-21)

- **File Toolkit 2.12:**
  - **Split into Batches: What to split.** A new first setting, **Files** (as before) or **Folders**. With **Folders**, the folders directly inside the chosen folder are dealt out into new batch folders (Batch_01, Batch_02, …) and every folder keeps everything inside it: its files and its own subfolders. For example 1,000 folders at **Folders per batch** 100 become 10 batch folders with 100 folders in each; **Number of batches** shares them out evenly over the number you give.
  - **Move** copies each folder into its batch, checks every file byte for byte, and only then removes the original folder (the browser cannot move a folder in one step). If a file cannot be read or does not match, the half-made copy is removed and the original is left alone. **Copy** keeps the originals. **Stop** works between files.
  - Loose files next to the folders are left where they are, and the log says how many. Batch folders from an earlier run (a name that starts with the batch name and ends in digits, and the skipped-files folder) are not dealt out again. A folder whose name is already used in the batch folder is skipped and listed; with **Put them in a folder** its files go into the Skipped folder with their subfolders.
  - The order can be **Folder name** or **Date modified (oldest first)**, where a folder counts as the date of the newest file inside it. The amount starts at 100 for folders (1000 for files) until you type your own number. The batch name cannot be empty when you split folders.
  - The settings, the preview, the question before it starts, the log and the info boxes say folders where they mean folders. Splitting files works as before.
  - New test `tests/t_batches.py` (made-up folders only).
- **Launcher 1.6:** unchanged.
- **Retired:** File Toolkit 2.11 is in [`retired/file-toolkit/`](../retired/README.md).

## Release 2.11 (2026-12-21)

- **File Toolkit 2.11:**
  - **Duplicate Finder, compare two folders: Copy which files.** A drop-down next to **Copy the files that are not in both**: **Both** (the files only in folder 1 and the files only in folder 2, as before, and where it starts every time), **Only the files that are only in folder 1**, or **Only the files that are only in folder 2**. The lists always show everything; only the copy is limited. A file you did not choose is marked **Not copied** and a later copy with the other choice copies it, without comparing again.
  - The question before copying, the log and the log file say which files were chosen. It has an **i** explanation and goes on its own line on a phone. The choice is not remembered.
  - The engine is the same file as the Duplicate Finder program 2.9 uses (`src/compare.js`).
  - New test `tests/t_which.py` (made-up files only).
- **Launcher 1.6:** unchanged.
- **Retired:** File Toolkit 2.10 is in [`retired/file-toolkit/`](../retired/README.md).

## Release 2.10 (2026-12-20)

- **File Toolkit 2.10:**
  - **Duplicate Finder: compare two folders and copy what is not in both.** A **Task** box at the top of the tab. Choose folder 1, folder 2 and a folder for the copies (three separate folders); **Compare the folders** only reads and shows what is only in folder 1, only in folder 2 and in both (the same bytes in the other folder, whatever the name); **Copy the files that are not in both** copies every file that is in only one folder into the third folder, keeping its folder path. Folders 1 and 2 are only read, each copy is checked byte for byte, a name already used by a different file gets `(2)`, and a file that changed after the comparison is skipped (leave it, or put it in `Skipped`). **Download preview** saves the whole list as Excel, CSV or text. The first task, finding duplicates inside one folder, works as before.
  - On a phone, a wide result table scrolls inside its box instead of making the page wider than the screen.
  - The engine is the same file as the Duplicate Finder program 2.8 uses (`src/compare.js`), so both give the same answer.
  - New test `tests/t_two.py` (made-up files only).
- **Launcher 1.6:** unchanged.
- **Retired:** File Toolkit 2.9 is in [`retired/file-toolkit/`](../retired/README.md).

## Release 2.9 (2026-12-18)

- **File Toolkit 2.9:**
  - **A "Save a log file" tick** above the log's file name on every tab. It starts ticked; unticked, no log file is saved. One choice for the whole program, remembered on this computer. It has an **i**.
  - **A "Save a skipped-files log" tick** for the Excel list of skipped files, in the same way.
- **Launcher 1.6:** shared code update, nothing you will notice.
- **Retired:** File Toolkit 2.8 and Launcher 1.5 are in [`retired/`](../retired/README.md).

## Release 2.8 (2026-12-18)

- **File Toolkit 2.8:**
  - **An "i" next to every setting and every result.** Press it and a small box explains it in plain words; Esc, a tap outside or a second tap closes it. The step-by-step panel on the right stays.
  - The About tab and the how-to panel are not changed.
- **Launcher 1.5:** shared code update, nothing you will notice.
- **Retired:** File Toolkit 2.7 and Launcher 1.4 are in [`retired/`](../retired/README.md).

## Release 2.7 (2026-12-16)

- **File Toolkit 2.7:**
  - **Leave out the columns you do not need.** Every column in the **Columns…** box has a tick box; an unticked column is left out of the saved Excel, CSV or text file. The button says how many are left out, the choice is remembered, and at least one column always stays. *Standard order* is now **Standard columns** (ticks everything, first order).
  - The results of this program are log lines and a saved preview, so there are no result tabs here.
- **Launcher 1.4:** shared code update, nothing you will notice.
- Tests: new `tests/t_round5.py`; the others were run again.
- **Retired:** File Toolkit 2.6 and Launcher 1.3 are in [`retired/`](../retired/README.md).

## Release 2.6 (2026-12-16)

- **File Toolkit 2.6:**
  - **Bulk Renamer: Find and replace by pattern.** `#` is any one digit and `@` any one letter in Find; in Replace with each `#` or `@` is filled with the next digit or letter found: `R###C####` → `R###-C####` renames `R131C0026_trace.sor` to `R131-C0026_trace.sor`. Same number of `#` and `@` in both boxes, or it stops with a plain message. Instructions and examples above the boxes.
  - **Advanced options:** *Only a complete ID*, *Use regular expressions* (`$1`, `$2`), and a legend of every command.
  - Files that do not match are skipped with the reason and follow the skipped-files choice from 2.5.
- **Launcher 1.3:** unchanged.
- Tests: new `tests/t_round4.py`; the others were run again. The shared pattern engine is `brand/js/pattern.js` (also used by Excel Cleanup).
- **Retired:** File Toolkit 2.5 is in [`retired/`](../retired/README.md).

## Release 2.5 (2026-12-15)

- **File Toolkit 2.5:**
  - **Drag to sort the columns.** In the **Columns…** box you can drag a column to where you want it (mouse: anywhere on the row; touch: the dots at the left). The up and down arrows stay.
  - **You decide what happens to skipped files.** Under *Settings* on Organizer, Gather Files, Split into Batches, Bulk Renamer, Copy and Compare and Duplicate Finder: **Leave them where they are** or **Put them in a folder** (default name `Skipped`, inside the destination, editable, remembered). Either way an Excel log (`Skipped_files_{stamp}.xlsx`, with a name box) has a row for every skipped file: name, the folder it was in, why it was skipped, what was done, where it is now. Leave: the log downloads and no folder changes. Put in a folder: each file is copied there, checked byte for byte, then removed from where it was (copy-only jobs copy it and the original stays); the log is saved in that folder. Nothing is deleted.
  - **Organizer:** the old *Unsorted* choice is folded into this; folders already called Unsorted stay where they are.
  - **Excel Match:** log only (cells kept because they already held something).
  - A folder called Skipped is not searched again (Gather Files when putting files in a folder, Duplicate Finder, the Dupes tab).
- **Launcher 1.3:** shared code update, nothing you will notice.
- Tests: new `tests/t_round3.py`; the others were run again.
- **Retired:** File Toolkit 2.4 and Launcher 1.2 are in [`retired/`](../retired/README.md).

## Release 2.4 (2026-12-14)

- **File Toolkit 2.4:**
  - **Look: light and dark.** A **Look** button in the header (next to the other buttons) cycles **Auto** (follows the computer's own light or dark setting), **Light** and **Dark**. Your choice is remembered. Printed labels and PDFs stay white.
  - **Name every download.** Each download has a name box with a standard name you can change; it is remembered. `{date}` (2026-12-14), `{time}` (1350) and `{stamp}` (20261214_135001) are filled in when you save; **Use the standard name** puts it back. This is for downloads only; files written into a folder you chose keep their own names.
  - **Choose the column order.** A **Columns…** button beside Download / Save lets you move columns up or down in the Excel, CSV and text files it saves. Order only: nothing is left out. It is remembered; **Standard order** puts it back.
  - **Browse or drop.** Wherever a program asks for a file or a folder you can click the button or drag the file or folder onto the box.
  - Every tab that saves a preview or a log has a name box for each file, and a Columns button for the preview. The standard names are unchanged.
- **Launcher 1.2:** the Look button and the dark look.
- Tests: `tests/t_toolkit.py` extended (name boxes, column order, folder drop, dark look). `tests/t_refresh.py` now reads the newest build.
- **Retired:** File Toolkit 2.3 and Launcher 1.1 are in [`retired/`](../retired/README.md).

## Release 2.3 (2026-12-10)

- **File Toolkit 2.3:**
  - **A Refresh button on every tab** (top right of the tab, beside its name). It starts only that tab over; every other tab keeps what it is doing. If the tab is busy it asks first, then stops the job. Files already moved or copied stay done.
  - **The Tabby Technologies look**, shared with every program in the repository. No tool changed how it works.
  - Permanent web address with no version number: `open/file-toolkit/` on the project's web page.
- **Launcher 1.1:** the same look. Nothing else changed.
- Tests: `tests/t_refresh.py` (new). `tests/t_toolkit.py` now reads the expected version from the file name, so it does not need editing for each release.
- **Retired:** File Toolkit 2.2 is in [`retired/`](../retired/README.md).

## Release 2.2 (2026-12-09)

- **File Toolkit 2.2:**
  - **Better progress bar on every tool.** The bar now shows what it is doing ("Moving file 1,204 of 6,000"), the percent and about how long is left, as in OTDR Trace Tools. While the tool is still looking through folders and cannot know the total yet, the bar moves back and forth and counts the items found so far. **Stop** works at any point, including while folders are being read. The screen is kept awake while a tool works, so a long job is not cut short by the computer going to sleep.
  - **Save the preview as Excel, CSV or text.** Every tab that shows a preview, a search or a check (Organizer, Gather Files, Copy and Compare, Folder Report, Folder Check, Bulk Renamer, Split into Batches, Duplicate Finder and Excel Match) now has **Save the preview as** under the progress bar. The file has **every** row, not only the lines shown on screen. The Excel file has a bold, frozen header, filters and a Summary sheet. Saving it changes nothing in your folders. Folder Report's *Every file* export also offers text now.
  - **Duplicate Finder checks every byte.** The tab now uses the same engine as the new standalone Duplicate Finder 2.1: same size, then a SHA-256 fingerprint of the whole file (any size), then each extra copy is compared with the copy that stays, byte for byte. Files with the same information in a different format (a `.pdf`, a `.trc` and a `.sor`) are different files and are never called duplicates. Files that look like copies of each other but differ are listed as *look alike, not duplicates*. The cleanest name stays by default.
  - **Removed from the Duplicate Finder tab:** the two quick modes (*same name and size*, *same size only*) could call different files duplicates and move them. The old 256 MB shortcut (first and last 4 MB only) is gone too.
  - Folder Report's file-name list and Excel Match's preview now save every matched row.
- Tests: `tests/t_toolkit.py` (new) runs the program in a headless browser and checks the progress text, Stop, and every saved preview in all three formats.
- **Retired:** File Toolkit 2.1 is in [`retired/`](../retired/README.md).

## Release 2.1 (2026-12-01)

- **File Toolkit 2.1:** removed the Snarky How-To tab, and the line about it on the About tab. The tools did not change. Tab order and hidden tabs saved in 2.0 carry over.
- **Retired:** File Toolkit 2.0 is in [`retired/`](../retired/README.md).

## Release 2.0 (2026-12-01)

- **File Toolkit 2.0:** the single-tool programs and File Toolkit 1.0 are combined into one program with nine tool tabs.
  - **Organizer** now also sorts by a pasted list (was Organize by List).
  - **Gather Files** replaces Flatten Folders, PDF Collector and Pull by List.
  - **Copy and Compare** replaces Copy and Verify, Merge Folders and Compare Two Folders.
  - **Folder Report** replaces Folder Name List, Folder Size Report and Inventory Export.
  - **Folder Check** replaces No-PDF Check, Empty Folder Cleaner and Name Pattern Checker.
  - **Duplicate Finder** and **Excel Match** are now tabs. Bulk Renamer and Split into Batches are carried over.
  - The two PDF tabs are gone. [OTDR Trace Tools](../otdr-trace-tools/README.md) does those jobs.
- Fixed: copying no longer replaces a file that has contents and shares a name with a file of a different size.
- Fixed: collecting PDFs skips a file only when its contents are identical, not just its name and size.
- Fixed: scan results are cleared when another folder is chosen, so a button can't act on the earlier folder.
- Fixed: Excel Match writes its log in *Inside one sheet* mode.
- Changed: empty folders are checked again just before removal.
- Changed: the `PDF`, `NoPDF` and `Duplicates` output folders are left out whatever capital letters they use.
- Changed: tab order and hidden tabs start at the default.
- **Retired:** all single-tool programs, File Toolkit 1.0 and Kit Builder 1.0 are in [`retired/`](../retired/README.md). The Launcher stays at 1.0.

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
