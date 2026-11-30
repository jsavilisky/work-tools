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
| EXFO Exchange Jobs Sheet Maker | `exfo-tools/` | HTML | TBD |
| OTDR PDF Reader | `exfo-tools/` | HTML | TBD |
| Tester FTP Copy | `exfo-tools/` | Script (no .exe) | TBD |
| Test Time Averages | `exfo-tools/` | HTML / Excel | TBD |
| File Organizer | `powershell-scripts/` | PowerShell | TBD |
| Folder Name Lists | `powershell-scripts/` | PowerShell | TBD |
| No-PDF Folder Check and copy scripts | `powershell-scripts/` | PowerShell | TBD |
| Date Folder Creator | `folder-tools/` | HTML | TBD |
| Flatten by Type | `folder-tools/` | To be confirmed | TBD |
| Excel Lookup and Match | `excel-match/` | To be confirmed | TBD |
| Consumables Inventory | `spreadsheets/` | Excel | TBD |
| Equipment Checkout | `spreadsheets/` | Excel | TBD |

## EXFO tools

### Jobs Sheet Maker

Builds job sheets for EXFO Exchange and exports **Excel** and **CSV**.

- Job form with a test point grid and generator, for multiple jobs.
- Multiple cables per job, with multiple ports or connectors and multiple fibers per connector (for example, 864 fibers at 16 per connector).
- Paste boxes for cable names (`testPointName`) and cable IDs (`identifier_Cable ID`).
- Dropdowns for test types and subtypes.
- Adjustable columns. Blank fields stay as blank columns in the export.
- Due date exported as a real Excel date.
- Lists for assignees, customers, company and custom job property values.
- Save jobs and reopen them later. **Clear all jobs** button.
- Beginner how-to with pictures and examples.

### OTDR PDF Reader

Reads EXFO OTDR report PDFs that share one layout and builds a table, one row per PDF. Test equipment: EXFO MaxTester 720D series.

- Looks through subfolders named by cable ID.
- Choose which fields to pull, and save presets.
- Preview, progress bar, cancel, and a list of unreadable PDFs.
- Exports CSV or Excel.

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

Creates nested folders for a chosen date range and date format:

```text
2026 Nov/
  2026-11-09 to 2026-11-15/
    2026-11-09/
    2026-11-10/
```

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
- Update the download link on the front page when a version changes.

## Adding or updating a file

1. On github.com, select **Add file**, then **Upload files**.
2. Upload the latest program. For File Toolkit and Office tools, use `file-toolkit/dist/` or `office-tools/programs/`. For a tool not added yet, drag in a folder with its planned folder name (from a computer).
3. Describe the change, including the version, and select **Commit changes**.
4. To refresh the downloads for File Toolkit or Office tools, run `py tools\make_downloads.py`, or ask Claude to do it. Zip names for the full sets are set inside that script.
