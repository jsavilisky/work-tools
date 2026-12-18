# Trace to PDF

**Just want to download?**
- [Trace to PDF v1.0](../downloads/single/Trace_to_PDF_v1.0.zip?raw=true): my own clean layout (Tabby look).
- [Trace to PDF (EXFO Look) v1.0](../downloads/single/Trace_to_PDF_EXFO_Look_v1.0.zip?raw=true): the layout of the report the EXFO instrument makes (without the EXFO logo).

Unzip, and open the `.html` file in Chrome or Edge. No install, no internet needed, and nothing is uploaded.

## What they do

Both programs read **`.sor` and `.trc` trace files** and save **a PDF next to each one** (same folder, same name, `.pdf`). The folders inside the folder you choose are searched too. The trace files are only read, never changed, and **a PDF that is already there is never replaced**.

They are two stand-alone programs, side by side, so you can decide which one to add to EXFO Tools. Everything except the look of the PDF is the same.

Permanent addresses: [`open/trace-to-pdf/`](https://jsavilisky.github.io/work-tools/open/trace-to-pdf/) and [`open/trace-to-pdf-exfo-look/`](https://jsavilisky.github.io/work-tools/open/trace-to-pdf-exfo-look/).

## The two looks

| | Trace to PDF | Trace to PDF (EXFO Look) |
|---|---|---|
| Page 1 | Header band with the Cable ID, Fiber ID, Job ID and a big **PASS** or **FAIL**; the reasons it failed; tiles for span length, span loss, ORL, average loss and injection level; the graph with numbered events; the event table | Like the instrument's report: *General Information*, *Locations*, *Results*, *Graph*, *Markers*, *Event Table*, with the Pass or Fail mark at the top and a signature line, date and page number at the bottom |
| Page 2 | Details: general information, instrument, markers, the limits used, test parameters and settings | *Macrobend* (empty table), *Pass/Fail Thresholds*, *Test Parameters*, *Test Settings* |
| Long event tables | Continue on more pages | Continue on more pages |

A trace file that holds more than one trace gets pages for each trace.

## Settings

- **Folders with trace files.** The button, or drag a folder onto the box. The program shows how many .sor and .trc files it found.
- **Trace files to use.** .sor, .trc, or both.
- **What goes in each PDF.** Tick boxes: general information, locations and instrument, results, the graph, markers, the event table, Pass/Fail limits, test parameters and settings. Whatever the trace file does not hold is shown as `---`, never guessed.
- **Pass or Fail.** Use the limits stored in each trace file, my own limits (typed in), or do not judge. Tick which limits count (splice loss, connector loss, span ORL, reflectance, span loss). A trace fails when one ticked limit is broken, and the PDF says which one and where.
- **The PDFs.** Name the same as the trace file (`report.sor` becomes `report.pdf`), or keep the file type (`report.sor.pdf`). A `.sor` and a `.trc` with the same name in one folder keep their file type so neither is lost. If a PDF with that name is already there: leave it alone and list it, or keep both and add (2), (3)…
- **Preview the first PDF** shows how the first trace file's PDF looks with the current settings. Nothing is saved.
- **Saved files.** Name for the results file and the log file.

**Results tab:** how many PDFs were made, left alone, or could not be made, and a table of every trace file (the **Columns…** button picks and orders columns). Save it as Excel, CSV or Text. A log file is saved when the PDFs are made (a tick box turns it off).

An **i** button next to every setting and every result explains it in plain words.

## What the numbers come from

The trace files are read with the same reader as [OTDR Trace Tools](../otdr-trace-tools/): EXFO's own data block in a `.trc` (and in the `.sor` an EXFO instrument writes) gives the curve, the event table, the markers, the limits and the test details. A `.sor` with only the standard blocks gives the curve, events, span loss and ORL, and the standard test details. Where something is **calculated** by the program: the average loss, the average and maximum splice loss, the *A-B LSA* numbers (a straight-line fit to the curve between markers A and B), the cumulative loss and Pass or Fail. **Not calculated** (shown as `---`): *A-B ORL* and *4-point Event Loss*.

## How it is built

`python3 trace-pdf/build.py` builds both programs from `src/`:

- `app.src.html`: the page (the shared Tabby look is put in by `tools/brand.py`)
- `app.js`: the program
- `reader.js`: the trace reader (on top of the OTDR reader that OTDR Trace Tools carries)
- `pdfmake.js`: the two PDF layouts (pdf-lib, standard Helvetica fonts)
- `info.js`: the **i** texts

pdf.js (for the preview) and pdf-lib (to write the PDFs) are the copies already in `file-toolkit/src/vendor/` and `office-tools/source/lib/`.

## Tests

- `tests/gen_traces.py`: makes **made-up** `.sor` and `.trc` files from scratch (nothing real, no customer data).
- `tests/t_trace.py [clean|exfo]`: opens each program in Chrome, picks a made-up folder, and checks the counts, the preview, the PDFs next to the files, the names, skipping and numbering, unreadable files, Pass or Fail from the file and from typed limits, Stop, a folder that refuses writing, the saved Excel, CSV, Text and log, light and dark, phone width, and that no trace file changed.

## What has not been checked

The layout and the numbers were compared by eye with a real EXFO report and real `.sor` and `.trc` files that were supplied while the programs were built. Those files are not kept in this repository (they carry customer names), so the tests use made-up traces. Not yet compared against the instrument's own output: *Maximum reflectance* (taken from the event table), the *Echo* event type, a saturated reflectance (shown with a `>` by the instrument), and how the instrument itself decides Pass or Fail for reflectance and span loss. Those two limits are therefore **off by default**.
