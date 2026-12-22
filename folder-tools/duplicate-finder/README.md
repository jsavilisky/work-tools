# Duplicate Finder

**Just want to download?** Go to the [front page](../../README.md). Part of [Folder tools](../README.md). **Where to get it now:** the **Duplicate Finder** tab of **Folder Tools**, which uses the same engine. It is no longer listed on its own on the tools page. The file stays in this folder and the old web address still opens the newest version.

Finds files that are identical **byte for byte**, shows them in sets with the copy that stays (KEEP) and the extras, saves the list as Excel, CSV or text, and can move the extras aside. It can also **compare two folders** and copy the files that are only in one of them into a third folder (you choose folder 1's, folder 2's or both). It is **a single `.html` file**: open it in Chrome or Edge, pick a folder, and it works. No install, no internet, nothing uploaded.

Program: [`../programs/Duplicate_Finder_v2.9.html`](../programs/Duplicate_Finder_v2.9.html) · **Version 2.9** · In the browser at the permanent address [`open/duplicate-finder/`](https://jsavilisky.github.io/work-tools/open/duplicate-finder/)

**New in 2.9:** **Copy which files** next to the copy button: **Both** (to start with), **only the files that are only in folder 1**, or **only the files that are only in folder 2**. The comparison always shows everything; the files you did not choose are marked *Not copied* and can be copied later by choosing the other side. See [Compare two folders](#compare-two-folders-and-copy-what-is-not-in-both).

**New in 2.8:** a **Task** box at the top. **Compare two folders and copy what is not in both** looks at folder 1 and folder 2 (sub-folders too) and copies every file that is in only one of them into a third folder, keeping each file's folder path. See [Compare two folders](#compare-two-folders-and-copy-what-is-not-in-both). It is also in the Duplicate Finder tab of File Toolkit 2.10. On a phone the result tables no longer make the page wider than the screen.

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

## Compare two folders and copy what is not in both

Set **Task** to **Compare two folders and copy what is not in both**. If folder 1 has the files 1, 2, 3 and folder 2 has 2, 3, 4, then 2 and 3 are **in both**, and **1 and 4 are copied** into a third folder.

1. Choose **folder 1**, **folder 2** and **the folder for the copies**. The three must be separate: the same folder twice, or one folder inside another, is refused with a message (the copies must never be searched, and nothing may be compared with itself). Folders 1 and 2 are opened for reading only.
2. **Compare the folders.** This only reads. The result shows how many files are only in folder 1, only in folder 2 and in both, in tabs (**Only in folder 1**, **Only in folder 2**, **In both**, **Could not be read**). **Download list** saves every file as Excel (one sheet for each tab and a Summary), CSV or text, with how each file was decided.
3. Choose **Copy which files**: **Both** (the files only in folder 1 and the files only in folder 2; it starts here every time), **Only the files that are only in folder 1**, or **Only the files that are only in folder 2**. If it looks right, click **Copy the files that are not in both** and confirm: the question says which files these are. Each file keeps its folder path inside the copy folder. A log downloads when it finishes.

**What "in both" means.** A file is in both folders when a file with **exactly the same bytes** is in the other folder. The name, date and place do not matter, so `3.bin` in one folder and `renamed3.bin` in the other are the same file. Two files with the same name but different bytes are different files: both are copied, and the second gets `(2)` added. The same three steps as above decide it (same size, then SHA-256 of the whole file, then a byte-for-byte comparison), and a file whose size does not occur in the other folder is never read.

- **Copy which files** only limits the copy: the tabs and the saved list always show both sides. The files of the side you did not choose are marked *Not copied: you chose to copy only the files that are only in folder N* in the **What happened** column. Choose the other side and click Copy again, without comparing again, to copy them. The log and the log file say which choice was used. The choice is not remembered: the program starts on Both each time. If the chosen side has nothing in it, the log says so and nothing is asked or copied.
- An identical file that sits twice in folder 1 and is not in folder 2 is copied twice (every file that is not in both is copied).
- A file that is already in the copy folder with the same bytes is not copied again, so the copy can be run again. A different file with the same name there is never overwritten: the new file gets a number.
- A file that changed after the comparison is skipped (left out, or copied into a `Skipped` folder inside the copy folder, as you choose under **Files the program skips**), with an Excel log of which files and why.
- **Ignore empty files** (ticked to start) leaves empty files out of the comparison. Unticked, an empty file in one folder counts as being in both if the other folder also has one.
- **Only look at these file types** limits both folders.
- Nothing is moved or deleted in folder 1 or folder 2. Each copy is checked byte for byte after it is made; a copy that does not match is deleted.

## Safety

- Finding only reads. Moving asks you to confirm, with the count and size.
- Nothing is deleted. If the browser cannot move a file directly, it copies it, checks the copy byte for byte, and only then removes the original. If the copy does not match, the copy is deleted and the original stays.
- A file is skipped if it changed after the comparison, or if the KEEP copy changed or went missing.
- A name already used in `Duplicates` gets `(2)`, `(3)`… unless the file there is identical, in which case only the original is removed.
- The `Duplicates` folder itself is left out of the search.
- Compare two folders: folders 1 and 2 are only read, and the copy folder is not allowed to be inside either of them. Copying asks you to confirm, with the count and size.
- On every start the program checks its own SHA-256 code against the browser's and shows a warning if they ever disagree.

## Testing

Run from this folder (needs Python and `playwright` with Chromium; set `CHROME_PATH` to use a specific browser). The tests drive the real program in headless Chromium, with the browser's private file system standing in for the folder picker, and compare against expectations worked out from how the files were built.

| Test | What it covers |
|---|---|
| [`tests/t_which.py`](tests/t_which.py) | **Copy which files** (new in 2.9), with made-up files: only folder 1, then only folder 2 without comparing again, Both, a side with nothing in it, the same name with different bytes (the number goes on whichever file comes second), the saved list and log saying what was chosen, not remembered after a reload, phone width |
| [`tests/t_two.py`](tests/t_two.py) | Compare two folders, with made-up files built to show every case: files in both under another name, same size but one last byte different, the same name with different bytes, empty files, file types, files in sub-folders, a file that changed after the comparison (left out, or put in `Skipped`), names already used in the copy folder, Stop, files read in pieces, two files that share a fingerprint, the three folders kept separate, the saved lists in all three formats, the copy and its log, and no sideways scrolling on a phone |
| [`tests/t_dup.py`](tests/t_dup.py) | The Refresh button (asks while a scan runs, stops it, starts the screen over), the SHA-256 against the standard one at 20 sizes, byte comparison, copy-name rules, a pile built like a real one (identical copies, one-byte differences, same name different bytes, different formats of the same stem), the move and its edge cases, the saved list in all three formats, Stop |
| [`tests/t_big.py`](tests/t_big.py) | Three 300 MB files, one with a single byte changed in the middle. The old 256 MB shortcut (first and last 4 MB) would have called them all identical |
| [`tests/t_scale.py`](tests/t_scale.py) | About 105,000 small files, 35,000 sets, built to look like a real large pile |

It has **not** been tried with Chrome's real folder picker on Windows. Try it on a copy of your files first.

## Building

`python3 build.py` writes `../programs/Duplicate_Finder_v<VERSION>.html` from `src/` and the zip library shared with File Toolkit. Bump `VERSION` in `build.py` when the program changes, and add a line to the [changelog](../CHANGELOG.md).
