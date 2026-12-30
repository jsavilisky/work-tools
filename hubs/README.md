# Combined pages: Work Tools, Work Tools Fast, EXFO Tools, Folder Tools, File Tools and Bid Tools

**Just want to download?** Go to the [front page](../README.md).

Four web pages, each with one row of tabs, replace the pile of separate programs. Every tab is an existing program (or one tab of File Toolkit) running inside the page, so **nothing about how the tools work changed**. Each is still a single `.html` file: open it in Chrome or Edge, no install, no internet, nothing uploaded.

> **Status: these pages are how you get these tools.** The stand-alone programs they are made from are no longer listed on the tools page (December 2026), except **Test Times by Fiber Count**, which is listed again on its own. Their files stay in the repository, because the pages are built from them, and their old web addresses (for example `open/file-toolkit/`) still open the newest version.

| Page | File | In the browser (permanent address) | Version |
|---|---|---|---|
| **Work Tools** | [`programs/Work_Tools_v1.4.html`](programs/Work_Tools_v1.4.html) | [`open/work-tools/`](https://jsavilisky.github.io/work-tools/open/work-tools/) | 1.4 |
| **Work Tools Fast** | [`programs/Work_Tools_Fast_v1.0.html`](programs/Work_Tools_Fast_v1.0.html) | [`open/work-tools-fast/`](https://jsavilisky.github.io/work-tools/open/work-tools-fast/) | 1.0 |
| **EXFO Tools** | [`programs/EXFO_Tools_v1.12.html`](programs/EXFO_Tools_v1.12.html) | [`open/exfo-tools/`](https://jsavilisky.github.io/work-tools/open/exfo-tools/) | 1.12 |
| **Folder Tools** | [`programs/Folder_Tools_v1.9.html`](programs/Folder_Tools_v1.9.html) | [`open/folder-tools/`](https://jsavilisky.github.io/work-tools/open/folder-tools/) | 1.9 |
| **File Tools** | [`programs/File_Tools_v1.12.html`](programs/File_Tools_v1.12.html) | [`open/file-tools/`](https://jsavilisky.github.io/work-tools/open/file-tools/) | 1.12 |
| **Bid Tools** | [`programs/Bid_Tools_v1.1.html`](programs/Bid_Tools_v1.1.html) | [`open/bid-tools/`](https://jsavilisky.github.io/work-tools/open/bid-tools/) | 1.1 |
| **Bid Tools, first version** | [`programs/Bid_Tools_v1.0.html`](programs/Bid_Tools_v1.0.html) (kept exactly as it was) | [`open/bid-tools-1-0/`](https://jsavilisky.github.io/work-tools/open/bid-tools-1-0/) | 1.0 |

The permanent addresses have no version number, so a bookmark keeps working when a page is updated. Add `#` and a tab name to open on that tab, for example `open/file-tools/#cleanup`. `tools/make_index.py` keeps each address an exact copy of the newest page.

## What is on each page

| Page | Group | Tabs | They come from |
|---|---|---|---|
| **EXFO Tools** | OTDR traces | Sort by ID · Join PDFs by cable · Read fields to Excel / CSV · Rename · Trace to PDF | OTDR Trace Tools 2.14 (the first four), Trace to PDF 1.2 |
| | Job builder | Jobs · Lists · Columns · How to | EXFO Exchange Job Builder 1.6 |
| | Checks | Check a Folder Against a List | List Compare 2.7 (its folder check) |
| **Folder Tools** | Move and rename | Organizer · Gather Files · Copy and Compare · Bulk Renamer · Split into Batches | File Toolkit 2.12 |
| | Check | Folder Report · Folder Check · Duplicate Finder | File Toolkit 2.12 |
| | Create | Date Folder Creator | Date Folder Creator 2.7 |
| **File Tools** | Excel and lists | Excel Match · Compare Two Lists · Excel Cleanup · Workbook Merge and Split | File Toolkit 2.12 (Excel Match), List Compare 2.7 (its two-list compare), Excel Cleanup 1.10, Workbook Merge and Split 1.8 |
| | PDF | PDF Merge and Split | PDF Merge and Split 1.7 |
| | Labels | Label Maker | Label Maker 1.7 |
| **Bid Tools** | Bid | Test Times · Job Bid | Test Times by Fiber Count 1.6, Job Bid Calculator 1.4 (each keeps its own steps row: Settings and Results, Rates and Job) |

*Bid Tools 1.1 still has Test Times 1.6 inside (Test Times 1.8 is out on its own). It is updated when you ask. Bid Tools 1.0 is kept as it was (it has Job Bid Calculator 1.3 inside): `"keep": ["1.0"]` in `hubs.json` stops the build from moving it to `retired/hubs/`. Both versions use the same browser storage, so a job typed in one is also there in the other, but a scoping box typed in 1.1 is dropped if the job is saved from 1.0.*

Every page has a **Look** button next to the **About** button. It cycles **Auto** (follows the computer's own light or dark setting), **Light** and **Dark**, and one click switches every tab together; your choice is remembered. Inside the tabs, every download has a name box, saved tables have a **Columns…** button for the column order, and folders and files can be dragged onto their boxes (see each program's page).

Every page also has an **About** button at the top right. It lists the tabs, what each one does and the version of the program behind it. The Cable Scan Log (computer and phone) is not part of these pages. It stays on its own.

The Duplicate Finder tab is the one inside File Toolkit: same size, then a SHA-256 of the whole file, then every extra copy compared with the copy that stays, **byte for byte**. A `.pdf`, a `.trc` and a `.sor` with the same information are different files and are never called duplicates. Nothing is deleted. There is no separate Duplicate Finder program in these pages, and none is planned. The stand-alone Duplicate Finder 2.9 is still in the repository, but it is not listed on the tools page any more.

## Work Tools: every tool in one page, list down the left

**Work Tools** holds the 25 tools of EXFO Tools, Folder Tools and File Tools in one page. The list of tools is down the left side, under three headings that fold open and shut (EXFO Tools 10, Folder Tools 9, File Tools 6), with the sections (OTDR traces, Job builder, Move and rename ...) as small labels. The tool you pick opens on the right.

* **Find a tool** box at the top of the list; **Open all** and **Close all** fold every heading.
* **Padlock** (top right): the page always opens locked. Unlock it to put the tools in your own order: drag a row by its dots, or use its up and down arrows. A tool stays inside its section, a section inside its heading, and the three headings can change places. **Reset to the original order** puts it all back. The order is kept in the browser, and also in the undo folder when one is chosen (see below).
* **Undo folder** button (top right): one parent folder for all the tools (for example `Tool Logs`), picked once and remembered by the browser (Chrome asks for permission again on each visit; the button turns amber and says *click to allow*). The undo journals of the tools will go in a folder of their own for each tool inside it. Version 1.0 uses it only for the order of the tools.
* **Phone:** the list is behind a **Menu** button; the Undo folder and padlock buttons are at the bottom of that menu.
* `#tool` addresses work as on the other pages, for example `open/work-tools/#gather`. Ids are the same as on the other pages except two that would have clashed: `bulkrename` (Bulk Renamer) and `joblists` (the job builder's Lists).
* One copy of each program is loaded, the first time one of its tools is opened: File Toolkit serves nine tools (the Folder Tools ones and Excel Match) and List Compare two. The page is about 9 MB.
* Work Tools keeps its own File Toolkit settings (`filetoolkit.work`), apart from the other pages.
* **Work Tools 1.4 folds every step of every tool away** (click a heading; a short summary stays on the folded line; **Collapse all sections / Expand all sections** above any tab with three or more; the cards that run something stay open; everything starts open each time) **and Join PDFs by cable can put a copy of each joined PDF in the original folder** (OTDR Trace Tools **2.16**; see [`worktools/otdr-trace-tools/README.md`](../worktools/otdr-trace-tools/README.md)).
* **Work Tools 1.3 also has its own Date Folder Creator, 2.8** ([`worktools/date-folder-creator/`](../worktools/date-folder-creator/README.md)) **and its own OTDR Trace Tools, 2.15 (2.16 from Work Tools 1.4)** ([`worktools/otdr-trace-tools/`](../worktools/otdr-trace-tools/README.md)), and Duplicate Finder (File Toolkit **2.15**), Date Folder Creator, Sort by ID, Join PDFs by cable and Rename keep an undo journal too, so every tool that changes files does.
* **Work Tools has its own File Toolkit, 2.15** (built from [`worktools/file-toolkit/`](../worktools/file-toolkit/README.md)): **Split into Batches** can carry on an earlier run (2.13), and five tools keep an **undo journal** (2.14, Work Tools 1.2): Bulk Renamer, Organizer, Gather Files, Split into Batches and Copy and Compare. Pick the **Undo folder** once (top right); the tools write down what they do before they do it, and the Undo folder button lists the last runs, newest first, with **Undo…** (a check first, then **Undo now**; anything that changed since is left alone and listed). **Clear old journals** keeps the last 30 of each tool. The other pages and the stand-alone File Toolkit keep 2.12.
* **EXFO Tools, Folder Tools, File Tools and Bid Tools are not changed.** They are built as before, from the same programs; `build_hubs.py` can give a page its own shell (`"shell"` in `hubs.json`; Work Tools uses `src/shell_work.src.html`), so the other pages keep `src/shell.src.html` byte for byte. Tests: `worktools/tests/t_worktools.py`.

## Work Tools Fast: the same page with faster file and folder tools

**Work Tools Fast 1.0** is Work Tools 1.4 with one thing changed: the tools that move and copy many files. It is a separate page, so the two can be run side by side on the same folders and timed. Work Tools 1.4 is byte for byte as it was.

* **A move is one rename.** Organizer, Gather Files, Split into Batches (files and folders) and the skipped-files copy move a file with the browser's own move (`FileSystemFileHandle.move`), which changes the folder entry and never touches the contents. No new file is written and no old one deleted, so the date modified is kept and nothing is left half done. The browser cannot move a folder, so Split into Batches makes the batch folder and renames each file into it, and removes the old folder only when it is empty. If the browser refuses a rename, that file is left where it is and listed. Only when the browser says it has no rename at all does the tool copy, check and delete as before (and says so once).
* **Every copy is compared byte for byte** straight after it is written (File Toolkit 2.15 compared byte for byte only in Split's folder mode). A copy that does not match is removed (or emptied, when it fills an existing file) and reported; the original is not touched. **Copy and Compare** has a new tick, **Compare every file byte for byte (slower, strictest)**, ticked to begin with; unticked, it checks the file is there and the same size, as before.
* **Several files at once.** Each of those tools has a **Files at once** box (1 to 8, starting at 4). The tool keeps a lock per destination name so two files that would get the same name are never written together; the result is identical to one at a time (tested). Copy and Compare also reads several folders' files at once when it plans and checks.
* **Undo:** a rename in the undo journal is undone by renaming the file back (date modified kept); only if that is refused does it copy back and check as before.
* **Carry-on of Split into Batches:** a folder that was stopped half way is finished by renaming the rest of its files in; files whose name is already in the batch folder are left in the old folder and listed (nothing is replaced). A folder in the last batch is treated as a cut-off copy (and made again) only when every file in it is byte for byte the same as the original.
* Work Tools Fast keeps its own File Toolkit settings (`filetoolkit.workfast`) and its own File Toolkit, **3.0** ([`workfast/file-toolkit/`](../workfast/README.md)). The shell is `src/shell_workfast.src.html` (a copy of Work Tools' with the undo for a move changed and one line in About). Everything else is the same programs as Work Tools 1.4.
* Not changed in this round: Bulk Renamer, Duplicate Finder, the Folder checks other than their copy (which gets the byte check), the OTDR tools and the Excel tools.

## Bid Tools: the memory file passes from Test Times to Job Bid by itself

The Test Times tab keeps the memory file (the test times from past jobs). The Job Bid tab only reads it. In this page the Job Bid tab uses **the same file the Test Times tab has open** without being asked, and follows it:

- Test Times starts, picks or saves its memory file (after reading PDFs, or after you type a fiber count in the Check list) and the Job Bid tab reads the file again within a second. Its memory line says **updates itself when Test Times saves it**.
- The Job Bid tab can be opened at any time: it asks the page which file Test Times has and uses it.
- **A different file is never switched.** If you picked another memory file in the Job Bid tab, or pressed **Don't use it**, nothing changes by itself: a card shows the file Test Times is using and a **Use that file** button.
- **A saved bid keeps its own rates.** Only the live rates move; the *Rates used by this bid* card offers the refresh as before.
- If Test Times lets go of its file, the Job Bid tab keeps the copy it has and stops saying it updates itself.
- Only the file's handle and a few numbers pass between the tabs, inside the page. Nothing is written, uploaded or kept.
- Opened on their own (`open/test-times/`, `open/job-bid-calculator/`), the two programs behave as before: there is no page around them, so nothing is handed over.

How it works: `hubs/src/bus.glue.js` gives this one page a small message board (`window.TTBUS`). Test Times 1.6 calls `TTBUS.emit('memory', …)` after it attaches, saves or drops its file; Job Bid 1.3 listens with `TTBUS.on('memory', 'bid', …)` and asks `TTBUS.last('memory')` when it opens. The other three pages have no such board and their programs never look for one. The test is `python3 hubs/tests/t_bidtools.py`.

## How it behaves

- **Each tab keeps its work.** Fill in something on Organizer, look at Gather Files, come back: it is still there, and so is the scroll position.
- **Refresh still works on one tab only.** The Refresh button at the top right of each tab is the program's own: it starts that tab over and leaves the others alone.
- **The address remembers the tab.** `…/Folder_Tools_v1.9.html#dupes` opens on Duplicate Finder. Bookmark a tab and the bookmark opens on it.
- **Programs load when you first open their tab,** so the page opens quickly even though File Tools and EXFO Tools are 2 to 3 MB.
- **Folder pickers, downloads and the clipboard work as before.** The programs run in frames of the same page, not on another site.
- Each program keeps its own saved settings (its remembered choices are shared with the standalone version of the same program when both are opened from the same place). The File Toolkit inside these pages always shows all of its tabs, whatever you hid in the standalone File Toolkit's Settings.

## How the pages are built

`hubs/hubs.json` says which program goes in each page and what each tab is. `python3 hubs/build_hubs.py` reads the **newest version** of each program from its folder, adds a few lines of style that hide the program's own title bar and tab row, and writes the page into `programs/`. The page itself is [`src/shell.src.html`](src/shell.src.html); it takes its look from `brand/` like every other program (`python3 tools/brand.py apply`).

The programs are not rewritten. The only change to one is a one-line patch for File Toolkit (a separate place to save its tab settings), and the build stops with an error if that line is not found.

**The version rule.** The programs inside a page, the tabs and the page itself are recorded in `parts.lock.json`. If any of them changes while the page's `version` in `hubs.json` stays the same, the build stops and asks for a new number. So when Excel Cleanup gets a new version, File Tools gets one too, and the About tab says which versions are inside.

```
python3 hubs/build_hubs.py             build every page
python3 hubs/build_hubs.py --check     fail if a page is out of date
python3 hubs/build_hubs.py --relock    accept a change without a new version number (only before a release)
python3 hubs/tests/t_hubs.py           the tests
python3 hubs/tests/t_bidtools.py       the Bid Tools hand-over test
python3 workfast/tests/t_fast.py       Work Tools Fast (rename moves, byte check, several files at once, undo, stop and carry on)
```

## Tests

`tests/t_hubs.py` (217 checks, made-up data, on `file://` and on `http://`):

- the pages match the programs inside them;
- every tab opens the right program and the right inner tab, and the program's own title bar and tab row are hidden;
- typed text and scroll position stay when you visit another tab;
- Refresh starts only its own tab over, and reloads a one-screen program inside its frame;
- the folder picker can be opened from inside the page, and a file downloads from inside the page;
- the `#tab` in the address opens that tab; About lists every tab and the right versions;
- a small job runs on each page (Excel Cleanup split at the first dash, Compare Two Lists, the Job Builder's cables, Date Folder Creator's preview);
- dark mode follows the computer's setting;
- the one **Look** button next to About switches the page and every tab to Light and Dark and back to Auto, a tab opened later starts in the same look, and the choice is remembered; the programs' own Look buttons are hidden;
- the file-name boxes (Excel Cleanup, the Job Builder, File Toolkit) are there inside the pages.

**Not tested here:** choosing a real folder in the Windows or Mac folder window. The browser used for tests cannot show it. Run a folder tab once on a real computer after a release.
