# Test data

Two zips of throw-away files and folders for trying every job. Nothing in them is needed to run the programs.

**Unzip a fresh copy before each test.** Most jobs move, copy, rename or remove files, so the folder changes when you run them. Inside each zip, every test has its own numbered folder and the `README_TESTING*.txt` files say what you should see.

**The notes inside the zips use the old program names.** Use the tables below to find the tab in File Toolkit.

## FileToolkit_TestData.zip

| Folder | Use with | What it tests |
|---|---|---|
| `1_Organizer_N69` | **Organizer**, first N characters, N = 69 | 10 serial-number folders, 3 files each. Names are padded to 69 characters, so folder names must lose trailing spaces and dots. `short_name_1.pdf` and `notes.txt` are left alone. |
| `2_Smarter_Organizer` | **Organizer**, the other ways of naming folders | Before/after a separator, last N characters, dates in names. `noseparator.pdf` is left alone by the separator choices. |
| `3_Folder_Name_List` | **Folder Report**, folder names | 14 folders, number order (`SN000009`, `SN000010` first), blank-line box, custom file name. |
| `4_No_PDF_Check` | **Folder Check**, folders with no PDF | Folders with no PDF, one with a PDF a level deeper, and duplicate names when copying. |
| `5_Flatten` | **Gather Files**, flatten folders | 8 files in subfolders with four `dup.txt` copies. |
| `6_Folder_Size_Report` | **Folder Report**, folder sizes | Large, Medium, Small, empty and a loose file. |
| `7_Empty_Folders` | **Folder Check**, empty folders | Nested empty folders, and folders that must be left alone. |
| `8_Split_Into_Batches` | **Split into Batches** | 2,345 small files: 1,000 per folder gives 1,000 / 1,000 / 345; 10 folders gives 235 or 234 each. |
| `9_Bulk_Renamer` | **Bulk Renamer** | Serial number to the front (example `SN000123`), a clash that is skipped, files already in order, a subfolder. |
| `10_PDF_Reader` | OTDR Trace Tools, **Read fields** | Three real EXFO report PDFs in cable-ID folders, plus `broken.pdf` that is listed as unreadable. |
| `11_PDF_Collector` | **Gather Files**, collect all PDFs | 5 PDFs in several folders. Two have the same name and contents, so one is skipped. |
| `12_Two_Folder_Tests` | **Copy and Compare** | `First` and `Second` folders with matching, different and one-sided files. |
| `13_Pull_By_List` | **Gather Files**, pull by list | Paste `4026009841536`, `SN000124`, `SN000999`. The last matches nothing. |
| `14_PDF_Rename` | OTDR Trace Tools, **Rename** | Real report PDFs for a Cable ID / Fiber ID / Job ID rename with clash numbering, plus `broken.pdf`. |

The test notes inside the zip are `README_TESTING.txt`, `_split`, `_rename`, `_pdf_rename_and_logs` and `_new_tools`.

## FileToolkit_NewTools_TestData.zip

For the jobs that still need trying on real files.

| Folder | Use with | What it tests |
|---|---|---|
| `1_Excel_Match` | **Excel Match** | Both modes: between two workbooks (`two_source.xlsx` into `two_target.xlsx`) and inside one sheet (`same_sheet.xlsx`). Spaces and capitals are ignored. A cell that already has a value is kept and reported. |
| `2_Duplicate_Finder` | **Duplicate Finder** | One set of duplicates, and two files with the same size but different contents. In 2.2 those two are **not** duplicates and must not be listed or moved. |
| `3_Inventory_Export` | **Folder Report**, every file | 6 files; typing `pdf` in the file-types box leaves 3. |
| `4_Organize_By_List` | **Organizer**, a list of IDs | An ID list with and without folder names; one ID that matches no file. |
| `5_Name_Pattern_Checker` | **Folder Check**, names | Shape `SN000123_trace1`: expect 3 flagged names. |

## What is in the real PDFs

Folders `10_PDF_Reader` (3 files) and `14_PDF_Rename` (3 files) each hold copies of the same real EXFO OTDR report, the one the PDF reading was developed against. It names a real customer, company, operator, instrument serial number and job. The three copies in `10_PDF_Reader` sit in folders named `4026009841536`, `…537` and `…538` only so there are three rows; the report inside is the same one.

**Replace those six PDFs with a sanitised report before this repository is ever made public.** Everything else in the test data is made up.
