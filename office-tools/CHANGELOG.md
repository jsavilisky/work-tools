# Changelog

Newest first. Version numbers are in each program's file name, tab title, header badge and log.

## 2026-12-18 - Round 16: the log tick is remembered (List Compare 2.7, Excel Cleanup 1.10, Workbook Merge and Split 1.8, PDF Merge and Split 1.7, Label Maker 1.7, Test Time Averages 1.5)

* **The "Also download a change log" tick is remembered.** It still starts ticked. Untick it once and it stays unticked on this computer until you tick it again. The *Download log of last run* button still works either way.
* **PDF Merge and Split:** when a merge makes several parts and they come down as one zip, the `_merge_log.txt` inside the zip now follows the tick too.
* **"Save a skipped-files log" tick** for the Excel list of skipped files (the programs that skip files), also remembered.
* Retired: the previous versions are in [`retired/office-tools/`](../retired/README.md).

## 2026-12-18 - Round 7: an "i" next to every setting and result (List Compare 2.6, Excel Cleanup 1.9, Workbook Merge and Split 1.7, PDF Merge and Split 1.6, Label Maker 1.6, Test Time Averages 1.4)

* **An "i" next to every setting and every result.** Press it and a small box explains it in plain words; Esc, a tap outside or a second tap closes it. The step-by-step panel on the right stays. It covers every tick box, drop-down and name box, every total above the results, and every column heading of the results tables. The shared parts (the sheet picker, *Save this table as*, *Columns*, the change log tick box, the name box) have the same words in every program. A column or a sheet that comes from your own file gets a short "i" that says so.
* The program tests were run with a checker that lists anything on screen without an "i" (set `TT_MISS=<file>` when running a test); nothing was left. `tools/t_info.py` opens each program on a desktop and on a phone in the dark look.
* Tests updated: the *Save this table as* bar now starts with an "i", so `t_round2.py` and `t_progress_save.py` skip it when they look for the Download button.
* **Retired:** the six previous versions are in [`retired/office-tools/`](../retired/README.md). File Tools 1.8 carries the new versions.

## 2026-12-17 - Round 6: leave columns out of the merged file, the split files and the cleaned file (Excel Cleanup 1.8, Workbook Merge and Split 1.6)

* **Correction.** Round 5's Columns box only covered the *Merge report* and *Split groups* tables, **not** the merged workbook, the split files or Excel Cleanup's cleaned file, and its note that *Source file* and *Source sheet* could now be left out was wrong. Round 6 fixes that.
* **A column list with tick boxes** under a new **Preview and columns** tab in **Workbook Merge and Split** (merge and split) and **Excel Cleanup**. Each column shows its letter and heading; an unticked column is left out of the downloaded `.xlsx`, `.csv` or zip (every split file, every sheet, and the Index sheet). A preview of the first rows shows what you will get, **Tick all** puts everything back, at least one column always stays, and a second **Download** button sits under the list. The *Merge report*, *Split groups* and *What changed* lists are on their own tabs, as before.
* **Remembered by column heading.** A column headed *Source file* stays out next time whichever letter it is in. To keep this visible, the note above the tabs says how many columns are left out and names them, the change log has a *Columns left out* section, and the tab label says *(N left out)*. A column with no heading of its own (*Column C*, or a sheet with no header row) is not remembered.
* **Split builds its files when you click Download** (not at *Split it*), so you can change the ticks and download again. Excel Cleanup has a sheet choice for the picker when two or more sheets were cleaned; *Duplicates removed* and sheets that were not changed are copied as they are.
* New versions: Excel Cleanup 1.8, Workbook Merge and Split 1.6 (File Tools 1.6 carries both). The other programs do not change. New test `tests/t_round6.py` (made-up data). Older tests updated for the renamed tab (`t_round5.py`, `t_pattern.py`, `t_progress_save.py`). **Retired:** Excel Cleanup 1.7 and Workbook Merge and Split 1.5 are in [`retired/`](../retired/README.md).

## 2026-12-16 - Round 5: leave out columns, result tabs (List Compare 2.5, Excel Cleanup 1.7, Workbook Merge and Split 1.5, PDF Merge and Split 1.5, Label Maker 1.5, Test Time Averages 1.3)

* **Leave out the columns you do not need.** Every column in the **Columns…** box has a tick box. An unticked column is left out of the saved Excel, CSV or text file **and** out of the table on the screen (the screen keeps the original order). The button says how many are left out, the choice is remembered, and at least one column always stays. *Standard order* is now **Standard columns** (ticks everything, first order). A table of Workbook Merge and Split's merge option can now drop *Source file* and *Source sheet* when you do not need them.
* **Result tabs** in two programs: **Excel Cleanup** (*What changed* opens first, then *Preview*) and **Test Time Averages** (*Time to do each cable*, *Time from one cable to the next*, and *All test units* only when the file has more than one). List Compare already had its own tabs; the others show one list or table, so there is nothing to split.
* New test `tests/t_round5.py`. The other office tests were updated for the new wording and tabs and run again. **Retired:** the previous versions are in [`retired/`](../retired/README.md).

