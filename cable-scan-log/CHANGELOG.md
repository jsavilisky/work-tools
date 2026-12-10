# Changelog

Newest first. The version number is in each program's file name, page title, header and log.

## Cable Scan Log v1.4 (desktop) and Cable Scan Log Mobile v1.4 - 2026-12-10

**Both versions get the same two things** (a feature added to one is added to the other).

- **A Refresh button. It never deletes data.** On the desktop it is at the top right of the *Scan*, *Records* and *Settings* panels, next to the panel's title; on the phone it is an icon in the header beside **Send**.
  - *Scan:* empties the boxes you were typing into and the message under them, and puts the cursor in the first box (the same as **Esc**, plus a fresh screen).
  - *Records:* puts the filters back to *Today* and clears the search box.
  - *Settings:* clears a name you typed but did not add (desktop); on the phone it just draws the screen again.
  - **Not touched:** the saved records, the names, the settings, the activity log, and the linked save file. The phone says "Refreshed. Your saved records are untouched."
- **The Tabby Technologies look,** shared with every program in the repository: a slate header with the logo, teal buttons and outlines. The phone's Home screen icon has the new picture (an icon made earlier keeps the old picture until the app is added again; records are not affected). On the phone, the name of the person using it moved into the line under the title (tap it to change it).
- The desktop page also has a permanent web address, `https://jsavilisky.github.io/work-tools/cable-scan-log/programs/`, with no version number. The phone's address is unchanged.
- New test `tests/t_refresh.js`: boxes cleared, and the whole saved data (records, settings, log) **identical** before and after, on both versions. The other tests now find the newest version by themselves. All tests were run again and pass.
- **Retired:** v1.3 of both is in [`retired/`](../retired/README.md).

## A fixed address and a QR code for the phone app (still Mobile v1.3) - 2026-12-08

**The app is unchanged (still v1.3).** What changed is how people reach it.

- **One address that never changes:** `https://jsavilisky.github.io/work-tools/cable-scan-log/programs/mobile/`. It opens `programs/mobile/index.html`, a copy of the newest `Cable_Scan_Log_Mobile_v<n>.html`. After an update people keep the same link, the same Home screen icon and the same records. No more sending a new link and adding a new icon for every version.
- **A QR code** for that address, in `qr/`: a printable one-page sheet (the code, the address, and three steps each for iPhone/iPad and Android), a PNG, and an SVG. It never needs reprinting while the address stays. The front page of the repository now has the address and the code at the top.
- **Updates reach phones that already have the app.** The release step (`tools/make_downloads.py`, now v2.0) copies the newest phone page to `index.html` and writes the version and a stamp of the page into `sw.js`, because a phone only fetches a new version when `sw.js` changed. The offline copy is fetched past the browser's 10-minute file cache (what GitHub Pages sets). `make_downloads.py --check` stops with an error if `index.html` or `sw.js` is out of step with the newest page, or the manifest does not start at the folder address. The new version is shown the next time the app is opened after the phone has fetched it.
- **Old addresses keep working:** a link to `Cable_Scan_Log_Mobile_v<n>.html` opens the newest app on a phone that already has the offline copy. (A phone that never had it opens that file itself.)
- The manifest starts at the folder address (`start_url` and `id` are `./`), so a Home screen icon added from the fixed address is tied to it, not to a version.
- **New:** `tools/make_qr.py` (makes the QR files), `tests/t_fixed.js` (first visit, offline, updates with a 10-minute file cache, a changed page with the same version number, old addresses, the release step) and `tests/t_qr.py` (reads the QR files back).
- The desktop version is not affected: it is one file on one computer and has no address.

**Not checked:** a real iPhone or Android phone (how soon a new version is noticed, the Home screen icon, a camera reading the printed code), and GitHub Pages itself, which can only be tried after this is merged. On an iPhone, a Home screen icon made earlier from a versioned address keeps its own records; **Send or back up before replacing it**.

## Cable Scan Log v1.3 (desktop) and Cable Scan Log Mobile v1.3 - 2026-12-07

**Both versions now do the same things.** Each had features the other lacked; v1.3 closes every gap. (From now on a feature added to one version is added to the other.)

**Desktop v1.3 gets what the phone had**

- **Camera scanning**, off by default (*Settings → Options → Camera scanning*). A **Scan with camera** button on the Scan tab fills the boxes in order from a webcam, saves the record after the last one and closes the camera. Same reader as the phone: Code 128 and Code 39 built in, more types where the browser offers them, a code must be seen twice, the same label is taken once, a non-number is refused for a number box. **Esc** or **Close camera** stops it. The keyboard and USB or Bluetooth scanners work as before.
- **Send by email**, with a **Send** button at the top and a card on the Scan tab. The share menu where the browser has one, otherwise three steps (save the file to Downloads, open the email, confirm). *Email as text* for a short list. A **send-to address** setting (*Settings → Sending by email*). Records sent are tagged **shared**, and the Records tab has **Not shared yet**. The CSV has a **Record ID** column, so it imports into the phone app or this one without doubling anything.
- **Load template** from the `templates` folder (it reads `mobile/templates/` next to the desktop file, so it needs the page opened from a web address; from a saved file it says so and points to **Import template file…**).
- The two template buttons are renamed to match the phone: **Import template file…** and **Export template**.
- Records imported from a file in v1.2 are marked **shared** when v1.3 first opens, so *Not shared yet* only counts the computer's own records. The camera is off and the send-to address is empty until set.

