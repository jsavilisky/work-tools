# Date Folder Creator 2.8 (Work Tools' own copy)

A copy of [`folder-tools/programs/Date_Folder_Creator_v2.7.html`](../../folder-tools/programs/Date_Folder_Creator_v2.7.html) that **only Work Tools uses**. The 2.7 program, Folder Tools and the stand-alone page are not touched.

The only difference: inside Work Tools it has the tick **Keep an undo journal** (ticked to begin with, remembered), under the *Create folders* button. Before a folder is made it is written down in the undo folder chosen at the top of the page. **Undo a run…** then removes the folders that run made, but only while they are still empty: a folder you put something into since is left alone and listed. A folder that was already there is never written down and never removed. Opened on its own (not inside Work Tools) the tick is not there and the program works exactly as 2.7.

Test: `python3 worktools/date-folder-creator/tests/t_datefolders.py` (the 2.7 test with the version changed) and `worktools/tests/t_undo.py` (undo scenario).
