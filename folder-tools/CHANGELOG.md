# Changelog

Newest first. The version number is in each program's file name, page title, header and log.

## Duplicate Finder v2.9 - 2026-12-21

- **Copy which files.** In **Compare two folders and copy what is not in both**, a drop-down next to the copy button chooses what is copied: **Both** (the files only in folder 1 and the files only in folder 2, as before), **Only the files that are only in folder 1**, or **Only the files that are only in folder 2**. The comparison and its tabs always show everything; only the copy is limited.
- A file you did not choose is left alone and marked **Not copied** in the list. Choose the other side and click **Copy** again (no new comparison needed) to copy it. A file already copied is not copied twice.
- The question before copying, the log and the log file say which files were chosen. It starts on **Both** each time the program opens (not remembered), has an **i** explanation, and goes on its own line on a phone.
- The engine is still shared with the Duplicate Finder tab of File Toolkit 2.11, so both give the same answer.
- New test `duplicate-finder/tests/t_which.py` (made-up files only). Date Folder Creator is unchanged at 2.7.
- **Retired:** Duplicate Finder 2.8 is in [`retired/folder-tools/`](../retired/README.md).

## Duplicate Finder v2.8 - 2026-12-20

- **Compare two folders and copy what is not in both.** A **Task** box at the top of the program: **Find duplicates inside one folder** (as before) or **Compare two folders and copy what is not in both**. Choose folder 1, folder 2 and a folder for the copies; the three must be separate. The program looks at every file in both folders (sub-folders too). A file is **in both** when a file with exactly the same bytes is in the other folder, whatever its name (same size, then SHA-256 of the whole file, then a byte-for-byte comparison). Every file that is in only one folder is copied into the third folder, keeping its folder path. A name already used by a different file gets `(2)`, `(3)`. Folders 1 and 2 are only read. Each copy is checked byte for byte.
- The result is in tabs (**Only in folder 1**, **Only in folder 2**, **In both**, **Could not be read**) and **Download list** saves it as Excel, CSV or text, with how each file was decided. Compare first, then copy; a copy can be run again and files already there are not copied twice. A file that changed after the comparison is skipped, with the usual skipped-files choice and log.
- The two-folder engine is shared with the Duplicate Finder tab of File Toolkit 2.10, so both give the same answer.
- On a phone, the result tables no longer make the page wider than the screen.
- New test `duplicate-finder/tests/t_two.py` (made-up files only). Date Folder Creator is unchanged at 2.7.
- **Retired:** Duplicate Finder 2.7 is in [`retired/folder-tools/`](../retired/README.md).

## Date Folder Creator v2.7 and Duplicate Finder v2.7 - 2026-12-18

- **A "Save a log file" tick** above the log's file name. It starts ticked, so nothing changes until you untick it; unticked, the program saves no log file (the messages on the screen still show what happened). Your choice is remembered on this computer, and it applies to every tool in the program. It has an **i** like every other setting.
- **A "Save a skipped-files log" tick** for the Excel list of skipped files. Also ticked to start. Unticked, the skipped files are still left or moved the way you chose, the screen says how many were skipped and that no log was saved.
- **Retired:** the 2.6 versions are in [`retired/folder-tools/`](../retired/README.md).

## Date Folder Creator v2.6 and Duplicate Finder v2.6 - 2026-12-18

- **An "i" next to every setting and every result.** Press it and a small box explains it in plain words; Esc, a tap outside or a second tap closes it. The step-by-step panel on the right stays.
- **Retired:** the 2.5 versions are in [`retired/folder-tools/`](../retired/README.md).

## Date Folder Creator v2.5 and Duplicate Finder v2.5 - 2026-12-16

- **Leave out the columns you do not need.** Every column in the Columns… box has a tick box; an unticked column is left out of the saved list or preview. The button says how many are left out. *Standard order* is now **Standard columns**.
- **Duplicate Finder: result tabs** (*Identical sets*, *Look alike, NOT duplicates*, *Could not be read*), with the summary above them. Date Folder Creator has one table, so no tabs.
- New test `duplicate-finder/tests/t_round5.py`. **Retired:** the 2.4 versions are in [`retired/folder-tools/`](../retired/README.md).

## Date Folder Creator v2.4 and Duplicate Finder v2.4 - 2026-12-15

- **Drag to sort the columns** in the Columns… box (mouse: anywhere on the row; touch: the dots at the left). The arrows stay.
- **Duplicate Finder: you decide what happens to skipped files.** A file that changed after the comparison, or whose KEEP copy changed or went missing, is left where it is or put in a folder, as you choose (default `Skipped`, inside the folder you chose, editable, remembered). An Excel log (`Skipped_files_{stamp}.xlsx`) lists each one with the reason. The Skipped folder is not searched again.
- **Date Folder Creator: a log of folders that could not be made** (an Excel file with the folder, where it was to go and why). Nothing is moved, so there is no folder choice.
- New test `tests/t_round3.py`. **Retired:** the 2.3 versions are in [`retired/folder-tools/`](../retired/README.md).

