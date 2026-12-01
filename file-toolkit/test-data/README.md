# Test data

Two zips of throw-away files and folders for trying every tool. Nothing in them is needed to run the programs.

**Unzip a fresh copy before each test.** Most tools move, copy, rename or remove files, so the folder changes when you run them. Inside each zip, every test has its own numbered folder and the `README_TESTING*.txt` files say what you should see.

## FileToolkit_TestData.zip

For the tools in the all-in-one File Toolkit (also available as single-tool programs).

| Folder | Use with | What it tests |
|---|---|---|
| `1_Organizer_N69` | Smart Organizer (first N characters, N = 69) | 10 serial-number folders, 3 files each. Names are padded to 69 characters, so folder names must lose trailing spaces and dots. `short_name_1.pdf` and `notes.txt` are left alone. |
| `2_Smarter_Organizer` | Smart Organizer (the other three modes) | Before/after a separator, last N characters, dates in names. `noseparator.pdf` is left alone by the separator modes. |
| `3_Folder_Name_List` | Folder Name List | 14 folders, number order (`SN000009`, `SN000010` first), blank-line box, custom file name. |
| `4_No_PDF_Check` | No-PDF Check | Folders with no PDF, one with a PDF a level deeper, and duplicate names when copying. |
| `5_Flatten` | Flatten Folders | 8 files in subfolders with four `dup.txt` copies. |
| `6_Folder_Size_Report` | Folder Size Report | Large, Medium, Small, empty and a loose file. |
| `7_Empty_Folders` | Empty Folder Cleaner | Nested empty folders, and folders that must be left alone. |
| `8_Split_Into_Batches` | Split into Batches | 2,345 small files: 1,000 per folder gives 1,000 / 1,000 / 345; 10 folders gives 235 or 234 each. |
| `9_Bulk_Renamer` | Bulk Renamer | Serial number to the front (example `SN000123`), a clash that is skipped, files already in order, a subfolder. |
| `10_PDF_Reader` | PDF Reader / Export tab, or OTDR Trace Tools (Read fields) | Three real EXFO report PDFs in cable-ID folders, plus `broken.pdf` that is listed as unreadable. |
| `11_PDF_Collector` | PDF Collector | 5 PDFs in several folders, one duplicate name and size that is skipped. |
| `12_Two_Folder_Tests` | Copy and Verify, Compare Two Folders, Merge Folders | `First` and `Second` folders with matching, different and one-sided files. |
| `13_Pull_By_List` | Pull by List | Paste `4026009841536`, `SN000124`, `SN000999`. The last matches nothing. |
| `14_PDF_Rename` | PDF Rename by Fields tab, or OTDR Trace Tools (Rename) | Real report PDFs for a Cable ID / Fiber ID / Job ID rename with clash numbering, plus `broken.pdf`. |

The test readmes inside the zip are `README_TESTING.txt`, `_split`, `_rename`, `_pdf_rename_and_logs` and `_new_tools`. `README_TESTING_new_tools.txt` in this zip covers folders 10 to 13 and was written before the five newer programs existed. The folder-by-folder guide for those programs is in the other zip.

## FileToolkit_NewTools_TestData.zip

For the five programs that are standalone only.

| Folder | Use with | What it tests |
|---|---|---|
| `1_Excel_Match` | Excel Match | Both modes: between two workbooks (`two_source.xlsx` into `two_target.xlsx`) and inside one sheet (`same_sheet.xlsx`). Spaces and capitals are ignored. A cell that already has a value is kept and reported. |
| `2_Duplicate_Finder` | Duplicate Finder | One set of duplicates, and two files that only match under "same size only". |
| `3_Inventory_Export` | Inventory Export | 6 files; typing `pdf` in the file-types box leaves 3. |
| `4_Organize_By_List` | Organize by List | An ID list with and without folder names; one ID that matches no file. |
| `5_Name_Pattern_Checker` | Name Pattern Checker | Shape `SN000123_trace1`: expect 3 flagged names. |

## What is in the real PDFs

Folders `10_PDF_Reader` (3 files) and `14_PDF_Rename` (3 files) each hold copies of the same real EXFO OTDR report, the one the PDF tools were developed against. It names a real customer, company, operator, instrument serial number and job. The three copies in `10_PDF_Reader` sit in folders named `4026009841536`, `…537` and `…538` only so there are three rows; the report inside is the same one.

**Replace those six PDFs with a sanitised report before this repository is ever made public.** Everything else in the test data is made up.
