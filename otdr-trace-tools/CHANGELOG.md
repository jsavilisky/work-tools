# Changelog: OTDR Trace Tools

## 2.14 (2026-12-20)

- **Rename trace files and PDFs in one run, each with its own name.** A new *Rename type*: **Trace files and PDFs together, each with its own name**. It has one name box for the `.sor` and `.trc` files and one for the PDFs, so the two kinds do not have to match. One Preview, one plan and one **Rename now** do both.
- **Each side** builds its own name from fields (trace fields for the trace files; PDF report fields for the PDFs, after **Find fields**), or uses the **naming convention**. Each side has its own *Dates look like*, *If a chosen field is empty*, *If the new name is already used* (so one side can keep both and the other skip) and *IDs* choices.
- **Recipes:** each side loads and saves recipes from the same shared list (a recipe made for the other kind keeps every spot; a spot whose field is not there is left empty to pick). **Save both as a pair** keeps the two names together under one name (*Saved pairs*), so one click loads both.
- **The shared parts** (folder, *Which files*, Cable ID formats, the log) are used by both sides. The Preview shows about half of each kind and has a **Kind** column. The saved plan has **File kind** and **Name made by** columns. The log lists both name patterns and each side's settings.
- Nothing is previewed, saved or renamed while a spot of a side that is needed is empty (a side whose files are not ticked is not needed). The other Rename types, the recipes list and the other tabs work as before.
- New test `tests/t_both.py`. **Retired:** v2.13 is in [`retired/`](../retired/README.md).

## 2.13 (2026-12-18)

- **Fold away the sections of the Rename tab.** Every section (*What kind of rename?*, *1. Choose the folder*, *Which files*, *2. Naming convention* or *2. Build the new name*, *Saved recipes*) has a **▾** on its title. Press the title to fold the section down to one line; a short summary of what is set in it shows beside the title (the folder and file types, *The whole folder*, the example name, the recipe that is loaded). Press it again to open it. Tab and Enter or Space work too.
- **Collapse all sections / Expand all sections** at the top of the tab fold or open every section on screen. With everything folded, **Preview first 20**, **Rename now**, the progress bar and the log are on the first screen, so you do not scroll up and down.
- A section you fold stays folded while the page is open (changing tab or the rename type does not open it again). It is not saved: the page, and **Refresh**, always start with everything open. The other three tabs are not changed yet.
- The Rename help says there is one recipe list for both kinds (it still said they were listed separately).
- New test `tests/t_collapse.py`. **Retired:** v2.12 is in [`retired/`](../retired/README.md).

## 2.12 (2026-12-18)

- **A "Save a log file" tick** above the log's file name. It starts ticked, so nothing changes until you untick it; unticked, the program saves no log file (the messages on the screen still show what happened). Your choice is remembered on this computer, and it applies to every tool in the program. It has an **i** like every other setting.
- **A "Save a skipped-files log" tick** for the Excel list of skipped files. Also ticked to start. Unticked, the skipped files are still left or moved the way you chose, the screen says how many were skipped and that no log was saved.
- New test `tools/t_logtick.py` (shared by every program). **Retired:** v2.11 is in [`retired/`](../retired/README.md).

## 2.11 (2026-12-18)

- **One list of Rename recipes for trace fields and PDF fields.** A recipe made for one kind loads for the other. Every spot and separator is kept; a spot whose field the other kind also has is filled in (*Subfolder name* and *Subfolder (cable ID)* count as the same field); a spot whose field is not there is left empty and asks you to pick one (the box says what the recipe had). Nothing is previewed, planned, saved as a recipe or renamed while a spot is empty.
- With PDF fields, a trace recipe's spots wait until **Find fields**, which then fills in every spot whose field the PDFs have.
- Your recipes from the two older lists are brought in the first time (the older lists are left as they are). A name that was in both lists becomes *name (trace)* and *name (PDF)*; saving under a name the other kind already uses does the same.
- New test `tests/t_recipes.py`. **Retired:** v2.10 is in [`retired/`](../retired/README.md).

## 2.10 (2026-12-18)

