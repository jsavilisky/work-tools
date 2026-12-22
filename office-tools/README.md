# Office Tools

**Just want to download?** Go to the [front page](../README.md). **Where to get it now:** **File Tools** (Compare Two Lists, Excel Cleanup, Workbook Merge and Split, PDF Merge and Split, Label Maker) and **EXFO Tools** (the folder check of List Compare). The **Office tools** set still holds the files. It is no longer listed on its own on the tools page. The file stays in this folder and the old web address still opens the newest version.

Six small desktop-style utilities for everyday office and field-office paperwork. Each one is **a single `.html` file**: double-click it, it opens in Chrome or Edge, and it works with no install, no internet and no account. Your files are processed inside the browser tab and **never uploaded anywhere**.

| Program | Version | What it does |
|---|---|---|
| [List Compare](#1-list-compare) | **v2.6** | Two tabs: compare two lists, or check a list of IDs against the file names that are really in a folder (Expected vs Actual) |
| [Excel Cleanup](#2-excel-cleanup) | **v1.9** | Removes hidden junk, trims, fixes case, de-duplicates, splits and combines columns |
| [Workbook Merge and Split](#3-workbook-merge-and-split) | **v1.7** | Combines many workbooks into one sheet, or cuts one sheet into many files |
| [PDF Merge and Split](#4-pdf-merge-and-split) | **v1.6** | Joins PDFs into packets with bookmarks, or cuts one PDF apart by page |
| [Label Maker](#5-label-maker) | **v1.6** | Prints Avery-style, single-label or plain-paper PDFs with Code 128 barcodes or QR codes from an Excel list |
| [Test Time Averages](#6-test-time-averages) | **v1.4** | Reads an Excel or CSV list of test results and gives the average time it takes to do a cable and the average time from one cable to the next |

The ready-to-use programs are in [`programs/`](programs/). The file name carries the version (`List_Compare_v2.7.html`) so you can always tell which copy is newest; the same version is shown in the page header and written at the top of every log file.

---

## Contents

- [Quick start](#quick-start)
- [What every program has in common](#what-every-program-has-in-common)
- [The programs](#the-programs)
  - [1. List Compare](#1-list-compare)
  - [2. Excel Cleanup](#2-excel-cleanup)
  - [3. Workbook Merge and Split](#3-workbook-merge-and-split)
  - [4. PDF Merge and Split](#4-pdf-merge-and-split)
  - [5. Label Maker](#5-label-maker)
  - [6. Test Time Averages](#6-test-time-averages)
- [Technical notes](#technical-notes)
- [Repository layout](#repository-layout)
- [Building from source](#building-from-source)
- [Versioning](#versioning)
- [Testing](#testing)
- [Limits and known issues](#limits-and-known-issues)
- [Troubleshooting / FAQ](#troubleshooting--faq)
- [Ideas for later](#ideas-for-later)
- [Licenses](#licenses)

---

## Quick start

1. Copy the `.html` file(s) you want from `programs/` to your computer or a USB thumb drive.
2. Double-click the file. It opens in your default browser; **Chrome or Edge is recommended** (see [browser support](#browser-support)).
3. Follow the numbered steps on the left. A **How to use** panel on the right explains each step in plain language.
4. Click the main button, review the result on screen, then download.

That is all. Nothing needs installing, and the programs keep working after you unplug from the network.

### System requirements

* A current desktop **Chrome or Edge** (any recent version). Windows, macOS and Linux all work.
* Enough free memory for the files you load. Each file is read into memory in the browser tab (see [limits](#limits-and-known-issues)).
* No Excel, no PDF software and no internet connection are needed to *run* the programs.

### Browser support

Developed and tested with Chrome. Edge uses the same engine and is expected to behave identically. Firefox and Safari were **not** tested; the folder pickers in particular (`webkitdirectory`) behave differently there. If something looks wrong, try Chrome or Edge first.

---

## What every program has in common

* **Single file, offline.** Libraries, styles and code are all inside the one `.html` file.
* **Private.** Files you open are read by the page itself. Nothing is sent to a server; there are no network calls at all.
* **Your originals are never changed.** Programs only read what you give them and offer *new* files to download.
* **How-to panel** on the right side of every page, written for non-technical users.
* **A Refresh button** at the top right of each screen, next to its title. It puts what you are looking at back to how it was when you opened it, so you can start a new job without closing the page. *List Compare* has two tabs, and Refresh on one tab does not touch the other. If a job is running it asks first, and then stops it. Your original files are never changed either way.
* **The Tabby Technologies look,** the same in every program in this repository.
* **A permanent web address** for each program on the project's web page (for example `open/list-compare/`), with no version number in it.
* **Drag to sort the columns.** In the **Columns…** box (List Compare, Workbook Merge and Split, Test Time Averages) drag a column to where you want it: mouse anywhere on the row, touch with the dots at the left. The arrows stay.
* **Result tabs.** Where a program shows two or more separate results, they are tabs: Excel Cleanup (*What changed* and *Preview and columns*) and Test Time Averages (*Time to do each cable*, *Time from one cable to the next* and, when the file has more than one test unit, *All test units*). The first tab opens first, and the tabs are reachable with the arrow keys. Workbook Merge and Split has two result tabs for each job (*Preview and columns* and the report or group list). Programs with one list or one table (List Compare, PDF Merge and Split, Label Maker) have nothing to split, so they have no result tabs.
* **Version badge** next to the title, and the version is part of the file name and the browser tab title.
* **Name every download.** A name box beside each Save / Download button holds a standard name you can change; it is remembered. `{date}` (2026-12-14), `{time}` (1350) and `{stamp}` (20261214_135001) are filled in when you save. **Use the standard name** puts it back. Refresh does not clear a remembered name; it is a setting.
* **Look: light and dark.** A **Look** button in the header cycles **Auto** (follows the computer's own light or dark setting), **Light** and **Dark**, and remembers your choice. Printed labels and PDFs stay white.
* **Choose the column order, and leave out the ones you do not need.** A **Columns…** button beside Save / Download moves columns up or down, and every column has a tick box: an unticked column is left out of the Excel, CSV and text files, and out of the table on the screen. The button says how many are left out. It is remembered; **Standard columns** puts it back. (The saved tables of List Compare, Workbook Merge and Split and Test Time Averages. The **data** that Excel Cleanup and Workbook Merge and Split produce has its own column list, described under each of those programs; PDFs and labels have no columns to choose.)
* **Browse or drop.** Anywhere the program asks for a file or a folder you can click the button or drag the file or folder onto the box.
* **Automatic change log.** When you download results, a plain-text log (`<output name>_log.txt`) is downloaded next to them listing what was read, which options were used and what was changed. Untick *"Also download a change log"* if you do not want it, or use *Download log of last run* at any time. Logs are UTF-8 text with Windows line endings, so they open cleanly in Notepad. Programs that produce a `.zip` also include the log inside the zip.
* **Progress you can read, and a Stop button** (List Compare 2.1, Excel Cleanup 1.1, Workbook Merge and Split 1.1, PDF Merge and Split 1.1). A long job shows what it is on, `x of y`, the percent, and about how long is left, and keeps the screen awake while it runs. **Stop** ends the job; nothing is saved or changed.
* **Save any results table.** Above each results table, *Save this table as* Excel, CSV or text keeps the **whole** table, not only the rows shown on screen. Saving changes nothing. (Not in Label Maker, which has no results table.)
* **Friendly errors.** A damaged, password-protected or unsupported file produces a plain message in a red bar at the top, not a blank page. In multi-file jobs, bad files are skipped and listed; the good files still process.
* **Excel and CSV input.** Anywhere a program asks for a list or table it accepts `.xlsx` and `.csv` (comma, semicolon, tab or pipe separated; the delimiter is detected; a byte-order mark is handled). Old `.xls` files are not supported - the program says so and asks you to *Save As* `.xlsx` first.

### Log file layout

The **Also download a change log** tick starts ticked and is remembered: untick it once and the program stops saving logs until you tick it again. The *Download log of last run* button works either way.

```
================================================================
<Program name> v<version> - run log
Run started: <date and time>
================================================================

--- Section title ---
line of detail
...
```

---

## The programs

### 1. List Compare

Two jobs on two tabs at the top of the left side. Each tab has its own how-to, results and log, and keeps them while you use the other.

#### Compare two lists

**Use it for:** "Which serial numbers are on my sheet but not in the other list?" Compare any two lists in seconds.

**Input (for each of list A and list B):** paste lines (one item per line; pasting a column from Excel works) *or* open an `.xlsx`/`.csv` and pick the sheet and the column.

**Matching options** (the first two are on by default; blank cells and blank lines are always ignored):

| Option | Effect |
|---|---|
| Ignore extra spaces *(on)* | `ABC 1` and ` ABC  1 ` count as the same |
| Ignore UPPER / lower case *(on)* | `abc-1` = `ABC-1` |
| Treat space, dash, underscore, dot and slash as the same *(off)* | `ABC-123` = `ABC_123` = `ABC 123` |
| Ignore leading zeros *(off)* | `007` = `7` |

The *In both* tab shows the item as written in A next to how it was written in B, so you can see what the matching rules glossed over.

**Result tabs**

| Tab | Meaning |
|---|---|
| Only in A | In A, missing from B |
| Only in B | In B, missing from A |
| In both | On both lists |
| Duplicates in A / B | The same item listed more than once inside one list |

Each item shows where it was found (row number in the file, or line number when pasted).

**Outputs:** copy any list to the clipboard; download an Excel workbook with one sheet per tab plus a *Summary* sheet; download the log (lists every item in *Only A* / *Only B* plus the options used).

#### Check a folder against a list (Expected vs Actual)

This was the separate Expected vs Actual Audit program.

**Use it for:** "Did every cable / serial number on my list actually end up in the folder?" - and "what files are in the folder that do not belong to anything on my list?"

**Steps:** load your Excel/CSV list and choose the **ID column** (optionally a description/job column so it appears in the report) → click the folder box and choose the folder (file *names* are read; nothing is opened or moved) → choose how to match → *Run the audit* → review tabs → download the Excel report.

**Match types**

| Type | Rule | Example (ID `112`) |
|---|---|---|
| **Own piece** (recommended) | The ID must stand alone in the name. Spaces, dashes, underscores and dots count as breaks | matches `112_report.pdf`, not `3112.pdf`; ID `ABC-123` matches `ABC_123.pdf` |
| Anywhere | Plain "contains" (short IDs can over-match) | matches both |
| Exactly | File name without extension equals the ID | `112.pdf` only |
| Starts with | Name begins with the ID | `112_x.pdf` |

**Required file types:** type e.g. `pdf` (or several) under *file types* to require that every ID has a file of each type. "Whole path" also looks at folder names, so a folder called `ABC-123` counts for every file inside it.

**Statuses**

| Status | Meaning |
|---|---|
| OK | At least one file matched (and every required type is present) |
| MISSING | No file matched that ID |
| MISSING TYPE | Files matched but a required type (e.g. pdf) is not among them |
| MULTIPLE | Only if you tick *more than one file of the same type* |
| Unmatched files tab | Files in the folder that no ID matched |

IDs listed twice are flagged ("times in list"). The Excel report has these sheets: *Summary*, *Audit - all IDs*, *Problems* (only what needs attention), *Matches* (every matching file path per ID) and *Unmatched files*.

> **Folder permission:** the browser asks you to allow reading the folder. That is normal; the data stays on your computer. Drag-and-drop of folders is not possible in browsers - click the box and choose the folder.

### 2. Excel Cleanup

**Use it for:** tidying a sheet *before* a lookup, a match or an import. Nothing is changed until you click Download, and the original is never modified.

**Steps:** load the workbook and tick the sheets to clean → choose all columns or only some (`A, C, E-G`) and whether row 1 is a header → tick the fixes → *Clean it* → review the "what changed" list → on the **Preview and columns** tab, untick any column you do not want in the file → *Download the cleaned file*.

**Leave columns out of the cleaned file (v1.8).** The **Preview and columns** tab lists every column of the cleaned sheet (its letter and its heading) with a tick box. An unticked column is left out of the downloaded `.xlsx` or `.csv`, and the table above the Download button shows the first rows of what you will get. With two or more cleaned sheets, a drop-down picks which sheet you are looking at; each sheet has its own ticks. *Tick all* puts every column back, and at least one column always stays. The choice is **remembered by column heading** (a column headed *Source file* stays out next time, whichever letter it is in), the note above the tabs and the change log name every column that was left out, and a column with no heading of its own (shown as *Column C*) is not remembered because there is no name to remember it by. The *Duplicates removed* sheet and sheets that were not changed are copied as they are. The cleaning itself (what is trimmed, replaced, split or combined) is not affected by what you leave out.

**The fixes**

| Fix | What it does |
|---|---|
| Hidden junk | Non-breaking spaces (from web pages/PDFs), line breaks and tabs inside a cell, zero-width and other invisible characters |
| Trim | Removes spaces before/after and doubled spaces inside |
| Case | UPPER, lower or Title Case. Title Case turns `JOHN SMITH` into `John Smith`; names like `O'Neil` become `O'neil` and `McDonald` becomes `Mcdonald`, so check them |
| Find and replace | One rule per line: `find => replace`. An empty right side deletes the text. The steps and two examples (`Sch => School`, `N/A =>`) are written in a box **above** the rules box. Options: match upper/lower case exactly; only when the whole cell equals the text |
| Find and replace by pattern | For text whose *shape* stays the same, such as a cable ID. In the rule, `#` is any one digit and `@` any one letter, and each `#` or `@` on the right of `=>` is filled with the next digit or letter that was found: `R###C#### => R###-C####` turns `R131C0026` into `R131-C0026` wherever it appears in a cell. Use the same number of `#` and `@` on both sides (a mismatch is stopped with a plain message so no digit is lost). The steps and examples sit above the rules box. **Advanced options** (a tick box) opens: *Only a complete ID* (skip a match stuck to more letters or digits), *Use regular expressions* (the left side becomes a regular expression and the right side may use `$1`, `$2`) and a legend of every command. Off by default; runs after the normal Find and replace; listed in the log as `pattern replace` |
| Leading zeros | Pads number-only codes to a length you choose (`42` → `000042`) and stores them as text so Excel keeps the zeros |
| Numbers stored as text | Converts text that is really a number (the green triangle in Excel). Codes starting with `0` and anything over 15 digits are deliberately left alone; a second tick-box lets you convert zero-led codes too |
| Blank rows / columns | Removes completely empty rows and columns |
| Duplicates | Choose the columns that define a duplicate (blank = the entire row), keep the first or the last one, optionally ignore case. Removed rows can go on a separate sheet so nothing is lost |
| Split | e.g. `Smith, John` into two columns - at a comma, semicolon, space, dash, underscore or your own text. The **Split at** drop-down picks which separator to cut at: **every one** (optionally limit the number of pieces), **the first one only**, **the last one only**, **the 2nd one only** or **the 3rd one only**. `AB-12-34` split at the first `-` gives `AB` and `12-34`; at the last `-` it gives `AB-12` and `34`. A cell without that many separators stays whole in the first new column. Examples are written above the fields. Optionally keep the original column. New columns go right after the original |
| Combine | Joins columns with a separator into a new last column (title of your choice); blank cells are skipped; the original columns can be removed |

**Order of work:** cell fixes → blank rows → duplicates → split/combine → blank columns last.

**Output:** a **values-only copy** - `.xlsx` (all sheets) or `.csv` (first cleaned sheet only). Formulas become their last calculated value; colors, column widths and charts are not copied. Dates stay real dates. Sheets over 1,048,575 rows cannot be saved as Excel - choose CSV.

### 3. Workbook Merge and Split

Two jobs on two tabs at the top of the left side.

#### Merge - many workbooks into one sheet

1. Add files (drop or click) or add a whole folder; order them with the arrows.
2. Choose which sheet to take from each file: the first, every sheet, or a sheet with a given name.
3. Leave **line up by header name** on: a file with the columns in a different order or with an extra column still lands under the right headings. New headings from later files are added on the right. Choose **by position** only when files have no headers or different headers but the same layout (the report warns when headers do not match).
4. *Combine them* → read the per-file report → download.

* *Source file* and *Source sheet* columns are added so every row can be traced back. Untick them under **Preview and columns** (v1.6) if you do not want them in the download; the choice is remembered.
* **Leave columns out before you download (v1.6).** After *Combine them* the **Preview and columns** tab lists every column of the merged data (letter and heading) with a tick box, and shows the first rows of the file you will get. An unticked column is not in the downloaded `.xlsx` or `.csv`. *Tick all* brings everything back, at least one column always stays, and the choice is remembered by column heading. The note above the tabs and the change log name every column that was left out. The *Merge report* is on the other tab and still lists every file. (Version 1.5 only let you leave columns out of the report and group tables, not out of the merged file; its note that *Source file* and *Source sheet* could be left out of the merge was wrong.)
* Files that cannot be read are skipped and listed with the reason; the rest still merge.
* Blank rows are skipped and counted in the report.

#### Split - one sheet into many

1. Load the workbook, pick the sheet and the column to split by (e.g. Technician, Job).
2. Either **one group per value**, or **pieces of N rows** (e.g. 1,000).
3. Pick **separate files** (delivered as one `.zip`) or **one workbook with a sheet per group**; some split options include an *Index* sheet.
4. *Split it* → download.

* Every group gets its own copy of the header row.
* **Leave columns out of every split file (v1.6).** After *Split it*, **Preview and columns** shows the same tick list for the sheet you are splitting, with a preview of the first rows. An unticked column is left out of **every** file (or sheet, or Index-sheet part) that you download, and the split is still made by the column you chose even if you leave that column out of the files. The files are built when you click Download, so you can change the ticks and download again without splitting again. The change log (and `_split_log.txt` in the zip) names what was left out.
* Blank cells in the split column go to a group called `(blank)`.
* File names are cleaned of characters Windows does not allow; sheet names are cut to 31 characters (an Excel rule).
* Outputs are values-only copies, as in Excel Cleanup.
* The `.zip` contains the log as `_split_log.txt`.

One Excel sheet holds about 1,048,000 data rows; for more, save as CSV.

### 4. PDF Merge and Split

Everything happens in the browser; PDFs never leave the computer and the originals are never changed.

#### Merge

1. Add PDFs (drop, click, or add a whole folder).
2. Order them: **Sort A-Z** (natural sort - `2` comes before `10`), **Reverse**, or the arrows on each row.
3. Leave **bookmarks** on to get a clickable list of the original files in the PDF's side panel (one bookmark per source file, using the file name).
4. Optional: start a **new output PDF after N files or N pages** - handy to keep packets small enough to email; you receive a `.zip` of parts (`Merged_part01.pdf`, `Merged_part02.pdf`, ...).
5. *Combine the PDFs* → download.

A PDF that cannot be read (damaged, or password protected) is **skipped and listed** in the result; the others still merge.

#### Split

1. Choose the PDF; the page count appears.
2. Pick how to cut: **every page**, **every N pages**, **page ranges**, or **remove some pages**.
3. Page ranges, e.g. `1-3, 4-6, 9, 12-`: pages 1-3, 4-6, page 9, and 12 to the end. Each range becomes its own file unless you tick *ONE new PDF*. A page outside the document gives a clear message (`"99" is outside this PDF (it has pages 1 to 10).`).
4. File names use tokens: `{name}` = original name, `{part}` = `01`, `02`, ..., `{pages}` = e.g. `p1-3`. Example result: `ten_p1-3.pdf`.
5. *Cut it* → download. Several files come as one `.zip` (with the log); a single result comes as a plain PDF.

Page content is copied exactly. **Bookmarks, form fields and links inside the original are not carried into split pieces.** Password-protected PDFs: open and print/save them to a new PDF first. Thousands of large PDFs use a lot of memory - use the "new output PDF after..." option to work in chunks.

### 5. Label Maker

Turns a list into a PDF of labels laid out for sheet stock (Avery-style) or single-label printers, with Code 128 barcodes or QR codes. Made for cable labels, asset tags and equipment tags.

**Steps**

1. **Data** - open an `.xlsx`/`.csv` (choose the sheet; say whether row 1 is a header) or paste lines. Each row becomes one label. Before any data is loaded the preview shows sample text so you can play with the design.
2. **Design** - choose a layout; type the text for up to three lines using column names in curly braces - `{Serial}` or just `{A}`. Mix in fixed text (`SN: {B}`). Click a column chip to insert it. Each line has its own font size.
3. **Code** - what the barcode / QR holds, e.g. `{A}` (QR codes can hold a full URL such as `https://example.com/asset/{A}`).
4. **Copies** - one each, a fixed number (1-500), or a number taken from a column (e.g. *Qty*).
5. **Sheet** - choose the label stock, **Plain paper** (Letter paper, you say how many labels go across and down), or *Custom* (inches or millimetres).
6. Check the preview (page by page), then **Create the label PDF**.

**Layouts:** text on top with barcode underneath; QR on the left with text on the right; text on the left with QR on the right; text only; barcode only; QR only. Text can be left-aligned or centered; the inner margin is adjustable.

**Built-in label stock** (US Letter 8.5" × 11" unless noted):

| Preset | Labels per sheet | Label size |
|---|---|---|
| Avery 5160 / 8160 | 30 (3 × 10) | 1" × 2-5/8" |
| Avery 5161 / 8161 | 20 (2 × 10) | 1" × 4" |
| Avery 5162 / 8162 | 14 (2 × 7) | 1-1/3" × 4" |
| Avery 5163 / 8163 | 10 (2 × 5) | 2" × 4" |
| Avery 5164 | 6 (2 × 3) | 3-1/3" × 4" |
| Avery 5167 / 8167 | 80 (4 × 20) | 1/2" × 1-3/4" |
| Single label | 1 per page | 1-1/8" × 3-1/2" (address-label rolls) |
| Single label | 1 per page | 2-1/4" × 1-1/4" |
| Single label | 1 per page | 4" × 6" (shipping) |
| **Plain paper** | you choose (1 to 12 across, 1 to 30 down) | Letter, upright. Each label is as big as fits: (8.5" − 2 × edge) ÷ across by (11" − 2 × edge) ÷ down. The edge space is 0.25" unless you change it. The outline box is ticked for you, so the page has cut lines |
| **Custom** | any | page size, labels across/down, label size, left/top margin, pitch - in inches or mm. Choosing *Custom* pre-fills the numbers from the preset you were on |

> The Avery measurements were typed in from published specs. **Always do one test print on plain paper** (tick *Draw an outline around each label*, hold it against a real sheet in front of a light) and use *Custom* to nudge the margins if needed.

**Plain paper:** pick *Plain paper (Letter)* in the sheet list, then type **Labels across**, **Labels down** and the **space around the edge of the page**. A line under the boxes says how big each label will be (2 across × 5 down with a 0.25" edge gives ten labels of 4" × 2.1"). It is for printing on ordinary paper and cutting the labels apart, so the outlines are on by default; untick the box if you do not want them. Copies work as before: one number for every label, or a number taken from a column. Letter paper upright only.

**Printing tips:** print at **100% / Actual size** ("Fit to page" shifts everything). **Start on label number** reuses a partly used sheet (labels count left to right, top to bottom).

**Codes**

* **Barcode = Code 128** (subsets B and C chosen automatically for the shortest code), readable by essentially all scanners; handles letters, digits and the keyboard symbols (plain ASCII - anything else, such as accented letters, is shown as `?` in the barcode, so use a QR code for those). Optionally prints the text under the bars. Long text means thin bars; a warning appears when the narrowest bar would be thinner than about 6 mil (0.45 pt) because it may not scan reliably. QR codes warn when one square would be smaller than 0.7 pt.
* **QR code**: automatic version, error correction L / M / Q / H (M is the default); any text, in any language (UTF-8).
* Text that does not fit shrinks (down to 4 pt) and is cut off beyond that. The warnings list lists every label affected - the preview checks the page shown, the final log checks **all** labels.
* Text uses the PDF standard font Helvetica (WinAnsi characters). Characters it cannot show print as `?`.

### 6. Test Time Averages

Reads an Excel or CSV list of test results and works out how long testing takes: **how long it takes to do a cable** (its first test to its last test, averaged over all the cables) and **how long it is from the end of one cable to the start of the next**. Your file is only read, never changed.

**Steps**

1. **Load** the file (drop it in or click the box). Pick the sheet if there is more than one (a sheet called *Data* is chosen for you). Say whether row 1 is a header.
2. **Check the columns** the program guessed from the titles: **test date**, **test time** (choose *(none)* if the date column also holds the time), **cable ID**, **connector** (optional) and the **serial number of the test unit** (optional).
3. If the file has more than one test unit, pick one. Each unit is worked out on its own; the bottom table puts them side by side.
4. Optional: **leave out anything longer than** a number of minutes (a cable stopped for lunch or overnight). Leave it empty to count everything.
5. Read the results, or **Download everything as Excel** (sheets *Summary*, *By cable*, *Between cables*, *By unit*, *Skipped rows*) with a change log. The file name is yours to choose, and the **Columns…** button sets the column order of each sheet.

**How the numbers are worked out**

* *Time to do a cable:* from the cable's first test to its last test; tests at 3:00 PM, 3:10 PM and 3:30 PM on one cable took 30 minutes. The top number is the mean of that across all cables. A cable with only one test has no time to measure, so it is left out of this average (and the page says how many).
* *From one cable to the next:* cables are put in order of their first test. The gap is the first test of a cable minus the last test of whichever earlier cable finished last (cable 1 ends 4:25 PM, cable 2 starts 4:35 PM: 10 minutes). A cable that starts before that has finished (two cables tested at the same time) is listed as an overlap and not counted.
* The **limit** leaves out any cable that took longer than that many minutes, and any cable-to-cable gap longer than that, and the page says how many were left out.

**Dates and times it reads:** real Excel dates and times; text such as `12/14/2026`, `2026-12-14`, `Dec 14, 2026`, `14-Dec-2026`, `3:05 PM`, `15:05`, `15:05:30`, `3pm`; a date and time together in one cell. `3/4/2026` is read month first (March 4); `25/12/2026` can only be day first. Times are taken as written, with no time-zone changes. A row it cannot read (blank cable ID, a time of "n/a") is skipped and listed with the reason. Old `.xls` files must be saved as `.xlsx` first.

---

## Technical notes

### Architecture

Each program is built from shared pieces plus its own three source files and inlined libraries:

```
common.css + common.js        shared page, tables, tabs, drop zones, error bar, run log, downloads
<id>.main.html                the left-hand controls
<id>.howto.html               the right-hand how-to text
<id>.js                       the program's logic
libs (inlined)                JSZip, pdf-lib, QR code
          └────────► build.js ────► programs/<Title>_v<ver>.html   (one self-contained file)
```

`source/programs.json` lists the programs, their versions, taglines and which libraries each needs. `</script` inside inlined code is escaped so a library cannot close the page's script block early.

### Excel (`.xlsx`) reader and writer

No spreadsheet library is used. A small reader/writer was written on top of JSZip:

* **Reader:** workbook and sheet list, shared strings and inline strings, numbers, booleans, dates (detected from the number format / cell style, with the 1900 and 1904 date systems), and **cached formula values** (formulas are not recalculated). Styling, merged-cell ranges, charts and images are ignored. Accepted extensions: `.xlsx`, `.xlsm`, `.xltx`, `.xltm` (macros are never run or kept).
* **Writer:** inline strings, numbers, real dates, eight built-in cell styles (plain, bold header, date, date-time, time, and three highlight fills used for status colouring), frozen header row, autofilter, column widths, and safe sheet names (31 characters, no forbidden characters, unique). Output opens in Excel, LibreOffice and Python `openpyxl` (round-trips were verified with the latter two).
* **CSV / text:** `.csv`, `.tsv` and tab-separated `.txt` are read; for CSV the delimiter is auto-detected, quoted fields and embedded newlines are handled, and a UTF-8 byte-order mark is accepted. CSV output is written with a BOM so Excel shows accented characters correctly.
* **Not supported:** `.xls`, `.xlsb`, and password-protected workbooks.

### Code 128

Written from scratch: the 107-pattern table, subset B/C selection and switching, mod-103 checksum, and a 10-module quiet zone either side. The pattern table was compared against the table inside the ReportLab library, and the rendered barcodes are scanned back by an independent decoder in `tests/dec128.py` that checks the checksum.

### QR codes

Uses *QRCode for JavaScript* by Kazuhiko Arase (MIT). Text is converted to UTF-8 bytes first so non-English text scans correctly; the version is chosen automatically for the data and the chosen error-correction level. The quiet zone around the code is 2 modules - narrower than the 4 the QR standard recommends - so keep the label's own margin clear of other print. Rendered codes are verified in the tests with OpenCV's `QRCodeDetector`.

### Label layout engine

Label stock is described in points (1/72 inch) from: page size, columns × rows, label size, left/top margin and horizontal/vertical pitch. The live preview is an SVG drawn from the same numbers used to write the PDF with `pdf-lib`, so what you see is what is printed.

### PDF bookmarks

`pdf-lib` has no outline API, so the bookmark tree (one entry per merged file, pointing at its first page) is built with low-level PDF objects and attached to the catalog.

### Folder access

Folder pickers use the browser's `webkitdirectory` file input, which provides the files' relative paths and names (and contents, when needed) after the user grants permission. Only List Compare's folder check reads names alone; the merge tools read file contents.

---

## Repository layout

```
office-tools/
├── README.md                     this file
├── CHANGELOG.md                  what changed in each version
├── THIRD_PARTY_NOTICES.md        open-source libraries used
├── .gitignore
├── programs/                     READY TO USE - the finished single-file programs
│   ├── List_Compare_v2.7.html
│   ├── Excel_Cleanup_v1.10.html
│   ├── Workbook_Merge_and_Split_v1.8.html
│   ├── PDF_Merge_and_Split_v1.7.html
│   ├── Label_Maker_v1.7.html
│   └── Test_Time_Averages_v1.5.html
├── source/                       what the programs are built from
│   ├── build.js                  Node script that assembles programs/
│   ├── programs.json             names, versions, taglines, libraries
│   ├── src/                      common.css, common.js, and <id>.main.html / .howto.html / .js
│   └── lib/                      jszip.min.js, pdf-lib.min.js, qrcode/ (QR code modules)
├── licenses/                     license texts of the bundled libraries
└── tests/                        browser smoke tests (Python + Playwright)
    ├── run_all.py
    ├── gen_data.py
    ├── pw.py, dec128.py
    └── t_*.py
```

**Using this inside a larger repo** (for example a `work-tools` repository): copy the whole `office-tools` folder in as a subfolder. All paths in the scripts are relative to their own location, so nothing needs editing. If you only want the finished programs, take the `programs/` folder.

---

## Building from source

Only needed if you want to change a program. Requires **Node.js** (any recent version; built and checked with Node 22). No `npm install` is needed - there are no dependencies.

```bash
cd office-tools
node source/build.js            # rebuild all six programs into programs/
node source/build.js listcompare # rebuild just one (use the id from programs.json)
```

Then open the new file in `programs/` in Chrome. The build is deterministic: rebuilding from an unchanged source produces byte-identical files.

Program ids: `listcompare`, `cleanup`, `mergesplit`, `pdftool`, `labels`.

List Compare has both tabs in one set of source files: each tab's code is wrapped in its own function in `listcompare.js`, and the element ids of the second tab that would clash start with `a`.

### Adding a new program

1. Create `source/src/<id>.main.html` (controls), `<id>.howto.html` (help text) and `<id>.js` (logic; shared helpers such as `loadTable`, `writeXlsx`, `makeDrop`, `renderTable`, `logBox`, `saveWithLog`, `RunLog` and `showError` live in `common.js`).
2. Add an entry to `source/programs.json` with `id`, `title`, `ver`, `tagline` and `libs`.
3. Run `node source/build.js <id>`.

---

## Versioning

Every program carries a version number in four places, all taken from `source/programs.json`: the **file name**, the **browser tab title**, the **header badge**, and the **first lines of its log**.

* **Patch** (`1.0` → `1.1`): fixes and small additions.
* **Major** (`1.x` → `2.0`): changed behaviour or a redesign.
* When you bump a version, change `ver` in `programs.json` and rebuild. The build does **not** delete older files, so remove the old `programs/..._v1.0.html` yourself (or keep it on purpose) and add an entry to [CHANGELOG.md](CHANGELOG.md).

Because the version is in the file name, two copies on a thumb drive can never be confused.

---

## Testing

The `tests/` folder holds browser smoke tests that drive each program in headless Chrome using generated sample data and print what they find. They cover the normal path and the awkward cases the programs were written to survive: leading/trailing spaces, mixed-case and duplicate IDs, leading zeros, dates and date-times, multi-sheet workbooks, CSV input, a file that is not a real `.xlsx`, a damaged PDF, a page range outside the document, differing column orders across merged files, and labels with text too long to fit.

```bash
cd office-tools/tests
python3 run_all.py              # generates data, then runs every test
```

Needs: Python 3, `playwright` (with a Chrome/Chromium; set `CHROME_PATH` to point at one if it is not auto-detected), `openpyxl`, `reportlab`, `opencv-python`, `numpy`, `pypdf` and poppler (`pdftoppm`). None of these is needed to *use* the programs.

* Most scripts **print results for a person to read** (a smoke test, not a pass/fail suite) and report any JavaScript errors the page raised. (`t_pdf.py` ends with an out-of-range page number on purpose, so its "errors" line shows that one message.)
* `t_refresh.py` also asserts (the Refresh buttons: List Compare's two tabs are independent, a running job asks first and stops, and the four one-screen programs start over).
* `t_progress_save.py` also asserts (progress text, Stop, and saving tables as Excel, CSV and text with every row).
* `t_round2.py` checks the Look button (Auto, Light, Dark, remembered, and the computer's own dark setting), the name boxes (standard name, a typed name with `{date}`, the file type, remembered, back to standard), the Columns box (Excel and CSV come out in the new order, remembered, back to standard) and dropping a folder.
* `t_round6.py` checks the column picker in Workbook Merge and Split (merge and split) and Excel Cleanup with made-up data: the tick list, the preview, the note and tab label, Excel and CSV downloads without the unticked column, the second Download button, the last column cannot be unticked, the run log, remembered by heading after a reload, Tick all, and a sheet with no headings.
* `t_label_plain.py` and `t_timeavg.py` also assert (plain-paper sheets read back from the PDF; the date and time reader, the arithmetic worked by hand, the unit picker, the gap limit and the Excel download of Test Time Averages). They write their made-up data to `tests/data/`.
* `t_labels_verify.py` is the other exception: it renders the label PDFs and **fails if a Code 128 barcode or QR code does not scan back to the expected text**.
* Generated data goes to `tests/data/` (git-ignored).

What has **not** been tested: Firefox/Safari, very large inputs (hundreds of thousands of rows or thousands of large PDFs), and printing on real label stock - do the plain-paper test described in [Label Maker](#5-label-maker) once for your printer.

---

## Limits and known issues

* **Memory:** inputs are read into the browser tab's memory. Tens of thousands of rows are fine; a few hundred thousand rows or very many large PDFs may be slow or run out of memory. Use CSV/chunked options where offered.
* **Excel row limit:** 1,048,575 rows per sheet. Larger results must be saved as CSV.
* **Formulas:** all output workbooks are **values-only**; cached results are used and formulas are not recalculated. Formatting (colors, widths, charts, merged cells) is not copied.
* **File types:** `.xls` (old Excel), `.xlsb`, password-protected workbooks and password-protected PDFs are rejected with an explanatory message.
* **Folders:** must be chosen by clicking; dropping a folder onto the page is not possible in browsers.
* **Split PDF:** bookmarks, form fields and links from the original are not kept in split pieces.
* **Label fonts:** printed text uses Helvetica only; characters outside it print as `?`. A QR code can still hold such text (UTF-8); a Code 128 barcode is limited to plain ASCII.
* **Title Case:** simple rules - `O'Neil` → `O'neil`, `McDonald` → `Mcdonald`. Review names after using it.
* **Downloads:** the browser may ask permission to download multiple files (output + log) at once. Allow it.

---

## Troubleshooting / FAQ

**The page opens but nothing happens when I drop files.** Click the drop box and choose the files instead. If the browser opened the file itself instead of the program, drop it *inside* the dashed box.

**"That file is not a valid .xlsx workbook."** It is damaged, password protected, or an old `.xls` renamed to `.xlsx`. Open it in Excel and use *Save As → Excel Workbook (.xlsx)*.

**Only one of my two downloads appeared (output but no log).** Chrome may be blocking multiple automatic downloads. Click the icon in the address bar and choose *Always allow*, or use *Download log of last run*.

**The folder check says MISSING but the file is in the folder.** Check the match type: *Own piece* needs the ID to stand alone (`112` will not match `3112.pdf`). Try *Anywhere* to see near-misses, and check the *Unmatched files* tab for slightly different spellings.

**Leading zeros disappear in my output.** Use the *Leading zeros* fix (Excel Cleanup) to store codes as text, or load the CSV with the column as text. The programs themselves keep codes that start with `0` as text.

**The barcode will not scan.** Use shorter text or a bigger label, print at 100%, and heed the "very dense" warning. Test with the scanner you will really use.

**Labels are shifted on the real sheet.** Print at *Actual size* (not "fit to page"). Do the plain-paper outline test and adjust margins with *Custom*.

**The merged PDF is huge or the browser freezes.** Use *start a new output PDF after N files/pages* to work in chunks.

---

## Ideas for later

* Fold the five programs into a single tabbed **File Toolkit** (one file, one tab each) alongside the file organizer, folder lists, rename and copy/verify tools.
* PDF: rotate pages, add page numbers, stamp a header/footer, extract text.
* Label Maker: logo/image on label, more stock presets (A4 / mm sheets), saved designs.
* List Compare: three-way compare; fuzzy matching for near-miss IDs.
* Excel Cleanup: saved "recipes" of fixes to re-run on the next file.

---

## Licenses

* The code written for these programs has **no license chosen yet**. Until one is added (for example MIT for open use, or leave it all-rights-reserved for a private repo), assume it is for the owner's own use.
* The bundled libraries (JSZip, pdf-lib, QRCode for JavaScript / qrcode-terminal) are open source and allow this use. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the [`licenses/`](licenses/) folder.