## Date Folder Creator v2.3 and Duplicate Finder v2.3 - 2026-12-14

- **Look: light and dark.** A Look button in the header (Auto, Light, Dark) follows the computer's own setting until you choose; it is remembered.
- **Name every download.** A name box for the saved preview / list and one for the log file, each with a standard name you can change (remembered; `{date}`, `{time}`, `{stamp}` are filled in when you save).
- **Columns…** sets the column order of the saved preview (Date Folder Creator) or duplicate list (Duplicate Finder). Order only; remembered.
- **Browse or drop:** a folder can be dragged onto the folder box.
- New test `tests/t_round2.py` (both programs). **Retired:** the 2.2 versions are in [`retired/folder-tools/`](../retired/README.md).

## Date Folder Creator v2.2 and Duplicate Finder v2.2 - 2026-12-10

- **A Refresh button** at the top right of each program, next to its title. It puts the screen back to how it was when you opened it. If folders are being made (or a scan is running) it asks first, and then stops. Folders already made, and files already moved, stay as they are. Date Folder Creator keeps your remembered choices.
- **The Tabby Technologies look,** shared with every program in the repository.
- A permanent web address for each, with no version number in it: `open/date-folder-creator/` and `open/duplicate-finder/` on the project's web page.
- Tests: Refresh checks added to `tests/t_datefolders.py` and `duplicate-finder/tests/t_dup.py`. The old versions (2.1) are in [`retired/folder-tools/`](../retired/README.md).

## Duplicate Finder v2.1 - 2026-12-09

First version in this repository. It builds on the standalone 2.0, which was never added here. It is also the engine behind the **Duplicate Finder** tab in File Toolkit 2.2, and it replaces that tab's two quick modes.

- Duplicates are decided **byte for byte**: same size, then a SHA-256 of the whole file (any size, read piece by piece), then every extra copy compared with the copy that stays. Names, dates and file types play no part, so a `.pdf`, a `.trc` and a `.sor` with the same information are different files.
- Files with the same name apart from "(2)", "- Copy" and "copy of", and the same size, but different bytes, are listed as *look alike, but not duplicates* and are never moved.
- **Progress bar:** the step ("Step 3 of 4"), "x of y", the percent and about how long is left. **Stop** works at any time; files already read are remembered. The screen is kept awake.
- **Save the list as Excel, CSV or text.** Every set is in the file. Excel also has the look-alike groups and a Summary sheet.
- Which copy stays: cleanest name (default), first by path, oldest or newest. Optional file-type filter and *Ignore empty files*.
- **Move the extra copies** into `Duplicates` (keeping folder paths), never deleting; a file that changed since the comparison is skipped; a log downloads.

## Date Folder Creator v2.1 - 2026-12-09

- **Better progress bar** while folders are made: "x of y folders", the percent and about how long is left, with **Stop** beside it. The screen is kept awake while it works.
- **Save the preview as Excel, CSV or text.** The file lists every folder the preview would make, with its level, name, full path and status (will be made, already there, or blocked by a file). Saving changes nothing in your folders.
- Tests: the preview downloads were added to `tests/t_datefolders.py`. Everything else works as in 2.0.
- **Retired:** Date Folder Creator 2.0 is in [`retired/`](../retired/README.md).

## Date Folder Creator v2.0 - 2026-11-30

First version in this repository. It replaces the earlier build of the Date Folder Creator, which was never numbered and was never added here, so this version was written from the description of that tool (nested month, week and day folders, with a selectable date format and date range) and the examples given for it. If the earlier build did something that is missing here, say so.

**New**

- **Pick your levels.** Tick any mix of Year, Month, Week and Day. They always nest Year, Month, Week, Day. Quick-pick buttons for the common mixes.
- **Year level** added, with its own name style.
- **Week start day** can be any day (default Monday).
- **Weeks that cross a month or year end** can be split (default, each day sits in its own month) or kept whole under the month they start in.
- **Name styles** for every level from a list, or a custom pattern (`yyyy`, `MMM`, `dd`, `[words]` and so on), and the words that join the two dates of a week.
- **Preview** shows the whole tree, the counts, and which folders already exist.
- **Warnings** for names shared by different dates, a file using a folder's name, long paths and very large jobs.
- **Quick date ranges:** this month, this year, next year, next 12 months.
- **Stop button**, progress bar and a downloaded log of every folder (`CREATED`, `EXISTS`, `FAILED`).
- Your choices are remembered in the browser.
- Version number in the file name, title, header and log.

**Defaults** reproduce the example names: month `2026 Nov`, week `2026-11-09 to 2026-11-15`, day `2026-11-9`. Choose `2026-11-09` from the Day list for zero-padded day names.

**Safety:** only adds folders. Existing folders are left alone. Nothing is deleted, renamed or moved.
