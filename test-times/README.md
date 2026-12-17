# Test Times by Fiber Count

**Just want to download?** [Tap here for Test Times by Fiber Count v1.0](../downloads/single/Test_Times_by_Fiber_Count_v1.0.zip?raw=true), unzip it, and open the `.html` file in Chrome or Edge.

## Test Times by Fiber Count v1.0

Reads your test PDFs and tells you **how long a cable takes**, by fiber count. It is **a single `.html` file** with no install and no internet needed. Nothing is uploaded, and the PDFs are only read: nothing in your folders is changed, moved or deleted.

Program: [`Test_Times_by_Fiber_Count_v1.0.html`](Test_Times_by_Fiber_Count_v1.0.html) · Open it in the browser at the permanent address [`open/test-times/`](https://jsavilisky.github.io/work-tools/open/test-times/) (no version number in it, so a bookmark keeps working)

It has two tabs, and an **i** button next to every setting and every result that explains it in plain words.

### 1. Settings

| Setting | What it does |
|---|---|
| **PDF folders** | Add every folder that holds test PDFs (the button, or drag a folder onto the box). The folders inside are searched too. |
| **Test unit** | Each tester has its own serial number, printed under *Location* in the PDF. After the PDFs are read, pick one unit or **All test units together**. |
| **Leave out anything longer than (minutes)** | Leaves out a cable that took longer, and a gap between two cables that is longer, so lunch and the night do not count. Empty = count everything. |
| **A PDF with no usable Cable ID** | Look for the serial number in the file name, or leave the PDF out. |
| **Old PDFs with only a serial number** | Count them as their own cable, or add them to that serial number's cable when it has just one. |
| **Saved files** | The name for the saved results and for the log, and a tick box for the log (on by default). |

Tap **Read the PDFs and show the results**. The program moves to the Results tab by itself.

### 2. Results

- **Three overall averages:** the **time to do one cable** (first test to last test, retests included), the **minutes per connector** (time to do the cable ÷ the number of different connectors), and the **time from one cable to the next** (from when a cable finished to when the next one started).
- **By fiber count:** one row for every fiber count (the 16 in `_16F_` in the file name) with the cables, the cables counted, the average minutes and time to do a cable, the average minutes per connector, and the shortest and longest cable. Cables with no fiber count in the name are in a row of their own, and the last row is all cables together. **Columns…** sets the order and leaves out columns you do not need.
- **Notes** say why a number is missing (a cable with one test, the limit, overlaps, no serial numbers).
- **PDFs not used:** how many, and why, with example file names.
- **Save these results** as **Excel** (the averages, the table and the PDFs not used, each on its own sheet), **CSV** and **Text** (the table with the overall row), or a one-page **PDF** report. Each download also saves a small log file (switch it off under Settings).

Changing the test unit, the limit or the two Cable ID settings updates the Results at once. The PDFs are not read again.

### How it is worked out

- **Cable:** chosen the same way as Sort by ID in [OTDR Trace Tools](../otdr-trace-tools/README.md): the Cable ID inside the PDF (serial number and cable ID). **Connector:** from the Fiber ID (`connector3`, or bundle 18 connector 3 for `connector-18-3`).
- **Test date and time:** the clock times printed on page 1 (month/day/year). Nothing is converted for time zones or daylight saving.
- **A cable with only one test** has nothing to measure: it is counted in the Cables column but not in the averages. **The same test found twice** (a copied folder: same cable, connector, date, time and size) is counted once.
- **Test units:** the unit's serial number is looked for on page 1, and on later pages only when it is not there. With all units together, the time from one cable to the next is worked out **for each unit on its own** and then averaged, so two testers working at once do not overlap. A cable tested on more than one unit is timed from its first test to its last across the units; with one unit picked, only that unit's tests are used. A PDF with no serial number is left out and listed. If **no** PDF has a serial number, the units cannot be told apart and everything is counted together (the program says so).

### Testing

[`tests/t_fiber.py`](tests/t_fiber.py) runs in headless Chromium with made-up PDFs (two test units, a cable on both, a serial number on page 2, no serial number, a one-test cable, a cable with no fiber count in its name) and checks every number worked out by hand: the three averages, the by fiber count table, the unit picker, the limit, the settings, every **i** button, the Columns box, the Excel, CSV, text and PDF downloads and the log, Refresh, a pile with no serial numbers, the dark look and a phone-width screen.

### Building

`python3 test-times/build.py` builds the single file from `src/times.src.html` (the PDF reader and pdf-lib are embedded from `file-toolkit/src/vendor/` and `office-tools/source/lib/`). The shared Tabby look comes from `brand/` (`python3 tools/brand.py apply`).

This program replaces the *Test times* tab that was in OTDR Trace Tools 2.7 and 2.8 (see [`retired/`](../retired/README.md)).
