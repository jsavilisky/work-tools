# Third-party notices

The programs in `programs/` are single files with a few open-source libraries pasted inside them. Each library keeps its own license;
the full license texts are in the [`licenses/`](licenses/) folder. All of them allow use in private and commercial work.

| Library | Used by | License | Where it comes from |
|---|---|---|---|
| **JSZip 3.10.1** | every program (reads and writes `.xlsx` and `.zip` files) | MIT *or* GPLv3 (your choice) - used here under **MIT** | https://stuk.github.io/jszip/ |
| **pdf-lib** (Andrew Dillon) | PDF Merge and Split, Label Maker | MIT | https://pdf-lib.js.org/ |
| **QRCode for JavaScript** (Kazuhiko Arase, 2009) | Label Maker (QR codes) | MIT | http://www.d-project.com/ - the copy in `source/lib/qrcode/` was taken from the `qrcode-terminal` npm package |
| **qrcode-terminal** (packaging of the QR code above) | Label Maker | Apache 2.0 | https://github.com/gtanner/qrcode-terminal |

Notes

* "QR Code" is a registered trademark of DENSO WAVE INCORPORATED.
* JSZip itself includes the **pako** compression code (MIT, https://github.com/nodeca/pako); it is credited in the header of the library as bundled,
  which is kept intact inside every program.
* Everything else - the page layout, the Excel reader/writer, the Code 128 barcode writer, the label layout engine, and each program's logic -
  was written for this project (no license has been chosen for it yet; see the README).
* The test scripts in `tests/` use Playwright, openpyxl, ReportLab, OpenCV, pypdf and poppler **on the developer's computer only**.
  None of them is included in the programs.
