# Changelog (OTDR Trace Tools 2.16, Work Tools' own copy)

## 2.16 - 2026-12-30

* **Join PDFs by cable: a copy in the original folder.** New tick in step 2, **Also put a copy in the original folder** (ticked to begin with, remembered). Each joined PDF is also added to the folder that holds most of that cable's PDFs (a tie goes to the first folder in the list; a subfolder counts as its own folder). Cables joined on an earlier run get their copy too, without being joined again. The folder for the joined PDFs still decides which cables are done.
* **Nothing of yours is replaced:** a PDF with the same name in the original folder that this program did not make (it has no hidden list of sources) is left alone and listed in the preview, on screen and in the log file. A joined PDF this program made earlier is replaced when the cable has new PDFs; an identical copy is left as it is ("already there"). The size is checked after each copy.
* **Joined PDFs found among the PDFs are not joined again** (they are recognised by their hidden list of sources), so a copy in an original folder is never read as one more PDF of the cable. The preview and the log say how many.
* **Preview and plan:** an **Original folder** column and a *Copy* column in the Excel/CSV plan, the counts above the table, and what each cable's copy will do (Copy, Replace the older copy, Already there, Left alone, No permission).
* **Permission:** folders are added with permission to write. At Preview, Join and the plan exports the program asks for it again if the browser dropped it (a dropped folder, a new day); if it is refused, no copies are made in that folder and the join carries on.
* **Undo journal:** the copies are journaled like the joined PDFs (a new copy is removed on undo; a replaced older copy cannot be put back, and the undo says so).
* The texts say it: step 1 no longer says the PDFs are "only read, never changed or moved" (they are still never changed, moved or deleted, but joined PDFs are added there), the confirm box lists the copies, the "How to join PDFs by cable" panel and the "i" explain it.
* Everything else is the same as 2.15.

## 2.15 - 2026-12-30

* **Undo journal** on **Sort by ID, Join PDFs by cable and Rename** (only inside Work Tools). A new tick, **Keep an undo journal** (ticked to begin with, remembered for each tab), sits under the file-name boxes, with a line that says where the runs are saved and a button to open the Undo folder panel.
* Before a tab changes anything it writes down what it is about to do in the undo folder chosen at the top of the page: every folder made, every file copied or moved (with its size), every file removed because an identical one was already there, every rename. If the journal cannot be written the tab stops and nothing more is changed.
* **Join PDFs by cable:** a joined PDF that is new is written down before and after it is made and is removed on undo. A joined PDF that **replaces an older one** cannot be put back; the journal lists it and the undo says so and leaves it alone. The PDFs that were joined are only read, never changed.
* **Skipped files** copied or moved into the Skipped folder by these tabs are written down when that step is done, with their log.
* The log file of a run is kept beside its journal.
* Everything else is the same as 2.14.
