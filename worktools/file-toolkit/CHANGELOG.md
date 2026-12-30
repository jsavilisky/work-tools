# Changelog (File Toolkit 2.15, Work Tools' own copy)

## 2.15 - 2026-12-30

* **Undo journal** on **Duplicate Finder**, in both ways: moving the extra copies aside (each file moved is written down first; a file removed because an identical copy was already in the Duplicates folder is written down as such, and undo puts it back from that copy while the copy is still the same size) and comparing two folders and copying into a third (only the third folder is changed: copies and the folders made for them are written down). Same tick, **Keep an undo journal**.
* The journal writes one change at a time even when a tab works on several files at once, and folders made at the same moment by two files are written down once.
* The undo folder is told about every folder the run changes (the third folder in the two-folder way).

## 2.14 - 2026-12-30

* **Undo journal** on five tabs: **Bulk Renamer, Organizer, Gather Files, Split into Batches, Copy and Compare**. A new tick, **Keep an undo journal** (ticked to begin with, remembered for each tab), sits under the buttons, with a line that says where the runs are saved and a button to choose the undo folder or open the list of runs. It only works inside Work Tools (the page offers the journal; a single program has none, and the tick is not shown).
* Before a tab changes anything it writes down what it is about to do (every rename, move, copy, folder made and empty folder removed) in the undo folder, a few lines at a time, so the lines are on disk before the changes happen. If the journal cannot be written the run stops before changing the next file. With no undo folder chosen the tab works as before and says *this change cannot be undone*; if the folder needs the browser's OK again it asks first (OK = go on without undo, Cancel = stop).
* The log file of a run is kept beside its journal.
* Files that **Skipped files** moves into a folder are written to the journal when that step is done.
* A stopped run is still undoable: only what was done is undone.
* The shared code is in the page (`hubs/src/shell_work.src.html`); the undo itself is done from the Undo folder panel.


## 2.13 - 2026-12-30

* **Split into Batches: Carry on an earlier run.** New tick, ticked to begin with. A stopped run (Stop button, closed browser, power cut) carries on where it left off: what is already inside a batch folder counts as done; the batch it stopped in is topped up; the numbering carries on after the highest batch with the digits already used; the preview says how many are done and how many are left; the log ends with how far it got when you press Stop. Works for files and for folders, Move and Copy. A cut-off copy in the last batch is made again; a same-name folder that is not a copy is left alone; in Move mode an original that is still here although its copy is in a batch folder is checked byte for byte and then removed. Untick it for the earlier behaviour.
* Nothing else changed from 2.12.
