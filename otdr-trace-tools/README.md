# OTDR Trace Tools

**Just want to download?** Go to the [front page](../README.md) and download **EXFO Tools**: its first four tabs are this program. **Where to get it now:** all four tabs are in **EXFO Tools**, and the File Toolkit thumb drive set still holds the program. It is no longer listed on its own on the tools page. The file stays in this folder and the old web address still opens the newest version.

## OTDR Trace Tools v2.14

One program for EXFO OTDR results: `.sor` and `.trc` trace files and PDF reports. It is **a single `.html` file** with no install and no internet needed. Nothing is uploaded. Try it on a copy of your files first.

Program: [`OTDR_Trace_Tools_v2.14.html`](OTDR_Trace_Tools_v2.14.html) · Open it in the browser at the permanent address [`open/otdr-trace-tools/`](https://jsavilisky.github.io/work-tools/open/otdr-trace-tools/) (no version number in it, so a bookmark keeps working)

| Tab | What it does | Works on |
|---|---|---|
| **Sort by ID** | Reads the Cable ID inside each file and puts it in a folder for that serial number and cable ID. Copy or move, exact-copy handling, typo warnings, downloadable plan. | PDF, `.sor`, `.trc` |
| **Join PDFs by cable** | Joins every PDF of one cable into one PDF, in connector order, with a bookmark for each connector. Looks through all the folders you add and only makes the cables that are not done. | PDF |
| **Read fields to Excel / CSV** | Choose columns, preview, save column presets, export. | Trace files (`.sor`, `.trc`) or PDF reports |
| **Rename** | Your naming convention, or a name you build from fields inside each file, or **both kinds at once with a different name for the trace files and for the PDFs**. Preview, downloadable plan, saved recipes (one list for trace fields and PDF fields) and saved pairs. | Convention: PDF, `.sor`, `.trc`. Own name: trace files or PDF reports. Together: all three |

Step-by-step instructions are in the panel on the right of each tab.

### What's new in v2.14

- **Fold away the sections of the Rename tab.** Press the **▾** on a section's title to fold it down to one line (a short summary of what is set stays beside the title), and press it again to open it. **Collapse all sections** and **Expand all sections** at the top do every section on screen. With everything folded, **Preview first 20**, **Rename now**, the progress bar and the log are on the first screen. The page and **Refresh** always start open. The other tabs are not changed yet.
- New test `tests/t_collapse.py`. **Retired:** v2.12 is in [`retired/`](../retired/README.md).

### What was new in v2.11

- **One list of Rename recipes for trace fields and PDF fields.** *Build my own name from trace fields* and *Build my own name from PDF report fields* now share their **Saved recipes**. A recipe made for one kind loads for the other.
  - Every spot and separator is kept. A spot whose field the other kind also has is filled in (**Cable ID**, **Fiber ID**, and so on; **Subfolder name** and **Subfolder (cable ID)** count as the same field). A spot whose field is not there is **left empty and asks you to pick one**; the box says what the recipe had.
  - Nothing is previewed, downloaded as a plan, saved as a recipe or renamed while a spot is empty. The message says which spot.
  - For PDF fields the program only knows the fields after **Find fields**. If a trace recipe is loaded first, its spots wait; **Find fields** then fills in every spot whose field the PDFs have.
  - Your recipes from both older lists are brought in the first time (the older lists are left as they are). If a trace recipe and a PDF recipe had the same name, they are now called *name (trace)* and *name (PDF)*. Saving a recipe under a name the other kind already uses does the same.
- New test `tests/t_recipes.py` (made-up traces and PDFs). **Retired:** v2.10 is in [`retired/`](../retired/README.md).

### What was new in v2.10

- **Cable ID formats.** A new setting, **Which Cable IDs to use**, with a **Cable ID formats** button, on Sort by ID, Join PDFs by cable, Read fields and Rename. It is **off** to start with, and then the program reads Cable IDs the way it always has. Turn it on and **only** a Cable ID that matches a format you ticked or typed is used. Any other Cable ID is left out and listed with the reason.
  - Three standard formats are built in: **Serial + R###-C####**, **Serial number only** and **MSG # to MSG #** (an ID with no serial number in front, like `MSG 2 to MSG 1`: the ID text names the cable, so the folder or joined PDF carries that text).
  - A box for your own formats, one per line: `#` is a digit, `@` a letter, `?` any one character and `*` any text (and `{serial}`, `{digits}`, `{letters}`). **Try an ID** shows which format an ID matches before you rely on it.
  - A **shared list** for everyone is the `formats/` folder in the repository ([how to add one](../formats/README.md)); it loads when the program is opened from the web address. **Import formats file…** and **Export my formats** move your own list between computers.
  - The Excel and CSV outputs leave the serial number column blank for an ID with no serial number; the log says whether formats were on; the choice is remembered and shared with Test Times by Fiber Count.
- **An "i" next to every setting and every result.** Press it and a small box explains that setting or result in plain words. Esc, a tap outside the box or a second tap closes it. The step-by-step panel on the right is unchanged. This covers every setting on all four tabs, every column of the results, and the PDF fields found in your reports.
- New test `tests/t_formats.py` (made-up PDFs): the formats in Sort by ID, Join PDFs by cable and Rename, the Read fields tab, the shared list and an "i" check on every tab. **Retired:** v2.9 is in [`retired/`](../retired/README.md).

### What was new in v2.9

- **The Test times tab is out.** It is now its own program, [Test Times by Fiber Count](../test-times/README.md), with a Settings tab and a Results tab. OTDR Trace Tools is back to four tabs: Sort by ID, Join PDFs by cable, Read fields to Excel / CSV and Rename. Nothing else changed.
- The tests for it moved too: `tests/t_times.py` and `tests/t_units.py` are gone from here (the new program has `test-times/tests/t_fiber.py`), and `t_refresh.py`, `t_round2.py` and `t_join.py` expect four tabs again. **Retired:** v2.8 is in [`retired/`](../retired/README.md).

### What was new in v2.8 and v2.7

- Both versions had a **Test times** tab (and v2.8 added a test unit picker to it). That tab is now the program [Test Times by Fiber Count](../test-times/README.md). The old versions with the tab are in [`retired/`](../retired/README.md).

### What was new in v2.6

- **A new tab, Join PDFs by cable.** Add every folder that holds your test PDFs (subfolders are searched, the PDFs are only read) and choose one folder for the results. It reads the Cable ID inside each PDF, the same way as Sort by ID, and writes **one PDF per cable** (for example `39260002224-R133-C0022.pdf`) holding all of that cable's PDFs **in connector order**: bundle first when a cable has bundles, then connector 1, 2, 3 and so on, and a retest right after the first test of its connector. Each connector gets a bookmark in the list at the side of the PDF (you can turn that off).
- **Only the cables that are not done.** A joined PDF carries a hidden list of the PDFs it was made from. On the next run a cable with nothing new is skipped, and a cable that has new PDFs (a late connector, a retest) is made again in order. A joined PDF whose old PDFs are not all in the folders you added this time is left alone, and so is a PDF of the same name that this program did not make. A PDF found twice (a copied folder) is joined once. PDFs with no usable ID follow the same *Files the program skips* choice as Sort by ID.
- **Preview first.** The preview lists every cable, the connectors found (for example `1-10, 12`, so a gap is easy to see), and what would happen; the plan downloads as Excel, CSV or text, and a log is saved with every run. Nothing is checked against a connector count.
- New test `tests/t_join.py` (made-up PDFs). `t_refresh.py` and `t_round2.py` now expect four tabs. The build now also embeds pdf-lib (to write PDFs). **Retired:** v2.5 is in [`retired/`](../retired/README.md).

### What was new in v2.5

- **Leave out the columns you do not need.** Every column in the **Columns…** box has a tick box. An unticked column is left out of the saved Excel, CSV or text file (the plan, the fields table, the rename plan) and, on **Read fields**, out of the preview table. The button says how many are left out, the choice is remembered, and at least one column always stays. **Standard columns** (it was *Standard order*) ticks everything and puts the columns back in the first order.
- **The Sort by ID report has two tabs.** **What it would do** (the summary, the kinds of file, the folders, files with no usable ID, exact copies) opens first. **Things to check (n)** (typos, serial numbers in several folders, names that do not match the file, other things to know) appears only when there is something to check. The arrow keys move between the tabs.
- Read fields and Rename show one table, so they have no tabs.
- Tests: new `tests/t_round5.py`.

### What was new in v2.4

- **Drag to sort the columns.** In the **Columns…** box (every program that has one) you can now drag a column to where you want it. A mouse can grab anywhere on the row; on a touch screen use the dots (⋮⋮) at the left of the row. The up and down arrows are still there. The list scrolls by itself when you drag near its top or bottom.
- **Files with no usable ID: you decide.** Under *3. Settings* on the Sort tab, **Files the program skips** is **Leave them where they are** or **Put them in a folder** (it used to be only *Unsorted*; folders already called Unsorted stay where they are). The folder is called `Skipped` by default, you can rename it and the name is remembered; it is made inside the destination, with a folder named after the folder each file came from. **Move** mode copies the file there, checks it byte for byte, and only then removes the original; **Copy** mode copies it and the original stays. The default is *Put them in a folder*, as before.
- **An Excel log of every skipped file** (`Skipped_files_{stamp}.xlsx`, with a name box): its name, the folder it was in, why it was skipped (for example *no serial number in the file name or inside*, or *the file changed after it was read*), what was done and where it went, plus an *About this run* sheet. When the files are left where they are, the log downloads; when they go in a folder, the log is saved in that folder too.
- The Skipped folder is not read again by the next preview.
- Tests: new `tests/t_round3.py`.

### What was new in v2.3

- **Look: light and dark.** A **Look** button in the header cycles **Auto** (follows the computer's own light or dark setting), **Light** and **Dark**, and remembers your choice. Printed labels and PDFs stay white.
- **Name every download.** A name box beside each Save / Download button holds a standard name you can change; it is remembered. `{date}` (2026-12-14), `{time}` (1350) and `{stamp}` (20261214_135001) are filled in when you save. **Use the standard name** puts it back. Files written into a folder you chose keep their own names.
- **Choose the column order, and leave out the ones you do not need.** A **Columns…** button beside Save / Download moves columns up or down, and every column has a tick box: an unticked column is left out of the saved files. It is remembered; **Standard columns** puts it back. (The saved plan, the fields table and the rename plan.)
- **Browse or drop.** Anywhere the program asks for a file or a folder you can click the button or drag the file or folder onto the box.

### What was new in v2.2

- **A Refresh button on each tab**, top right, beside the tab's name. It starts only that tab over (folder, options, preview and messages). The other two tabs keep what they have. If the tab is in the middle of a job it asks first, then stops that job; files already moved, copied or renamed stay done.
- **The Tabby Technologies look**, shared with every program in the repository. The tools work as before.

### What's new in v2.1

- **Download as Text.** Next to *Download plan (Excel)* and *(CSV)* on the Sort and Rename tabs there is now *Download plan (Text)*, and the Read tab has *Export to text*. The text file has the columns lined up, and opens in Notepad. It lists every file, not only the first lines shown in the preview.
- **Progress shows the percent as well.** The bar now reads like `1,200 of 5,000 files · 24% · about 3 min left`. Stop and the keep-the-screen-awake behaviour are unchanged.

### What's new in v2.0

v2.0 is v1.2 plus the two PDF programs from the File Toolkit, **PDF Reader / Export** and **PDF Rename by Fields**.

- **Read fields** now reads PDF reports: every report field, with its own saved column presets.
- **Rename** has a third type, *Build my own name from PDF report fields*, with spots and separators, date style, empty-field choice and saved recipes.
- **Which files** on the Read and Rename tabs: the whole folder, or only the files you tick. This now works for trace files too.

How the PDF jobs differ from the old programs:

| Old PDF programs | Now |
|---|---|
| Field tick boxes did not show after **Find fields** in PDF Reader / Export | They show |
| Preview showed the first 5 rows | Preview shows the first 10 files |
| Rename preview did not show name clashes | Preview shows the `(2)` names and the skipped files |
| The example name did not update when date or empty-field settings changed | It updates |
| With *keep both*, running Rename again could rename the numbered files again | Files that already carry their number are left alone |
| No rename plan to download | Download the plan as Excel, CSV or text |

Column presets saved in the old File Toolkit are stored under the same name, so they show up here when the browser shares storage between the two files. Recipes saved there (and the trace recipes saved here) are brought into the one shared recipe list the first time v2.11 opens. This was checked in a test browser, not on a Windows PC. A preset only picks fields that the loaded reports have.

### Naming convention

Built from what is inside each file, for example (made-up numbers):

`10000000001-R001-C0001_16F_22M_connector1_AA_BB_CC`

Serial number, cable ID, fibres, length, connector (or `connector-bundle-number` for cables with bundles) and company codes. Parts a file does not have are left out. Fibres, length and company codes come from the Cable ID or the file name, and can optionally be borrowed from other files of the same cable.

### Safety

- Preview changes nothing. Moving and renaming ask first.
- Nothing is overwritten. In Move mode an original is removed only after the copy is read back and matches.
- Every run that copies, moves, renames or exports downloads a log. Untick **Save a log file** above the log's file name to turn it off (the choice is remembered, for every tool in the program). The Excel list of skipped files has its own tick, **Save a skipped-files log**.
- There is no undo button. The rename log lists every old and new name.

### Limits

- Needs Google Chrome or Microsoft Edge on a computer.
- PDF fields are written for the EXFO OTDR report layout. All the PDFs in a run should share it, and scanned images have no text to read.
- Report dates are read as month/day/year.

## Testing

Run in headless Chromium, with the browser's private file system in place of the real folder picker:

- **Recipes (v2.11):** [`tests/t_recipes.py`](tests/t_recipes.py) checks the one shared recipe list: the two older lists merged once and left alone, the (trace) and (PDF) names, a recipe loaded for the other kind (spots filled, spots left empty to pick, the message), nothing previewed or renamed while a spot is empty, Find fields filling the empty spots, and saving and deleting.
- **Join (v2.6):** [`tests/t_join.py`](tests/t_join.py) makes up PDFs for cables whose connectors are shuffled over two folders (twelve connectors, a retest, bundles, one single-PDF cable, an exact copy, a PDF with no ID, a damaged file) and checks the order of the pages and bookmarks, that a second run changes nothing, that late PDFs rebuild only their cable in order, that a cable whose old joined file holds PDFs from a folder that is no longer added is left alone, that a PDF made by hand is never replaced, the plan file, the skipped-files choice, and a results folder inside a source folder.
- **Round 3 (v2.4):** [`tests/t_round3.py`](tests/t_round3.py) checks Sort by ID with the skipped files left, put in a folder (copy and move), a custom folder name, the log's rows and that the Skipped folder is not read again.
- **Round 2 (v2.3):** [`tests/t_round2.py`](tests/t_round2.py) checks the Look button, the name boxes, the Columns order (Excel and CSV) and dropping a folder.
- **Refresh (v2.2):** [`tests/t_refresh.py`](tests/t_refresh.py) checks that each tab has its own button, that refreshing one tab leaves the others alone, that a busy tab asks first (Esc and Cancel change nothing) and that *Stop and refresh* stops the job.
- **Against v1.2:** sorting, trace reading and renaming, run side by side on made-up trace files including bundle names. 60 comparisons, no differences.
- **Against the old PDF programs** (File Toolkit v1.0), on the sample reports in the File Toolkit test data: 138 comparisons and checks, none failed. The intended differences are in the table above.

It has **not** been tried with Chrome's real folder picker on Windows, or on a very large folder.

## Building from source

```
python3 otdr-trace-tools/build.py
```

Python 3 is the only requirement. The source is [`src/otdr.src.html`](src/otdr.src.html). The build adds the PDF and zip libraries from `file-toolkit/src/vendor/` and names the output from the `VER` constant in the source. To release a change: raise `VER` and the page title, add to the [changelog](CHANGELOG.md), build, run `python3 tools/make_downloads.py`, and update the download links.

## Third-party code

Embeds **pdf.js** (Apache-2.0) and **JSZip** (used under its MIT option). Details and licence texts: [File Toolkit third-party notices](../file-toolkit/THIRD_PARTY_NOTICES.md). No licence has been chosen for this program's own code.

## Before making this repository public

The built-in how-to text uses example serial numbers and company codes that look real. Check them and swap in made-up ones first.

## Older versions

v2.2, v2.1 and v1.2 are in the [retired folder](../retired/README.md).
