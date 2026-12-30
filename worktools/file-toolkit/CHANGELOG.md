# Changelog (File Toolkit 2.13, Work Tools' own copy)

## 2.13 - 2026-12-30

* **Split into Batches: Carry on an earlier run.** New tick, ticked to begin with. A stopped run (Stop button, closed browser, power cut) carries on where it left off: what is already inside a batch folder counts as done; the batch it stopped in is topped up; the numbering carries on after the highest batch with the digits already used; the preview says how many are done and how many are left; the log ends with how far it got when you press Stop. Works for files and for folders, Move and Copy. A cut-off copy in the last batch is made again; a same-name folder that is not a copy is left alone; in Move mode an original that is still here although its copy is in a batch folder is checked byte for byte and then removed. Untick it for the earlier behaviour.
* Nothing else changed from 2.12.
