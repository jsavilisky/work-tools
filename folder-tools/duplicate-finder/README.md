# Duplicate Finder

**Just want to download?** Go to the [front page](../../README.md). Part of [Folder tools](../README.md).

Finds files that are identical **byte for byte**, shows them in sets with the copy that stays (KEEP) and the extras, saves the list as Excel, CSV or text, and can move the extras aside. It is **a single `.html` file**: open it in Chrome or Edge, pick a folder, and it works. No install, no internet, nothing uploaded.

Program: [`../programs/Duplicate_Finder_v2.7.html`](../programs/Duplicate_Finder_v2.7.html) · **Version 2.7** · In the browser at the permanent address [`open/duplicate-finder/`](https://jsavilisky.github.io/work-tools/open/duplicate-finder/)

**New in 2.7:** a **Save a log file** tick above the log's file name (and **Save a skipped-files log** for the Excel list of skipped files). Both start ticked; untick one and that file is not saved. The choice is remembered.

**New in 2.4:** drag a column to reorder it in the **Columns…** box, and **Files the program skips**: a file that changed after the comparison, or whose KEEP copy changed or went missing, is left where it is or put in a folder named `Skipped` (inside the folder you chose; you can rename it), with an Excel log of every skipped file and why. The Skipped folder is not searched again.

**New in 2.3:** a **Look** button (Auto, Light, Dark), a name box for the saved list and one for the log, a **Columns…** button for the order of the list's columns, and drag-and-drop for the folder box. See the [change log](../CHANGELOG.md).

**New in 2.2:** a **Refresh** button at the top right, next to the title. It puts the screen back to how it was when you opened it, so you can start another scan without closing the page. If a scan is running it asks first and then stops it. Refresh changes nothing in your folders, and files already moved to `Duplicates` stay there. The program also has the Tabby Technologies look now.

The same engine is the **Duplicate Finder** tab in [File Toolkit](../../file-toolkit/README.md) (since 2.2). Use this one when you only need duplicates; it also remembers the files it has already read when you search again, and shows the results as tables.

## How it decides two files are the same

Only **contents** count. Names, dates and file types play no part. Three steps, each one narrowing the last:

1. **Same size.** A file with a size no other file has cannot have a twin and is never read.
2. **Same fingerprint.** A SHA-256 of the **whole** file, however big (large files are read piece by piece, so memory is not a limit).
3. **Byte for byte.** Each extra copy is compared with the KEEP copy, every byte. Only files that pass are called duplicates.

So a `.pdf`, a `.trc` and a `.sor` that carry the same information are **different files** and are never listed as duplicates. "…connector4 (2).trc" and "…connector.trc" are duplicates only if their bytes are exactly the same. Files with the same name (apart from "(2)", "- Copy" and "copy of") and the same size but different bytes are listed separately as **look alike, but not duplicates** and are never moved.

## How to use it

1. **Choose folder…** and allow the permission. Everything inside it, including sub-folders, is looked at.
2. Set **which copy stays**: the cleanest name (no "(2)" or "Copy", then the shortest name, then the oldest), the first by folder and name, the oldest, or the newest. Optionally list the file types to look at (`trc, sor, pdf`) and tick **Ignore empty files**.
3. **Find duplicates.** This only reads. The bar shows the step ("Step 3 of 4: 120 of 5,000 files, 2.1 GB of 9.8 GB"), the percent and about how long is left. **Stop** works at any time.
4. Read the result. Under **Save the list as** pick **Excel (.xlsx)**, **CSV (.csv)** or **Text (.txt)** and click **Download list**. The file has **every** set, however many are shown on screen. The Excel file has the sets, the look-alike groups and a Summary sheet.
5. If it looks right, **Move the extra copies**. Each extra goes into a `Duplicates` folder (name can be changed) made inside the folder you chose, **keeping its folder path**, so it is easy to put back. Nothing is deleted. A log downloads when it finishes.

The screen is kept awake while it works.

## Safety

- Finding only reads. Moving asks you to confirm, with the count and size.
- Nothing is deleted. If the browser cannot move a file directly, it copies it, checks the copy byte for byte, and only then removes the original. If the copy does not match, the copy is deleted and the original stays.
- A file is skipped if it changed after the comparison, or if the KEEP copy changed or went missing.
- A name already used in `Duplicates` gets `(2)`, `(3)`… unless the file there is identical, in which case only the original is removed.
- The `Duplicates` folder itself is left out of the search.
- On every start the program checks its own SHA-256 code against the browser's and shows a warning if they ever disagree.

## Testing

Run from this folder (needs Python and `playwright` with Chromium; set `CHROME_PATH` to use a specific browser). The tests drive the real program in headless Chromium, with the browser's private file system standing in for the folder picker, and compare against expectations worked out from how the files were built.

| Test | What it covers |
|---|---|
| [`tests/t_dup.py`](tests/t_dup.py) | The Refresh button (asks while a scan runs, stops it, starts the screen over), the SHA-256 against the standard one at 20 sizes, byte comparison, copy-name rules, a pile built like a real one (identical copies, one-byte differences, same name different bytes, different formats of the same stem), the move and its edge cases, the saved list in all three formats, Stop |
| [`tests/t_big.py`](tests/t_big.py) | Three 300 MB files, one with a single byte changed in the middle. The old 256 MB shortcut (first and last 4 MB) would have called them all identical |
| [`tests/t_scale.py`](tests/t_scale.py) | About 105,000 small files, 35,000 sets, built to look like a real large pile |

It has **not** been tried with Chrome's real folder picker on Windows. Try it on a copy of your files first.

## Building

`python3 build.py` writes `../programs/Duplicate_Finder_v<VERSION>.html` from `src/` and the zip library shared with File Toolkit. Bump `VERSION` in `build.py` when the program changes, and add a line to the [changelog](../CHANGELOG.md).
