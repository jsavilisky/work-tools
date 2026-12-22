# Notes

> **Draft.** The tools below have not been added to this repository. These notes were written from build notes, so check each one against its program file when it is added.

## Safety rules

- Test on a copy of your files first. Tools that move, rename, merge or delete can be hard to undo.
- Check the current folder before running any script.
- Keep the change logs a tool downloads until you have confirmed the results.
- Do not commit real names, customer data, test reports, passwords or private links.

## Tools not added yet

| Tool | Planned folder | Type | Version |
|---|---|---|---|
| Tester FTP Copy | `exfo-tools/` | Script (no .exe) | TBD |
| Test Time Averages | `exfo-tools/` | HTML / Excel | TBD |
| File Organizer | `powershell-scripts/` | PowerShell | TBD |
| Folder Name Lists | `powershell-scripts/` | PowerShell | TBD |
| No-PDF Folder Check and copy scripts | `powershell-scripts/` | PowerShell | TBD |
| Flatten by Type | `folder-tools/` | To be confirmed | TBD |
| Excel Lookup and Match | `excel-match/` | To be confirmed | TBD |
| Consumables Inventory | `spreadsheets/` | Excel | TBD |
| Equipment Checkout | `spreadsheets/` | Excel | TBD |

## EXFO tools

Reading and renaming OTDR reports and traces is done: see [OTDR Trace Tools](../otdr-trace-tools/README.md).

The jobs sheet maker is done too: see the [EXFO Exchange Job Builder](../exfo-tools/README.md).

### Tester FTP Copy

Gets results off the tester through its built-in FTP server, which avoids slow USB copies.

Requirements it must meet:

- **Copy only.** Never delete anything on the tester.
- Keep file names exactly as they are.
- Do not treat files as duplicates just because they are the same size.
- No `.exe` files.

### Test Time Averages

Works from a `Data` sheet with test date, test time, cable ID and connector in columns A to D.

- Average minutes between tests for each cable ID.
- Average time between one cable ID and the next.
- Filter by unit serial number when more than one unit is testing.

## PowerShell scripts

| Script | What it does |
|---|---|
| File Organizer | Moves each file into a folder named from the first 69 characters of its name. Shorter names are skipped. Trailing spaces and dots are trimmed from the folder name. |
| Folder Name List | Writes subfolder names to a text file such as `foldernames.txt` |
| Spaced Folder Name List | The same, with a blank line between names |
| No-PDF Check | Lists folders with no PDF in `NoPDF.txt` in the root folder |
| No-PDF Copy | Copies (does not move) files from those folders into a `NoPDF` folder |
| PDF Copy | Copies all PDFs into one `PDF` folder, skipping duplicates |

## Folder tools

### Date Folder Creator

Added as **v2.0** in `folder-tools/`. Any mix of year, month, week and day folders for a chosen date range, with selectable name styles. See the [folder tools README](../folder-tools/README.md).

### Flatten by Type

Flattens nested folders and puts all files of one type into their own folder.

## Excel matching

- **Two-file lookup:** looks up each value from column A of the second file in column AJ of the first. On a match, copies column B of the first file into column B of the second.
- **Same-sheet match:** matches column C to column A and moves columns C and D onto the matching row. Built for about 7,000 rows in A and 700 in C.

## Spreadsheets

Store blank copies only. No real names or records.

### Consumables Inventory

Tracks supplies such as pens and who receives them, so no one gets too many.

- Sheets for items, employees, the issue log and receiving.
- Issue limits by role: installer, technician, foreman, supervisor, office.
- Lock formula columns so they are not erased.

### Equipment Checkout

A weekly log for equipment that goes out and comes back the same day.

- Employee roster sheet.
- Equipment dropdown that matches the equipment list.
- Weekly sheet you can copy for the next week.

## Running scripts and spreadsheets

### PowerShell scripts

1. Copy the script to your PC.
2. Open the script in Notepad and read what it does.
3. Open PowerShell in the folder you want to work on. The scripts act on the **current folder**.
4. Run the script. If Windows or company policy blocks it, check with IT.

### Spreadsheets

Keep the blank copy in this repository unchanged. Save a separate working copy for real entries.

## Version numbers

- Every program should show its version number on screen. Scripts should show it in a comment at the top.
- A program that already has a number keeps it. One without a number starts at **1.0**.
- Raise the second number for fixes and small changes (1.0 to 1.1).
- Raise the first number for major changes (1.1 to 2.0).
- If you change how the programs look, change it once in `brand/` and run `py tools\brand.py apply` (then rebuild the programs). `py tools\brand.py check` says if any program is out of date.
- The front page and the tools page get their links and version numbers from the file names. After a version changes, run `py tools\make_index.py` (see below).

## Adding or updating a file

1. On github.com, select **Add file**, then **Upload files**.
2. Upload the latest program. For File Toolkit and Office tools, use `file-toolkit/dist/` or `office-tools/programs/`. For OTDR Trace Tools, use `otdr-trace-tools/`. Replaced programs go in `retired/` and get a row in its README. For a tool not added yet, drag in a folder with its planned folder name (from a computer).
3. Describe the change, including the version, and select **Commit changes**.
4. To refresh the downloads, run `py tools\make_downloads.py`, or ask Claude to do it. The zip names (including the full sets) take their version numbers from the program files. It also keeps the phone app's fixed address in step.
5. To refresh the tools page (`index.html`) and the program tables on the front page, run `py tools\make_index.py` after step 4. It finds the newest version of each program, so no link is left pointing at a retired file. It also makes each program's **permanent web address** (for example `open/file-toolkit/index.html`), a copy of the newest version that has no version number in its address, and with `--check` it stops if a copy is not identical to the newest file. To add a program, add one entry to the list at the top of that script. `py tools\make_index.py --check` says if anything is out of date, and `python tools/t_index.py` tests the page in a browser (new tabs, every link, phone width). Programs that one of the three combined pages (EXFO Tools, Folder Tools, File Tools) has taken over are listed under `UNLISTED` in `tools/make_index.py`: they are not on the page, have no download of their own, and their permanent address is still made and checked.
