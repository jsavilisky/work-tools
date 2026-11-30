# Work Tools

Small, practical programs for file handling, EXFO test results, Excel cleanup, PDFs, labels and inventory tracking.

> **DRAFT (updated November 30, 2026).** File Toolkit and Office tools are in this repository at version 1.0. Entries for the other work tools were written from build notes, and their files have not been added yet. Check each against its program when it is added.

## Contents

- [Repository layout](#repository-layout)
- [Tool list and versions](#tool-list-and-versions)
- [Getting started](#getting-started)
- [Safety rules](#safety-rules)
- [File Toolkit](#file-toolkit)
- [Office tools](#office-tools)
- [EXFO tools](#exfo-tools)
- [PowerShell scripts](#powershell-scripts)
- [Folder tools](#folder-tools)
- [Excel matching](#excel-matching)
- [Spreadsheets](#spreadsheets)
- [Home projects](#home-projects)
- [Version numbers](#version-numbers)
- [Adding or updating a file](#adding-or-updating-a-file)

## Repository layout

| Folder | What goes in it |
|---|---|
| `file-toolkit/` | File Toolkit, Launcher, Kit Builder and the standalone tools |
| `office-tools/` | Excel tools, PDF merge and split, label maker |
| `exfo-tools/` | Jobs sheet maker, PDF reader, tester FTP copy, test time averages |
| `powershell-scripts/` | File organizer, folder name lists, no-PDF folder check |
| `folder-tools/` | Date folder creator, flatten-by-type |
| `excel-match/` | Excel matching tools |
| `spreadsheets/` | Blank copies of the inventory and equipment checkout sheets |

## Tool list and versions

| Tool | Folder | Type | Version |
|---|---|---|---|
| File Toolkit | `file-toolkit/` | HTML | 1.0 |
| Launcher | `file-toolkit/` | HTML | 1.0 |
| Kit Builder | `file-toolkit/` | HTML | 1.0 |
| Excel Match (standalone) | `file-toolkit/` | HTML | 1.0 |
| Duplicate Finder (standalone) | `file-toolkit/` | HTML | 1.0 |
| Inventory Export (standalone) | `file-toolkit/` | HTML | 1.0 |
| Organize by List (standalone) | `file-toolkit/` | HTML | 1.0 |
| Name Pattern Checker (standalone) | `file-toolkit/` | HTML | 1.0 |
| List Compare | `office-tools/` | HTML | 1.0 |
| Expected vs Actual Audit | `office-tools/` | HTML | 1.0 |
| Excel Cleanup | `office-tools/` | HTML | 1.0 |
| Workbook Merge and Split | `office-tools/` | HTML | 1.0 |
| PDF Merge and Split | `office-tools/` | HTML | 1.0 |
| Label Maker | `office-tools/` | HTML | 1.0 |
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

## Getting started

File Toolkit files are in `file-toolkit/dist/`, and the Office tools are in `office-tools/programs/`. Each folder's README has full instructions. A version of **TBD** means the file has not been added yet.

### HTML programs

1. Download the `.html` file to your PC or thumb drive.
2. Open it in Google Chrome.
3. If the browser asks for access to a folder, check that it is the folder you meant to pick.
4. Read the program's how-to before the first real run.

### PowerShell scripts

1. Copy the script to your PC.
2. Open the script in Notepad and read what it does.
3. Open PowerShell in the folder you want to work on. The scripts act on the **current folder**.
4. Run the script. If Windows or company policy blocks it, check with IT.

### Spreadsheets

Keep the blank copy in this repository unchanged. Save a separate working copy for real entries.

## Safety rules

- Test on a copy of your files first. Tools that move, rename, merge or delete can be hard to undo.
- Check the current folder before running any script.
- Keep the change logs a tool downloads until you have confirmed the results.
- Do not commit real names, customer data, test reports, passwords or private links.

## File Toolkit

One tabbed `.html` program that replaces a set of separate file tools.

### Design

- A tab for each tool, with that tool's how-to in a panel on the right.
- An **About** tab with general instructions.
- A second, casual how-to tab (contains profanity).
- A **Settings** tab to turn tabs on or off and change their order.
- A change log download each time a tool runs.
- PDF readers that work on a whole folder or only selected files.
- A set of test files and folders for trying each function.

### Tools

These 15 tools are tabs in the all-in-one File Toolkit 1.0.

| Tool | Purpose |
|---|---|
| Smart Organizer | Sort files into folders, with more options than the original basic organizer |
| Folder Name List | Save folder names to a text file you name, with optional blank lines between |
| Flatten Folders | Bring files out of nested folders |
| Folder Size Report | Report how large folders are |
| Empty Folder Cleaner | Find and remove empty folders |
| No-PDF Folder Check | Find folders that contain no PDF |
| Split into Batches | Divide many files into folders by count, such as 10,000 files into 10 folders of 1,000 |
| Bulk Renamer | Rename many files, such as moving a serial number to the front of each name |
| PDF Collector | Gather PDF files together |
| PDF Reader / Export | Read fields from PDFs and export them |
| PDF Rename by Fields | Rename PDFs from chosen fields, in your order, with your separators |
| Copy and Verify | Copy files and check the copies |
| Pull by List | Pull out the files named in a list |
| Compare Two Folders | Show differences between two folders |
| Merge Folders | Combine folders |

### Standalone tools

These were to be tried on their own before joining the toolkit.

| Tool | Purpose |
|---|---|
| Excel Match | Match values between two workbooks or within one sheet, choosing the columns |
| Duplicate Finder | Find duplicate files |
| Inventory Export | Export a list of files |
| Organize by List | Sort files according to a list |
| Name Pattern Checker | Check file names against a pattern |

### Launcher and Kit Builder

- **Launcher:** a thumb drive menu where you can add, remove and group programs.
- **Kit Builder:** makes a new tabbed `.html` kit from the programs you choose.

## Office tools

| Tool | Purpose |
|---|---|
| List Compare | Compare two lists |
| Expected vs Actual Audit | Check what you have against what should be there |
| Excel Cleanup | Tidy up spreadsheet data |
| Workbook Merge and Split | Combine workbooks or break one apart |
| PDF Merge and Split | Combine PDFs or break one apart |
| Label Maker | Make labels |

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

## Home projects

These belong in the separate `home-projects` repository.

| Project | Version | Notes |
|---|---|---|
| Cook Itinerary (Android) | 1.1 | Meal timing app using Plan to Eat. Needs Android 8 or newer. |
| Holiday Cooking Itinerary (web) | 1.0 | Open `cooking-itinerary/index.html` in a browser. |
| Pet Health Tracker | TBD | Planned as a Docker container for Unraid. Confirm what has been built. |
| Media Library | TBD | Self-hosted web app. Confirm what has been built. |

### Cook Itinerary quick start

1. In GitHub, open **Actions**, then **Build app**, and download **CookItinerary-app** from the latest successful run.
2. Extract the download on the phone and install `app-debug.apk`.
3. Add your Plan to Eat **Recipes** calendar link. Keep that link private.
4. Pick the day, add dishes, set **Eat at**, and tap **Start timers**.
5. Run the 10 second test alarm with the phone locked before relying on it.

Full instructions are in `cooking-itinerary/android/README.md`. Each cloud build has a new temporary signing key, so uninstall the old app before installing a newer one. This erases saved times and the calendar link.

## Version numbers

- Every program should show its version number on screen. Scripts should show it in a comment at the top.
- A program that already has a number keeps it. One without a number starts at **1.0**.
- Raise the second number for fixes and small changes (1.0 to 1.1).
- Raise the first number for major changes (1.1 to 2.0).
- Update the table in this README when a version changes.

## Adding or updating a file

1. Open the repository on github.com and go into the right folder.
2. Select **Add file**, then **Upload files**.
3. Drag in the latest program file.
4. Describe the change, including the version, and select **Commit changes**.
