# Changelog: Job Bid Calculator

## 1.1 (2026-12-22)

Round 2. Made for managers who are not technical: plain words, one big button that always says what to do next, and nothing to learn first.

- **Start here button** at the top of both tabs: *Start here: pick your memory file* → *Next: type the cables in your job* → *Next: type a name for this job* → *Next: save this bid* → *Next: make the bid sheet to print or send*. Pressing it does that step (opens the file picker, moves the cursor to the right box, saves).
- **How to use this:** three steps with a small picture each. It opens by itself the first time and is one tap away after that.
- **Plain words:** the memory file and the bid file are explained in a sentence beside them, the word JSON is not shown anywhere, and every message that says something went wrong also says what to do next.
- **Save this bid / Open a saved bid / Save as a new file:** a bid file keeps the job, the result that was on screen **and the rates it was made with**. The suggested name starts with words (*Bid - Hospital job.json*). The page says when the bid has changed since it was saved, and warns before the tab is closed with unsaved changes.
- **A reopened bid keeps its old rates.** Picking a newer memory file does not move a bid that is already made. **Refresh the rates from the latest memory file** first shows how many hours and days the bid would go up or down, then asks before it changes anything. The saved file is only replaced when you press Save this bid.
- **Bid sheet** for the manager: a **PDF** (job, result, cables, the working, how far each percent box can move it, the rates used and where they came from) or an **Excel** workbook (sheets Bid, Job lines, The working, Minus and plus, Rates used).
- **Company settings file:** one file that holds the company start values (working day, breaks, lunch, how to count, the date to start from, the Cable ID formats). A box already changed by hand on the job keeps what was typed. Saved and opened from the Rates tab.
- **Use only tests from this date:** a cable whose first counted test is before that day is left out as a whole.
- **Cables still to check:** the Rates tab lists the cables that still have a flag in Test Times (for example connectors missing), and the Job result shows a red warning with the count.
- Everything in 1.0 works the same, with the same numbers. 1.0 stays on the tools page next to 1.1 until you say to remove it.
- Tests: `tests/t_bid11.py` (new) and `tests/t_bid.py` (still passes on 1.1).

## 1.0 (2026-12-22)

- **New program.** Reads the Test Times by Fiber Count memory file (only reads it) and turns it into hours and days for a bid.
- **Rates tab:** pick the memory file, set how to count (the same rules as Test Times, so a cable gets the same time in both), and read the **rate table** by fiber count: cables behind it, hours per cable, middle cable, hours per fiber, shortest, longest, and minus and plus the combined percent. Thin fiber counts are marked.
- **Job tab:** lines of fiber count × cables, hours per cable you can type yourself, an estimate (marked) for a fiber count with no history, testers working at once, working day (10 hours to start), breaks (2 of 15 minutes) and lunch (60 minutes), nights away, setup and tear down typed for every job (per job, per day, per cable, with a note), time from one cable to the next, and three percent boxes (retest allowance, crew speed, job difficulty) that are **added together, not multiplied**.
- **Result:** days and working time with the working shown step by step, and how far each percent box can move it (minus, average, plus). Times are written as **1 hour 34 minutes (1.57 h)**.
- The job is kept in the browser. An **i** button explains every setting and column.
- Tests: `tests/t_bid.py`.
