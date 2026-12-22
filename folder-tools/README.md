# Folder tools

**Just want to download?** Go to the [front page](../README.md). **Where to get it now:** **Folder Tools** has both: its **Date Folder Creator** tab and its **Duplicate Finder** tab (the one inside File Toolkit). It is no longer listed on its own on the tools page. The file stays in this folder and the old web address still opens the newest version.

- [Date Folder Creator](#date-folder-creator-v26): make year, month, week and day folders for a date range
- [Duplicate Finder](#duplicate-finder-v26): find files that are identical byte for byte, and set the extras aside

## Duplicate Finder v2.9

Finds files that are the same **byte for byte** (same size, then a SHA-256 of the whole file, then each extra copy compared with the copy that stays), lists them in sets, saves the list as Excel, CSV or text, and can move the extras into a `Duplicates` folder. It can also **compare two folders** and copy the files that are only in one of them (folder 1's, folder 2's or both, as you choose) into a third folder (new in 2.8; the choice is new in 2.9). A `.pdf`, a `.trc` and a `.sor` with the same information are different files and are never called duplicates. Nothing is deleted.

Program: [`programs/Duplicate_Finder_v2.9.html`](programs/Duplicate_Finder_v2.9.html) · Details, safety rules and tests: [`duplicate-finder/README.md`](duplicate-finder/README.md)

## Date Folder Creator v2.6

Makes a tree of date folders for a date range, so you don't have to type hundreds of folder names. It is **a single `.html` file**: open it in Chrome or Edge, pick a folder, and it makes the folders. No install, no internet, nothing uploaded.

Program: [`programs/Date_Folder_Creator_v2.7.html`](programs/Date_Folder_Creator_v2.7.html) · In the browser at the permanent address [`open/date-folder-creator/`](https://jsavilisky.github.io/work-tools/open/date-folder-creator/)

### What's new in Duplicate Finder v2.9

- **Copy which files.** When you compare two folders, a drop-down next to **Copy the files that are not in both** chooses what is copied: **Both** (the files only in folder 1 and the files only in folder 2, as before), **Only the files that are only in folder 1**, or **Only the files that are only in folder 2**. The comparison and its lists always show everything; the choice only limits the copy.
- A file you did not choose is left alone and marked **Not copied** in the list (the **What happened** column of the saved list says why). Choose the other side and click Copy again, without comparing again, to copy it. A file already copied is not copied twice.
- The question before copying, the log and the log file say which files were chosen. It starts on **Both** every time the program opens (the choice is not remembered), and it has an **i** explanation.
- On a phone the drop-down goes on its own line.
- Tests: new `tests/t_which.py` in `duplicate-finder/tests/` (made-up files only). The same choice is in the Duplicate Finder tab of File Toolkit 2.11.
- **Retired:** Duplicate Finder 2.8 is in [`retired/folder-tools/`](../retired/README.md). Date Folder Creator stays at 2.7.

### What was new in Duplicate Finder v2.8

- **Compare two folders and copy what is not in both.** A **Task** box at the top. Choose folder 1, folder 2 and a folder for the copies. A file counts as in both when a file with exactly the same bytes is in the other folder (the name does not matter). Every file that is in only one folder is copied into the third folder, keeping its folder path; the originals are not touched. Folder 1 has 1, 2, 3 and folder 2 has 2, 3, 4: 1 and 4 are copied. The result is in tabs and can be saved as Excel, CSV or text. Details in the [Duplicate Finder README](duplicate-finder/README.md#compare-two-folders-and-copy-what-is-not-in-both).
- On a phone, the result tables no longer make the page wider than the screen.
- Tests: new `tests/t_two.py` in `duplicate-finder/tests/`. The same task is in the Duplicate Finder tab of File Toolkit 2.10.
- **Retired:** Duplicate Finder 2.7 is in [`retired/folder-tools/`](../retired/README.md). Date Folder Creator stays at 2.7.

### What's new in v2.6 (both programs)

- **An "i" next to every setting and every result.** Press it and a small box explains it in plain words; Esc, a tap outside or a second tap closes it. The step-by-step panel on the right stays. Date Folder Creator: the levels, the first and last day, the week start, the folder name style of each level, what joins the parts, and the saved preview. Duplicate Finder: which copy stays, the folder for the extras, the file types, empty files, the skipped-files choice, the saved list and the result tables.
- **Retired:** the 2.5 versions are in [`retired/folder-tools/`](../retired/README.md).

### What was new in v2.5 (both programs)

- **Leave out the columns you do not need.** Every column in the **Columns…** box has a tick box. An unticked column is left out of the saved list or preview (Excel, CSV or text). The button says how many are left out, the choice is remembered, and at least one column always stays. **Standard columns** (it was *Standard order*) ticks everything and puts the columns back in the first order.
- **Duplicate Finder: result tabs.** The result lists are tabs: **Identical sets (n)**, **Look alike, NOT duplicates (n)** and **Could not be read (n)**. The summary stays above them, a tab that is empty is not shown, and the tab you chose stays chosen when you press *Show the next 100 sets*. Date Folder Creator shows one preview table, so it has no tabs.
- Tests: new `tests/t_round5.py` in `duplicate-finder/tests/`.

### What was new in v2.4 (both programs)

- **Drag to sort the columns.** In the **Columns…** box (every program that has one) you can now drag a column to where you want it. A mouse can grab anywhere on the row; on a touch screen use the dots (⋮⋮) at the left of the row. The up and down arrows are still there. The list scrolls by itself when you drag near its top or bottom.
- **Duplicate Finder: skipped files.** A file that changed after the comparison, or whose KEEP copy changed or went missing, is not moved as a duplicate. Under **Files the program skips** you choose to **leave it where it is** or **put it in a folder** (default `Skipped`, inside the folder you chose; editable and remembered; it keeps the file's folder path). An Excel log says which files and why: it downloads when you leave them and is saved in the Skipped folder when you put them there. The Skipped folder is not searched again.
- **Date Folder Creator: skipped folders.** A folder that can't be made (for example a file with that name is already there) is listed in an Excel log (`Skipped_files_{stamp}.xlsx`, with a name box) with the reason. Nothing is moved, so there is no folder choice.
- Tests: new `tests/t_round3.py` (both programs).

### What was new in v2.3 (both programs)

- **Look: light and dark.** A **Look** button in the header cycles **Auto** (follows the computer's own light or dark setting), **Light** and **Dark**, and remembers your choice.
- **Name every download.** A name box beside the save button (and one for the log file) holds a standard name you can change; it is remembered. `{date}`, `{time}` and `{stamp}` are filled in when you save. **Use the standard name** puts it back.
- **Choose the column order** of the saved preview or list with the **Columns…** button, and (from v2.5) leave out the ones you do not need. Remembered. **Standard columns** puts it back.
- **Browse or drop:** drag a folder onto the folder box instead of clicking **Choose folder…**.
- Tests: `tests/t_round2.py` (both programs).

### What was new in v2.2: Refresh and the Tabby look

- **A Refresh button** at the top right, next to the title. It puts the screen back to how it was when you opened it (the folder, the dates and the preview), so you can start another job without closing the page. If folders are being made, it asks first and then stops. Folders already made stay made. Your remembered choices (levels, name styles, week start) are kept.
- **The Tabby Technologies look,** shared with every program in the repository.

### What's new in v2.1: progress bar and saving the preview

- **Better progress bar** while the folders are made: "1,204 of 6,000 folders · 20% · about 2 min left", with a **Stop** button next to it. The screen is kept awake while it works.
- **Save the preview as Excel, CSV or text.** After **Preview**, choose a format under the list and click **Download preview**. The file lists **every** folder it would make (its level, name, full path and status: will be made, already there, or blocked by a file), not only the lines shown on screen. It changes nothing in your folders.

### What's new in v2.0: pick your levels

Tick any mix of **Year, Month, Week and Day**. They always nest in that order. Examples for 9 to 10 November 2026:

| You tick | You get |
|---|---|
| Year, Month, Week, Day | `2026/2026 Nov/2026-11-09 to 2026-11-15/2026-11-9` |
| Year, Month, Day | `2026/2026 Nov/2026-11-9` |
| Month, Week, Day | `2026 Nov/2026-11-09 to 2026-11-15/2026-11-9` |
| Year, Week, Day | `2026/2026-11-09 to 2026-11-15/2026-11-9` |
| Month, Day | `2026 Nov/2026-11-9` |
| Week, Day | `2026-11-09 to 2026-11-15/2026-11-9` |
| Year, Month | `2026/2026 Nov` |
| Day only | `2026-11-9` |

Any other mix works too. There are quick-pick buttons for the common ones.

### How to use it

1. Open the file in Chrome or Edge.
2. **Choose folder…** and allow the permission. The date folders are made inside it.
3. Tick the levels you want.
4. Set the first and last day, or tap *This month*, *This year*, *Next year* or *Next 12 months*.
5. Pick a naming style for each level (see below). The example lines update as you go.
6. **Preview** lists every folder it would make and how many are already there. Nothing is made yet. To keep the list, pick **Excel, CSV or Text** and click **Download preview**.
7. **Create folders**, confirm, and a log downloads when it finishes. **Stop** cancels part-way; what was already made stays.

### It only adds folders

It never deletes, renames or moves anything. A folder that already exists is left alone with whatever is inside it, and is logged as `EXISTS`. If a **file** already has the name of a folder it wants to make, that folder (and anything that would go inside it) is skipped and logged as `FAILED`. Running it twice is safe.

### Folder names

Each level has a list of styles, plus **Custom…**. The defaults match the original examples:

| Level | Default | Other styles |
|---|---|---|
| Year | `2026` | `26` |
| Month | `2026 Nov` | `2026-11`, `2026-11 Nov`, `11 Nov`, `Nov`, `November`, `2026 November` |
| Week | `2026-11-09 to 2026-11-15` | `2026-11-9 to …`, `11-09 to 11-15`, `Nov 9 to Nov 15`, `Nov 9, 2026 to …` |
| Day | `2026-11-9` | `2026-11-09`, `09`, `9`, `11-09`, `Mon 9`, `2026-11-09 Mon`, `09 Mon` |

A week name is the first date and the last date with joining words between them. The joining words are `to` by default and can be changed.

**Custom patterns** are built from these pieces:

| Piece | Gives | Piece | Gives |
|---|---|---|---|
| `yyyy` | 2026 | `dddd` | Monday |
| `yy` | 26 | `ddd` | Mon |
| `MMMM` | November | `dd` | 09 |
| `MMM` | Nov | `d` | 9 |
| `MM` | 11 (and 03) | `M` | 11 (and 3) |

Put plain words in square brackets, because letters such as `d` and `M` are pieces: `[Day] dd` gives `Day 09`. Month and day names are in English.

Characters Windows doesn't allow in folder names (`\ / : * ? " < > |`) are swapped for a dash.

### Weeks

- **Weeks start on** Monday by default. Any day can be chosen.
- A week is a calendar week. The first and last week of your range keep their full names (for example `2026-11-09 to 2026-11-15`), but only days inside your range are made.
- **A week that runs past the end of a month** (such as 30 November to 6 December) can be handled two ways when Month is ticked:
  - **Split** (default): `2026 Nov/2026-11-30 to 2026-11-30/2026-11-30` and `2026 Dec/2026-12-01 to 2026-12-06/…`. Every day is filed under its own month.
  - **Keep the whole week** under the month it starts in: `2026 Nov/2026-11-30 to 2026-12-06/` with the December days inside it, and no `2026 Dec` folder unless another week starts in December.
- If Year is ticked but Month isn't, the same choice applies at the end of a year. If neither is ticked, weeks are never cut.

### Warnings

The preview warns you about:

- **Shared names.** Two different dates that would get the same folder name share one folder. For example month `Nov` over a range that covers two years, or day `09` with no week or month above it. Tick Year or put the year in the name.
- A **file** already using a folder's name.
- **Long paths.** Windows stops at 260 characters in total.
- A very large number of folders.

Limits: 15,000 days (about 41 years) and 30,000 folders at once. Years 1900 to 2200.

### Log file

Every run that creates folders downloads `DateFolderCreator_<date>_<time>.log.txt`. It starts with the version, the folder, the levels, the date range, the week settings and the name patterns, then lists every folder as `CREATED`, `EXISTS` or `FAILED`, and ends with a summary. A preview makes no log.

Untick **Save a log file** above the log's file name to turn the log off. It starts ticked and the choice is remembered. The Excel list of skipped folders has its own tick, **Save a skipped-files log**.

### Remembered choices

Your levels, name styles, week start and week handling are remembered in the browser on that computer. They are not stored on the thumb drive, and the dates are not remembered.

## Testing

[`tests/t_datefolders.py`](tests/t_datefolders.py) runs the program in headless Chromium, using the browser's private file system in place of the real folder picker, and compares what it made with a separate Python version of the rules. It covers:

- every one of the 15 level mixes, split and whole weeks, three week-start days and three date ranges (270 runs, including a leap year and a year end);
- hand-checked cases for a week crossing a month end and a year end;
- naming styles, custom patterns and joining words;
- existing folders, a file blocking a name, running twice, Stop, the log, limits, warnings and remembered choices.

All checks pass, including the Refresh button (it asks while folders are being made, stops, and starts the screen over). It has **not** been tried with Chrome's real folder picker on Windows, so test on a small range in a throw-away folder first.

To run it: `python3 folder-tools/tests/t_datefolders.py` (needs Python and `playwright` with Chromium; set `CHROME_PATH` to use a specific browser).

## Versions

See the [changelog](CHANGELOG.md). The version is in the file name, the page title and header, and the top of every log.

## Not here yet

**Flatten by Type** (flatten nested folders and group files by file type) is planned for this folder. For flattening by itself, use **Gather Files** (*Flatten folders*) in [File Toolkit](../file-toolkit/README.md).
