# EXFO tools

**Just want to download?** Go to the [front page](../README.md). **Where to get it now:** the Job Builder is four tabs of **EXFO Tools** (Jobs, Lists, Columns, How to). It is no longer listed on its own on the tools page. The file stays in this folder and the old web address still opens the newest version.

Reading and renaming OTDR reports and traces is a separate program: see [OTDR Trace Tools](../otdr-trace-tools/README.md).

## EXFO Exchange Job Builder v1.5

Builds the job file that EXFO Exchange imports. You type or paste your jobs, cables and test types, and it writes an **Excel** file and a **CSV** file. It is **a single `.html` file**: open it in Chrome or Edge. No install, no internet, nothing uploaded.

Program: [`programs/EXFO_Exchange_Job_Builder_v1.6.html`](programs/EXFO_Exchange_Job_Builder_v1.6.html) · In the browser at the permanent address [`open/exfo-job-builder/`](https://jsavilisky.github.io/work-tools/open/exfo-job-builder/)

The program has its own **How to** tab with pictures and worked examples. This page is the short version.

### What's new in v1.5

- **An "i" next to every setting and every result.** Press it and a small box explains it in plain words; Esc, a tap outside or a second tap closes it. The step-by-step panel on the right stays. Every box on the Lists, Columns, Jobs and Cables tabs has one, and so does every column of the test points grid. The **How to** tab is unchanged.
- **Retired:** v1.4 is in [`retired/exfo-tools/`](../retired/README.md).

### Quick start

1. **Lists** tab: add your email domain once, then add people, customers and companies. You pick from these later.
2. **Jobs** tab: type the job **name**, pick the company and customer and due date, and tick the assignees.
3. Paste your **cable names** in the first box and your **cable IDs** in the second box, one per line and in the same order. Press **Create cables**.
4. Type the fiber count and fibers per connector for each cable (864 fibers at 16 per connector makes 54 connectors). Press **Build all cables**.
5. Type the test types (for example `OTDR|A->B`) in the shaded row, then press **This cable** or **All cables**.
6. Press **Export Excel** and/or **Export CSV** at the top. Import the CSV into EXFO Exchange.

### What it does

- Job form with a test point grid and generator, for multiple jobs.
- Multiple cables per job, with multiple connectors and multiple fibers per connector. A test point name pattern you can change (`{cable}`, `{conn}`, `{fiber}`), and fiber numbers that either restart on each connector or continue across the cable.
- Dropdowns for test types and subtypes: FIP, OTDR, iOLM and OLX with their directions, plus OLTS, OPM, CD/PMD, PONTEST, SPEEDTEST, WIFITEST, iOptics, EtherSAM, EtherBERT, CPRI, eCPRI, RFC 2544, RFC 6349, Cable Test, Picture, Check Live Fibre and GPS.
- Adjustable columns on the **Columns** tab: custom job properties, test point identifiers and the number of test type columns. The columns Exchange requires cannot be renamed.
- Due date exported as a real Excel date. Assignee emails are built as `firstname.lastname@yourdomain`, in lowercase.
- Checks before export: it lists up to 10 problems (no job name, no test point name, no first test type, a cable never built) and asks if you still want to export.
- The Excel file has a **Jobs** sheet and a **Legend** sheet, with the header colors from the EXFO guide.
- **Save project** and **Open project** keep a backup file of everything. **Import CSV** loads an earlier export (it replaces the jobs and columns on screen and keeps your Lists). **Clear all jobs** starts over, and asks first.

### Your work is saved in this browser only

It saves automatically as you type, but only in the browser you used. Another browser or computer, or clearing browser data, will not have it. Press **Save project** at the end of each day to keep a backup file.

### About this version

Version 1.3 has no change you will notice: it carries the same shared code as the other programs (it has no skipped files, and its job file keeps the layout EXFO Exchange needs, so there is no Columns button).

Version 1.2 added:

- **Look: light and dark.** A **Look** button in the header (Auto, Light, Dark) follows the computer's own setting until you choose; it is remembered.
- **Name the files.** Two name boxes under the title bar: one for the Excel and CSV (standard `exchange-jobs-{date}`) and one for the project file (standard `exfo-jobs-project-{date}`). They are remembered. **The job file itself is unchanged: its columns and their order are exactly what EXFO Exchange needs, and there is no Columns button.**
- **Drop to open.** Drag a saved project (`.json`) or an Exchange CSV anywhere on the page to open or import it (the same checks and the same question as the buttons).

Version 1.0 was added to this repository exactly as uploaded, with no version number on screen. Version 1.1 adds:

- **The version number** next to the title (v1.1).
- **A Refresh button** at the top right of each tab, next to its name. It clears what you have typed but not added (the cable-name and cable-ID boxes on Jobs, a new person's name on Lists) and draws the tab again from what is saved. **Your saved jobs, lists and columns are never touched.**
- **The Tabby Technologies look,** shared with every program in the repository. The Export, Save project and Open project buttons keep working as before.

Tested by [`tests/t_exfo.py`](tests/t_exfo.py): the version, a Refresh button on all four tabs, the typed-but-not-added boxes cleared while the saved data is byte-for-byte the same, saved work still there after reopening, and Export CSV and Export Excel.
