# Tool reference

The same instructions you see in the side panel of each program, in one place. Version numbers shown are for release 1.0. All programs share the [common workflow](../README.md#how-every-tool-works): choose a folder, preview, run, confirm, and a log file downloads.

Contents: [Smart Organizer](#smart-organizer) · [Folder Name List](#folder-name-list) · [No-PDF Check](#no-pdf-check) · [Flatten Folders](#flatten-folders) · [Split into Batches](#split-into-batches) · [Bulk Renamer](#bulk-renamer) · [PDF Reader / Export](#pdf-reader--export) · [PDF Rename by Fields](#pdf-rename-by-fields) · [PDF Collector](#pdf-collector) · [Copy and Verify](#copy-and-verify) · [Compare Two Folders](#compare-two-folders) · [Merge Folders](#merge-folders) · [Pull by List](#pull-by-list) · [Folder Size Report](#folder-size-report) · [Empty Folder Cleaner](#empty-folder-cleaner) · [Excel Match](#excel-match) · [Duplicate Finder](#duplicate-finder) · [Inventory Export](#inventory-export) · [Organize by List](#organize-by-list) · [Name Pattern Checker](#name-pattern-checker)

## Smart Organizer

| | |
|---|---|
| File | `Programs/SmartOrganizer_v1.0.html` |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | none |

**What it does:** sorts the loose files in one folder into new subfolders. Each file goes into a folder named from part of its own file name, so everything for one serial number ends up together.

**Steps**

1. Click **Choose folder…** and pick the folder that holds the files. Allow the permission Chrome asks for.
2. Pick how the folder name is made: **first N characters** (use 69 to match your old PowerShell script), **last N characters** (not counting .pdf or .sor), **text before** the first chosen character, or **text after** the last chosen character.
3. Fill in N, or the chosen character such as _ or -.
4. Pick **Move** or **Copy**. Copy leaves the originals where they are.
5. Click **Preview**. Every line is a folder that will be made and how many files go in it. Files that don’t fit the rule are listed as left alone.
6. Click **Organize now** and confirm.

**Example:** with “text before _”, the file CBL001_A_trace.pdf goes in a folder called CBL001.

**Watch out for:** only files sitting directly in the chosen folder are sorted, not files already inside subfolders. Spaces and dots at the end of a folder name are removed because Windows won’t allow them. A file whose name already exists in the target folder is skipped, never overwritten.

**If it goes wrong:** click **Stop**. Whatever already moved stays moved, and the log shows exactly what went where.

## Folder Name List

| | |
|---|---|
| File | `Programs/FolderNameList_v1.0.html` |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | none |

**What it does:** makes a list of the subfolder names inside a folder, such as your serial numbers, and can save it as a text file or copy it for Excel.

**Steps**

1. Choose the folder whose subfolders you want listed.
2. Tick **Blank line between names** if you want an empty line after every name (handy for pasting every other row in Excel).
3. Type the file name to save. foldernames.txt is the default.
4. Click **Show list** to look at it first.
5. Click **Save file in the folder** to write the .txt into that folder, or **Copy list** to paste it into Excel or an email.

**Example:** folders SN000101 and SN000102 give the lines SN000101 and SN000102, or with the box ticked, SN000101, a blank line, SN000102, a blank line.

**Watch out for:** saving replaces a file that already has that name. Only the folders directly inside the chosen folder are listed, not folders inside those. Names sort in number order, so SN9 comes before SN10.

## No-PDF Check

| | |
|---|---|
| File | `Programs/NoPDFCheck_v1.0.html` |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | none |

**What it does:** finds the subfolders that have no PDF in them, lists them, and can copy everything from those folders into one place so you can see what’s missing.

**Steps**

1. Choose the main folder that holds all the subfolders (the cable ID folders).
2. Tick **Also look inside folders within each subfolder** only if PDFs might sit one level deeper.
3. Click **Check folders**. The folders with no PDF are listed, with a count out of the total.
4. Click **Save the list as a .txt** to write NoPDF.txt (or the name you typed) into the main folder.
5. Click **Copy their files into the folder** to copy all files from those folders into a folder called NoPDF (or the name you typed).

**Watch out for:** files are copied, never moved. If two files have the same name, the second gets (2) added. The NoPDF folder itself is never checked.

**If it goes wrong:** the log lists every file copied. Delete the NoPDF folder to undo it.

## Flatten Folders

| | |
|---|---|
| File | `Programs/FlattenFolders_v1.0.html` |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | none |

**What it does:** pulls every file out of all the subfolders and puts them in the main folder. It is the opposite of the organizer.

**Steps**

1. Choose the main folder.
2. Choose **Move** or **Copy**. Copy leaves everything in the subfolders as well.
3. Choose what happens when a file name already exists: **keep both** (adds (2), (3)…) or **skip** the file.
4. Leave **remove folders left empty** ticked if you want the leftover empty folders cleaned up after a move.
5. Click **Preview** to see how many files will come out and from where.
6. Click **Flatten now** and confirm.

**Watch out for:** files already in the main folder stay where they are. Two files with the same name from different folders can’t both keep the name, which is why the “keep both” choice exists. The folder structure is gone afterwards, so use Copy if you might want it back.

**If it goes wrong:** the log lists each file with the folder it came from.

## Split into Batches

| | |
|---|---|
| File | `Programs/SplitIntoBatches_v1.0.html` |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | none |

**What it does:** splits the files in one folder into several new folders with the same number of files in each. For example, 10,000 files become 10 folders of 1,000.

**Steps**

1. Choose the folder that holds the files.
2. Pick **Files per folder** and enter 1000, or pick **Number of folders** and enter 10.
3. Type what the folder names start with. They are numbered Batch_01, Batch_02 and so on, with enough digits to keep them in order.
4. Choose the order the files are dealt out in: by file name, or by date modified (oldest first).
5. Choose **Move** or **Copy**.
6. Click **Preview**. Each folder is shown with its first and last file.
7. Click **Split now** and confirm.

**Watch out for:** only files directly in the chosen folder are split. With files per folder, the last folder gets whatever is left over (2,345 files at 1,000 each gives 1,000, 1,000 and 345). With number of folders, files are shared out as evenly as possible. Moving copies each file and then deletes the original, so very large files take longer.

## Bulk Renamer

| | |
|---|---|
| File | `Programs/BulkRenamer_v1.0.html` |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | none |

**What it does:** changes many file names at once. The first option moves the serial number to the front, so “Cable A12 test SN000123_trace1.pdf” becomes “SN000123_Cable A12 test_trace1.pdf”.

**Steps**

1. Choose the folder that holds the files. Tick the box if the files are inside subfolders too.
2. Pick what to do: move the serial number to the front, find and replace text, add text to the start or end, or remove characters from the start or end.
3. For **Move the serial number to the front**, copy one serial number out of a file name and paste it into the example box. The tool learns its shape from it: letters stay letters and digits stay digits, so every serial number needs the same shape and length. Pick the separator to put after it.
4. Click **Preview** and read every old name and its new name.
5. If it looks right, click **Rename now** and confirm.

**Watch out for:** files with no serial number are left alone. A new name that is already used, or that two files would share, is skipped and listed in red. Changes that only alter capital letters are skipped. The file ending (.pdf and so on) is never changed.

**If it goes wrong:** the log has every old name and new name. Click **Download list** for the same list as a spreadsheet-friendly CSV.

## PDF Reader / Export

| | |
|---|---|
| File | all-in-one tab only. The standalone program is [retired](../../retired/README.md); see [OTDR Trace Tools](../../otdr-trace-tools/README.md) |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | embedded PDF reader and Excel libraries (larger file) |

**What it does:** reads the PDFs and builds a table with one row per PDF. You choose which fields go in it and save it as Excel or CSV.

**Steps**

1. Choose the main folder (the one that holds the cable ID folders).
2. Under **Which PDFs**, leave **The whole folder** selected, or choose **Only the PDFs I tick** and tick the ones you want.
3. Click **Find fields**. Every field found in the first PDF is listed. Tick the ones you want, or use **Select all** or **Select none**. Your last choice is remembered.
4. Optional: click **Save ticked fields as preset…** to reuse a set of fields later, and **Load preset** to bring it back.
5. Click **Preview first rows** to check the table.
6. Choose Excel or CSV, then click **Export all PDFs**. Watch the progress bar. **Stop** cancels.

**What you get:** the cable ID folder name and PDF name, the general information, locations, results, markers, thresholds, test parameters and settings, plus the event table as one column with its rows separated by “ ; ”.

**Watch out for:** everything is saved as text so long cable IDs keep every digit. PDFs that can’t be read are listed in red and skipped. Thousands of PDFs can take several minutes. All the PDFs must share the same layout.

## PDF Rename by Fields

| | |
|---|---|
| File | all-in-one tab only. The standalone program is [retired](../../retired/README.md); see [OTDR Trace Tools](../../otdr-trace-tools/README.md) |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | embedded PDF reader and Excel libraries (larger file) |

**What it does:** renames PDFs using fields read from inside them. For example, Cable ID, Fiber ID and Job ID joined with dashes turns a PDF into 4026009841536-Connector7-Freebird.pdf.

**Steps**

1. Choose the main folder.
2. Under **Which PDFs**, leave **The whole folder** selected, or choose **Only the PDFs I tick** and tick the ones you want.
3. Click **Find fields**. Three spots appear, already set to Cable ID, Fiber ID and Job ID if the PDF has them.
4. For each spot, pick the field you want there. Type the separator that comes after it (_ - a space, or anything).
5. Use **Add a spot** or **Remove last spot** to change how many parts the name has. The example line shows the name the first PDF would get.
6. Choose how dates look, what to do when a field is empty, and what to do when the new name is already used.
7. Click **Preview first 20** and read the old and new names.
8. Click **Rename now**. It reads every PDF, tells you how many will be renamed and how many skipped, and asks you to confirm.

**Recipes:** click **Save this as a recipe…** to keep a pattern, and **Load recipe** to bring it back.

**Watch out for:** characters Windows won’t allow, like / and :, are swapped for a dash. The .pdf ending stays. Names that would clash are skipped (or get (2), (3) if you chose that), and nothing is overwritten. Dates are read as month/day/year.

**If it goes wrong:** the log lists every old and new name.

## PDF Collector

| | |
|---|---|
| File | `Programs/PDFCollector_v1.0.html` |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | none |

**What it does:** copies every PDF from the folder and all its subfolders into one folder.

**Steps**

1. Choose the main folder.
2. Check the name of the folder to copy into. PDF is the default, and it is made inside the main folder.
3. Click **Preview** to see how many PDFs were found.
4. Click **Copy PDFs** and confirm.

**Watch out for:** originals stay where they are. A PDF with the same name and the same size as one already copied is skipped as a duplicate. The same name with a different size is copied with (2), (3) added. PDFs already inside the target folder are ignored.

**If it goes wrong:** the log lists every PDF copied. Delete the PDF folder to undo it.

## Copy and Verify

| | |
|---|---|
| File | `Programs/CopyAndVerify_v1.0.html` |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | none |

**What it does:** copies a whole folder, subfolders and all, into another folder, then checks that every file arrived with the same size.

**Steps**

1. Choose the folder to copy **from**.
2. Choose the second folder to copy **into**, for example an empty folder on the thumb drive.
3. Click **Copy and verify** and confirm.
4. Read the report at the end: it says how many files were checked and lists anything missing or the wrong size.

**Verify only:** checks an earlier copy without copying anything. Use it when you’re not sure a big copy finished.

**Watch out for:** files already in the second folder with the same size are skipped. The two folders can’t be inside each other. The checking compares names and sizes, not the contents byte by byte.

## Compare Two Folders

| | |
|---|---|
| File | `Programs/CompareTwoFolders_v1.0.html` |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | none |

**What it does:** shows which files are only in one folder, and which have the same name but a different size. Nothing is changed.

**Steps**

1. Choose the first folder.
2. Choose the second folder.
3. Click **Compare**. The differences are listed in red.
4. Click **Download differences** to keep the list as a CSV.

**Watch out for:** files are matched by their path inside each folder and by size, so the same file in a different subfolder counts as a difference.

## Merge Folders

| | |
|---|---|
| File | `Programs/MergeFolders_v1.0.html` |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | none |

**What it does:** copies everything from the first folder into the second, keeping the subfolders, without overwriting anything.

**Steps**

1. Choose the first folder (the one to copy from).
2. Choose the second folder (the one to merge into).
3. Decide what to do when the same name has a different size: keep both or skip.
4. Click **Preview**. It counts new files, files already there and files with a name clash.
5. Click **Merge now** and confirm.

**Watch out for:** the first folder is never changed. Files already in the second folder with the same size are left alone. The two folders can’t be inside each other.

## Pull by List

| | |
|---|---|
| File | `Programs/PullByList_v1.0.html` |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | none |

**What it does:** copies only the files that match a list of IDs, such as serial numbers or cable IDs, into one new folder.

**Steps**

1. Choose the folder to search. Its subfolders are searched too.
2. Paste the IDs, one per line. You can copy a whole column from Excel.
3. Choose how to match: by file name, by folder name, or both.
4. Click **Preview**. It shows how many files match and which IDs found nothing.
5. Click **Pull files** and confirm.

**Watch out for:** matching is “contains”, so the ID 123 also matches 1234. Use full IDs. Files are copied, not moved. A name already in the new folder gets (2) added.

## Folder Size Report

| | |
|---|---|
| File | `Programs/FolderSizeReport_v1.0.html` |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | none |

**What it does:** shows how many files and how much space each subfolder uses.

**Steps**

1. Choose the main folder.
2. Click **Create report**. Big folders can take a minute.
3. Sort by size or by name.
4. Use **Download CSV** or **Copy table** to take the report into Excel.

**Watch out for:** files sitting directly in the main folder are shown on one extra line. Sizes include everything inside each subfolder.

## Empty Folder Cleaner

| | |
|---|---|
| File | `Programs/EmptyFolderCleaner_v1.0.html` |
| In the all-in-one File Toolkit | yes |
| Built-in libraries | none |

**What it does:** finds folders with nothing in them and removes them if you say so.

**Steps**

1. Choose the main folder.
2. Click **Find empty folders** and read the list.
3. Click **Remove the folders listed** and confirm.

**Watch out for:** a folder counts as empty only if it holds no files, in it or in any folder inside it. Hidden files count as files. Removed folders do not go to the Recycle Bin, but they were empty, so nothing is lost.

## Excel Match

| | |
|---|---|
| File | `Programs/ExcelMatch_v1.0.html` |
| In the all-in-one File Toolkit | standalone only for now (waiting for testing before joining the all-in-one) |
| Built-in libraries | embedded Excel library |

**What it does:** matches values in an Excel workbook and fills in or moves data for you. It has two modes, and it always saves a **copy** of the workbook. Your original file is never changed.

**Mode 1, between two workbooks** (look each value up in the other file and copy a column across):

1. Click **Choose Excel file…** under Workbook 1 and pick the file to read from. Pick its sheet.
2. Under **Look in column** type the column that holds the IDs to search (for example AJ). Under **Copy from column** type the column whose value you want copied (for example B).
3. Choose Workbook 2, the file that gets filled in, and its sheet.
4. Under **Match the values in column** type the column in Workbook 2 that holds the IDs (for example A). Under **Write the result into column** type where the copied value goes (for example B).

**Mode 2, inside one sheet** (for example match column A to column C, then bring C and D up onto the matching A row):

1. Choose the workbook and its sheet.
2. Under **Match the values in column** type the long list (A). Under **With the values in column** type the column with the keys to find (C).
3. Under **Columns to bring up** list the columns to move, in order (C, D). Under **Put them in columns** type where they land on the matching row (C, D).
4. Leave **Remove the originals** ticked to clear the old cells after moving.

**Both modes:** set **Header rows to skip** (0 if there are none). Click **Preview** to see how many matched and a few examples, then **Match and save a copy**. The copy downloads as (original name)_matched.xlsx.

**Watch out for:** values written are saved as text. Cells that already hold something are kept and reported unless you choose Overwrite. If the same ID appears twice, the first one found wins. Rows that matched nothing stay where they are. Use a .xlsx or .xlsm file, not an old .xls. Close the workbook in Excel first.

## Duplicate Finder

| | |
|---|---|
| File | `Programs/DuplicateFinder_v1.0.html` |
| In the all-in-one File Toolkit | standalone only for now (waiting for testing before joining the all-in-one) |
| Built-in libraries | none |

**What it does:** finds files that are the same and can move the extra copies out of the way. It never deletes anything.

**Steps**

1. Choose the folder. Its subfolders are searched too.
2. Choose how to decide two files are the same: **same size and contents** (most accurate, a bit slower), **same name and size**, or **same size only** (rough, will give false matches).
3. Choose which copy stays in place: the first by path, the oldest or the newest.
4. Click **Find duplicates**. Each set shows the copy that stays (KEEP) and the extras.
5. Click **Download list** to keep the list as a CSV.
6. To tidy up, check the folder name and click **Move the extra copies**, then confirm.

**Watch out for:** the extras are moved into a folder (Duplicates by default), not deleted, so you can look them over first. Files already in that folder are ignored. Comparing contents reads every file that shares a size with another, so a huge folder takes a while. Files over 256 MB are compared by their first and last 4 MB plus size.

## Inventory Export

| | |
|---|---|
| File | `Programs/InventoryExport_v1.0.html` |
| In the all-in-one File Toolkit | standalone only for now (waiting for testing before joining the all-in-one) |
| Built-in libraries | embedded Excel library |

**What it does:** makes a list of every file in a folder and its subfolders, as an Excel or CSV file.

**Steps**

1. Choose the folder.
2. To list only some types, type them in the box (for example pdf, sor). Leave it blank for everything.
3. Untick **Include files in subfolders** if you only want the files directly in the folder.
4. Click **Preview** to see the first rows and the count.
5. Choose Excel or CSV and click **Export the list**.

**What you get:** one row per file with its folder, file name, type, size in bytes, readable size and date modified.

**Watch out for:** thousands of files take a little while because each file’s size and date are read. Values are saved as text.

## Organize by List

| | |
|---|---|
| File | `Programs/OrganizeByList_v1.0.html` |
| In the all-in-one File Toolkit | standalone only for now (waiting for testing before joining the all-in-one) |
| Built-in libraries | none |

**What it does:** sorts files into folders using a list you paste in. It is the organizer, except you decide which ID goes in which folder.

**Steps**

1. Choose the folder that holds the files.
2. Paste your list, one per line. Either just an ID (the folder gets that name) or an ID, a tab or comma, then the folder name. Copying two columns straight from Excel works.
3. Choose whether the ID must be at the **start** of the file name or can be **anywhere** in it.
4. Choose Move or Copy, and what to do with files that match nothing.
5. Click **Preview**. It shows each folder with its file count and any list entries that matched no file.
6. Click **Organize now** and confirm.

**Example:** the line SN000123, Cable 7 puts every file starting with SN000123 into a folder called Cable 7.

**Watch out for:** only files directly in the chosen folder are used. If several IDs match one file, the longest ID wins. A file whose name is already in the target folder is skipped, never overwritten.

## Name Pattern Checker

| | |
|---|---|
| File | `Programs/NamePatternChecker_v1.0.html` |
| In the all-in-one File Toolkit | standalone only for now (waiting for testing before joining the all-in-one) |
| Built-in libraries | none |

**What it does:** checks file or folder names against rules and lists the ones that break them. It changes nothing.

**Steps**

1. Choose the folder.
2. Choose whether to check file names, folder names or both, and whether to include subfolders.
3. Fill in any rules you want. Leave a rule blank to skip it. You can require an exact length, a start, some text the name must contain, or a shape: type one good example name and the tool requires the same pattern, where letters match letters and digits match digits.
4. The three ticked checks catch characters Windows doesn’t allow, names that end in a space or dot, and double spaces. The path limit flags names that could cause copy errors because the path is too long.
5. Click **Check names**. Each flagged name is listed with the reason.
6. Click **Download list** to keep the flagged names as a CSV.

**Watch out for:** the path length counts from the chosen folder down, not the whole path on the drive, so leave some room. Windows allows 260 characters in total.
