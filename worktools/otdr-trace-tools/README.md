# OTDR Trace Tools 2.16 (Work Tools' own copy)

A copy of [`otdr-trace-tools/`](../../otdr-trace-tools/README.md) (2.14) that **only Work Tools uses**. EXFO Tools, the stand-alone page and everything else keep building from `otdr-trace-tools/`.

Build: `python3 worktools/otdr-trace-tools/build.py` (reads the same shared libraries as the original). Tests: `worktools/otdr-trace-tools/tests/` (the original tests, with their paths adjusted) and `worktools/tests/t_undo.py`.

What is different (see [`CHANGELOG.md`](CHANGELOG.md)): inside Work Tools, **Sort by ID, Join PDFs by cable and Rename** have the tick **Keep an undo journal**. Opened on its own the tick is not there and the program works exactly as 2.14.

New in 2.16: **Join PDFs by cable** has the tick **Also put a copy in the original folder** (ticked to begin with). Each joined PDF is also added to the folder that holds most of that cable's PDFs; a PDF with that name that this program did not make is never replaced; the joined PDFs of an earlier run are not joined again. This part works with or without the undo journal and in every page that uses this copy.
