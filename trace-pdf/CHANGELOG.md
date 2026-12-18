# Changelog: Trace to PDF and Trace to PDF (EXFO Look)

## 1.0 (2026-12-18)

First version of both programs.

- **Two stand-alone programs.** *Trace to PDF* (a clean Tabby layout) and *Trace to PDF (EXFO Look)* (the layout of the instrument's own report, without the EXFO logo). Same settings and results in both.
- Reads **.sor and .trc** files (folders and the folders inside them) and saves **a PDF next to each trace file**. The trace files are only read. A PDF that is already there is never replaced: it is left alone and listed, or the new one is saved as name (2), (3)…
- A PDF is named like the trace file, or keeps the file type (`report.sor.pdf`). A `.sor` and a `.trc` with one name in one folder keep their file type automatically.
- **What goes in each PDF** is ticked in Settings: general information, locations and instrument, results, the graph, markers, the event table, Pass/Fail limits, test parameters and settings. A missing value shows as `---`.
- **Pass or Fail** from the limits stored in each trace file, from your own limits, or not at all. Tick which limits count (splice loss, connector loss, span ORL, reflectance, span loss; reflectance and span loss start unticked). The PDF says which limit failed and where.
- **Preview the first PDF** draws it on the page before anything is saved.
- **Results tab:** counts, a table of every trace file (Columns… to choose and order), saved as Excel, CSV or Text; a log file is saved when the PDFs are made.
- An **i** button next to every setting and every result.
- Test: `tests/t_trace.py` (made-up traces from `tests/gen_traces.py`; 52 checks for Trace to PDF and 53 for the EXFO Look one).