- **Cable ID formats.** New setting **Which Cable IDs to use** (a **Cable ID formats** button) on Sort by ID, Join PDFs by cable, Read fields and Rename. Off to start with. When on, only a Cable ID that matches a ticked standard format (Serial + R###-C####, Serial number only, MSG # to MSG #), a ticked shared format or a line you typed is used; the others are left out and listed with the reason. An ID with no serial number (`MSG 2 to MSG 1`) is named by its own text. Own formats: `#` digit, `@` letter, `?` any one character, `*` any text. Shared list: the `formats/` folder on GitHub, plus **Import formats file…** and **Export my formats**.
- A Cable ID that is there but matches no format is not rescued from the file name.
- **An "i" next to every setting and every result.** Press it and a small box explains that setting or result in plain words. Esc, a tap outside the box or a second tap closes it. The step-by-step panel on the right is unchanged.
- New test `tests/t_formats.py`. **Retired:** v2.9 is in [`retired/`](../retired/README.md).

## 2.9 (2026-12-17)

- **The Test times tab is taken out.** It is now its own program, Test Times by Fiber Count. OTDR Trace Tools is back to four tabs. Nothing else changed.
- Tests: `t_times.py` and `t_units.py` moved to the new program (as `t_fiber.py`); `t_refresh.py`, `t_round2.py` and `t_join.py` expect four tabs again. **Retired:** v2.8 is in [`retired/`](../retired/README.md).

## 2.8 (2026-12-17)

- **Test times knows the test unit.** Reads the Serial number under Location in each PDF. With more than one unit there is a *Test unit* drop-down (one unit, or all together) and a new *By unit* tab; every table, the Excel, CSV and text downloads follow the pick. Time from one cable to the next is worked out for each unit on its own, then averaged. A cable tested on two units is timed first test to last test across both. A PDF with no serial number is left out and listed; if none has one, everything is counted together.
- Excel gets a *By unit* sheet and a *Test unit* column. New test `tests/t_units.py`; `t_times.py` updated for six tabs. **Retired:** v2.7 is in [`retired/`](../retired/README.md).

## 2.7 (2026-12-17)

- **New tab: Test times.** Reads the Cable ID, Fiber ID, test date and test time inside each PDF and shows, for each cable: first test, last test, time to do the cable (first to last, retests included), connectors (different connectors tested), tests, retests, minutes per connector and the connectors found. **By connector count** and **By fiber count** (from the file name, for example `_16F_`) tabs give the averages for cables of the same size. **From one cable to the next** has an optional limit in minutes. A last tab lists the PDFs that could not be used and why.
- One Excel file with every table on its own sheet, or CSV and text for the table on screen; *Columns…* works on each table. The same test found twice is counted once.
- New test `tests/t_times.py`; `t_refresh.py`, `t_round2.py` and `t_join.py` updated for five tabs. **Retired:** v2.6 is in [`retired/`](../retired/README.md).

## 2.6 (2026-12-17)

- **New tab: Join PDFs by cable.** One PDF per serial number and cable ID, holding all of that cable's PDFs in connector order (bundle, connector, then test time), with a bookmark for each connector. Add as many folders as you like; they are searched, never changed. Cables that are already joined and have nothing new are skipped; a cable with new PDFs is made again in order; a joined PDF whose old PDFs are not all in the folders you added, or one this program did not make, is left alone. Exact copies are joined once. PDFs with no usable ID follow the skipped-files choice. Preview, plan (Excel, CSV, text) and a log.
- Embeds pdf-lib to write the PDFs. New test `tests/t_join.py`; `t_refresh.py` and `t_round2.py` updated for four tabs. **Retired:** v2.5 is in [`retired/`](../retired/README.md).

## 2.5 (2026-12-16)

- **Leave out the columns you do not need.** Every column in the Columns… box has a tick box; an unticked column is left out of the saved file and, on Read fields, out of the preview table. The button says how many are left out. *Standard order* is now **Standard columns**.
- **The Sort by ID report has two tabs:** *What it would do* and *Things to check (n)* (only when there is something to check).
- New test `tests/t_round5.py`. **Retired:** v2.4 is in [`retired/`](../retired/README.md).

## 2.4 (2026-12-15)

- **Drag to sort the columns** in the Columns… box (mouse: anywhere on the row; touch: the dots at the left). The arrows stay.
- **Skipped files: you decide.** *Files the program skips* in the Sort settings: leave them where they are, or put them in a folder (default `Skipped`, editable, remembered, made inside the destination with a folder named after where each file came from). Move copies, checks byte for byte, then removes the original; Copy leaves the original. This replaces the old *Unsorted* choice (folders already called Unsorted stay).
- **An Excel log of every skipped file** with the name, the folder it was in, why, what was done and where it went. It downloads when the files are left, and is saved in the Skipped folder when they are put there. Its name can be changed.
- The Skipped folder is not read again by a new preview.
- New test `tests/t_round3.py`. **Retired:** v2.3 is in [`retired/`](../retired/README.md).

## 2.3 (2026-12-14)

- **Look: light and dark.** A Look button in the header (Auto, Light, Dark) follows the computer's own setting until you choose; it is remembered.
- **Name every download.** Each tab has a name box for the log and one for the saved table (plan, fields, rename plan). Standard names are the same as before; `{date}`, `{time}`, `{stamp}` are filled in when you save.
- **Columns…** beside the Excel, CSV and text buttons sets the column order of the saved table. Order only; remembered.
- **Browse or drop:** a folder can be dragged onto each folder box.
- New test `tests/t_round2.py`. **Retired:** v2.2 is in [`retired/`](../retired/README.md).

## 2.2 (2026-12-10)

- **A Refresh button on each tab** (top right, beside the tab's name). It starts only that tab over; the other tabs are not touched. A busy tab asks first, then stops its job (files already moved, copied or renamed stay done).
- **The Tabby Technologies look**, shared with every program in the repository.
- A permanent web address with no version number: `open/otdr-trace-tools/` on the project's web page.
- New test `tests/t_refresh.py`. **Retired:** v2.1 is in [`retired/`](../retired/README.md).

## 2.1 (2026-12-09)

- **Text download.** *Download plan (Text)* on the Sort and Rename tabs and *Export to text* on the Read tab, next to Excel and CSV. Columns are lined up, one line per file, every file included.
- **Progress shows the percent** as well as the count and the time left (`1,200 of 5,000 files · 24% · about 3 min left`).

## 2.0 (2026-12-01)

- Combined with File Toolkit's **PDF Reader / Export** and **PDF Rename by Fields**.
- Read fields tab reads trace files or PDF reports.
- Rename tab adds *Build my own name from PDF report fields*, with recipes.
- Read and Rename tabs can work on the whole folder or only ticked files.
- PDF rename: download the plan as Excel or CSV, preview shows name clashes, files already numbered are not renamed again.

## 1.2

- Cables with bundles: a Fiber ID such as `connector-18-3` is bundle 18, connector 3, and is used when sorting, reading and renaming. New **Bundle** column.
- Loosely written names (`432 Fiber`, `24 meters`) are understood in any order.

## 1.1 and earlier

Not recorded here. First added to this repository at 2.0.
