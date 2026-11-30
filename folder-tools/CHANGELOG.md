# Changelog

Newest first. The version number is in each program's file name, page title, header and log.

## Date Folder Creator v2.0 - 2026-11-30

First version in this repository. It replaces the earlier build of the Date Folder Creator, which was never numbered and was never added here, so this version was written from the description of that tool (nested month, week and day folders, with a selectable date format and date range) and the examples given for it. If the earlier build did something that is missing here, say so.

**New**

- **Pick your levels.** Tick any mix of Year, Month, Week and Day. They always nest Year, Month, Week, Day. Quick-pick buttons for the common mixes.
- **Year level** added, with its own name style.
- **Week start day** can be any day (default Monday).
- **Weeks that cross a month or year end** can be split (default, each day sits in its own month) or kept whole under the month they start in.
- **Name styles** for every level from a list, or a custom pattern (`yyyy`, `MMM`, `dd`, `[words]` and so on), and the words that join the two dates of a week.
- **Preview** shows the whole tree, the counts, and which folders already exist.
- **Warnings** for names shared by different dates, a file using a folder's name, long paths and very large jobs.
- **Quick date ranges:** this month, this year, next year, next 12 months.
- **Stop button**, progress bar and a downloaded log of every folder (`CREATED`, `EXISTS`, `FAILED`).
- Your choices are remembered in the browser.
- Version number in the file name, title, header and log.

**Defaults** reproduce the example names: month `2026 Nov`, week `2026-11-09 to 2026-11-15`, day `2026-11-9`. Choose `2026-11-09` from the Day list for zero-padded day names.

**Safety:** only adds folders. Existing folders are left alone. Nothing is deleted, renamed or moved.