**Phone v1.3 gets what the desktop had**

- **Import files.** *Records tab → Import files…* takes one or several `.csv` files made by a **Send** button (from another phone or from the desktop version). Same preview as the desktop (new, already imported, problems with row numbers, who the file is from), columns matched to boxes by name with *add as a new box / put in a box / skip*, a file sent twice never doubles, odd Excel dates and times are read, and each import is written to the activity log. The Record ID becomes the record's id, so the phone's next Send carries it unchanged. Imported records count as shared.
- **Import template file…** under *Settings → Box templates*: reads a template `.json` from the phone (made on the phone or the desktop), shows the boxes, and replaces the boxes after you confirm. It works with no web address.
- **Records filters:** *This week (Mon–today)* and *Custom dates…* (a from and a to date), as on the desktop.

**Both**

- The import preview now names **who each file is from**. The import wording says "file", not "phone file", since either program can send one.
- A template file written with no description is still valid JSON (it used to write an invalid file if the description was missing; the apps always passed one, so this could not happen from the buttons).
- Help text for each addition, in both programs.

**New file names and addresses:** `Cable_Scan_Log_v1.3.html` and `Cable_Scan_Log_Mobile_v1.3.html`. The phone app has a **new web address**, so send the new link and add it to the Home screen again; on an iPhone a new Home screen icon may start with an empty log, so *Send* or back up before switching. The records themselves are not changed: data saved by v1.1 and v1.2 opens in v1.3 (tested). The old files are no longer in the repository.