## 2026-12-16 - Round 4: Excel Cleanup 1.6, find and replace by pattern

* **New in Excel Cleanup:** **Find and replace by pattern.** A new tick box opens a section like Find and replace. In a rule, `#` is any one digit and `@` any one letter; on the right of `=>` each `#` or `@` is filled with the next digit or letter found: `R###C#### => R###-C####` turns `R131C0026` into `R131-C0026` everywhere in a cell, even inside longer text. Instructions with examples sit above the rules box. Tick **Advanced options** for regular expressions (`(R\d{3})(C\d{4}) => $1-$2`), *Only a complete ID*, and a legend of every command. Off by default. A mismatch in the number of `#` or `@` is stopped with a plain message.
* New test `tests/t_pattern.py` (made-up IDs). The shared pattern engine is `brand/js/pattern.js`; the other office programs do not change. **Retired:** Excel Cleanup 1.5 is in [`retired/`](../retired/README.md).

## 2026-12-15 - Round 3: drag to sort columns

* **Drag to sort the columns.** In the **Columns…** box you can drag a column to where you want it (mouse: anywhere on the row; touch: the dots at the left). The up and down arrows stay.
* New versions: List Compare 2.4, Excel Cleanup 1.5, Workbook Merge and Split 1.4, PDF Merge and Split 1.4, Label Maker 1.4 and Test Time Averages 1.2. Only the programs with a Columns box show the change; the others carry the same shared code, so you will not notice anything. The old versions are in [`retired/`](../retired/README.md).
* These programs do not move or rename files, so the skipped-files choice (File Toolkit, OTDR Trace Tools, Folder Tools) does not apply to them.

## 2026-12-14 - Round 2: Look, file names, column order, drop

