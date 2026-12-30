# File Toolkit 2.13 (Work Tools' own copy)

A copy of [`file-toolkit/`](../../file-toolkit/README.md) (2.12) that **only Work Tools uses**. EXFO Tools, Folder Tools, File Tools and the stand-alone File Toolkit are built from `file-toolkit/` and are not touched by anything here. Built with `python3 worktools/file-toolkit/build.py` into `dist/FileToolkit_v2.13.html` (no Launcher, no thumb-drive folder). The zip library is read from `file-toolkit/src/vendor/`. At version 2.12 this build is byte for byte the same as `file-toolkit/dist/FileToolkit_v2.12.html` (checked when it was made).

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
