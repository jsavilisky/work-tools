# Test Times by Fiber Count

**Just want to download?** [Tap here for Test Times by Fiber Count v1.3](../downloads/single/Test_Times_by_Fiber_Count_v1.4.zip?raw=true), unzip it, and open the `.html` file in Chrome or Edge.

## Test Times by Fiber Count v1.3

Reads your test PDFs and tells you **how long a cable takes**, by fiber count. It is **a single `.html` file** with no install and no internet needed. Nothing is uploaded, and the PDFs are only read: nothing in your folders is changed, moved or deleted.

Program: [`Test_Times_by_Fiber_Count_v1.4.html`](Test_Times_by_Fiber_Count_v1.4.html) · Open it in the browser at the permanent address [`open/test-times/`](https://jsavilisky.github.io/work-tools/open/test-times/) (no version number in it, so a bookmark keeps working)

It has two tabs, and an **i** button next to every setting and every result that explains it in plain words.

### 1. Settings

| Setting | What it does |
|---|---|
| **PDF folders** | Add every folder that holds test PDFs (the button, or drag a folder onto the box). The folders inside are searched too. |
| **Test unit** | Each tester has its own serial number, printed under *Location* in the PDF. After the PDFs are read, pick one unit or **All test units together**. |
| **Leave out anything longer than (minutes)** | Leaves out a cable that took longer, and a gap between two cables that is longer, so lunch and the night do not count. Empty = count everything. |
| **A PDF with no usable Cable ID** | Look for the serial number in the file name, or leave the PDF out. |
| **Old PDFs with only a serial number** | Count them as their own cable, or add them to that serial number's cable when it has just one. |
| **Which Cable IDs to count** | Off to start with, and then every Cable ID is counted. The **Cable ID formats** button lets you tick the formats to use (Serial + R###-C####, Serial number only, MSG # to MSG #, the shared list) and type your own. With it on, **only** cables whose Cable ID matches are counted. |
| **Work out the fiber count from the connectors** | Off until you tick it. For a cable whose file names show no fiber count, the fiber count is the number of different connectors tested × **Fibers per connector** (a whole number, **2** to start with = duplex), so 8 connectors is 16F and 12 connectors is 24F. The **file name always wins**. The cable goes in the same row as the cables whose names say that count. A note under the table says how many cables were worked out this way. |
| **Saved files** | The name for the saved results and for the log, and a tick box for the log (on by default). |

Tap **Read the PDFs and show the results**. The program moves to the Results tab by itself.

### 2. Results

- **Three overall averages:** the **time to do one cable** (first test to last test, retests included), the **minutes per connector** (time to do the cable ÷ the number of different connectors), and the **time from one cable to the next** (from when a cable finished to when the next one started).
- **By fiber count:** one row for every fiber count (the 16 in `_16F_` in the file name, or worked out from the connectors when you tick that setting) with the cables, the cables counted, the average minutes and time to do a cable, the average minutes per connector, and the shortest and longest cable. Cables with no fiber count are in a row of their own (**(not in the file name)**, or **(no fiber count found)** when the connector setting is on and a cable has no connector number either), and the last row is all cables together. **Columns…** sets the order and leaves out columns you do not need.
- **Notes** say why a number is missing (a cable with one test, the limit, overlaps, no serial numbers).
- **PDFs not used:** how many, and why, with example file names.
- **Save these results** as **Excel** (the averages, the table and the PDFs not used, each on its own sheet), **CSV** and **Text** (the table with the overall row), or a one-page **PDF** report. Each download also saves a small log file (switch it off under Settings).

Changing the test unit, the limit or the two Cable ID settings updates the Results at once. The PDFs are not read again.

### How it is worked out

- **Cable:** chosen the same way as Sort by ID in [OTDR Trace Tools](../otdr-trace-tools/README.md): the Cable ID inside the PDF (serial number and cable ID). **Connector:** from the Fiber ID (`connector3`, or bundle 18 connector 3 for `connector-18-3`).
- **Test date and time:** the clock times printed on page 1 (month/day/year). Nothing is converted for time zones or daylight saving.
- **A cable with only one test** has nothing to measure: it is counted in the Cables column but not in the averages. **The same test found twice** (a copied folder: same cable, connector, date, time and size) is counted once.
- **Test units:** the unit's serial number is looked for on page 1, and on later pages only when it is not there. With all units together, the time from one cable to the next is worked out **for each unit on its own** and then averaged, so two testers working at once do not overlap. A cable tested on more than one unit is timed from its first test to its last across the units; with one unit picked, only that unit's tests are used. A PDF with no serial number is left out and listed. If **no** PDF has a serial number, the units cannot be told apart and everything is counted together (the program says so).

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

### Building

`python3 test-times/build.py` builds the single file from `src/times.src.html` (the PDF reader and pdf-lib are embedded from `file-toolkit/src/vendor/` and `office-tools/source/lib/`). The shared Tabby look comes from `brand/` (`python3 tools/brand.py apply`).

This program replaces the *Test times* tab that was in OTDR Trace Tools 2.7 and 2.8 (see [`retired/`](../retired/README.md)).
