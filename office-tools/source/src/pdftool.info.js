/* The "i" explanations for PDF Merge and Split (Round 13). Plain words; one entry for each setting and each result.
   Edit here, then run:  node office-tools/source/build.js */
TT.info.rules({
/* ---- Merge ---- */
'1 · Add the PDFs to combine': ['PDFs to combine', 'Drop the PDFs here, or click to choose them, or add a whole folder. Put them in order with Sort A-Z (numbers sort naturally, so 2 comes before 10), Sort Z-A, Reverse order or the arrows on each row. Your PDFs are never changed.'],
'2 · Options': ['Options', 'How the combined PDF is built and what it is called.'],
'Add a bookmark for each PDF (named after the file) so you can jump between them': ['Bookmarks', 'Adds a clickable list in the PDF’s side panel with one entry for each original file, so you can jump straight to it.'],
'Start a new output PDF after this many files': ['New PDF after this many files', 'Starts a new combined PDF after this many files, to keep each packet small enough to email. 0 means never. You then get a .zip of parts.'],
'...or after this many pages': ['New PDF after this many pages', 'Starts a new combined PDF once it holds this many pages. 0 means never. Works together with the file limit; whichever is reached first starts a new PDF.'],
'Name for the combined PDF': ['Name for the combined PDF', 'The name of the file you download. <code>{date}</code>, <code>{time}</code> and <code>{stamp}</code> are filled in when it is saved. The ending is added for you.'],
'PDFs combined': ['PDFs combined', 'How many of the PDFs you added were read and joined.'],
'skipped': ['Skipped', 'PDFs that could not be read (damaged or password protected). They are listed in the table and the rest still merge.'],
'pages': ['Pages', 'How many pages the combined PDFs hold altogether.'],
'output file': ['Output files', 'How many PDFs the merge made. More than one means the files are delivered together in a .zip.'],
'output files (zip)': ['Output files', 'How many PDFs the merge made. More than one means the files are delivered together in a .zip.'],
'Output file': ['Output file', 'The name of a combined PDF the merge made. A skipped PDF is listed here with the reason.'],
'PDFs': ['PDFs', 'How many of your PDFs went into this combined PDF.'],
'Pages': ['Pages', 'How many pages the PDF holds.'],
'Size': ['Size', 'How big the file is.'],
'File': ['File', 'The name of the PDF.'],
/* ---- Split ---- */
'1 · Choose the PDF to cut apart': ['The PDF to cut apart', 'Open the PDF you want to cut. Its page count appears. The original is never changed.'],
'2 · How to cut it': ['How to cut it', 'Choose one way of cutting: every page, every few pages, page ranges, or removing pages.'],
'One file for every page': ['One file for every page', 'Makes a separate PDF for each page.'],
'A new file every pages': ['A new file every few pages', 'Makes a new PDF after this many pages, for example every 10 pages.'],
'Page ranges:': ['Page ranges', 'Type the pages to cut out, separated by commas: <code>1-3, 4-6, 9, 12-</code> means pages 1 to 3, 4 to 6, page 9 and page 12 to the end. Each range becomes its own file.'],
'Put all those pages together in ONE new PDF (instead of one file per range)': ['One PDF from all the ranges', 'Joins all the ranges you typed into a single new PDF instead of making one file per range.'],
'Remove these pages and keep the rest:': ['Remove these pages', 'Type the pages to leave out, for example <code>1, 5-6</code>. Every other page is kept in one new PDF.'],
'File names (when several files are made)': ['File names', 'How the files are named when the cut makes more than one. <code>{name}</code> is the original name, <code>{part}</code> is 01, 02, 03 …, and <code>{pages}</code> is like p1-3. Press a token under the box to add it.'],
'PDFs made': ['PDFs made', 'How many new PDFs the cut made. Several come as one .zip; a single result comes as a plain PDF.'],
'PDF made': ['PDF made', 'How many new PDFs the cut made. Several come as one .zip; a single result comes as a plain PDF.'],
'pages in the original': ['Pages in the original', 'How many pages the PDF you chose has.'],
'pages written': ['Pages written', 'How many pages are in the new PDFs altogether. It can differ from the original when you remove pages, or when ranges overlap.'],
});
