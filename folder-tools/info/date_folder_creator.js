/* The "i" explanations for Date Folder Creator (Round 13). Plain words; one entry for each setting.
   This file is the source. tools/apply_info.py puts it into the newest Date_Folder_Creator_v*.html between the markers. */
TT.info.rules({
'Year': ['Year folders', 'Tick it to make a folder for each year (for example <b>2026</b>). Folders always nest in this order: Year, then Month, then Week, then Day.'],
'Month': ['Month folders', 'Tick it to make a folder for each month inside its year. With Year unticked, the months sit directly in the folder you chose.'],
'Week': ['Week folders', 'Tick it to make a folder for each week (for example <b>2026-11-09 to 2026-11-15</b>). Which day a week starts on is the <b>Weeks start on</b> setting.'],
'Day': ['Day folders', 'Tick it to make a folder for each day (for example <b>2026-11-10</b>).'],
'First day': ['First day', 'The first date to make folders for. Click the box and pick a date from the calendar, or use a quick range.'],
'Last day': ['Last day', 'The last date to make folders for. The range includes this day.'],
'Weeks start on': ['Weeks start on', 'The day a week folder begins. The first and last week of your range may be shorter if the range does not start or end on that day.'],
'When a week runs past the end of a month (or year)': ['A week that runs past the end of a month', 'Some weeks start in one month and finish in the next. <b>Split it</b> puts each day in its own month, so the week is in two folders. <b>Keep the whole week under the month it starts in</b> keeps all seven days together.'],
'Year folder': ['Year folder name', 'How the year folder is named. Pick a style to see an example, or choose <b>Custom</b> and type your own pattern (the panel on the right lists what you can use).'],
'Month folder': ['Month folder name', 'How each month folder is named, for example <b>2026 Nov</b>. Pick a style, or choose <b>Custom</b> and type your own pattern.'],
'Week folder': ['Week folder name', 'How each week folder is named, for example <b>2026-11-09 to 2026-11-15</b>. Pick a style, or choose <b>Custom</b> and type your own pattern.'],
'Day folder': ['Day folder name', 'How each day folder is named, for example <b>2026-11-10</b>. Pick a style, or choose <b>Custom</b> and type your own pattern.'],
'Joined by': ['Joined by', 'The text between the first and the last day of a week folder name. The standard is <code> to </code>, which makes <b>2026-11-09 to 2026-11-15</b>.'],
'Files the program skips': ['Files the program skips', 'The program only makes folders, so this matters only if something cannot be made. <b>Leave them where they are</b> or <b>put them in a folder</b>. Nothing is deleted. A log says what happened.'],
'Folder name': ['Folder for skipped items', 'The name of the folder skipped items go into.'],
'Name of the skipped-files log': ['Name of the skipped-files log', 'The Excel file that lists anything skipped and why. <code>{date}</code>, <code>{time}</code> and <code>{stamp}</code> are filled in when it is saved. Press <b>Use the standard name</b> to go back to the normal name.'],
'Save the preview as': ['Save the preview as', 'The kind of file <b>Download preview</b> makes: Excel (.xlsx), CSV (.csv) or plain text (.txt). It lists every folder that would be made.'],
'Name for the saved preview': ['Name for the saved preview', 'The name of the preview file you download. <code>{date}</code> and <code>{time}</code> are filled in when it is saved. Press <b>Use the standard name</b> to go back to the normal name.'],
'Name for the log file': ['Name for the log file', 'The text file that records which folders were made and anything that went wrong. <code>{date}</code> and <code>{time}</code> are filled in when it is saved.']
});
