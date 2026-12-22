# Changelog: Job Bid Calculator

## 1.0 (2026-12-22)

- **New program.** Reads the Test Times by Fiber Count memory file (only reads it) and turns it into hours and days for a bid.
- **Rates tab:** pick the memory file, set how to count (the same rules as Test Times, so a cable gets the same time in both), and read the **rate table** by fiber count: cables behind it, hours per cable, middle cable, hours per fiber, shortest, longest, and minus and plus the combined percent. Thin fiber counts are marked.
- **Job tab:** lines of fiber count × cables, hours per cable you can type yourself, an estimate (marked) for a fiber count with no history, testers working at once, working day (10 hours to start), breaks (2 of 15 minutes) and lunch (60 minutes), nights away, setup and tear down typed for every job (per job, per day, per cable, with a note), time from one cable to the next, and three percent boxes (retest allowance, crew speed, job difficulty) that are **added together, not multiplied**.
- **Result:** days and working time with the working shown step by step, and how far each percent box can move it (minus, average, plus). Times are written as **1 hour 34 minutes (1.57 h)**.
- The job is kept in the browser. An **i** button explains every setting and column.
- Tests: `tests/t_bid.py`.
