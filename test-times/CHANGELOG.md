# Changelog: Test Times by Fiber Count

## 1.4 (2026-12-18)

- Shared code update. The **Also save a log file with every download** tick was already there (and remembered); nothing else changes. **Retired:** v1.3 is in [`retired/`](../retired/README.md).

## 1.3 (2026-12-18)

- **Cable ID formats replace the R###-C#### box.** *Which Cable IDs to count* has a **Cable ID formats** button. Off to start with. Tick the standard formats (Serial + R###-C####, Serial number only, MSG # to MSG #), the shared ones from the `formats/` folder, or type your own (`#` digit, `@` letter, `?` any one character, `*` any text). With it on only matching Cable IDs are counted; the rest are left out and listed. An ID with no serial number (`MSG 2 to MSG 1`) is its own cable. **Import formats file…** and **Export my formats** move your list. A saved "only R###-C####" carries over as that standard format.
- A Cable ID that is there but matches no format is not rescued from the file name.
- The Excel summary, the text file, the PDF report and the log say whether formats were on. The setting is shared with OTDR Trace Tools.
- **An "i" next to every setting and every result.** Press it and a small box explains that setting or result in plain words.
- Test: `tests/t_fiber.py` (165 checks, with a pile of `MSG 2 to MSG 1` cables, the dialog, the shared list and the carry-over of the old box). **Retired:** v1.2 is in [`retired/`](../retired/README.md).

## 1.2 (2026-12-17)

- **New setting: Only count Cable IDs like R133-C0022.** Off until you tick it. Only cables whose Cable ID has the letter R, digits, an optional dash, the letter C and digits are timed (capital or small letters, any number of digits). Every other cable is left out of the averages, the by fiber count table and the gaps between cables, and its PDFs are listed on *PDFs not used* with the reason.
- A note under the table says how many cables and PDFs were left out, and a chip at the top of the Results says the box is on. Ticking it updates the Results at once, without reading the PDFs again. It is remembered.
- The Excel summary, the text file, the PDF report and the log say whether it was on. A new "i" button explains it.
- If every cable is left out, the Results say so in plain words.
- Test: `tests/t_fiber.py` (132 checks, with a fourth made-up pile). **Retired:** v1.1 is in [`retired/`](../retired/README.md).

## 1.1 (2026-12-17)

- **New setting: Work out the fiber count from the connectors.** Off until you tick it. A cable whose file names show no fiber count gets (the number of different connectors tested × **Fibers per connector**), so 8 connectors is 16F and 12 connectors is 24F. **Fibers per connector** is a whole number that starts at 2 (duplex) and is remembered.
- **The file name wins:** a cable whose name shows a fiber count keeps it. The cable goes in the same row as the cables whose names say that count, and a note under the table says how many were worked out from the connectors (and that a cable only partly tested lands in a row that is too small).
- The connector count uses all of the cable's tests, so the row does not change with the test unit picked.
- With the setting on, cables with no fiber count and no connector number are in a row called **(no fiber count found)**.
- The Excel summary, the text file, the PDF report and the log say whether the setting was on, and the log marks each cable that used it.
- Two new "i" buttons (the setting and the number), and the By fiber count and Fiber count "i" texts mention the rule.
- Test: `tests/t_fiber.py` (110 checks, with a third made-up pile). **Retired:** v1.0 is in [`retired/`](../retired/README.md).

## 1.0 (2026-12-17)

- **New program.** Reads the test PDFs and shows the **overall averages** (time to do one cable, minutes per connector, time from one cable to the next) and a **table by fiber count**. It replaces the Test times tab of OTDR Trace Tools 2.7 and 2.8.
- Two tabs: **Settings** and **Results**, with an **i** button next to every setting and every result that explains it.
- Test unit picker (the serial number under Location), a limit in minutes, and the two Cable ID settings.
- Save as **Excel**, **CSV**, **Text** or a one-page **PDF**; a name box for the saved file and the log; **Columns…** for the table; a **Refresh** button; light and dark.
- Test: `tests/t_fiber.py`.
