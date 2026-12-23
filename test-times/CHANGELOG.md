# Changelog: Test Times by Fiber Count

## 1.8 (2026-12-23)

- **Filter Check the fiber counts by the connectors found.** A drop-down lists every different **Connectors found** value with how many cables have it (1-8 (214 cables), 1-12 (60 cables), ...). It works together with Only the cables to check and Find a cable.
- **Select all, and one fiber count for many cables.** A tick box on every row and a **Select all** tick (every cable that matches the filters, not only the 100 shown). A bar then takes a fiber count and **Set the fiber count** puts it on every ticked cable, after asking ("Set 214 cables to 16F?", and how many already had a fix, which is replaced). It is the same as typing the number in each cable's Fix column: typed by you, it wins over everything, is never moved by the list of fiber counts, and is saved in the memory file when one is used. **Clear the fix on the selected** takes the typed counts off again. Changing a filter clears the ticks.
- Everything else is as in 1.7. **Bid Tools is not updated** (it still has Test Times 1.6 inside).
- Tests: new `tests/t_bulk.py` (38 checks, 120 made-up cables); `tests/t_sizes.py`, `tests/t_fiber.py` and `tests/t_memory.py` pass (they read the Check table from its second column now). **Retired:** v1.7 is in [`retired/`](../retired/README.md).

## 1.7 (2026-12-23)

- **Fiber counts we have.** A new box on the Settings tab: type the fiber counts your cables really come in. A cable whose fiber count is not on the list moves **up** to the next size on it (23 becomes 24, 22 becomes 24), for counts from the file name and for counts worked out from the connectors. A count on the list is never changed; a count you type yourself in Check the fiber counts is never moved; a count bigger than your biggest size stays as it is. Empty = off (nothing changes).
- **A limit for the move.** A second box (starts at 5): a count is left alone when the next size is that many fibers away or more (19 stays 19, 20 goes to 24). A count that was left alone has its own row and a reason in Check the fiber counts.
- **Where it shows.** A note under the table says how many cables moved (for example 23F to 24F) and how many were left alone, a chip says the list is on, **Where it came from** in Check the fiber counts says "file name (23F), moved up to 24F", and the Excel, text and log files list the sizes and how many cables moved.
- **Double the times.** A tick box for checking: the time to do a cable, the minutes per connector, and the shortest and longest cable are doubled, as if both fibers of each duplex pair were tested. The time from one cable to the next and the number of cables are not changed, and the limit is checked on the real time. It starts off every time. A chip, the tile names, a note, the Excel sheet **Overall average**, the text and PDF reports and the log all say **times doubled**, and the saved file names end in **(times doubled)**. The **By fiber count** sheet keeps the same headings and rows, so a doubled file does not look different inside that sheet; the file name is what tells them apart.
- "Work out the fiber count from the connectors" and "Fibers per connector" are unchanged. The list works after them.
- **Bid Tools is not updated in this version.** Bid Tools 1.0 still has Test Times 1.6 inside (`hubs/hubs.json` points at the 1.6 file in `retired/test-times/`), and is updated when you ask.
- Tests: new `tests/t_sizes.py` (53 checks); `tests/t_fiber.py` and `tests/t_memory.py` pass. **Retired:** v1.6 is in [`retired/`](../retired/README.md) (and is still the one inside Bid Tools).

## 1.6 (2026-12-22)

- Inside the new **Bid Tools** page, Test Times tells the Job Bid tab which memory file it uses and when it saves it, so the Job Bid tab can use the same file by itself. Nothing but the file's handle and a few numbers is passed, and nothing is written or sent. **Opened on its own (or anywhere else) nothing changes at all**: there is no page around it, so nothing is told.
- Tests: `tests/t_memory.py` and `tests/t_fiber.py` unchanged and passing; the hand-over is tested in [`hubs/tests/t_bidtools.py`](../hubs/tests/t_bidtools.py). **Retired:** v1.5 is in [`retired/`](../retired/README.md).

## 1.5 (2026-12-22)

- **Memory file.** Pick (or start) a small file on the Settings tab. It remembers the Cable ID, Fiber ID, test date, test time and test unit of every PDF it has read, so next time **only the new PDFs are opened**. A PDF counts as the same when its name, size and date changed are the same; a changed one is read again and its old record is replaced. PDFs that are no longer in the folders stay in the numbers until you press **Forget**. The file is saved when a run ends and when you press **Stop**. One earlier version is kept inside the file, with **Go back to the earlier version**. The browser can remember the file and the folders for next time (**Use them again**). A file that is not a memory file is refused in plain words.
- **Read only some cables.** A folded card: only these fiber counts (from the file name), what to do with a name that shows no fiber count, skip a Cable ID that matches no format, and only PDFs last changed between two dates. A PDF that does not fit is never opened and is listed under PDFs not used with the reason. The picks are remembered.
- **Just count them:** says how many PDFs there are, how many the memory file knows and how many would be read, without reading any.
- **Check the fiber counts** on the Results tab: every cable with the fiber count used, where it came from, the connectors found as ranges, and what looks wrong in plain words (names that disagree, a name that does not fit the connectors tested, a connector missing in the middle, no fiber count). A **Fix** box sets the right fiber count; it is saved in the memory file. A note, an Excel sheet, the text file and the log list the cables to check.
- The chips, the notes, the Excel summary, the text file, the PDF report and the log say whether a memory file was used and which picks were on.
- Settings are in three steps: 1 memory file, 2 PDF folders, 3 read. New **i** buttons explain every new setting and every column of the check list.
- Tests: `tests/t_memory.py` (98 checks, new) and `tests/t_fiber.py` (165 checks, repointed). **Retired:** v1.4 is in [`retired/`](../retired/README.md).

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
