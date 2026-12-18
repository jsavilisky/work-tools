# Changelog: Trace to PDF

## 1.2 (2026-12-18)

- Shared code update. The **Also save a log file when the PDFs are made** tick was already there (and remembered); nothing else changes. **Retired:** v1.1 is in [`retired/`](../retired/README.md).

## 1.1 (2026-12-18)

- **One program, the EXFO layout.** The PDF is laid out like the report the EXFO instrument makes (without the EXFO logo). The clean Tabby layout is gone, and with it the second program, *Trace to PDF (EXFO Look)*. Settings, results, names and everything else work as before; what you had set in the EXFO Look program is kept.
- **Now a tab in EXFO Tools** (EXFO Tools 1.9), as well as its own program. The fixed address `open/trace-to-pdf-exfo-look/` forwards to `open/trace-to-pdf/`.
- Test `tests/t_trace.py` runs the one program (53 checks). **Retired:** Trace to PDF 1.0 and Trace to PDF (EXFO Look) 1.0 are in [`retired/`](../retired/README.md).

## 1.0 (2026-12-18)

First version, as two programs (a clean layout and an EXFO layout).

- **Two stand-alone programs.** *Trace to PDF* (a clean Tabby layout) and *Trace to PDF (EXFO Look)* (the layout of the instrument's own report, without the EXFO logo). Same settings and results in both.
- Reads **.sor and .trc** files (folders and the folders inside them) and saves **a PDF next to each trace file**. The trace files are only read. A PDF that is already there is never replaced: it is left alone and listed, or the new one is saved as name (2), (3)…
- A PDF is named like the trace file, or keeps the file type (`report.sor.pdf`). A `.sor` and a `.trc` with one name in one folder keep their file type automatically.
- **What goes in each PDF** is ticked in Settings: general information, locations and instrument, results, the graph, markers, the event table, Pass/Fail limits, test parameters and settings. A missing value shows as `---`.
- **Pass or Fail** from the limits stored in each trace file, from your own limits, or not at all. Tick which limits count (splice loss, connector loss, span ORL, reflectance, span loss; reflectance and span loss start unticked). The PDF says which limit failed and where.
- **Preview the first PDF** draws it on the page before anything is saved.
- **Results tab:** counts, a table of every trace file (Columns… to choose and order), saved as Excel, CSV or Text; a log file is saved when the PDFs are made.
- An **i** button next to every setting and every result.
- Test: `tests/t_trace.py` (made-up traces from `tests/gen_traces.py`; 52 checks for Trace to PDF and 53 for the EXFO Look one).
