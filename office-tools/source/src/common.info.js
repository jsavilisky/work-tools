/* The "i" explanations that every office program shares (Round 13): the sheet picker, the Save this table bar, the Columns box and so on.
   Each program adds its own in <program>.info.js. Plain words. Edit here, then run:  node office-tools/source/build.js */
TT.info.rules({
/* ---- loading a file ---- */
'Sheet': ['Sheet', 'An Excel file can hold several sheets (the tabs along the bottom in Excel). Where you can pick one, choose the sheet this program should read; a CSV file has just one. In a table, it is the sheet the row belongs to.'],
'First row is a header': ['First row is a header', 'Tick it when row 1 of your sheet holds column titles (such as Serial or Cable ID) and not real data. The program then treats row 1 as the titles and starts reading from row 2. Untick it when row 1 is already data.'],
'Column to use': ['Column to use', 'The column of your file the program should take the items from. Pick it from the list, or type its letter (A, B, C …) in the small box.'],
/* ---- the bar above every results table ---- */
'Save this table as': ['Save this table', 'Saves the <b>whole</b> table, not only the rows you can see on screen, as an Excel (.xlsx), CSV (.csv) or plain text (.txt) file. Nothing in your files is changed by saving it.', 'The <b>Columns</b> button next to it lets you leave columns out and put them in the order you want in the saved file.'],
'File name': ['File name', 'The name of the file. In the box next to a table’s Save button it is the name the saved file gets; <code>{date}</code>, <code>{time}</code> and <code>{stamp}</code> are filled in when it is saved, and the ending is added for you. In a table it is the name of the file the row is about.'],
'Columns': ['Columns', 'Tick the columns you want in the saved file and drag them (or use the arrows) into the order you want. Columns you untick are left out of the saved file. At least one column always stays.'],
'Also download a change log (.txt) every time I download results': ['Change log', 'Tick it and a small text file comes down with every download. It lists what was read, the settings used and what the program did, so you have a record of the job. Untick it if you do not want the extra file; the program remembers your choice. The “Download log of last run” button still works when it is unticked.'],
/* ---- the tables that show a person's own data ---- */
'Result': ['Result', 'What the program made from your settings. Nothing is saved until you press the download button.'],
'Results': ['Results', 'What the program found from your settings. Use the tabs and tables below to look through it, then download what you need. Nothing in your files is changed.'],
});
/* the headings and column names that come from the person's own file are different every time */
TT.info.fallback('.pk-item', t => [t, 'A column of your file. Tick it to keep it in the saved file; untick it to leave it out. The arrows or dragging change where it sits.']);
TT.info.fallback('table.t th', t => [t, 'A column of this table, with the title it has in your file or in the results.']);
