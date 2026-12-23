# Test Times by Fiber Count

**Just want to download?** [Tap here for Test Times by Fiber Count v1.8](../downloads/single/Test_Times_by_Fiber_Count_v1.8.zip?raw=true), unzip it, and open the `.html` file in Chrome or Edge. It is also the Test Times tab of **Bid Tools**, next to the Job Bid Calculator ([Bid Tools v1.0](../downloads/single/Bid_Tools_v1.0.zip?raw=true)); Bid Tools still has version 1.6 of Test Times inside, and it is updated when you ask.

## Test Times by Fiber Count v1.8

Reads your test PDFs and tells you **how long a cable takes**, by fiber count. It is **a single `.html` file** with no install and no internet needed. Nothing is uploaded, and the PDFs are only read: nothing in your folders is changed, moved or deleted.

Program: [`Test_Times_by_Fiber_Count_v1.8.html`](Test_Times_by_Fiber_Count_v1.8.html) · Open it in the browser at the permanent address [`open/test-times/`](https://jsavilisky.github.io/work-tools/open/test-times/) (no version number in it, so a bookmark keeps working)

It has two tabs, and an **i** button next to every setting and every result that explains it in plain words.

### 1. Settings

| Setting | What it does |
|---|---|
| **1. Memory file** (optional) | A small file that remembers what was read from each PDF, so next time **only the new PDFs are read**. Pick one, or start a new one. See *The memory file* below. |
| **2. PDF folders** | Add every folder that holds test PDFs (the button, or drag a folder onto the box). The folders inside are searched too. |
| **Read only some cables** | A folded card. Only PDFs that fit are opened: only these **fiber counts** (from the file name), skip a **Cable ID** that matches no format, only PDFs **last changed** between two dates. See *Reading only some cables* below. |
| **Test unit** | Each tester has its own serial number, printed under *Location* in the PDF. After the PDFs are read, pick one unit or **All test units together**. |
| **Leave out anything longer than (minutes)** | Leaves out a cable that took longer, and a gap between two cables that is longer, so lunch and the night do not count. Empty = count everything. |
| **A PDF with no usable Cable ID** | Look for the serial number in the file name, or leave the PDF out. |
| **Old PDFs with only a serial number** | Count them as their own cable, or add them to that serial number's cable when it has just one. |
| **Which Cable IDs to count** | Off to start with, and then every Cable ID is counted. The **Cable ID formats** button lets you tick the formats to use (Serial + R###-C####, Serial number only, MSG # to MSG #, the shared list) and type your own. With it on, **only** cables whose Cable ID matches are counted. |
| **Work out the fiber count from the connectors** | Off until you tick it. For a cable whose file names show no fiber count, the fiber count is the number of different connectors tested × **Fibers per connector** (a whole number, **2** to start with = duplex), so 8 connectors is 16F and 12 connectors is 24F. The **file name always wins**. The cable goes in the same row as the cables whose names say that count. A note under the table says how many cables were worked out this way. |
| **Fiber counts we have** | Type the fiber counts your cables really come in, like `2, 12, 16, 24, 32, 48, 64, 144, 576, 1152`. A cable whose fiber count is **not on the list** moves **up** to the next size on it (23 becomes 24, 22 becomes 24). It works on counts from the file name and on counts worked out from the connectors (so a cable that was only partly tested, 11 of its 12 connectors = 22F, goes to the 24F row). A count on the list is never changed, a count you type yourself in **Check the fiber counts** is never moved, and a count bigger than your biggest size stays as it is. Empty = off. It is remembered. |
| **Leave a count alone when the next size is this many fibers away or more** | Starts at **5**: 23 goes to 24 and 20 goes to 24 (4 away), but 19 stays 19 (5 away). A count left alone is in a row of its own and is listed in **Check the fiber counts** with the reason. Only used when the list above is filled in. It is remembered. |
| **Double the times** | A tick box for checking. You test one half of each duplex pair, and this shows the numbers **as if both halves were tested**: the time to do a cable, the minutes per connector, and the shortest and longest cable are doubled (x2). **Not doubled:** the time from one cable to the next, and the number of cables. The limit is checked on the real time, before doubling. It starts **off every time** you open the program (it is not remembered). Every screen says **times doubled**, and the saved file names end in **(times doubled)**. The cable time runs from the first PDF to the last, so it includes the moves between connectors: doubling it is a rough guide, not an exact time. |
| **Saved files** | The name for the saved results and for the log, and a tick box for the log (on by default). |

**3. Read.** Tap **Read the PDFs and show the results** (with a memory file that already knows PDFs it says **Read the new PDFs and show the results**). The program moves to the Results tab by itself. **Just count them** only says how many PDFs are found, how many are already known and how many would be read, without reading any.

### 2. Results

- **Three overall averages:** the **time to do one cable** (first test to last test, retests included), the **minutes per connector** (time to do the cable ÷ the number of different connectors), and the **time from one cable to the next** (from when a cable finished to when the next one started).
- **By fiber count:** one row for every fiber count (the 16 in `_16F_` in the file name, or worked out from the connectors when you tick that setting) with the cables, the cables counted, the average minutes and time to do a cable, the average minutes per connector, and the shortest and longest cable. Cables with no fiber count are in a row of their own (**(not in the file name)**, or **(no fiber count found)** when the connector setting is on and a cable has no connector number either), and the last row is all cables together. **Columns…** sets the order and leaves out columns you do not need.
- **Check the fiber counts** (a folded card, open when something looks wrong): one row for every cable with the fiber count used, where it came from, the connectors found, and what looks wrong, and a **Fix** box. See below.
- **Notes** say why a number is missing (a cable with one test, the limit, overlaps, no serial numbers).
- **PDFs not used:** how many, and why, with example file names. PDFs left out by your picks are listed here too.
- **Save these results** as **Excel** (the averages, the table, **Check the fiber counts** and the PDFs not used, each on its own sheet), **CSV** and **Text** (the table with the overall row), or a one-page **PDF** report. Each download also saves a small log file (switch it off under Settings).

Changing the test unit, the limit or the two Cable ID settings updates the Results at once. The PDFs are not read again.

### How it is worked out

- **Cable:** chosen the same way as Sort by ID in [OTDR Trace Tools](../otdr-trace-tools/README.md): the Cable ID inside the PDF (serial number and cable ID). **Connector:** from the Fiber ID (`connector3`, or bundle 18 connector 3 for `connector-18-3`).
- **Test date and time:** the clock times printed on page 1 (month/day/year). Nothing is converted for time zones or daylight saving.
- **A cable with only one test** has nothing to measure: it is counted in the Cables column but not in the averages. **The same test found twice** (a copied folder: same cable, connector, date, time and size) is counted once.
- **Test units:** the unit's serial number is looked for on page 1, and on later pages only when it is not there. With all units together, the time from one cable to the next is worked out **for each unit on its own** and then averaged, so two testers working at once do not overlap. A cable tested on more than one unit is timed from its first test to its last across the units; with one unit picked, only that unit's tests are used. A PDF with no serial number is left out and listed. If **no** PDF has a serial number, the units cannot be told apart and everything is counted together (the program says so).

### The memory file (v1.5)

- **In Bid Tools (v1.6):** the Job Bid tab next to this one uses this memory file by itself and follows it when it is saved. This program only tells the page which file it has and when it saves it; on its own it behaves exactly as before. See [`hubs/README.md`](../hubs/README.md).

- **Why:** reading thousands of PDFs takes long, and most were read last time. The memory file keeps, for each PDF, its Cable ID, Fiber ID, test date, test time and test unit. A PDF that is in it is **not opened again**.
- **How:** on the Settings tab press **Pick my memory file…** (or **Start a new memory file…** the first time). Then read as usual. The file is saved again when a run ends, and also when you press **Stop** (what was read so far is kept, so the next run carries on from there). It is a small `.json` file, saved straight to the file you picked.
- **Same PDF:** the file name, the size and the date the file was last changed are the same. If any of them changed, the PDF is read again, and its old record is replaced (it is never counted twice). A PDF that could not be read is not remembered.
- **PDFs that are no longer in the folders** stay in the numbers (so a run over a new batch adds to the old ones). The page says how many, and **Forget the PDFs that are not in these folders** takes them out after asking.
- **The earlier version** of the file is kept inside it. **Go back to the earlier version** swaps them (the version you leave becomes the earlier one, so you can switch back). Because a program in the browser cannot make a second file next to it, it is kept inside the file, one version back.
- **Last time:** the browser can remember the memory file and the folders. The next time you open the program, a **Use them again** button puts them back (the browser asks for your OK once).
- **Other computer or cloud:** keep the file in a folder your computer already syncs (OneDrive, Google Drive, Dropbox) and pick it on the other computer. The program cannot sign in to a cloud by itself. A PDF copied to another place can get a new date, and is then read once more.
- **Keep it private:** it holds Cable IDs and file names. It is never part of this repository.
- The fiber counts you fix (below) are saved in it too. The Excel summary, the text file, the PDF report and the log say whether a memory file was used and how many PDFs came from it.

### Reading only some cables (v1.5)

- A PDF that does not fit is **never opened**. It is listed under **PDFs not used** with the reason.
- **Only these fiber counts** (for example `24` or `16, 24`): from the fiber count in the file name (the 16 in `_16F_`). **A PDF whose name shows no fiber count**: read it (the fiber count may come from its connectors), or leave it out.
- **Skip a PDF whose file name shows a Cable ID that matches none of the Cable ID formats:** only when the formats are on, and only when the name has a serial number to look at.
- **Only PDFs last changed from … to …:** the date of the file (as Windows shows it, the day you type is included), not the test date inside the PDF, which would need the PDF to be opened.
- The picks are remembered. A chip on the Results tab and a note say how many PDFs were left out.

### Check the fiber counts (v1.5)

- One row for **every cable** (a folded card on the Results tab, open when something looks wrong): the **fiber count used** and **where it came from** (file name, connectors, typed by you, not found), the **connectors found** as ranges (`1-10, 12`, each bundle on its own), the number of PDFs, and **Check**.
- **Check** says in plain words: the PDF names show different fiber counts; the name says 24F but only 11 connectors were tested; a connector is missing in the middle (`connector 11 missing between 1 and 12`); there is no fiber count at all. **Looks right** means none of these were found (it cannot know a connector that was never tested at all).
- **Only the cables to check** (on to start with), a search box, and 100 rows at a time.
- **Fix:** type the right fiber count and press Enter. The cable goes in that row at once, the box is kept, and it is saved in the memory file (without a memory file it is only kept until the program is closed). Empty the box to go back.
- The Excel file has a **Check the fiber counts** sheet with every cable, the text file and the log list the ones to check.

**Filter and fix many cables at once (v1.8).**
- **Connectors found** drop-down: it lists every different value with how many cables have it (for example **1-8 (214 cables)**, **1-12 (60 cables)**), the most common first. Pick one and only those cables are listed. It works together with **Only the cables to check** and **Find a cable**.
- **Select all** ticks **every cable that matches the filters**, not only the 100 shown (you can also tick single cables in the first column). A line says how many are selected.
- When something is ticked, a bar appears: type a **fiber count** and press **Set the fiber count**. It asks first ("Set 214 cables to 16F?") and says how many already had a fix, which is replaced. It does the same as typing the number in the Fix column of each cable: the count is **typed by you**, wins over the file name and the connectors, and is **never moved** by your list of fiber counts. With a memory file the fixes are saved in it; without one they are kept until you close the program.
- **Clear the fix on the selected** takes the typed counts off again (it asks first). **Unselect all** only clears the ticks. Changing a filter also clears the ticks, so a count is never set for a cable that is not on the screen.

### Cable ID formats (v1.3)

- **Why:** the newer cables were tested after the practice, so the older ones with other Cable IDs should not pull the times up. And some Cable IDs have no serial number in front (like `MSG 2 to MSG 1`).
- **Off to start with.** Press **Cable ID formats** (in *Which Cable IDs to count*) and tick what you want. Three standard formats are built in: **Serial + R###-C####**, **Serial number only** and **MSG # to MSG #**. Own formats go in the box, one per line: `#` is a digit, `@` a letter, `?` any one character, `*` any text (and `{serial}`, `{digits}`, `{letters}`). **Try an ID** shows which format it matches. The shared list is the `formats/` folder in the repository ([how to add a format](../formats/README.md)). **Import formats file…** and **Export my formats** move your list between computers.
- **With it on, only matching Cable IDs are counted.** A cable whose Cable ID matches no format is left out of the averages, the by fiber count table, the test unit list and the gaps between cables. An ID with no serial number is its own cable, named by its text. A note says how many cables and PDFs were left out, a chip on the Results tab says formats are on, and the PDFs are listed on *PDFs not used*.
- A Cable ID that is there but matches no format is **not** rescued from the file name. The file name is only looked at when the Cable ID inside is empty, and then the name has to match a format too.
- Ticking or un-ticking a format updates the Results at once. The setting is remembered (and shared with [OTDR Trace Tools](../otdr-trace-tools/README.md)), and the Excel summary, the text file, the PDF report and the log say whether formats were on. The old **Only count Cable IDs like R133-C0022** box from v1.2 is now the first standard format, and a saved "on" carries over.

### The fiber count from the connectors (v1.1)

- **Why:** many real cable names have no `_16F_` in them. Most cables use duplex connectors (2 fibers each), so the number of connectors says the fiber count: 8 connectors is 16F, 12 is 24F.
- **The connector count** is the number of different connectors (a bundle and a connector number together) found in all of the cable's PDFs, the same number the *minutes per connector* use. It does **not** change with the test unit you pick, so a cable tested on two units stays in the same row.
- **A cable only partly tested** (11 of its 12 connectors, or just 1) is put in a row that is too small (22F, or 2F). Nothing is hidden: the note under the table says how many cables were worked out from connectors, so an odd row is easy to spot.
- **A cable with no connector number** in its PDFs and no fiber count in its name stays in the **(no fiber count found)** row.
- The setting and the number are remembered. The Excel summary, the text file, the PDF report and the log all say whether it was on.

### Testing

[`tests/t_fiber.py`](tests/t_fiber.py) (165 checks) runs in headless Chromium with made-up PDFs (two test units, a cable on both, a serial number on page 2, no serial number, a one-test cable, a cable with no fiber count in its name) and checks every number worked out by hand: the three averages, the by fiber count table, the unit picker, the limit, the settings, every **i** button, the Columns box, the Excel, CSV, text and PDF downloads and the log, Refresh, a pile with no serial numbers, the dark look and a phone-width screen. For v1.1 a third made-up pile checks the connector setting: 2, 4 and 1 fibers per connector, a whole-number message for 0, 2.5 and an empty box, that the file name wins over the connectors, a cable tested on both units staying in one row whichever unit is picked, a cable with no connector number, that the setting is remembered, and that the saved files and the log say what was used. For v1.2 a fourth made-up pile has five cables (`R200-C0001`, `R201C0002` with no dash, `r12-c3`, `OLD-0004`, and a serial number alone) and checks the numbers with the box off (32 minutes) and on (20 minutes, 3 cables), the 4 PDFs listed as not used, the note and the chip, the Excel, text, PDF and log, the setting remembered after a reload, and a pile where every cable is left out.

[`tests/t_memory.py`](tests/t_memory.py) (98 checks) covers v1.5 with made-up PDFs: the memory file (new, picked, refused when it is not one, saved when a run ends and on Stop, only new PDFs read, a changed PDF read again, missing PDFs kept and forgotten, the earlier version and going back, last time), the picks (fiber counts, no fiber count, Cable ID formats, dates), Check the fiber counts (every flag, search, Fix, Excel sheet), every **i**, and a phone-width screen.

[`tests/t_sizes.py`](tests/t_sizes.py) (53 checks) covers v1.7 with made-up PDFs: with the list empty nothing changes; with the list 23, 22, 20 and 11 move up while 19, 7 and 2000 stay; the notes, the chip and the Check the fiber counts rows; the connector option together with the list (11 connectors x 2 = 22 goes to 24F); the limit box and its errors; a typed fiber count is never moved; and double the times (the numbers, the limit on the real time, the labels, the Excel, CSV, text and PDF names and contents, back to the real numbers, and what is remembered).

[`tests/t_bulk.py`](tests/t_bulk.py) (38 checks) covers v1.8 with made-up PDFs (120 cables): the Connectors found drop-down and its counts, the filter with the other two filters, the tick boxes and Select all (including 110 cables with only 100 shown), the question before setting (Cancel changes nothing), a typed count that a list of sizes does not move, replacing a fix, clearing, the error messages, and the fixes in the saved Excel file.

### Building

`python3 test-times/build.py` builds the single file from `src/times.src.html` (the PDF reader and pdf-lib are embedded from `file-toolkit/src/vendor/` and `office-tools/source/lib/`). The shared Tabby look comes from `brand/` (`python3 tools/brand.py apply`).

This program replaces the *Test times* tab that was in OTDR Trace Tools 2.7 and 2.8 (see [`retired/`](../retired/README.md)).
