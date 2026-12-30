# Changelog

Newest first.

## 2026-12-30 - Round 38: Work Tools Fast 1.0 (a separate, faster page to compare with Work Tools)

* **New page, Work Tools Fast 1.0** (`open/work-tools-fast/`, listed on the tools page under Work Tools). It is Work Tools 1.4 with faster file and folder tools; Work Tools 1.4 and every other page are **byte for byte as they were**.
* **Moves are renames** (Organizer, Gather Files, Split into Batches in both modes, the skipped-files copy): the browser changes the folder entry instead of copying the file and deleting the original. The browser cannot move a folder, so Split makes the batch folder and renames each file in, and removes the old folder only when it is empty. A refused rename leaves the file (or the whole folder, put back) where it was and says so; it copies, checks and deletes only when the browser has no rename at all.
* **Every copy is checked byte for byte** right after it is written, in all these tools and in the folder check's copy; a bad copy is removed and reported. Copy and Compare has a new tick for the byte-for-byte compare of the whole folder pair (ticked to begin with).
* **Files at once** (1 to 8, starting at 4) in Organizer, Gather Files, Copy and Compare and Split into Batches, with a lock per destination name, so the result is the same as one at a time.
* **Undo** renames a moved file back; **Split's carry-on** finishes a folder stopped half way by renaming the rest in, never replacing a file; a folder in the last batch counts as cut off only when its files are byte for byte the same as the original's.
* **Correction to earlier rounds:** File Toolkit 2.15 (Work Tools 1.4) compared byte for byte only in Split's folder mode and for skipped files; Organizer, Gather Files and Split (files) copied then deleted without comparing, and Copy and Compare's *Verify* checked only that the file was there with the same size. Work Tools 1.4 is left exactly like that; Work Tools Fast fixes it.
* **Timing on made-up files** (`workfast/tests/compare_speed.py`, the browser's own file system, which has no virus scanner and no slow disk, so these are not real-drive numbers): Gather Files, 600 files in 60 folders: Work Tools **3.7 s**, Work Tools Fast **1.2 s**. Split into Batches, 100 folders of 20 files: Work Tools **12.4 s**, Work Tools Fast **2.6 s**. Same result in both (same counts, same bytes). Your real drive took about 0.3 to 0.4 s a file in Work Tools 1.4, which is far more than this test shows, so the real gain depends on what slows your computer down (most likely the security software looking at every file written), and is **not measured yet**: time one real job in both pages.
* Built with `workfast/file-toolkit/build.py` (File Toolkit **3.0**) and `hubs/src/shell_workfast.src.html`; the tools page is version 1.11.
* Tests: `workfast/tests/t_fast.py` (51 checks: page loads and settings; Files at once limits; Gather by rename with names, date modified and bytes; Undo; 8 at once equals 1 at a time; browser without rename; damaged copy caught in Gather and in Copy and Compare; Split files; Split folders with an empty sub-folder, journal and Undo; Stop then carry on; a folder stopped half way; a refused rename puts the folder back; same-name folder in the last batch; Organizer; byte-for-byte compare of a 4 MB file and a one-byte flip). All other suites pass unchanged.

## 2026-12-30 - Round 37: Work Tools 1.4 (fold-away sections, Join PDFs by cable also in the original folder)

* **Work Tools 1.4: fold-away sections in every tool.** Each step of a tool (the cards headed *1. Choose the folder*, *2. Settings* and so on) folds to one line when you click its heading (or press Enter or Space on it). The folded line keeps a short summary of what is set in it (up to three things, then *+2 more*), and the tools that ask for it still show what matters when everything is folded: **Collapse all sections / Expand all sections** sit above any tab with three or more sections and leave the cards that run something (Run, Create, Join now …) and the progress and log open. Everything starts open each time; nothing is remembered. The program inside each tool is not changed for this: the page does it from outside, so the same tools in the other pages are as they were.
* **Join PDFs by cable puts a copy in the original folder** (OTDR Trace Tools **2.16**, Work Tools' own copy). New tick in step 2: **Also put a copy in the original folder** (ticked to begin with). Each joined PDF is also added to the folder that holds most of that cable's PDFs (when two folders hold the same number: the first one in the list; a cable with PDFs in several folders gets one copy). Cables joined on an earlier run get their copy too, without being joined again. The preview and the Excel plan have an **Original folder** column and say *Copy*, *Replace the older copy*, *Already there*, *Left alone* or *No permission*; the log and the log file list every copy.
* **Never replaces a PDF this program did not make:** a PDF with the same name in the original folder that has no hidden list of sources is left alone and listed. A joined PDF this program made earlier may be replaced when the cable has new PDFs (that cannot be put back; the undo says so). The joined PDFs that are found among your PDFs are **not joined again** (the preview and the log say how many). The folder for the joined PDFs still decides which cables are done. The PDFs you added are still never changed, moved or deleted.
* **Permission:** the folders are now added with permission to write, and when Chrome has not given it (a dropped folder, a new day) it asks as soon as you click Preview or Join; if it is refused, no copies are made in that folder and the join itself carries on.
* **Undo:** the copies are written into the undo journal like the joined PDFs, so *Undo* removes them (only while they are still the size they were made). **Fixed (from 1.3):** after a normal run the undo check also said some changes *cannot be undone* (the note written just before each new file is made); now it says that only when a run really stopped in the middle of a file.
* **EXFO Tools 1.12, Folder Tools 1.9, File Tools 1.12 and Bid Tools 1.0 / 1.1 are byte for byte as they were**, and so are the stand-alone programs. The tools page has one new row, Work Tools 1.4.
* Tests: `worktools/tests/t_fold.py` (new: 22 tools fold, summaries, Collapse all leaves the action cards open, keyboard, starts open after a reload), `worktools/tests/t_origcopy.py` (new: copy in the folder with most PDFs, a subfolder, a tie, a PDF made by hand is left alone, tick off then on, no permission, a new PDF replaces the copy, undo), `t_undo.py` (25 scenarios), `t_worktools.py` and all the OTDR Trace Tools tests run against the new page.

## 2026-12-30 - Round 36: Work Tools 1.3 (undo journal, the rest of the tools)

* **Work Tools 1.3:** the undo journal now also covers **Duplicate Finder** (both ways: moving the extra copies aside, and copying into a third folder), **Date Folder Creator**, and the three OTDR tabs that change files: **Sort by ID, Join PDFs by cable and Rename**. Each has the same tick, **Keep an undo journal** (ticked to begin with), and the Undo folder panel undoes them the same way as the first five.
* **Versions inside:** File Toolkit **2.15** (Work Tools' own copy), Date Folder Creator **2.8** (new copy in `worktools/date-folder-creator/`) and OTDR Trace Tools **2.15** (new copy in `worktools/otdr-trace-tools/`). The 2.12, 2.7 and 2.14 programs that the other pages use are not touched.
* **New in the journal:** a file removed because an identical copy was already there (Duplicate Finder, Sort by ID) is put back from that copy, and only while the copy is still the same size. A joined PDF that **replaces an older joined PDF** cannot be put back (the older file is gone); the undo says so and leaves it alone, and the PDFs it was made from were never changed. A joined PDF that is new is removed on undo.
* The journal now writes one change at a time even when a tool works on several files at once (Duplicate Finder reads four at a time).
* **EXFO Tools 1.12, Folder Tools 1.9, File Tools 1.12 and Bid Tools 1.0 / 1.1 are byte for byte as they were**, and so are the stand-alone programs.
* Not yet: Join PDFs by cable also putting a copy in the original folder, and fold-away sections in every tool (next round).
* Tests: `worktools/tests/t_undo.py` now has 25 scenarios (Duplicate Finder both ways, a removed duplicate put back, Date Folder Creator with a folder that has your file in it, Sort by ID move and copy, Join PDFs by cable including the replaced PDF, Rename); the original File Toolkit, OTDR Trace Tools and Date Folder Creator tests run against the new copies (copies of the OTDR and Date Folder Creator tests live next to them).

## 2026-12-30 - Round 35: Work Tools 1.2 (undo journal, first five tools)

* **Work Tools 1.2:** the **Undo folder** button now does something. The tools that come from File Toolkit are **2.14** (Work Tools' own copy): **Bulk Renamer, Organizer, Gather Files, Split into Batches and Copy and Compare** have a tick, **Keep an undo journal** (ticked to begin with), and write down every rename, move, copy, folder made and empty folder removed in the undo folder *before* they do it (one small file at a time, so a long run never rewrites what it has written). If the journal cannot be written the run stops before changing the next file. With no undo folder chosen they work as before and say the change cannot be undone; if the folder needs the browser's OK again they ask first.
* The Undo folder panel lists the last runs (newest first, with how many changes, whether it finished, and the folders it worked in). **Undo…** checks what is on the disk now and says what will be undone and what cannot be (changed since), then **Undo now**. Moves are copied back, checked byte for byte and only then removed; copies and folders the run made are removed only if they still look the way the run left them; whatever changed is left alone and listed. A stopped run can be undone, and a run can be undone in more than one go. The folders of an old run are asked for again by name if the browser no longer holds them. **Clear old journals** keeps the last 30 of each tool.
* **EXFO Tools 1.12, Folder Tools 1.9, File Tools 1.12 and Bid Tools 1.0 / 1.1 are byte for byte as they were**, and so are the stand-alone programs.
* Not yet: Duplicate Finder, the OTDR tools (Sort by ID, Join PDFs by cable, Rename) and Date Folder Creator have no journal yet (next round).
* Tests: `worktools/tests/t_undo.py` (new: 17 scenarios with made-up folders), `t_worktools.py` (the tick is in the tools, the page opened from a file reaches the journal), and the File Toolkit tests run against 2.14.

## 2026-12-30 - Round 34: Work Tools 1.1 (Split into Batches carries on where it stopped)

* **Work Tools 1.1:** the tools that come from File Toolkit are File Toolkit **2.13**, which is Work Tools' own copy (`worktools/file-toolkit/`). **Split into Batches** has a new tick, **Carry on an earlier run (skip what is already in a batch folder)**, ticked to begin with. A run you stopped (the Stop button, or the browser closed) carries on where it left off: what is already inside a batch folder counts as done, the batch it stopped in is topped up, the numbering goes on after the highest batch with the same digits, the preview says how many are done and how many are left, and the log ends with *Stopped: 540 of 1,000 done. Run it again with the same settings to carry on.* Files and folders, Move and Copy. See [`worktools/file-toolkit/CHANGELOG.md`](../worktools/file-toolkit/CHANGELOG.md).
* **EXFO Tools 1.12, Folder Tools 1.9, File Tools 1.12 and Bid Tools 1.0 / 1.1 are byte for byte as they were**, and so are the stand-alone programs (File Toolkit stays at 2.12 for them).
* Tests: `worktools/file-toolkit/tests/t_carryon.py` (new), `t_batches.py` and `t_round3.py` (copies that run the earlier behaviour with the tick off), and the other File Toolkit tests run against 2.13; `worktools/tests/t_worktools.py` checks the tick is in Work Tools and not in the other pages.

## 2026-12-30 - Round 33: Work Tools 1.0 (new page; the other pages are not touched)

* **New page, Work Tools 1.0:** all 25 tools of EXFO Tools, Folder Tools and File Tools in one page, with the list of tools down the left side (layout B of the four mock-ups): three folding headings, section labels, a **Find a tool** box, **Open all / Close all**, and `#tool` addresses. On a phone the list is behind a **Menu** button.
* **Padlock** to arrange the tools in your own order (drag or up/down arrows; locked every time the page opens; **Reset to the original order**) and an **Undo folder** button (one parent folder for all the tools, remembered by the browser; version 1.0 keeps the order of the tools in it, the undo journals come in the next rounds).
* The programs inside are the same as in the three older pages (File Toolkit 2.12, OTDR Trace Tools 2.14, Date Folder Creator 2.7 ...). **EXFO Tools 1.12, Folder Tools 1.9, File Tools 1.12 and Bid Tools 1.0 and 1.1 are byte for byte as they were**, and so are their zips and addresses. On the tools page there is one new row, Work Tools, at the top (the colour stripes of the other rows moved down one place with it).
* `build_hubs.py` 1.1: a page can name its own shell (`"shell"`) and headings (`"tops"`) in `hubs.json`; the pages without them build exactly as before.
* Tests: `worktools/tests/t_worktools.py` (new, file:// and http://, desktop and phone); `tools/t_index.py` and `tools/t_info.py` know the new page; `hubs/tests/t_hubs.py` skips it (it has its own test).

## 2026-12-29 - Round 32: Bid Tools 1.1 (Bid Tools 1.0 is kept)

* **Bid Tools 1.1:** the Job Bid tab is Job Bid Calculator 1.4 (the time for the job stays at the top while you scroll, each cable is done by one tester, a Scoping card; see [`bid-calculator/CHANGELOG.md`](../bid-calculator/CHANGELOG.md)). The Test Times tab is still Test Times 1.6, as asked.
* **Bid Tools 1.0 stays exactly as it was:** `programs/Bid_Tools_v1.0.html` and its zip are byte for byte the same, and it has its own address on the tools page, `open/bid-tools-1-0/`. `build_hubs.py` has a new `"keep"` list in `hubs.json` for this: a version listed there is not moved to `retired/hubs/` when a newer one is built.
* Tests: `tests/t_bidtools.py` and `tools/t_index.py` (two Bid Tools rows and two zips).

## 2026-12-23 - Round 30: Bid Tools is not changed (it keeps Test Times 1.6)

* Test Times by Fiber Count 1.7 is out on its own (see [`test-times/CHANGELOG.md`](../test-times/CHANGELOG.md)). **Bid Tools 1.0 is not updated:** the Test Times part in `hubs.json` points at the 1.6 file kept in `retired/test-times/`, so the page is byte for byte as before and `parts.lock.json` does not change. To put 1.7 into Bid Tools, change that part's `glob` back to `test-times/Test_Times_by_Fiber_Count_v*.html` and raise Bid Tools to version 1.1.

## 2026-12-22 - Round 28: Bid Tools 1.0

* **New page, Bid Tools 1.0:** the **Test Times** tab (Test Times by Fiber Count 1.6) and the **Job Bid** tab (Job Bid Calculator 1.3) side by side. The Job Bid tab uses the memory file the Test Times tab has open **by itself** and follows it when Test Times saves (a different file, or Don't use it, is never switched; a saved bid keeps its own rates). See [README](README.md).
* `build_hubs.py` can add a small script to one page (`"glue"` in `hubs.json`); only Bid Tools has one, so the other three pages are byte for byte as before.
* Test: `tests/t_bidtools.py`.

## 2026-12-21 - Round 21: Folder Tools 1.9 and File Tools 1.12

* The **Split into Batches** tab has **What to split**: **Files** (as before) or **Folders**. With Folders, the folders inside the chosen folder are dealt out into new batch folders and each folder keeps everything inside it, for example 1,000 folders at 100 per batch become 10 batch folders (File Toolkit 2.12 inside). EXFO Tools 1.12 is unchanged.
* Previous hub versions are in [`retired/hubs/`](../retired/README.md).

## 2026-12-21 - Round 20: Folder Tools 1.8 and File Tools 1.11

* The **Duplicate Finder** tab has **Copy which files** when it compares two folders: the files only in folder 1, the files only in folder 2, or both (File Toolkit 2.11 inside). It starts on Both each time. EXFO Tools 1.12 is unchanged.
* Previous hub versions are in [`retired/hubs/`](../retired/README.md).

## 2026-12-20 - Round 19: Folder Tools 1.7 and File Tools 1.10

* The **Duplicate Finder** tab can also **compare two folders and copy what is not in both** into a third folder (File Toolkit 2.10 inside). Choose folder 1, folder 2 and a folder for the copies, click **Compare the folders**, then **Copy the files that are not in both**. EXFO Tools 1.12 is unchanged.
* Previous hub versions are in [`retired/hubs/`](../retired/README.md).

## 2026-12-20 - Round 18: EXFO Tools 1.12

* The **Rename** tab of EXFO Tools has the new Rename type **Trace files and PDFs together, each with its own name** (one name for the `.sor` and `.trc` files, another for the PDFs, with saved pairs). This is OTDR Trace Tools 2.14 inside. Folder Tools 1.6 and File Tools 1.9 are unchanged.
* Previous hub version is in [`retired/hubs/`](../retired/README.md).

## 2026-12-18 - Round 17: EXFO Tools 1.11

* The **Rename** tab of EXFO Tools can fold its sections away (**▾** on each title, **Collapse all sections** / **Expand all sections** at the top). This is OTDR Trace Tools 2.13 inside. Folder Tools 1.6 and File Tools 1.9 are unchanged.
* Previous hub version is in [`retired/hubs/`](../retired/README.md).

## 2026-12-18 - Round 16: EXFO Tools 1.10, Folder Tools 1.6, File Tools 1.9

* The programs inside have the **Save a log file** tick (and the **Save a skipped-files log** tick): untick it and no log file is saved. Each program remembers its own choice.
* Previous hub versions are in [`retired/hubs/`](../retired/README.md).

## 2026-12-18 - Round 15: EXFO Tools 1.9

* **New tab: Trace to PDF**, in the OTDR traces group. It makes a PDF report from every `.sor` and `.trc` trace file in a folder, saved next to the trace file, laid out like the report the EXFO instrument makes. It is Trace to PDF 1.1 inside.
* **One list of Rename recipes** for trace fields and PDF fields (OTDR Trace Tools 2.11 inside). A recipe made for one kind loads for the other; a spot whose field is not there is left empty for you to pick.
* Folder Tools 1.5 and File Tools 1.8 do not change. EXFO Tools 1.8 is in [`retired/hubs/`](../retired/README.md).

## 2026-12-18 - Round 13: EXFO Tools 1.8, Folder Tools 1.5 and File Tools 1.8

* **An "i" next to every setting and every result** in every tab, and, in EXFO Tools, the **Cable ID formats** button on the OTDR tabs (OTDR Trace Tools 2.10). The new versions inside: EXFO Tools has OTDR Trace Tools 2.10, EXFO Exchange Job Builder 1.5 and List Compare 2.6. Folder Tools has File Toolkit 2.8 and Date Folder Creator 2.6. File Tools has File Toolkit 2.8, Excel Cleanup 1.9, Workbook Merge and Split 1.7, PDF Merge and Split 1.6, Label Maker 1.6 and List Compare 2.6.
* The old versions (EXFO Tools 1.7, Folder Tools 1.4, File Tools 1.7) are in [`retired/hubs/`](../retired/README.md).

## 2026-12-17 - Round 10: EXFO Tools 1.7 and File Tools 1.7

* **EXFO Tools 1.7:** the **Test times** tab is taken out of the OTDR traces group. It is now its own program, Test Times by Fiber Count. OTDR Trace Tools 2.9 is inside.
* **File Tools 1.7:** the **Test Time Averages** tab is taken out of the Excel and lists group. The program itself is still in the Office tools download.
* Folder Tools 1.4 does not change. EXFO Tools 1.6 and File Tools 1.6 are in [`retired/hubs/`](../retired/README.md).

## 2026-12-17 - Round 9: EXFO Tools 1.6

* **Test times knows the test unit.** The serial number under Location in each PDF picks the unit. With more than one unit there is a *Test unit* drop-down and a *By unit* tab, and the time from one cable to the next is worked out for each unit on its own. It is OTDR Trace Tools 2.8 inside.
* Folder Tools 1.4 and File Tools 1.6 do not change. EXFO Tools 1.5 is in [`retired/hubs/`](../retired/README.md).

## 2026-12-17 - Round 8: EXFO Tools 1.5

* **New tab: Test times**, in the OTDR traces group. It reads the PDFs and shows how long each cable took, the averages by connector count and fiber count, and the time from one cable to the next. It is OTDR Trace Tools 2.7 inside.
* Folder Tools 1.4 and File Tools 1.6 do not change. EXFO Tools 1.4 is in [`retired/hubs/`](../retired/README.md).

## 2026-12-17 - EXFO Tools 1.4

* **New tab: Join PDFs by cable**, in the OTDR traces group. It joins every PDF of one cable into one PDF in connector order, and skips the cables that are already done. It is OTDR Trace Tools 2.6 inside.
* Folder Tools 1.4 and File Tools 1.6 do not change. EXFO Tools 1.3 is in [`retired/hubs/`](../retired/README.md).

## 2026-12-17 - Round 6: File Tools 1.6

* **Leave columns out of the files you download.** **Excel Cleanup** (the cleaned file) and **Workbook Merge and Split** (the merged file and every split file) have a **Preview and columns** tab with a tick box for each column and a preview of the first rows. The choice is remembered by column heading, and the note above the tabs and the change log name what was left out.
* New versions inside File Tools: Excel Cleanup 1.8, Workbook Merge and Split 1.6. The other programs, EXFO Tools 1.3 and Folder Tools 1.4 do not change.
* File Tools 1.5 is in [`retired/hubs/`](../retired/README.md).

## 2026-12-16 - Round 5: EXFO Tools 1.3, Folder Tools 1.4, File Tools 1.5

* **Leave out the columns you do not need** in every tab's **Columns…** box: each column has a tick box, and an unticked column is left out of the saved Excel, CSV or text file (and off the screen where the screen shows the same table). The button says how many are left out. *Standard order* is now **Standard columns**.
* **Result tabs** where a tab has two or more separate results: Excel Cleanup (*What changed* | *Preview*) and Test Time Averages in File Tools, Duplicate Finder (*Identical sets* | *Look alike* | *Could not be read*) in Folder Tools, and the Sort by ID report (*What it would do* | *Things to check*) in EXFO Tools. Tabs with one list or table have no result tabs.
* New versions inside: OTDR Trace Tools 2.5, EXFO Exchange Job Builder 1.4, File Toolkit 2.7, Date Folder Creator 2.5, Duplicate Finder 2.5, List Compare 2.5, Excel Cleanup 1.7, Workbook Merge and Split 1.5, PDF Merge and Split 1.5, Label Maker 1.5, Test Time Averages 1.3.
* EXFO Tools 1.2, Folder Tools 1.3 and File Tools 1.4 are in [`retired/hubs/`](../retired/README.md).

## 2026-12-16 - Round 4: Folder Tools 1.3, File Tools 1.4

* **Find and replace by pattern** in two tabs: **Bulk Renamer** (Folder Tools, for file names) and **Excel Cleanup** (File Tools, for cells). `#` is any one digit and `@` any one letter, and the right side is filled in order: `R###C#### => R###-C####` turns `R131C0026` into `R131-C0026`. Tick **Advanced options** for regular expressions, *Only a complete ID* and a legend of every command.
* New versions inside: File Toolkit 2.6 and Excel Cleanup 1.6. EXFO Tools 1.2 is unchanged.
* Folder Tools 1.2 and File Tools 1.3 are in [`retired/hubs/`](../retired/README.md).

## 2026-12-15 - Round 3: EXFO Tools 1.2, Folder Tools 1.2, File Tools 1.3

* **Drag to sort the columns** in every tab's **Columns…** box (mouse anywhere on the row, touch with the dots at the left); the arrows stay.
* **You decide what happens to skipped files** in the tabs that move, copy or rename files (Sort by ID, Organizer, Gather Files, Copy and Compare, Bulk Renamer, Split into Batches, Duplicate Finder): leave them where they are, or put them in a folder named **Skipped** (editable, remembered), with an Excel log of every skipped file and why. Date Folder Creator and Excel Match only make a log (nothing is moved).
* New versions inside: File Toolkit 2.5, OTDR Trace Tools 2.4, EXFO Exchange Job Builder 1.3, List Compare 2.4, Excel Cleanup 1.5, Workbook Merge and Split 1.4, PDF Merge and Split 1.4, Label Maker 1.4, Test Time Averages 1.2, Date Folder Creator 2.4, Duplicate Finder 2.4.
* EXFO Tools 1.1, Folder Tools 1.1 and File Tools 1.2 are in [`retired/hubs/`](../retired/README.md).

## 2026-12-14 - Round 2: EXFO Tools 1.1, Folder Tools 1.1, File Tools 1.2

* A **Look** button next to **About** on every page (Auto, Light, Dark). One click switches every tab together and the choice is remembered. Auto follows the computer's own setting.
* Inside the tabs: a **name box** for every download, a **Columns…** button for the column order of saved tables, and drag-and-drop for files and folders. The Job Builder's job file keeps its layout; only its file names can be changed.
* **Test Time Averages** (File Tools) now gives how long it takes to do a cable and how long from one cable to the next.
* New versions inside: File Toolkit 2.4, OTDR Trace Tools 2.3, EXFO Exchange Job Builder 1.2, List Compare 2.3, Excel Cleanup 1.4, Workbook Merge and Split 1.3, PDF Merge and Split 1.3, Label Maker 1.3, Test Time Averages 1.1, Date Folder Creator 2.3.
* EXFO Tools 1.0, Folder Tools 1.0 and File Tools 1.1 are in [`retired/hubs/`](../retired/README.md).

## 2026-12-14 - File Tools 1.1

* **File Tools 1.1** has a new tab, **Test Time Averages**, in the *Excel and lists* group. It reads an Excel or CSV list of test results and gives the average minutes between tests on the same cable and between one cable and the next. See [Office tools](../office-tools/README.md#6-test-time-averages).
* The **Label Maker** tab is now version 1.2, which can print on plain Letter paper with a number of labels across and down that you choose.
* File Tools 1.0 is in [`retired/hubs/`](../retired/README.md). EXFO Tools and Folder Tools did not change (1.0).

## 2026-12-14 - EXFO Tools 1.0, Folder Tools 1.0, File Tools 1.0

* Three combined pages, each with one row of tabs and an About button: **EXFO Tools** (OTDR traces, the Job Builder, the folder check), **Folder Tools** (File Toolkit's folder tabs and Date Folder Creator) and **File Tools** (Excel Match, Compare Two Lists, Excel Cleanup, Workbook Merge and Split, PDF Merge and Split, Label Maker).
* Built from the existing programs, so the tools work as before. The old programs are unchanged.
* On the tools page and in the README, each with an **Open in browser** link at a permanent address (`open/exfo-tools/`, `open/folder-tools/`, `open/file-tools/`) and a **Download** zip. The old programs stay listed until they are retired.
