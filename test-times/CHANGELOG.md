# Changelog: Test Times by Fiber Count

## 1.0 (2026-12-17)

- **New program.** Reads the test PDFs and shows the **overall averages** (time to do one cable, minutes per connector, time from one cable to the next) and a **table by fiber count**. It replaces the Test times tab of OTDR Trace Tools 2.7 and 2.8.
- Two tabs: **Settings** and **Results**, with an **i** button next to every setting and every result that explains it.
- Test unit picker (the serial number under Location), a limit in minutes, and the two Cable ID settings.
- Save as **Excel**, **CSV**, **Text** or a one-page **PDF**; a name box for the saved file and the log; **Columns…** for the table; a **Refresh** button; light and dark.
- Test: `tests/t_fiber.py`.
