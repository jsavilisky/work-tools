# Changelog

Newest first. The version number is in each program's file name, page title, header and log.

## Cable Scan Log Mobile v1.0 - 2026-12-07

First phone version. It is the desktop v1.1 log laid out for iPhones, iPads and Android phones, with a way to email the log. Each person uses their own phone and their own copy of the records.

**New**

- **Send by email.** Opens the phone's share menu with the log attached as a CSV, so it can go through Mail, Gmail, Outlook or any email app. Choose *Not shared yet*, *Today's records* or *Everything*. The send screen shows the address from Settings with a **Copy** button, because a web page cannot fill in the recipient.
- **Fallback when the share menu is not available or fails:** saves the CSV on the phone and opens a plain email with the address, subject and the first records in the body. **Email as text (no attachment)** does the same without the file.
- Records are tagged **shared** only after the share menu completes. Cancelling leaves them not shared.
- **Phone layout:** one column, large boxes, 16 px or larger text (no zoom on iPhones), big tap targets, a bottom bar for Scan, Records, Settings and Help, and safe-area spacing for the notch and the home bar. The bottom bar hides while the keyboard is open.
- **On-screen keyboard switch** for Bluetooth scanners. Off means the boxes stay selected but the keyboard does not open. A **Next** button beside each box for typing by hand, and number boxes open a number pad.
- **Install to the Home screen** (manifest, icons) and **works offline** after one visit (service worker). Asks the browser to protect the saved records from cleanup.
- Vibrates on save on Android. Beeps on both.
- Name is typed once per phone instead of picked from a list.
- Excel and CSV saves go through the share menu where the phone supports it (use *Save to Files* on an iPhone), and download otherwise.

**Same as desktop v1.1:** editable scan boxes, strip prefix, add suffix, duplicate warning, bad-number check, undo and delete, Excel and CSV export, backup and restore, activity log.

**Not in this version:** linked save file (a desktop browser feature), camera scanning, sync to a server, import into the desktop version.

**Tested** in Chromium emulating an iPhone 13 and a Pixel 7 with a stand-in share menu. **Not tested** on real iOS or Android devices. See the [README](README.md#testing).

## Cable Scan Log v1.1 - 2026-12-05

**New**

- **Add suffix** setting for each scan box, next to *Strip prefix*. For example `m` on Fiber length and `f` on Fiber count save `1500` as `1500m` and `12` as `12f`. Not added twice if the scan already ends with it. Not shown for pick-from-a-list boxes. The duplicate check compares both the scanned and the suffixed value.

**Fixed**

- A scan could be split across two boxes (`CBL-` in one box, `002` in the next) when the program moved the cursor in the middle of a scan. The cursor is now moved only after a save, Clear, Esc, a name change or a tab change.
- The status bar said *Saving...* while the duplicate warning was open. It now says to choose Cancel or Save anyway.
- The how-to called the duplicate warning a red box; it is a warning box.

Records saved by v1.0 are kept when v1.1 opens.

## Cable Scan Log v1.0 - 2026-12-01

First version, for one shared station with a USB or Bluetooth barcode scanner. Not added to this repository; v1.1 is the first copy here.

- Scan boxes for Cable ID, S/N, Fiber length and Fiber count, editable in Settings (names, order, required, text / number / pick-from-a-list, strip prefix).
- Name picked from a list before scanning. Date and time added automatically.
- Duplicate warning, bad-number check, undo, delete, beeps.
- Excel and CSV export, linked CSV save file, backup and restore, activity log, how-to panel.
