# Changelog: Job Bid Calculator

## 1.4 (2026-12-29)

- **The time for the job stays at the top of the Job tab.** The bar with the result (for example *0 days 2 hours 5 minutes (0.25 days) · 2 hours 5 minutes (2.08 h) of working time*) now stays on screen while you scroll, so a box far down the page can be changed without scrolling back up. It is small on a phone.
- **Each cable is done by one tester.** Before, the time was shared evenly (4 testers and 1 cable of 3 hours gave 45 minutes). Now whole cables are dealt out, longest first, each to the tester with the least so far, and the busiest tester sets the time: 1 cable of 3 hours with 4 testers is **3 hours**, 5 cables of 3 hours with 4 testers is **6 hours**. The working lists each tester with the cables they do, says when only some of the testers have a cable (*4 testers (1 used)*), and the result, the minus and plus table and both bid sheets follow it. One tester is exactly as before.
- **A Scoping card.** *Minutes per connector* (the connectors come from the fiber count and the *Fibers per connector* setting, 2 to start) and *Minutes per cable*, both empty until you type them, a note, and **who scopes**: *the tech testing the cables also scopes* (the scoping time is added to each cable the tester does) or *another tech scopes* (with a *Techs scoping* box, 1 to start; the job takes the **longer** of the testers and the scoping techs, because they work at the same time). The percent boxes change the testers' time, not the scoping. It is on both bid sheets, in the bid file and in the working.
- **Bid files are format 2 from this version on.** Job Bid Calculator 1.3 and Bid Tools 1.0 will say *saved by a newer version* instead of opening a bid they would work out wrongly. A bid saved by 1.3 or earlier opens here; when it has more than one tester and the time is not the same any more, a note on the Result says what it was saved with and what it says now, until you save it again.
- Tests: `tests/t_bid14.py` (new); `t_bid.py` works out the sharing the new way, `t_bid11.py` expects format 2. **Retired:** v1.3 is in [`retired/`](../retired/README.md) and is still inside Bid Tools 1.0.

## 1.3 (2026-12-22)

- Inside the new **Bid Tools** page, next to Test Times, this program **uses the memory file Test Times has open by itself**, and reads it again whenever Test Times saves it (new PDFs, a typed fiber count). The memory line then ends with *updates itself when Test Times saves it*. The file is still only read.
- **Nothing is switched behind your back.** If you picked a different memory file, or pressed *Don't use it*, a card shows the file Test Times is using with a **Use that file** button. A saved bid keeps its own rates.
- **Opened on its own, nothing changes:** there is no Test Times next to it, so the new card never shows.
- Tests: `tests/t_bid.py` unchanged and passing; the hand-over is tested in [`hubs/tests/t_bidtools.py`](../hubs/tests/t_bidtools.py). **Retired:** v1.2 is in [`retired/`](../retired/README.md).

## 1.0 retired (2026-12-22)

Version 1.0, the first round, was taken off the tools page at your request. Its file is in [`retired/bid-calculator/`](../retired/README.md), it has no web address or download any more, and version 1.2 is unchanged.

## 1.2 (2026-12-22)

Made after a photo of the Rates tab on real data: "1,028 cables to check" next to a table of 79 cables looked like a mistake. The numbers were right, the words were not.

- **The red box now says what it means:** *1,028 cables still need a fiber count or may have a wrong one*, and how many of them have no fiber count at all (those are **not in the rate table**). It used to say *to check*, which sounded finished.
- **A new tile, In the rate table:** *79 of 1,194*, with why the others are left out (no fiber count, only one test, over the limit).
- **A suggestion, never switched on by itself:** when cables have no fiber count, the red box has a button **Work out the fiber count from the connectors…**. It shows how many cables it would add, which new fiber counts appear, and how many cables with only one connector would land in a 2F row, and asks. **Cancel** changes nothing; **Turn it on** ticks the setting (it can be turned off again under How to count).
- **A red warning on the Job result when the rate table uses under half of the cables found**, with how many have no fiber count and what to do. The warning about cables that still need a fiber count is in the same plain words.
- **The bid sheet (PDF and Excel) says how many cables the rates came from**, out of how many were found, and why the others were left out. The warnings are on the sheet too.
- A bid saved with 1.1 opens in 1.2 and shows the same new warning and tile (they are worked out from the rates saved in the bid; the bid file format is unchanged).
- Tests: `tests/t_bid12.py` (new, made-up cables only: a memory file where most cables have no fiber count in their names); `t_bid.py` and `t_bid11.py` pass on 1.2.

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
- Everything in 1.0 works the same, with the same numbers. 1.0 stayed on the tools page next to 1.1 until it was retired on 2026-12-22.
- Tests: `tests/t_bid11.py` (new) and `tests/t_bid.py` (still passes on 1.1).

## 1.0 (2026-12-22)

- **New program.** Reads the Test Times by Fiber Count memory file (only reads it) and turns it into hours and days for a bid.
- **Rates tab:** pick the memory file, set how to count (the same rules as Test Times, so a cable gets the same time in both), and read the **rate table** by fiber count: cables behind it, hours per cable, middle cable, hours per fiber, shortest, longest, and minus and plus the combined percent. Thin fiber counts are marked.
- **Job tab:** lines of fiber count × cables, hours per cable you can type yourself, an estimate (marked) for a fiber count with no history, testers working at once, working day (10 hours to start), breaks (2 of 15 minutes) and lunch (60 minutes), nights away, setup and tear down typed for every job (per job, per day, per cable, with a note), time from one cable to the next, and three percent boxes (retest allowance, crew speed, job difficulty) that are **added together, not multiplied**.
- **Result:** days and working time with the working shown step by step, and how far each percent box can move it (minus, average, plus). Times are written as **1 hour 34 minutes (1.57 h)**.
- The job is kept in the browser. An **i** button explains every setting and column.
- Tests: `tests/t_bid.py`.