* **Look: light and dark** in every program. A **Look** button in the header (Auto, Light, Dark) follows the computer's own setting until you choose; your choice is remembered. Printed labels and PDFs stay white.
* **Name every download.** A name box with a standard name you can change, remembered, with `{date}`, `{time}` and `{stamp}` filled in when you save. Excel Cleanup: `{file}_cleaned`. Label Maker: `Labels`. List Compare: `List_Compare_Results` and `Audit_Results`. Workbook Merge and Split: `Merged` and `Split`. PDF Merge and Split: `Merged`, and the split names. Every saved table (**Save this table as**) has its own box. Refresh keeps a remembered name.
* **Choose the column order** with a **Columns…** button beside Download on every saved table (List Compare, Workbook Merge and Split, Test Time Averages). Order only; remembered.
* **Browse or drop.** A folder can now be dragged onto the folder boxes (List Compare's folder check, and the whole-folder boxes in Workbook Merge and Split and PDF Merge and Split). Files could already be dropped; they still can..
* **Test Time Averages v1.1** now gives **how long it takes to do a cable** (first test to last test, averaged) and **how long from one cable to the next**. Version 1.0's "average minutes between tests" is gone. A cable with one test is left out of the first average and counted; the limit leaves out any cable or gap longer than it.
* New versions: List Compare 2.3, Excel Cleanup 1.4, Workbook Merge and Split 1.3, PDF Merge and Split 1.3, Label Maker 1.3, Test Time Averages 1.1. The old versions are in [`retired/`](../retired/README.md).
* New test `tests/t_round2.py`.

## 2026-12-14 - Test Time Averages v1.0 and Label Maker v1.2

* **New: Test Time Averages v1.0.** Reads an Excel or CSV list of test results and gives the average minutes between tests on the same cable, and between one cable and the next. You choose which column holds the date, the time, the cable ID, the connector and the serial number of the test unit; with more than one test unit you pick one. Optional limit to ignore long gaps (lunch, overnight). Saves everything as one Excel workbook, with a log. It is a tab in File Tools 1.1, and is in the Office tools zip. New test `tests/t_timeavg.py`.
* **Label Maker v1.2:** a new sheet choice, **Plain paper**. It prints on ordinary Letter paper: you type how many labels go **across** and **down** (and the space around the page edge), the labels fill the page, and cut lines are drawn by default. The copies options are unchanged. Label Maker v1.1 is in [`retired/office-tools/`](../retired/README.md). New test `tests/t_label_plain.py`.
* The other four programs did not change.

## 2026-12-14 - Excel Cleanup v1.3

* **Excel Cleanup v1.3:** the **Find and replace** instructions are now written in a box **above** the rules box, with the steps and two examples (`Sch => School` and `N/A =>`), so a new tech does not have to guess the `find => replace` format.
* **Split columns** has a new **Split at** drop-down under it: every one (as before), the first one only, the last one only, the 2nd one only, the 3rd one only. Short examples sit above the fields. The "Most pieces" box only shows for "every one". A cell that does not have that many separators is left whole in the first new column.
* The other four programs did not change. Excel Cleanup v1.2 is in [`retired/office-tools/`](../retired/README.md). New test `tests/t_cleanup_split.py`.

## 2026-12-10 - Refresh button and the Tabby look

* **List Compare v2.2, Excel Cleanup v1.2, Workbook Merge and Split v1.2, PDF Merge and Split v1.2 and Label Maker v1.1** each have a **Refresh** button at the top right of the screen, next to its title. It puts the screen back to how it was when you opened it. In **List Compare** each of the two tabs has its own Refresh, and one tab never touches the other. If a job is running, Refresh asks first and then stops it. Your original files are never changed.
* **The Tabby Technologies look:** a slate header with the logo, teal buttons, and the version badge, the same in every program in the repository.
* A permanent web address for each program (`open/list-compare/`, `open/excel-cleanup/`, `open/workbook-merge-split/`, `open/pdf-merge-split/`, `open/label-maker/`), with no version number in it.
* **Excel Cleanup, Workbook Merge and Split, PDF Merge and Split and Label Maker** now say in their headers what they do ("Clean up a sheet", "Merge or split workbooks", "Merge or split PDFs", "Make labels").
* New test `tests/t_refresh.py`. The other tests find the newest version by themselves. The old versions are in [`retired/office-tools/`](../retired/README.md).

## 2026-12-09 - progress bar and saving tables

* **List Compare v2.1, Excel Cleanup v1.1, Workbook Merge and Split v1.1 and PDF Merge and Split v1.1** now have a better progress bar, like the one in OTDR Trace Tools: `x of y`, the percent, about how long is left, a **Stop** button, and the screen is kept awake while a job runs. Stop ends the job and saves nothing. Before, there was a bar and a line of text only.
* **Save this table as Excel, CSV or text.** Every results table (List Compare, the folder check, Cleanup's changes list and cleaned sheet, the merge and split reports, the PDF output lists) has a bar above it. It saves the whole table, not only the rows shown on screen. Excel Cleanup's *cleaned sheet* table saves the whole cleaned sheet.
* A job that fails now hides its progress bar instead of leaving it on screen.
* **Label Maker v1.0** did not change (it has no results table). The old versions of the four programs are in [`retired/office-tools/`](../retired/README.md).
* New test `tests/t_progress_save.py`.

## 2026-12-01 - List Compare v2.0

* **List Compare v2.0** now holds two tabs: *Compare two lists* and *Check a folder against a list (Expected vs Actual)*. The second is the former Expected vs Actual Audit program; its matching, results, Excel report and log work as before. The log and the report's Summary sheet now name List Compare.
* **Expected vs Actual Audit v1.0** and **List Compare v1.0** are retired to [`retired/office-tools/`](../retired/README.md).
* The other four programs did not change and stay at v1.0.

## 2026-11-27 - packaging

* Gathered the six office programs into one repository-ready folder: finished programs, build source, bundled libraries and license texts, tests, and a full README.
* Build script now writes to `programs/` and reads libraries from `source/lib/` so it works from a fresh checkout.
* Tests moved into the package, made portable (relative paths, `CHROME_PATH`), and a barcode/QR scan-back check was added (`t_labels_verify.py`).
* The rebuilt programs are byte-identical to the v1.0 files delivered earlier - no program changed.

## v1.0 - first release (all six programs)

* **List Compare v1.0** - only in A / only in B / in both / duplicates; four matching options; copy lists; Excel results workbook with summary; log.
* **Expected vs Actual Audit v1.0** - Excel/CSV list of IDs vs the file names in a folder; four match types; required file types; OK / MISSING / MISSING TYPE / MULTIPLE statuses; unmatched-files tab; Excel report; log.
* **Excel Cleanup v1.0** - hidden junk, trim, case, find/replace, leading zeros, numbers stored as text, blank rows/columns, duplicates (with removed-rows sheet), split and combine columns; `.xlsx` or `.csv` output; log.
* **Workbook Merge and Split v1.0** - merge many workbooks/CSVs by header name or position with source columns and a per-file report; split by column value or by row count into a zip of files or one workbook with a sheet per group; log.
* **PDF Merge and Split v1.0** - merge with natural sorting, bookmarks per file and optional size-limited parts; split every page / every N pages / page ranges / remove pages with `{name}` `{part}` `{pages}` file-name tokens; damaged PDFs skipped and listed; log.
* **Label Maker v1.0** - Code 128 barcodes and QR codes; six Avery-style sheet layouts, three single-label sizes and a custom sheet editor; up to three text lines from column names; copies by number or column; start-on-label and test outlines; live preview; per-label warnings; log.
