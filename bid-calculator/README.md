# Job Bid Calculator

**Just want to download?** [Tap here for Job Bid Calculator v1.0](../downloads/single/Job_Bid_Calculator_v1.0.zip?raw=true), unzip it, and open the `.html` file in Chrome or Edge.

## Job Bid Calculator v1.0

Turns the numbers from [Test Times by Fiber Count](../test-times/README.md) into **hours and days for a bid**. It is **a single `.html` file** with no install and no internet needed. Nothing is uploaded. Test Times by Fiber Count is not changed: this is its own program.

Program: [`Job_Bid_Calculator_v1.0.html`](Job_Bid_Calculator_v1.0.html) · Open it in the browser at the permanent address [`open/job-bid-calculator/`](https://jsavilisky.github.io/work-tools/open/job-bid-calculator/)

It has two tabs, and an **i** button next to every setting and every column that explains it in plain words. Time is written the way people say it, **1 hour 34 minutes**, with the decimal beside it (**1.57 h**) so a manager can check the math by hand.

### 1. Rates

- **Memory file:** pick the memory file that Test Times by Fiber Count keeps. It is **only read**: nothing in it is changed, and no PDF is opened. The program shows the file name, how many PDFs it remembers, when it was saved, and how many fiber counts were fixed in Test Times (those fixed counts are used). The browser can remember the file for next time (**Use it again**; the browser asks for your OK).
- **How to count:** the same rules as Test Times (the code that works out a cable's time is copied from it, so one cable gives one time in both programs): leave out anything longer than N minutes (so lunch and the night do not count), what to do with a PDF with no usable Cable ID, old PDFs with only a serial number, the Cable ID formats, and working out the fiber count from the connectors. A change updates the table at once.
- **Rate table**, one row for every fiber count: the **cables behind it**, the **hours per cable** (average, first test to last test, retests included), the **middle cable**, the **hours per fiber** (hours per cable ÷ fiber count), the shortest and longest cable, and the hours per cable **minus and plus** the combined percent of the three percent boxes on the Job tab. A fiber count with fewer than 5 cables is marked **thin** (you can change the 5).
- **Notes:** thin fiber counts, cables with no fiber count, cables over the limit, a memory file that is more than 60 days old, and a warning when no limit is set and a cable took more than 8 hours.

### 2. Job

Type the job; the result and the working update as you type, and the job is kept in the browser.

- **Cables:** one line for every fiber count with the number of cables. The hours per cable come from the rate table. A fiber count with no history is **estimated** from the hours per fiber of the nearest fiber count that has history, and marked so. **Hours per cable you type** replaces the table for a line (marked typed).
- **The working day:** testers working at once (1), working day in hours (**10**), breaks a day (**2**) and minutes each (**15**), lunch in minutes (**60**), nights away.
- **Setup and tear down / breakdown:** typed for every job. Each has **hours per job**, **hours per day** (it shortens each day's working time) and **minutes per cable**, with a note.
- **Time from one cable to the next:** ticked, it is added for every cable. The minutes are the average from the memory file unless you type your own.
- **Three percent boxes** (retest allowance, crew speed, job difficulty), each with a note. They are **added together, not multiplied**: plus 10 and plus 10 is plus 20, so the time is multiplied by 1.20. They change the time on the cables and between them, not the setup, breaks or lunch.
- **Result:** the days (for example *2 days 3 hours 42 minutes (2.44 days)*), the working time, the whole days to book, nights away, and **the working under it**, step by step. Then **how far each box can move it**: for each of the three boxes, the job with that percent taken off (minus), none (the average) and added (plus), and a last row for all three together. A box left at 0 counts as 10%, so there is always a range to see.

### How it is worked out

- Cables per fiber count are timed like Test Times: first test to last test on the cable, so it is **tester time on the cable only** (no travel, loading the truck, waiting on the customer or cleaning up).
- Working time on the cables = (hours per cable × cables, added up over the lines + minutes between cables × cables) × (1 + the three percents). Setup and tear down per cable is added to that, the total is divided by the testers, and setup and tear down for the job is added. Work in one day = working day − breaks − lunch − setup and tear down per day. Days = working time ÷ work in one day.
- Keep the memory file private: it holds Cable IDs and file names. It is never part of this repository.

### Later (version 1.1)

Save and reopen a bid, the Excel and PDF bid sheet, and a shared settings file with the company-wide start values.

### Tests

`python3 bid-calculator/tests/t_bid.py` (every PDF and cable in it is made up).
