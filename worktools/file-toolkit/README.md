# File Toolkit 2.15 (Work Tools' own copy)

A copy of [`file-toolkit/`](../../file-toolkit/README.md) (2.12) that **only Work Tools uses**. EXFO Tools, Folder Tools, File Tools and the stand-alone File Toolkit are built from `file-toolkit/` and are not touched by anything here. Built with `python3 worktools/file-toolkit/build.py` into `dist/FileToolkit_v2.14.html` (no Launcher, no thumb-drive folder). The zip library is read from `file-toolkit/src/vendor/`. At version 2.12 this build is byte for byte the same as `file-toolkit/dist/FileToolkit_v2.12.html` (checked when it was made).

Everything not listed in [`CHANGELOG.md`](CHANGELOG.md) works as in the File Toolkit [README](../../file-toolkit/README.md).

## Split into Batches: carry on an earlier run

Tick **Carry on an earlier run (skip what is already in a batch folder)** (it starts ticked). A file (or folder, when you split folders) whose name is already inside one of the batch folders counts as done, so a run you stopped carries on where it left off.

* The preview says how many are done and how many are left, for example *Carrying on an earlier run: 17 folders already done, in 2 batch folders (Batch_01 to Batch_02; Batch_02 has 7 of 10). 23 left.*
* The batch it stopped in is filled up to the batch size first (*Batch_02: 3 more folders (7 → 10; ...)*), then the numbering goes on after the highest batch. The batch folders keep the digits they already have (Batch_1, Batch_2 go on as Batch_3).
* **Number of batches** plans from everything, done and left, so the batches come out the size first planned. If you change the amount between runs, the batch folders already made keep their size and the new amount applies to what is left (the log says so).
* **Stop** works as before. The log ends with *Stopped: 17 of 40 done. Run it again with the same settings to carry on.*
* **Cut-off copy:** only the highest-numbered batch can hold one (the run was working in it). If a copy there has only some of the original's files (same sizes), it is removed and made again; the original is never touched. A different folder or file with the same name that is *not* a copy is left alone and handled as before (skipped and listed if it lands in the same batch).
* **Move, original still there:** if the copy is already in a batch folder but the original was not removed (the run stopped between the check and the removal), the original is checked byte for byte against the copy and only then removed. If anything differs, nothing is removed and the log says so.
* Untick the tick to start over as before (the numbering starts again at 01).

Tests (made-up folders only): `python3 worktools/file-toolkit/tests/t_carryon.py`. `tests/t_batches.py` and `tests/t_round3.py` are copies of the File Toolkit tests that run the earlier behaviour with the tick off; the other File Toolkit tests (`file-toolkit/tests/t_toolkit.py`, `t_round2.py` ... `t_refresh.py`) are run against this build by giving them its path.

## Undo journal (Bulk Renamer, Organizer, Gather Files, Split into Batches, Copy and Compare, Duplicate Finder)

*Duplicate Finder (2.15): both ways have the tick. Moving the extra copies aside is written down file by file; a file removed because an identical copy was already in the Duplicates folder is put back from that copy on undo (while the copy is the same size). Comparing two folders and copying into a third changes only the third folder, and only that is written down.*

Only inside Work Tools. Under the buttons of these five tabs is a tick, **Keep an undo journal** (ticked to begin with). Before the tab changes a file or folder it writes the change down in the **undo folder** (the button at the top of the page), in a folder named after the tool, in a folder for the run (`2026-12-30 09-41-12`), as small files `p0001.jsonl`, `p0002.jsonl` and so on. The log file of the run is saved beside them as `log.txt`.

What is written down, one line each: a rename (`rn`), a file moved (`mv`) or copied (`cp`), a folder moved (`mvd`) or copied (`cpd`) with its file count and size, a folder made (`md`), an empty folder removed (`rd`). Lines are written a few at a time (every 20 changes, or 1 second) **before** the changes they describe. If the computer loses power, the last second of changes may be missing from the journal.

The **Undo folder** button at the top lists the last runs (newest first). **Undo…** opens a check first: it looks at what is on the disk now for every line and says how many changes will be undone and how many cannot be (a file that is gone, a name that is taken, a copy that is a different size now), then waits for **Undo now**. Renamed files are renamed back; moved files are copied back, checked byte for byte and only then removed from where they went; copies the run made are removed (only if they still have the size they had); folders the run made are removed only if they are empty; empty folders it removed are made again. Anything that does not look as the run left it is left alone and listed. Only the newest run of a tool can be undone first. A run can be undone in more than one go.

If the browser no longer holds a folder the run worked in (another computer, or the browser was cleared), the Undo asks you to choose it again by name. **Clear old journals** keeps the last 30 runs of each tool.

Limits: a copy is recognised by name and size, not by reading it again, so a copy you changed without changing its size is removed with the others. Files moved by the skipped-files step are written down after that step finishes, not before.

Tests (made-up folders only): `python3 worktools/tests/t_undo.py`.