**Differences that stay, because of the device:** the desktop has a *Scanning as* name list and a linked save file; the phone has one name, the offline copy and Home screen icon, the on-screen keyboard setting and vibration. See the [README](README.md#where-the-two-versions-differ-by-design).

**Tested** in Chromium with files made by the real programs: the older phone, template, camera, decoder and desktop test suites all pass on v1.3, plus a new test that runs both programs together (see the [README](README.md#testing)): each program imports the other's Send file, the same three files give identical boxes and records in both, the same template gives identical boxes in both, the desktop camera reads a fake camera video, and the desktop send flow runs with a stand-in share menu. **Not tested:** a real iPhone or Android phone, a real webcam, a real share menu or email app, GitHub Pages itself, files saved again by real Excel, the linked save file's picker, Edge and Safari. There is still no *undo import*.

## Cable Scan Log v1.2 (desktop) - 2026-12-07

The desktop version can now **import the files the phones send**, and it can **import and export box templates** (the same template files the phone app uses).

**New**

- **Import phone files.** *Records tab → Import phone files…* takes one or several `.csv` files from the phone app's *Send* button. A preview shows, for each file and in total, how many records are **new**, how many were **already imported** and how many have a **problem** (with the row numbers and the reason), and nothing is added until you click *Import*.
- **Columns are matched to the boxes by name.** A column that is not a box here is listed with a choice: **add as a new box** (the default), **put in** a box you pick, or **skip**. Two columns cannot go into the same box (the Import button turns off and says so).
- **A file sent twice does not double up.** Each phone record has a *Record ID*; it is kept on the imported record, so the same file (or the same record in two files) is imported once. It still works after a backup and restore. If you delete an imported record and import its file again, it comes back.
- Each record keeps the **date, time and name** from the phone. New names are added to the *Scanning as* list. Values are imported **exactly as the phone saved them** (a suffix such as `m` is not added a second time).
- **Repeated cable IDs or S/Ns are imported without asking.** The preview and the result only say how many there were.
- One line is written to the activity log for each import (`PHONE FILES IMPORTED`).
- A file that cannot be imported is named with the reason: no *Record ID* column (the phone's Excel export and files exported from this program have none), an Excel workbook, an empty file, or a file that is not from the phone app. The other files in the same import still go in.
- Files that were opened and saved again in Excel are read where the date or time was rewritten (`12/7/2026`, `2:05 PM`), and `;` or tab separators are accepted. A day-first date is read as such only when the first number is over 12.
- **Box templates (Settings).** *Export template…* saves the current boxes as a `.json` file (name, description, one box per line); *Import template…* reads one, lists the boxes it sets up, and replaces the boxes after you confirm. It is the same file format as the phone app, so a template made here loads on the phones (upload it to the phone app's `templates` folder and add it to `templates/index.json`), and a template exported on a phone loads here. Settings says which template the boxes came from and whether they were changed by hand since.
- Records are kept when a template is imported, the same as on the phone: a box with the same name keeps its data, a removed box with that name comes back with its data, and boxes with records that the template leaves out stay as extra columns in saved files.
- Every template file is checked first; a mistake is explained in a sentence and nothing is changed.
- How-to text for both, in the Help panel.
- Windows are kept inside the screen: long dialogs scroll, and their buttons stay at the bottom.

**Fixed**

- The Remove-field message said saved files show a removed box as "label (old)". Saved files show it under its own name (the Records screen shows "(old)"). The message now says that.

**Not changed:** how records are saved, so records from v1.1 are kept when v1.2 opens in the same browser (tested).

**Tested** in Chromium with files made by the real phone app (see the [README](README.md#testing)). **Not tested:** files from a real phone's email, files saved again by a real Excel, the linked save file's browser file picker, Edge, or Safari. There is no *undo import*; to take an import back, restore a backup made before it.

## Cable Scan Log Mobile v1.2 - 2026-12-07

Box templates, and a change of plan for iPhones: **the app must be opened from a web address.** On a real iPhone the saved `.html` file showed only a still page, because iOS previews a saved file without running its program. The simplest free web address is GitHub Pages (see the [README](README.md#getting-it-onto-each-phone)).

**New**

- **Box templates.** *Settings → Box templates → Load template* lists ready-made box setups from the `templates` folder next to the app. Tap one, check the boxes it lists, then *Use this template*. It sets only the boxes (names, order, type, required, duplicate warning, keep value, strip prefix, add suffix, list choices), never the name, email address, records or other options. Techs can still change the boxes afterwards, and Settings says when they have.
- **Export template.** Saves the current boxes as a template file and shows how to add it to the list (upload the file to `templates`, add its name to `templates/index.json`).
- **Records are kept.** A template box takes over a current box of the same name; a box that was removed earlier and comes back takes its old data back; current boxes with records that the template leaves out stay in the saved files as extra columns. Nothing is deleted.
- **Every template file is checked.** A mistake (for example a misspelled setting) is listed with the file name and a sentence on what to fix, and the other templates still work.
- The list is kept on the phone after one visit, so it opens with no signal. On a slow signal the app waits 6 seconds and then uses the copy it has.
- Sample template `cable-scan.json` (Cable ID, S/N, Fiber length with `m`, Fiber count with `f`), a how-to in `templates/README.md`, and Help text.
- The front page now has a single-file download for the phone app (Cable_Scan_Log_Mobile_v1.2.zip), plus the folder version with the templates.

**Fixed**

- The Remove-box message said saved files show a removed box as "label (old)". Saved files show it under its own name (the Records screen shows "(old)"). The message now says that.

**Not changed:** how records are saved, so records from v1.1 are kept when v1.2 opens at the same web address (tested).

**Tested** in Chromium (iPhone 13 and Pixel 7 emulation, a local web server): box templates including mistakes in files, a missing list, offline after one visit, export and loading the exported file back, and an upgrade from v1.1 data; the earlier phone, camera and barcode-reader tests all pass again. **Not tested** on a real iPhone or Android phone from a web address, or on GitHub Pages itself. See the [README](README.md#testing).

## Cable Scan Log Mobile v1.1 - 2026-12-07

For use **with no website or server**: the phone opens the saved `.html` file. Sending by email is now an honest three-step hand-off, and there is an optional camera scanner, **off by default**.

**New**

- **Camera scanning.** Settings → *Camera scanning* (off by default) adds a **Scan with camera** button. It fills the boxes in order, saves the record after the last one, then closes the camera and puts the keyboard away. Reads **Code 128** and **Code 39** with a reader built into the page (nothing to download). Where the browser has its own barcode reader (Chrome on Android) it also reads QR codes and other types. A code must be seen twice before it counts, the same label is taken once, and a number box that gets letters is refused with a message. Torch button where the phone allows it. The camera stops on Close or when the app is switched away.
- **Send by email, three steps.** When the phone does not offer its share menu (the usual case for a saved file), Send shows: **1 Save the file**, **2 Open the email** (address, subject and first records pre-filled), **3 I attached it and sent it**. Records are marked shared only after step 3. Where the share menu is available there is still the one-tap **Share by email**.
- Each send step is written to the activity log.
- Settings shows *Running from a saved file on this phone. It works with no signal.* when opened that way.
- Help rewritten for sending, the camera, Bluetooth scanners and where records are stored.

**Changed**

- The old "needs hosting" wording is gone. The extra files (`manifest.webmanifest`, `sw.js`, icons) are only for a possible future web server; the page works alone.
- Download renamed `Cable-Scan-Log-Mobile_v1.1.zip`.

**Not changed:** the saved record format, so v1.0 phone records are kept when v1.1 opens (as long as it is opened from the same place).

**Tested** in Chromium (iPhone 13 and Pixel 7 emulation, the page opened from its file, Chromium's fake camera playing a video of four labels). Barcode reader: 24 of 24 hand-made cases; 300 harder random barcodes with 0 wrong reads and 33 no-reads (mostly very blurry); 200 pictures with no barcode all read as nothing. **Not tested** on a real iPhone or Android phone, a real camera, or the real share menu and email apps. **Known risk:** how iOS runs a saved `.html` file. QR codes are not read on iPhones. See the [README](README.md#limits-and-known-issues).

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
