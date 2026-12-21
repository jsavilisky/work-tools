/* The "i" explanations for Duplicate Finder (Round 13). Plain words; one entry for each setting and each result.
   Edit here, then run:  python3 folder-tools/duplicate-finder/build.py */
TT.info.rules({
'Task': ['Task', '<b>Find duplicates inside one folder</b>: looks inside one folder for files that are identical byte for byte, and can move the extra copies aside.', '<b>Compare two folders and copy what is not in both</b>: looks at folder 1 and folder 2 and copies the files that are only in one of them into a third folder (you choose the ones only in folder 1, the ones only in folder 2, or both). Folders 1 and 2 are only read, and nothing is deleted.', 'Your choice is remembered on this computer.'],
'Copy which files': ['Copy which files', 'Which of the files that are only in one folder <b>Copy the files that are not in both</b> copies: <b>Both</b> (the files that are only in folder 1 and the files that are only in folder 2), <b>only the files that are only in folder 1</b>, or <b>only the files that are only in folder 2</b>. It starts on Both every time you open the program. The comparison always shows everything: this only limits the copy. A file you did not choose stays on the list, marked “Not copied”, and a later copy with another choice copies it. Files that are in both folders are never copied.'],
'Which copy stays where it is': ['Which copy stays', 'Files that are exact copies of each other form a set. One of them stays where it is (it is marked KEEP); the others are the extra copies that get moved.', '<b>Cleanest name</b>: the one without “(2)” or “Copy” in its name, then the shortest. <b>First by folder and name</b>: A to Z. <b>The oldest</b> or <b>the newest</b>: by the date the file was last changed.'],
'Move the extra copies into this folder*': ['Folder for the extra copies', 'The name of the folder the extra copies are moved into. It is made inside the folder you chose, and each extra keeps its own folder path inside it. Nothing is deleted.'],
'Only look at these file types*': ['Only look at these file types', 'Type the file endings you care about, separated by commas, for example <code>trc, sor, pdf</code>. Only those files are compared. Leave it empty to look at every file.'],
'Ignore empty (0 byte) files': ['Ignore empty files', 'Files with nothing in them are all identical, so they would all be called duplicates. Tick this to leave them out (the usual choice). When you compare two folders, an empty file in one folder would count as being in both if the other folder also has one; ticked, empty files are neither compared nor copied.'],
'Files the program skips': ['Files the program skips', 'A file is skipped when it cannot be read, moved or copied, or when it changed after the comparison. <b>Leave them where they are</b>, or <b>put them in a folder</b>: they are copied into it and checked. Nothing is deleted. When you compare two folders the originals always stay. A log of every skipped file and the reason is saved.'],
'Folder name': ['Folder for skipped files', 'The name of the folder the skipped files go into. It is made inside the folder you chose.'],
'Name of the skipped-files log': ['Name of the skipped-files log', 'The Excel file that lists every skipped file and why. <code>{date}</code>, <code>{time}</code> and <code>{stamp}</code> are filled in when it is saved. Press <b>Use the standard name</b> to go back to the normal name.'],
'Save the list as': ['Save the list as', 'The kind of file <b>Download list</b> makes: Excel (.xlsx), CSV (.csv) or plain text (.txt). It lists every set of duplicates and which copy is kept. When you compare two folders it lists every file that is only in folder 1, only in folder 2, or in both.'],
'Name for the saved list': ['Name for the saved list', 'The name of the file you download. <code>{date}</code> and <code>{time}</code> are filled in when it is saved. Press <b>Use the standard name</b> to go back to the normal name.'],
'Name for the log file': ['Name for the log file', 'The text file that records what the program did: every file it moved and anything that went wrong. <code>{date}</code> and <code>{time}</code> are filled in when it is saved.'],
/* results */
'Set': ['Set', 'A number for each set of exact copies. Every row with the same number is a copy of the same file.'],
'Folder': ['Folder', 'The folder the file is in, starting from the folder you chose (folder 1 or folder 2 when you compare two folders).'],
'File name': ['File name', 'The name of the file.'],
'Size': ['Size', 'The size of the file. Exact copies always have exactly the same size.'],
'Modified': ['Modified', 'When the file was last changed. It is used when you choose the oldest or the newest copy to keep.'],
'What happened': ['What happened', 'What was done to this file: it stayed (KEEP), or it was moved into the duplicates folder, or it was copied (when you compare two folders), or why it could not be.'],
'Where': ['Where', 'Which folder the file is in (folder 1 or folder 2), and whether it is only there or also in the other folder.'],
'How it was decided': ['How it was decided', 'Why the file counts as only in one folder or in both: no file of that size in the other folder, a different fingerprint, or identical to a file in the other folder after every byte was compared.'],
'Group': ['Group', 'A number for each group of files with the same name and size that were not byte-for-byte identical, so they are not duplicates.'],
'Version': ['Version', 'The different versions inside a group. Files with the same start but different contents are different versions.'],
'Fingerprint (start)': ['Fingerprint (start)', 'A short code made from the first part of the file. Two files that look alike can have the same start but differ later, so they are not duplicates.'],
'File': ['File', 'A file that could not be read.'],
'Why': ['Why', 'The reason the file could not be read or compared.'],
'Columns': false,
'Find duplicates': false
});
