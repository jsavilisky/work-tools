# OTDR Trace Tools 2.15 (Work Tools' own copy)

A copy of [`otdr-trace-tools/`](../../otdr-trace-tools/README.md) (2.14) that **only Work Tools uses**. EXFO Tools, the stand-alone page and everything else keep building from `otdr-trace-tools/`.

Build: `python3 worktools/otdr-trace-tools/build.py` (reads the same shared libraries as the original). Tests: `worktools/otdr-trace-tools/tests/` (the original tests, with their paths adjusted) and `worktools/tests/t_undo.py`.

What is different (see [`CHANGELOG.md`](CHANGELOG.md)): inside Work Tools, **Sort by ID, Join PDFs by cable and Rename** have the tick **Keep an undo journal**. Opened on its own the tick is not there and the program works exactly as 2.14.
