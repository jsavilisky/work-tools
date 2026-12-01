# Third-party notices

The File Toolkit programs embed two open-source libraries so they work offline from a thumb drive. Both are included unchanged. The copies used by the build are in `src/vendor/`, and the full licence texts are in `src/vendor/licenses/`.

## pdf.js

- Used by: the all-in-one File Toolkit (PDF tabs) and [OTDR Trace Tools](../otdr-trace-tools/README.md).
- Files: `src/vendor/pdf.min.mjs`, `src/vendor/pdf.worker.min.mjs` (v6.2.108)
- Copyright Mozilla Foundation
- Licence: Apache License 2.0. Full text: `src/vendor/licenses/pdfjs-LICENSE.txt`
- Source: https://github.com/mozilla/pdf.js

## JSZip

- Used by: Excel Match, Inventory Export, the all-in-one File Toolkit, and OTDR Trace Tools (to write `.xlsx` files).
- File: `src/vendor/jszip.min.js` (v3.10.1)
- Copyright 2009-2016 Stuart Knightley, David Duponchel, Franz Buchinger, António Afonso
- Licence: JSZip is dual licensed under the MIT licence or the GPLv3, at the user's choice. This project uses it **under the MIT licence**. Full text: `src/vendor/licenses/jszip-LICENSE.md`
- JSZip includes pako, released under the MIT licence.
- Source: https://github.com/Stuk/jszip

## Where the libraries sit inside the programs

At build time each library is converted to base64 and placed in a `<script type="text/plain">` block inside the program's `.html` file. At run time it is turned into a blob URL and loaded. The licence notices at the top of each library are kept inside those blocks.

## The File Toolkit's own code

No licence has been chosen yet for the code in `src/toolkit.src.html`, `src/launcher.src.html`, `src/kitbuilder.src.html`, `src/kit.tpl.html`, `src/common.css` and `build.py`. Until one is added, all rights are reserved by the author.
