# Job Bid Calculator

**Just want to download?** [Tap here for Bid Tools v1.1](../downloads/single/Bid_Tools_v1.1.zip?raw=true) (the Job Bid Calculator is a tab of it, next to Test Times), unzip it, and open the `.html` file in Chrome or Edge. (Bid Tools 1.0, the first version, is kept as it was: [Bid Tools v1.0](../downloads/single/Bid_Tools_v1.0.zip?raw=true).)

## Job Bid Calculator v1.4

Turns the numbers from [Test Times by Fiber Count](../test-times/README.md) into **hours and days for a bid**. It is **a single `.html` file** with no install and no internet needed. Nothing is uploaded. Test Times by Fiber Count is not changed: this is its own program.

Program: [`Job_Bid_Calculator_v1.4.html`](Job_Bid_Calculator_v1.4.html) · Open it in the browser at the permanent address [`open/job-bid-calculator/`](https://jsavilisky.github.io/work-tools/open/job-bid-calculator/) · The first version, 1.0, was retired on 2026-12-22 (its file is in the [retired](../retired/README.md) folder, and it has no web address any more).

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

### What version 1.1 adds (made for managers who are not technical)

- **The big button.** At the top of both tabs one big button always says what to do next: *Start here: pick your memory file*, then *Next: type the cables in your job*, *Next: type a name for this job*, *Next: save this bid*, *Next: make the bid sheet to print or send*. Pressing it does the step.
- **How to use this.** Three steps with a picture each. It opens the first time the page is opened and is one tap away after that.
- **Plain words.** The memory file and the bid file each have a sentence beside them. The word JSON is never shown. A message that says something is wrong also says what to do about it.
- **Save and reopen a bid.** *Save this bid* writes a **bid file**: the job, the result that was on screen, and **the rates it was made with** (the memory file name and date, the rate table, the counting settings, the cables still to check). *Open a saved bid* brings everything back exactly. *Save as a new file* makes a second bid file. The page says when the bid has changed since it was saved, and the browser warns before the tab is closed with unsaved changes.
- **A reopened bid keeps its old rates.** If a newer memory file is picked, a bid that is already made does not move. **Refresh the rates from the latest memory file** shows how many hours and days the bid would go up or down, then asks. The older bid file is only replaced when you press Save this bid (or save the refreshed one as a new file to keep both).
- **Bid sheet.** A **PDF** or an **Excel** file for a manager: job and result, the cables, the working step by step, how far each percent box can move it, and the rates used with where they came from. The Excel file has the sheets Bid, Job lines, The working, Minus and plus and Rates used.
- **Company settings file.** One file with the company start values: the working day, breaks and lunch, how to count, the date to start from and the Cable ID formats. It is opened and saved on the Rates tab. A box on the job that was already changed by hand keeps what was typed; boxes still at the old start value take the new one. A new job starts from the company values.
- **Use only tests from this date.** A cable whose first counted test is before that date is left out as a whole.
- **Cables still to check.** The Rates tab lists the cables that still have a flag in Test Times, and the Job result shows a red warning with the count.

### What version 1.4 adds

- **The time for the job stays at the top of the Job tab** while you scroll, so you never scroll back up to see what a box did.
- **Each cable is done by one tester.** With 4 testers and 1 cable of 3 hours the job is 3 hours, not 45 minutes. Whole cables are dealt out, longest first, and the busiest tester sets the time; the working lists every tester. One tester is as before.
- **Scoping.** A Scoping card with minutes per connector and minutes per cable, and who scopes: the tech testing the cables (added to each cable) or another tech (the job takes the longer of the two lines, because they work at the same time).
- **Bid files are format 2.** Job Bid Calculator 1.3 and Bid Tools 1.0 refuse a new bid with a plain message; an older bid opens here, with a note when its time is not the same any more.

### What version 1.3 adds

- **Inside Bid Tools it uses the memory file Test Times has open, by itself.** The Test Times tab sits next to this one. When it picks, saves or drops its memory file, this program reads the file again (it is still only read) and the memory line ends with *updates itself when Test Times saves it*. It never switches behind your back: if you picked another file, or pressed *Don't use it*, a card shows the file Test Times is using and a **Use that file** button. A saved bid keeps its own rates. On its own (the permanent address below) nothing changes. See [`hubs/README.md`](../hubs/README.md).

### What version 1.2 adds

- **The Rates tab tells you how many cables the rate table really uses.** A tile, **In the rate table**, says for example *79 of 1,194* and why the others are left out (no fiber count in the file names, only one test, over the limit). The cables with no fiber count are not in the table, however many were timed.
- **The red box says what it means:** *1,028 cables still need a fiber count or may have a wrong one*, and how many have no fiber count at all. (It used to say *to check*, which sounded as if they had been checked.)
- **A suggestion for cables with no fiber count.** The red box has the button **Work out the fiber count from the connectors…**. It shows how many cables it would add, the new fiber counts, and how many cables with only one connector would land in a 2F row, then asks. Nothing is switched on until you press **Turn it on**; it can be turned off again under How to count. A cable that was only partly tested lands in the wrong row, so look at the table afterward.
- **A red warning on the Job result when the table uses under half of the cables found**, so a manager sees it where the bid is. It is on the bid sheet too, with a line saying how many cables the rates came from.

Versions 1.0, 1.1, 1.2 and 1.3 are in the [retired](../retired/README.md) folder. The memory file is only ever read. A saved bid file is a private record of what was quoted: keep it out of this repository (it names the memory file and the rates, and the memory file holds Cable IDs).

### Tests

`python3 bid-calculator/tests/t_bid.py` (checks the newest version), `python3 bid-calculator/tests/t_bid11.py` (the 1.1 features: the big button, the bid file, the old and refreshed rates, the Excel and PDF sheet, the settings file) `python3 bid-calculator/tests/t_bid12.py` (the 1.2 features: the rate table count, the red box, the connector suggestion, the under-half warning) and `python3 bid-calculator/tests/t_bid14.py` (the 1.4 features: the bar that stays at the top, each cable on one tester, scoping, the older bids, the bid sheets). Set `VERSION=1.0` to test the retired first version. Every PDF and cable in them is made up.
