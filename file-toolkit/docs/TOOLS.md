# Tool reference

The same instructions you see in the side panel of [File Toolkit v2.2](../README.md), one section per tab. All tabs share the [common workflow](../README.md#how-every-tool-works): choose a folder, preview, run and confirm. Under the progress bar of every tab, **Save the preview as** downloads the whole preview list as Excel, CSV or text, and the bar shows "x of y", the percent and about how long is left. **Stop** cancels.

Contents: [Organizer](#organizer) · [Gather Files](#gather-files) · [Copy and Compare](#copy-and-compare) · [Folder Report](#folder-report) · [Folder Check](#folder-check) · [Bulk Renamer](#bulk-renamer) · [Split into Batches](#split-into-batches) · [Duplicate Finder](#duplicate-finder) · [Excel Match](#excel-match) · [Settings](#settings)

## Organizer

**What it does:** sorts the loose files in one folder into new subfolders. The folder names come from part of each file name, or from a list you paste in.

**Steps**

1. Click **Choose folder…** and pick the folder that holds the files. Allow the permission Chrome asks for.
2. Under **Name the folders from**, pick: **first N characters** (use 69 to match your old PowerShell script), **last N characters** (not counting .pdf or .sor), **text before** the first chosen character, **text after** the last chosen character, or **a list of IDs that I paste**.
3. Fill in N or the chosen character such as _ or -. For a list, paste it, one per line: just an ID (the folder gets that name), or an ID, a tab or comma, then the folder name. Copying two columns straight from Excel works.
4. For a list, choose whether the ID must be at the **start** of the file name or can be **anywhere** in it, and what to do with files that match nothing.
5. Pick **Move** or **Copy**. Copy leaves the originals where they are.
6. Click **Preview**. Every line is a folder that will be made and how many files go in it. Files that are left alone, and list entries that matched no file, are shown too.
7. Click **Organize now** and confirm.

**Examples:** with “text before _”, the file CBL001_A_trace.pdf goes in a folder called CBL001. With a list, the line SN000123, Cable 7 puts every file starting with SN000123 into a folder called Cable 7.

**Watch out for:** only files sitting directly in the chosen folder are sorted, not files already inside subfolders. If several IDs on a list match one file, the longest ID wins. Spaces and dots at the end of a folder name are removed because Windows won’t allow them. A file whose name already exists in the target folder is skipped, never overwritten.

**If it goes wrong:** click **Stop**. Whatever already moved stays moved, and the log shows exactly what went where.

**Log file:** every time this tool changes, copies, renames, removes, saves or exports something, it downloads a log called FileToolkit_(tool)_(date)_(time).log.txt. The log lists the settings used, every file it touched and any problems. Previews don’t make one. Chrome may ask you to allow multiple downloads the first time.

## Gather Files

**What it does:** brings files out of many folders into one place.

**Steps**

1. Choose the main folder.
2. Under **Start from**, pick the job. It fills in the settings for you, and you can change any of them.
3. **Which files:** all files, only some file types, or files that match a list of IDs.
4. **Put them in:** the main folder itself (this only takes files out of subfolders), or one folder inside the main folder.
5. Choose **Move** or **Copy**, and what to do when a file name is already used.
6. Click **Preview** to see how many files were found and which ones.
7. Click **Gather files now** and confirm.

**The three jobs**

- **Flatten folders:** all files, up into the main folder, moved, keep both on a clash, empty folders removed.
- **Collect all PDFs:** PDF files, copied into a folder called PDF. Identical copies are skipped.
- **Pull by list:** paste IDs, one per line. Matching files are copied into a folder called Pulled. Choose to match by file name, folder name, or both. IDs with no match are listed.

**Identical copies:** “identical” means every byte is the same. Two files with the same name and size but different contents are both kept. When moving, a file that was skipped as identical stays where it was.

**Watch out for:** matching a file name is “contains”, so the ID 123 also matches 1234; use full IDs. A folder name has to match the ID exactly. Capital letters must match in both. Files already in the target folder are ignored. After flattening, the folder structure is gone, so use Copy if you might want it back. **Remove folders left empty** removes every empty folder under the main folder, including ones that were empty before.

**If it goes wrong:** the log lists each file, where it came from and what it is called now.

**Log file:** every time this tool changes, copies, renames, removes, saves or exports something, it downloads a log called FileToolkit_(tool)_(date)_(time).log.txt. The log lists the settings used, every file it touched and any problems. Previews don’t make one. Chrome may ask you to allow multiple downloads the first time.

## Copy and Compare

**What it does:** copies one folder into another and checks that every file arrived, or shows how two folders differ.

**Steps**

1. Choose the **first folder** (to copy from).
2. Choose the **second folder** (to copy into, or to compare with), for example one on the thumb drive.
3. Decide what to do when the same file name has a different size: keep both or skip.

**The buttons**

- **Preview copy:** counts and lists new files, files already there and name clashes. Changes nothing.
- **Copy and verify:** copies what is missing, keeping subfolders, then checks every file by name and size.
- **Verify only:** checks an earlier copy without copying anything. Use it when you’re not sure a big copy finished.
- **Compare both folders:** lists files only in the first folder, only in the second, or with a different size. Changes nothing.
- **Download differences:** saves the last comparison as a CSV.

**Watch out for:** the first folder is never changed. A file already there with the same name and size counts as copied; contents are not compared byte by byte. No file that has something in it is overwritten. A completely empty file with the same name as one that has contents is filled in, because that is usually a copy that was cut off. The two folders can’t be inside each other.

**If it goes wrong:** the log lists every file copied and every problem found.

**Log file:** every time this tool changes, copies, renames, removes, saves or exports something, it downloads a log called FileToolkit_(tool)_(date)_(time).log.txt. The log lists the settings used, every file it touched and any problems. Previews don’t make one. Chrome may ask you to allow multiple downloads the first time.

## Folder Report

**What it does:** makes a report about a folder. Pick one under **Which report**.

**Folder names** (the subfolder names, such as your serial numbers)

1. Tick **Blank line between names** if you want an empty line after every name.
2. Type the file name to save. foldernames.txt is the default.
3. Click **Show list**, then **Save file in the folder** or **Copy list**.

**Folder sizes** (file count and space used)

1. Click **Create report**. Big folders can take a minute.
2. Sort by size or by name.
3. Use **Download CSV** or **Copy table** to take it into Excel.

**Every file** (an inventory)

1. To list only some types, type them in (for example pdf, sor). Leave it blank for everything.
2. Untick **Include files in subfolders** for just the files directly in the folder.
3. Click **Preview**, choose Excel or CSV, and click **Export the list**.

**What the inventory holds:** folder, file name, type, size in bytes, readable size and date modified.

**Watch out for:** saving the folder names replaces a file that already has that name. The names and sizes reports show the folders directly inside the chosen folder; sizes include everything inside each one, and files sitting directly in the main folder get one extra line.

**Log file:** every time this tool changes, copies, renames, removes, saves or exports something, it downloads a log called FileToolkit_(tool)_(date)_(time).log.txt. The log lists the settings used, every file it touched and any problems. Previews don’t make one. Chrome may ask you to allow multiple downloads the first time.

## Folder Check

**What it does:** looks for problems. Pick one under **What to check for**.

**Folders with no PDF**

1. Choose the main folder that holds the subfolders.
2. Tick **Also look inside folders within each subfolder** only if PDFs might sit one level deeper.
3. Click **Check folders**.
4. **Save the list as a .txt** writes NoPDF.txt (or your name) into the main folder. **Copy their files into the folder** copies everything from those folders into a folder called NoPDF. Files are copied, never moved; a second file with the same name gets (2). The NoPDF folder itself is not checked.

**Empty folders**

1. Click **Find empty folders** and read the list.
2. Click **Remove the folders listed** and confirm.

A folder is empty only if it holds no files, in it or in any folder inside it. Hidden files count. Each folder is checked again just before it is removed. Removed folders do not go to the Recycle Bin.

**Names that break your rules** (changes nothing)

1. Check file names, folder names or both, with or without subfolders.
2. Fill in the rules you want; leave a box blank to skip it. You can require an exact length, a start, some text, or a shape: type one good name and letters must match letters, digits match digits.
3. The ticked checks catch characters Windows doesn’t allow, names ending in a space or dot, double spaces and paths that are too long.
4. Click **Check names**, then **Download list** to keep the flagged ones.

**Watch out for:** the path length counts from the chosen folder down, not the whole path on the drive. Windows allows 260 characters in total.

**Log file:** every time this tool changes, copies, renames, removes, saves or exports something, it downloads a log called FileToolkit_(tool)_(date)_(time).log.txt. The log lists the settings used, every file it touched and any problems. Previews don’t make one. Chrome may ask you to allow multiple downloads the first time.

## Bulk Renamer

**What it does:** changes many file names at once. The first option moves the serial number to the front, so “Cable A12 test SN000123_trace1.pdf” becomes “SN000123_Cable A12 test_trace1.pdf”.

**Steps**

1. Choose the folder that holds the files. Tick the box if the files are inside subfolders too.
2. Pick what to do: move the serial number to the front, find and replace text, add text to the start or end, or remove characters from the start or end.
3. For **Move the serial number to the front**, copy one serial number out of a file name and paste it into the example box. The tool learns its shape from it: letters stay letters and digits stay digits, so every serial number needs the same shape and length. Pick the separator to put after it.
4. Click **Preview** and read every old name and its new name.
5. If it looks right, click **Rename now** and confirm.

**Watch out for:** files with no serial number are left alone. A new name that is already used, or that two files would share, is skipped and listed in red. Changes that only alter capital letters are skipped. The file ending (.pdf and so on) is never changed.

**If it goes wrong:** the log has every old name and new name. Click **Download list** for the same list as a spreadsheet-friendly CSV.

**Log file:** every time this tool changes, copies, renames, removes, saves or exports something, it downloads a log called FileToolkit_(tool)_(date)_(time).log.txt. The log lists the settings used, every file it touched and any problems. Previews don’t make one. Chrome may ask you to allow multiple downloads the first time.

## Split into Batches

**What it does:** splits the files in one folder, or the folders in one folder, into several new folders with the same number in each. For example, 10,000 files become 10 folders of 1,000, or 1,000 folders become 10 batch folders of 100 folders each (every folder keeps all of its files).

**Steps**

1. Choose the folder that holds the files or folders.
2. Pick **What to split**: **Files** or **Folders**.
3. Pick **Files per folder** (**Folders per batch**) and enter 1000 (or 100), or pick **Number of folders** (**Number of batches**) and enter 10.
4. Type what the new folder names start with. They are numbered Batch_01, Batch_02 and so on, with enough digits to keep them in order.
5. Choose the order they are dealt out in: by name, or by date modified (oldest first; a folder counts as the date of the newest file inside it).
6. Choose **Move** or **Copy**.
7. Click **Preview**. Each new folder is shown with its first and last file or folder.
8. Click **Split now** and confirm.

**Watch out for:** only files (or folders) directly in the chosen folder are split. With files per folder, the last folder gets whatever is left over (2,345 files at 1,000 each gives 1,000, 1,000 and 345). With number of folders, they are shared out as evenly as possible. Moving copies each file and then deletes the original, so very large files take longer.

**Splitting folders:** each folder is copied into its batch with everything inside it, every file is checked to be identical to the original, and only then, when you chose **Move**, is the original folder removed (the browser cannot move a folder in one step, so a big job takes a while). If a file does not match or cannot be read, the half-made copy is removed and the original is left alone. Loose files next to the folders are left where they are, and the log says how many. Batch folders from an earlier run (a name that starts with the batch name and ends in digits) are not dealt out again. A folder whose name is already used in the batch folder is skipped and listed in the skipped-files log; with **Put them in a folder** its files are moved into the Skipped folder, with their subfolders.

**Log file:** every time this tool changes, copies, renames, removes, saves or exports something, it downloads a log called FileToolkit_(tool)_(date)_(time).log.txt. The log lists the settings used, every file it touched and any problems. Previews don’t make one. Chrome may ask you to allow multiple downloads the first time.

## Duplicate Finder

**What it does:** finds files that are really the same and can move the extra copies out of the way. It never deletes anything.

**Steps**

1. Choose the folder. Its subfolders are searched too.
2. Choose which copy stays in place: the one with the cleanest name (no "(2)" or "Copy"), the first by path, the oldest or the newest. You can also look at only some file types and ignore empty files.
3. Click **Find duplicates**. Each set shows the copy that stays (KEEP) and the extras. This only reads.
4. Under the progress bar, pick **Excel, CSV or text** and click **Download preview** to keep the whole list.
5. To tidy up, check the folder name and click **Move the extra copies**, then confirm.

**To compare two folders instead,** set **Task** to **Compare two folders and copy what is not in both**. Choose folder 1, folder 2 and a folder for the copies (three separate folders, none inside another). Click **Compare the folders** (this only reads), then choose **Copy which files** and click **Copy the files that are not in both**. A file is in both when a file with exactly the same bytes is in the other folder, whatever its name: if folder 1 has 1, 2, 3 and folder 2 has 2, 3, 4, then 1 and 4 are copied. **Copy which files** starts on **Both** (the files only in folder 1 and the files only in folder 2). Choose **Only the files that are only in folder 1** or **Only the files that are only in folder 2** to copy one side. The lists always show everything; the files you did not choose are marked "Not copied", and a later copy with the other choice copies them. The choice is not remembered. Each file keeps its folder path in the copy folder, a name already used by a different file there gets (2), folders 1 and 2 are only read, and each copy is checked byte for byte.

**What "the same" means:** two files are duplicates only when **every byte is the same**. The tool checks (1) the same size, (2) the same SHA-256 fingerprint of the **whole** file, however big, and (3) compares each extra copy with the KEEP copy **byte for byte**. Names and dates play no part. So a `.pdf`, a `.trc` and a `.sor` with the same information are different files and are never called duplicates. Files with the same name (apart from "(2)" and the like) and the same size but different bytes are listed as **look alike, not duplicates** and are left alone.

**Watch out for:** the extras are moved into a folder (Duplicates by default), keeping their folder path, not deleted. Files already in that folder are ignored. A file is skipped if it changed after the comparison. Every file that shares a size with another one is read in full, so a huge folder takes a while.

**Log file:** every time this tool changes, copies, renames, removes, saves or exports something, it downloads a log called FileToolkit_(tool)_(date)_(time).log.txt. The log lists the settings used, every file it touched and any problems. Previews don’t make one. Chrome may ask you to allow multiple downloads the first time.

## Excel Match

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

**Log file:** every time this tool changes, copies, renames, removes, saves or exports something, it downloads a log called FileToolkit_(tool)_(date)_(time).log.txt. The log lists the settings used, every file it touched and any problems. Previews don’t make one. Chrome may ask you to allow multiple downloads the first time.

## Settings

**What it does:** lets you hide the tabs you don’t use and put the rest in the order you like.

1. Untick a tab to hide it. Tick it again to bring it back.
2. Use ▲ and ▼ to move a tab up or down.
3. **Reset to default** shows every tab in the original order.

**Good to know:** the choices are saved in this browser on this computer. On another computer the tabs start in the default order.

## Reading and renaming OTDR reports and traces

Those jobs are in a separate program: see [OTDR Trace Tools](../../otdr-trace-tools/README.md).
