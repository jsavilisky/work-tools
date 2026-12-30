# Changelog (OTDR Trace Tools 2.15, Work Tools' own copy)

## 2.15 - 2026-12-30

* **Undo journal** on **Sort by ID, Join PDFs by cable and Rename** (only inside Work Tools). A new tick, **Keep an undo journal** (ticked to begin with, remembered for each tab), sits under the file-name boxes, with a line that says where the runs are saved and a button to open the Undo folder panel.
* Before a tab changes anything it writes down what it is about to do in the undo folder chosen at the top of the page: every folder made, every file copied or moved (with its size), every file removed because an identical one was already there, every rename. If the journal cannot be written the tab stops and nothing more is changed.
* **Join PDFs by cable:** a joined PDF that is new is written down before and after it is made and is removed on undo. A joined PDF that **replaces an older one** cannot be put back; the journal lists it and the undo says so and leaves it alone. The PDFs that were joined are only read, never changed.
* **Skipped files** copied or moved into the Skipped folder by these tabs are written down when that step is done, with their log.
* The log file of a run is kept beside its journal.
* Everything else is the same as 2.14.
