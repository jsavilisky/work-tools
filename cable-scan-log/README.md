# Cable Scan Log

**Just want to download?** Go to the [front page](../README.md).

A barcode-scanner entry log for the cables people worked on. Scan the cable ID, the serial number, the fiber length and the fiber count; each scan fills the next box, and when the last box is filled the record saves itself and the boxes clear for the next cable. The date, time and the person's name are added automatically.

There are two programs. Each is **a single `.html` file**.

| Program | Version | For | What it does |
|---|---|---|---|
| [Cable Scan Log](#desktop-version) | **v1.4** | One shared Windows or Mac computer, with a USB or Bluetooth scanner | Everyone at one station picks their name and scans. Saves in the browser, optionally also to a CSV file on the computer. Exports Excel or CSV. Has everything the phone version has: **imports the CSV files** other programs send, **box templates**, **sends the log by email**, and an optional **camera scanner**. |
| [Cable Scan Log Mobile](#phone-version) | **v1.4** | iPhones, iPads and Android phones, each person on their own device | The same log on a phone, with the same functions as the desktop version: a Bluetooth scanner or, if turned on, the phone's **camera**; **box templates**; sends the log by email in a few taps; and **imports the CSV files** other programs send. Works with no signal. **On an iPhone it has to be opened from a web address**, and it has one that never changes: [`https://jsavilisky.github.io/work-tools/cable-scan-log/programs/mobile/`](https://jsavilisky.github.io/work-tools/cable-scan-log/programs/mobile/) or the [QR code](#the-qr-code). |

The programs are in [`programs/`](programs/). The version is in the file name, the page title, the page header and the top of every log file.

**Both versions do the same things.** A feature that is added to one is added to the other (the [few differences that come from the device](#where-the-two-versions-differ-by-design) are listed below).

**The two versions do not share data by themselves.** Each keeps its own records in its own browser. To bring records from one program into another, **Send** from the first and import the CSV file in the second (see [Importing files](#importing-files-both-versions)).

---

## Contents

- [What the two versions have in common](#what-the-two-versions-have-in-common)
- [Where the two versions differ by design](#where-the-two-versions-differ-by-design)
- [Desktop version](#desktop-version)
- [Phone version](#phone-version)
- [Importing files (both versions)](#importing-files-both-versions)
- [Box templates (both versions)](#box-templates-both-versions)
- [Sending the log by email (both versions)](#sending-the-log-by-email-both-versions)
- [Camera scanning (both versions)](#camera-scanning-both-versions)
- [Using a Bluetooth scanner](#using-a-bluetooth-scanner)
- [The columns in the saved files](#the-columns-in-the-saved-files)
- [Limits and known issues](#limits-and-known-issues)
- [Testing](#testing)
- [Repository layout](#repository-layout)
- [Ideas for later](#ideas-for-later)

---

## What the two versions have in common

- **Scan boxes you can change.** The four boxes (Cable ID, S/N, Fiber length, Fiber count) are set up in **Settings**. Rename, reorder, add or remove boxes; make a box required or optional; make it text, a number, or a pick-from-a-list.
- **Strip prefix.** Text a scanner adds in front of a value (for example `SN:`) is removed before saving.
- **Add suffix.** A letter added to the end of a value, such as `m` for a length or `f` for a count. `1500` is saved as `1500m`. If the scan already ends in the suffix it is not added twice. Not applied to pick-from-a-list boxes.
- **Duplicate warning.** A cable ID or S/N that is already logged asks before saving: *Cancel, fix it* or *Save anyway* for real repeat work. It looks at today's records or at all records (a setting).
- **Bad-scan check.** A number box that receives letters turns red and asks for a rescan.
- **Undo last saved**, and delete from the Records tab. Every delete is written to the activity log.
- **Records tab filters:** today, yesterday, this week (Monday to today), last 7 days, this month, **custom dates**, everything, and **not shared yet**; plus a person filter and a search box.
- **Send by email** with a *shared* tag, **import** of the CSV files the other program sends, **box templates** (load from the list, import a file, export), and an optional **camera scanner** (off by default). Each is described below.
- **Beeps** (sound can be turned off). The phone version can also vibrate on Android.
- **Excel and CSV export.** Dates and times are real Excel date and time values, number boxes are real numbers, and values with a suffix (`1500m`) are text. CSV opens in Excel with the right characters.
- **Full backup** to a `.json` file, **restore** from one, and a downloadable **activity log**.
- **Version number** shown on screen and written at the top of the logs.

## Where the two versions differ by design

These come from the device, not from a missing feature:

| | Desktop | Phone |
|---|---|---|
| Who is scanning | A **name list** (*Scanning as*), because several people share one computer | One **name**, asked once on the phone |
| A second copy of the records | A **linked save file** (Chrome or Edge) | **Offline copy** of the app and a **Home screen** icon (needs a web address) |
| Typing | The keyboard or a scanner | An **on-screen keyboard** setting for use with a Bluetooth scanner, and vibration on Android |
| Camera | A webcam or a camera on the computer | The phone's camera, with the torch where the phone allows it |
| Email | Share menu where the browser has one, otherwise the three steps (the file goes to the Downloads folder) | Share menu where the phone has one, otherwise the three steps |
| Loading a template from the list | Needs the app opened from a web address | Needs the app opened from a web address |

## Desktop version

**File:** [`programs/Cable_Scan_Log_v1.4.html`](programs/Cable_Scan_Log_v1.4.html). **In the browser:** [`https://jsavilisky.github.io/work-tools/cable-scan-log/programs/`](https://jsavilisky.github.io/work-tools/cable-scan-log/programs/), an address with no version number that is the same after every update (the page there is a copy of the newest file, and it needs the `mobile/templates/` folder beside it to list the templates)

1. Copy the file to the computer and double-click it. It opens in Chrome or Edge.
2. Pick your name from the list at the top, or **+ Add name**. The scan boxes stay locked until a name is picked, so every record carries a person.
3. Click in the first box and scan. The cursor jumps to the next empty box. After the last required box, the record saves, beeps and clears. **F2** saves by hand, **Esc** clears the boxes.
4. The right side of the page has a how-to panel, and a Records tab lists, filters, exports and deletes records.

The scanner must be in **keyboard (HID) mode** and send **Enter** after each scan (a Tab also works).

**Where records live.** Every scan is saved in the browser right away. For a second copy, go to **Settings → Saving and backups → Link a save file**, pick a place once, and every scan rewrites that CSV (Chrome or Edge only; after a browser restart click **Reconnect** once). Do not clear the browser's site data for this file.

**Added in v1.4 (desktop):** a **Refresh** button at the top right of the *Scan*, *Records* and *Settings* panels, next to each panel's title, and **the Tabby Technologies look** (a slate header with the logo and teal buttons). **Refresh never deletes data.** On *Scan* it empties the boxes you were typing into (and the message under them) and puts the cursor back in the first box. On *Records* it puts the filters back to *Today* and clears the search box. On *Settings* it clears a name you typed but did not add. The saved records, the names, the settings and the activity log are not touched, and the linked save file is not rewritten. A record that was not finished (some boxes filled in) is only cleared from the screen, the same as pressing **Esc**.

**Added in v1.3:** everything the phone version had that this one lacked: [camera scanning](#camera-scanning-both-versions) (off by default), [sending the log by email](#sending-the-log-by-email-both-versions) with a *Send* button, a *shared* tag and a **Not shared yet** filter, and [loading a template from the templates folder](#box-templates-both-versions). The two import-template buttons are now named **Import template file…** and **Export template**.

**Added in v1.2:** [import of the CSV files the phones send](#importing-files-both-versions), and import and export of [box templates](#box-templates-both-versions).

**Added in v1.1:** the *Add suffix* setting, and a fix for a scan being split across two boxes when the cursor was moved by the program in the middle of a scan.

## Phone version

**Open it:** [`https://jsavilisky.github.io/work-tools/cable-scan-log/programs/mobile/`](https://jsavilisky.github.io/work-tools/cable-scan-log/programs/mobile/) (the same address after every update), or scan the [QR code](#the-qr-code).

**File:** [`programs/mobile/Cable_Scan_Log_Mobile_v1.4.html`](programs/mobile/Cable_Scan_Log_Mobile_v1.4.html). The same page is also saved as [`programs/mobile/index.html`](programs/mobile/index.html), which is what that address opens.

**Added in v1.4 (phone):** a **Refresh** icon in the header, beside **Send**, and **the Tabby Technologies look** (a slate header with the logo, teal buttons, a new Home screen icon). **Refresh never deletes data.** On *Scan* it empties the boxes and puts the cursor in the first one; on *Records* it puts the filters back to *Today* and clears the search; on *Settings* it just draws the screen again. It then says "Refreshed. Your saved records are untouched." Records, your name, settings and the activity log are not changed. The name of the person using the phone moved into the line under the title (tap it to change it). Home screen icons made before v1.4 keep their old picture until you add the app again; the records stay either way.

**Added in v1.3:** [import of CSV files](#importing-files-both-versions) (the ones other phones or the desktop version send), **Import template file…** under [box templates](#box-templates-both-versions), and the Records filters *This week* and *Custom dates…*. Its own file name is new, but people no longer need it: the app is now opened from a [fixed address](#updating-the-app) that does not change (this is how it is handed out, not a change to the app, so it is still v1.3).

The app is that one page. Beside it in [`programs/mobile/`](programs/mobile/) are `index.html` (a copy of it), `manifest.webmanifest`, `sw.js` and `icon-*.png` (they let a phone keep an offline copy and add an icon to the Home screen when the app is on a web address) and the [`templates/`](programs/mobile/templates/) folder.

### Getting it onto each phone

**Use a web address. This is required on an iPhone or iPad.** When an `.html` file is opened from the Files app on an iPhone, iOS only shows a preview of the page. The preview does not run the page's program, so the app appears as a still picture and does nothing. (This is what was seen on a real iPhone.) Others report that iOS does not offer to open a saved `.html` file in Safari either. The same page works when it is opened from a web address.

**GitHub Pages is a free way to get a web address** for a public repository, with no server of your own:

1. In the repository on GitHub: **Settings → Pages**. Under the source, choose to deploy from the **main** branch, folder **/ (root)**, and save.
2. After a minute or two GitHub shows the site's address at the top of that page. The app is at that address followed by `/cable-scan-log/programs/mobile/` (with no file name). For this repository that is `https://jsavilisky.github.io/work-tools/cable-scan-log/programs/mobile/`.
3. Send that link to each phone (a text or email is fine), or let people scan the [QR code](#the-qr-code).

The page is public, because the repository is public: anyone with the link can open the app. The app holds no data. The scan records stay on each phone and never go to GitHub.

**On each phone:**

1. Open the link in **Safari** (iPhone, iPad) or **Chrome** (Android).
2. **Add it to the Home screen before the first scan.** iPhone: Share, then *Add to Home Screen*. Android: the ⋮ menu, then *Install app* (or the button in Settings). On an iPhone the Home screen icon keeps its own storage, separate from a Safari tab, so records scanned in a Safari tab are not seen by it. Pick one way and use it every time.
3. Open it from the Home screen, enter your name once, and type the **email address to send to** in Settings.
4. Open it once with a signal so the phone keeps a copy. Settings then shows *Offline mode: ready*, and the app opens with no signal. Load a [box template](#box-templates-both-versions) while you have a signal.

**Android: a saved file may also work** (not checked on a real phone). Save the `.html` file to the phone (Files or Downloads) and open it with Chrome. Box templates cannot load this way, and on some phones the share menu and the camera are not offered. The web address is the better way for everyone.

### The QR code

A QR code for the address is in [`qr/`](qr/):

| File | Use it for |
|---|---|
| [`Cable_Scan_Log_QR_Sheet.pdf`](qr/Cable_Scan_Log_QR_Sheet.pdf) | **Print this.** One page: the code, the address as text, and three steps each for iPhone/iPad and Android |
| [`Cable_Scan_Log_QR.png`](qr/Cable_Scan_Log_QR.png) | An email, a chat message, a slide or a sign |
| [`Cable_Scan_Log_QR.svg`](qr/Cable_Scan_Log_QR.svg) | A poster or label printed at any size |

**On a phone:** point the Camera app at the code and tap the link that appears. Open it in **Safari** (iPhone, iPad) or **Chrome** (Android) and then add it to the Home screen **before the first scan** (steps above). The code holds the folder address, so it never needs reprinting when the app is updated.

The code is made by [`tools/make_qr.py`](../tools/make_qr.py) (needs the `reportlab` and `Pillow` packages). Only if the web address ever changes (a renamed repository or account), edit `ADDRESS` at the top of that file, run it again, and commit the new files in `qr/`. Errors in the printout are tolerated up to about a quarter of the code (error correction level Q). When printed, keep a white border of at least four modules (the sheet does).

### Updating the app

**The address does not change.** [`programs/mobile/index.html`](programs/mobile/index.html) is a copy of the newest `Cable_Scan_Log_Mobile_v<n>.html`, and the folder address opens it. To release a new phone version:

1. Put the new `Cable_Scan_Log_Mobile_v<n>.html` in `programs/mobile/` (and remove the old one, if you like).
2. Run `py tools\make_downloads.py`. It copies the newest page to `index.html`, writes that version and a stamp of the page into `sw.js`, and rebuilds the downloads. (`py tools\make_downloads.py --check` only checks, and stops with an error if `index.html` or `sw.js` is out of step; run it before every commit.)
3. Commit `index.html`, `sw.js` and the downloads together with the new page, and update the front page's table.

The stamp matters. A phone only installs a new version when `sw.js` has changed, so a page that changes without it would not reach phones that already have the app; the release step always sets it.

**What a phone does:** it checks for a newer copy when the app is opened with a signal (the browser decides when; it may wait up to about a day between checks), and shows the new version **the next time the app is opened after that**. The records stay, because the address is the same. Everyone is moved to the new version at about the same time; there is no way to keep a phone on an old one, and nothing in the app announces an update. How soon real phones update has **not been checked**; the test asks the browser to check right away.

**Older addresses:** a link to `Cable_Scan_Log_Mobile_v<n>.html` still opens the app, and on a phone that already has the offline copy it opens the newest version. A phone that never opened the app opens that file itself, so keep an old file in the folder if links to it are still out there (the old versions are in [`retired/`](../retired/README.md); the retired desktop v1.3 has no `mobile/templates/` folder beside it, so its *Load template from the list* does not work there). Records belong to the browser or Home screen icon they were saved in and to its web address, so a Safari tab and a Home screen icon on an iPhone do not see each other's records, and **an iPhone icon made from an old address may be a different log from one made from the fixed address**. Send the log (or use Backup) before replacing an icon; v1.3 can import the CSV it sent. Moving to the fixed address in Safari or Chrome on a phone shows the same records as the old address, because they share one browser storage.

The box templates are in one folder shared by all versions.

### Scanning on the phone

- With the **on-screen keyboard** on (the default) you type in the box and tap **Next** (or the keyboard's Next/Return key). Number boxes open a number pad.
- With a Bluetooth scanner, turn the on-screen keyboard **off**. The boxes then ignore the keyboard but still take what the scanner types, and the program keeps a box selected for you.
- To use the phone's own camera instead, turn on [camera scanning](#camera-scanning-both-versions) in Settings.
- The big status bar at the top says what to scan next and turns amber if no box is selected.
- Screens: **Scan**, **Records** (filter, search, export, delete), **Settings**, **Help**.

## Importing files (both versions)

Either version can import the CSV file that the other one (or another phone) sends with its **Send** button. This is how records from several phones end up in one place, and how records can be put back after a phone lost its data. Save the file on the computer or phone (an email attachment can be saved to Files or Downloads), then:

1. **Records tab → Import files…** and pick one file, or several at once.
2. Read the preview. For each file it says who the records are from, and how many are **new**, how many were **already imported** and how many have a **problem** (with the row numbers and reasons). **Nothing is added until you click or tap Import.**
3. Columns are matched to the boxes **by name**. A column that is not one of the boxes is listed with a choice: **Add as a new box** (the default), **Put in the box…** (pick one), or **Skip this column**. Two columns cannot go into the same box.
4. Click or tap **Import**. The result says how many records went in, which boxes (and, on the desktop, names) were added, and how many repeated a cable ID or S/N.

What it does:

- **A file sent twice does not double up.** Each record in a Send file has a *Record ID*. It is kept on the imported record, so the same record is never added twice, whether it comes in the same file again, another file, a file the same program sent, or after a backup and restore. (If you delete an imported record and import its file again, it comes back, because its Record ID went with it.)
- Each record keeps the **date, time and person's name** from the file. On the desktop, new names are added to the *Scanning as* list.
- Values are imported **exactly as the file has them**. A suffix such as `m` was added when the record was scanned and is not added again.
- **Imported records count as already shared**, because they came from something that was sent. They are not in *Not shared yet*, and they keep their Record ID if they are sent again.
- **Repeated cable IDs or S/Ns are imported without asking**; the preview and the result only say how many there were.
- Records are put in date and time order with the ones already there.
- The import is written to the activity log (`PHONE FILES IMPORTED`) with the file names and counts.
- A file that cannot be imported is named with the reason, and the other files still go in. That includes a file with no *Record ID* column (so **the Excel export and the desktop's *Export CSV* cannot be imported**; use the file a **Send** button makes), an Excel workbook, an empty file and a file that is not from this program.
- A file that was opened and saved again in Excel is read where Excel changed the date or time (`12/7/2026`, `2:05 PM`), and files that use `;` or tab between columns are accepted. Excel may also have dropped leading zeros (`00123` becomes `123`); that cannot be undone, so import the file as it was sent.
- **There is no undo for an import.** Make a backup first if you want a way back (*Settings → Saving and backups*).

## Box templates (both versions)

A template sets up the scan boxes in one step, so every phone and the desktop use the same ones. The two versions read and write **the same template file**, so a template made on one loads on the other (see the [file format](programs/mobile/templates/README.md)). In **Settings → Box templates**:

- **Load template** shows the list from the [`templates`](programs/mobile/templates/) folder. Pick one to see the boxes it sets up, then **Use this template**. Techs can still rename, move, add or remove boxes afterwards, and Settings says when the boxes were changed after a template was loaded.
- **Import template file…** reads a template `.json` file from the device (made on the desktop or the phone), lists the boxes it sets up, and replaces the boxes after you confirm. It works with no web address.
- **Export template** saves the boxes as they are now in a `.json` file. It holds no records. To put it on the list, upload it to the `templates` folder on GitHub and add its name to `templates/index.json`.
- A template sets **only the boxes** (names, order, type, required, duplicate warning, keep value, strip prefix, add suffix, list choices). It never changes the person's name, the email address, the records or the other options.
- **Records are kept.** A template box with the same name as a current box takes it over, so its old records stay lined up. A removed box with that name comes back with its data. Current boxes with records that the template does not have stay in the saved files as extra columns. Nothing is deleted.
- **Load template needs a web address.** The list is read from the `templates` folder next to the app. On the phone the first time needs a signal, and after that the phone keeps the last list it saw. On the desktop the folder is `mobile/templates/` next to the desktop file, which is how it is laid out in this repository on GitHub Pages. A copy opened from a saved file cannot load the list and says so; **Import template file…** still works.
- **You make the templates.** Set the boxes up in the app, then **Export template**. The folder has a [how-to](programs/mobile/templates/README.md) with the file format. A sample, [`cable-scan.json`](programs/mobile/templates/cable-scan.json), has Cable ID, S/N, Fiber length (adds `m`) and Fiber count (adds `f`).
- **Mistakes are caught.** Every file is checked. A wrong one is explained in a sentence, or listed with its name and what to fix, and the others still work. Nothing is changed.

## Sending the log by email (both versions)

A web page cannot attach a file to an email by itself, and it cannot see inside the email app. So sending is a short, honest hand-off. Tap or click **Send** (top right) or **Send by email** on the Scan screen and choose what to send: *Not shared yet*, *Today's records* or *Everything*.

**If the device offers its share menu** (it needs a browser that supports it; phones usually do, computers vary), the screen shows one **Share by email** button. It opens the share menu with the log attached as a **CSV file**; pick Mail, Gmail, Outlook or any other email app.

**Otherwise**, the screen shows three steps:

1. **Save the file.** Saves the CSV on the device (the Downloads folder on a computer).
2. **Open the email.** Opens a new email in the email app with the address, subject and the first records in the body already filled in. Attach the saved file to it and send.
3. **I attached it and sent it.** Click or tap this when it is done. Only then are the records tagged **shared**, so the next send defaults to *Not shared yet*.

Notes:

- The **address** is filled in from Settings (*Sending by email* on the desktop). The email app may not obey the pre-filled parts; the Send screen also shows the address with a **Copy** button.
- *Shared* means "I said I sent it". The program cannot see whether the email was really sent, so check the email app's Sent folder. Nothing is deleted by sending. Records show a **shared** tag in the Records list on the desktop.
- **Email as text (no attachment)** puts the records in the body of the email instead. The body is cut off at roughly 1,800 characters, so a long list ends with a note that the rest is in the file.
- With no signal, the email app holds the message and sends it when the device is back online.
- The file has a **Record ID** column, so the other program can import it without doubling anything up (see [Importing files](#importing-files-both-versions)).
- The Records tab also has **Save Excel file** and **Save CSV** (phone: use *Save to Files* on an iPhone if the share menu opens, otherwise it just downloads) or **Export Excel** and **Export CSV** (desktop).
- Each send step is written to the activity log (`SEND FILE SAVED`, `SEND EMAIL OPENED`, `SHARED`, `EMAIL AS TEXT`).

## Camera scanning (both versions)

**Off by default.** Turn it on in **Settings → Camera scanning** (*Options* on the desktop). A **Scan with camera** button then appears on the Scan screen. On the desktop it uses a webcam or a camera on the computer; the keyboard and USB or Bluetooth scanners keep working.

1. Tap or click **Scan with camera**. The browser asks for permission to use the camera the first time.
2. The screen says which box it is filling (*Scan Cable ID*, then *Scan S/N* and so on). Hold the barcode in the middle of the screen, along the red line.
3. Each barcode fills the next box and shows what it read. After the last box the record saves, the camera closes, and the boxes clear. A number box that gets letters is rejected with a message, and the camera keeps waiting for the right label.
4. **Close camera** (or **Esc** on the desktop) stops it at any time. It also stops if you switch apps or tabs. The torch button appears where the camera allows it.

What it reads:

- **Everywhere:** **Code 128** (all three types) and **Code 39**, with a reader built into the page. It needs no download and no internet.
- **Also where the browser offers it** (Chrome on Android, and Chrome or Edge on some computers): QR codes, EAN and the other types that browser's own barcode reader supports. Settings lists them.
- **iPhones and iPads:** Safari has no built-in barcode reader, so only Code 128 and Code 39 are read. **QR codes are not read on an iPhone.**

Two safeguards: a code has to be seen twice before it counts, and the same label held in front of the camera is taken once, not into every box.

Limits: a **blurry, out-of-focus or very small** barcode will not read (the reader would rather read nothing than read wrong); glare and curved labels make it harder; and the camera may not be offered at all when a page is opened from a saved file in some browsers, in which case Settings says so. A hardware scanner is faster and more reliable for heavy use.

## Using a Bluetooth scanner

- Pair the scanner in the phone's Bluetooth settings and put it in **keyboard (HID)** mode. Make it send **Enter** after each scan.
- On **Android**, turn the app's *On-screen keyboard* option off so the keyboard stops opening. On iPhones and iPads, the on-screen keyboard normally hides while a hardware keyboard is connected.
- Keep a box selected (teal outline). If scans go nowhere, tap the box.

## The columns in the saved files

The CSV that a **Send** button makes (on the phone or the desktop) is `Date, Time, Operator, <your scan boxes in order>, <removed boxes that still have data>, Record ID`. The Excel files, and the desktop's **Export CSV** button, leave out *Record ID*: they are for reading, not for importing. A box that was removed in Settings, or left out by a template, still appears as a column after the boxes, under its own name, for records that have data in it, so nothing is lost. The *Record ID* is a unique code for each record. Both versions use it when importing, so a file sent twice is not added twice, and a record keeps the same ID when it is imported somewhere else and sent on.

## Limits and known issues

- **Not tested on a real iPhone or Android phone with the web address, or with a real webcam or share menu on a computer.** All automated testing used Chromium on a computer, pretending to be an iPhone 13 and a Pixel 7, with a stand-in share menu and a video file playing as the camera. See [Testing](#testing). The one real-phone finding so far: opening the saved `.html` file on an iPhone shows a still picture (see [Getting it onto each phone](#getting-it-onto-each-phone)). Try one iPhone and one Android phone on the web address before handing it out.
- **The app's offline copy, updates and templates have not been tried on GitHub Pages.** Everything was tested on a local web server (which was set to let browsers keep files for 10 minutes, as GitHub Pages does). The fixed address only exists once this change is merged and Pages has rebuilt the site (a minute or two): open it once to check. The offline copy and the templates folder depend on the files being served from the same folder, which they are in this repository.
- **Updates and the QR code on real phones are unchecked.** How soon an iPhone or Android phone notices a new version, whether the Home screen icon made from the fixed address keeps the app offline, and whether a real phone camera reads the printed code have not been seen. The code was read back by a computer program from the PNG, a 150 dpi picture of the PDF, the SVG, and a small, blurred, tilted, noisy copy. Try it on one iPhone and one Android phone before printing a pile.
- **No update notice and no way to hold a phone back.** The new version simply appears the next time the app is opened after the phone has fetched it, for everyone at once.
- **Camera and share menu** are more likely to work on the web address (https), but they have not been seen on a real phone. On the desktop version they have not been seen on a real webcam or a real computer share menu either; if either is missing, the screen says so and the keyboard, a scanner and the three-step email still work.
- **Shared does not mean delivered.** See above.
- **Records live in the phone's browser**, for one web address. Clearing Safari or Chrome website data, or using a private tab, loses them. Send often and keep a backup. iPhones may also remove website data for sites not used for a while. The page asks the browser to protect its storage, and Settings says whether it did.
- **Every page on the same GitHub Pages address shares one browser storage.** The app keeps its records under its own name, so other pages do not collide, but any other page on that address could read them. Only an issue if other pages are added there.
- **No automatic sync.** Nothing is sent by itself, and there is no server.
- **QR and non-Code-128/39 barcodes** are read only where the browser has its own barcode reader (Chrome on Android, and some computers).
- **Vibrate** works on Android only.
- **Records tab** shows the newest 200 matches on the phone. Saving or sending always includes all of them.
- **Desktop version:** the *linked save file* needs Chrome or Edge, and the file cannot be written if the browser has lost permission (click **Reconnect**).
- **Data is separate** between the desktop and phone versions (until you import a CSV that one sent into the other), and between different web addresses, copies or browsers on the same phone. Nothing moves by itself.
- **Importing files:** only the `.csv` from a **Send** button works. There is no undo for an import, and a record imported from a file has its Record ID only while the record exists. Only month-first (US) dates are read when Excel rewrote a date, apart from an obvious day-first date.
- **Imported records count as shared.** A record imported from a file is treated as already sent. If you want to send it again, choose *Everything*.
- **Load template on the desktop** needs the app opened from a web address with the `mobile/templates` folder next to it. From a saved file use **Import template file…**.

## Testing

All of these run in Chromium from a computer. None of them replaces trying real phones.

**Phone screens and sending** ([`tests/t_mobile.js`](tests/t_mobile.js)): runs the app emulating an **iPhone 13** and a **Pixel 7**.

- the name prompt, locked boxes, scanning by keyboard and by the **Next** buttons, bad numbers, suffixes, duplicate warning (cancel and save anyway);
- layout: no sideways scrolling on any screen, 16 px or larger inputs (stops iPhone zoom), tap targets at least 40 px, number pad for number boxes, and the bottom bar hiding while the keyboard is open;
- **share menu:** the file, its type, subject and message go to a **stand-in share menu**; records are marked shared only after it succeeds; cancelling leaves them not shared; an error or a browser with no share menu falls back to the three steps;
- **the three steps:** save, open email (the pre-filled `mailto:` link is checked), then confirm, and only then marked shared; the activity log records each step;
- the Excel file opens with real dates, times and numbers, and the CSV starts with the byte-order mark Excel needs;
- Records filter, search and delete; backup and restore; removing a box keeps its data in exports;
- the page opened **straight from its file** (`file://`) on an emulated Pixel 7: scanning, saving, the Send screen and the status line. It also notes that Chromium opens a local file as a secure page but has no share menu there.

**Box templates** ([`tests/t_templates.js`](tests/t_templates.js)): starts its own small web server for the app folder and opens the app from it.

- the checker accepts the sample and refuses 15 kinds of mistake (wrong format or version, missing name, no boxes, too many boxes, misspelled setting, duplicate names, bad type, a text where true/false is needed, list without choices, suffix on a list, choices on a text box, a semicolon in a choice, too-long values, blank names) with a sentence that says what to fix; keys starting with `_` are ignored;
- the list shows name and boxes; Cancel changes nothing; applying sets the boxes, suffixes and the "from the template" line, and logs it; the next scan saves `1500m` and `12f`;
- boxes with the same name keep their old data lined up; a different template keeps the other old boxes as columns, loses no record and reuses no id; going back to the first template brings its boxes back with their data and leaves no two columns with the same name;
- "changed by hand since" shows after an edit and after a reload;
- a broken file, a misspelled setting, an unsafe file name (`../secret.json`) and a missing file are each named in the list with the reason while the good template still loads; no list, a broken list, a wrong-shaped list and an empty list give plain messages;
- half-typed values trigger a "will be cleared" warning;
- **Export template**: right file name, one box per line, passes the checker, an empty name is refused, the next steps are shown, and loading the exported file on a fresh phone gives identical boxes;
- a saved-file copy explains why it cannot load templates;
- **offline after one visit:** with the network switched off the list and the template still load from the phone;
- a phone with **v1.1 records and settings** opens the newest version with all of them kept;
- the screens fit an iPhone-sized window.

**Fixed address and QR code** ([`tests/t_fixed.js`](tests/t_fixed.js), [`tests/t_qr.py`](tests/t_qr.py)): `t_fixed.js` serves a copy of the phone folder from a small web server that tells browsers to keep every file for 10 minutes (like GitHub Pages) and uses the real service worker.

- the folder address opens the app, the offline copy is ready, and the manifest starts at that address;
- after one visit it opens with the network off from the folder address, from `index.html` and from the versioned address, scanning works offline, and all three show the same records;
- a **new version put at the same address** (v9.9 in the test) reaches a phone that had the current version, the old offline copy is removed, and the 2 records are still there;
- a page changed **without a new version number** still arrives when the release step has changed the stamp in `sw.js`, and, as a control, does **not** arrive when it has not;
- the versioned address opens the newest app, online and offline, on a phone that has the offline copy; records scanned at the versioned address are there at the folder address;
- the release step (in a copy of the repository): picks v1.10 as newer than v1.9, sets the version and stamp, can be run twice with no change, and `--check` stops with a message after a hand-edited `index.html` or a manifest that starts anywhere but the folder address; the real repository passes `--check`; no download is made from `index.html`.

`t_qr.py` reads the PNG (also at a quarter size and with extra white around it), a 150 dpi picture of the PDF sheet (one page, with the address printed as text) and the SVG back with OpenCV, checks that each gives the exact address, and checks that both READMEs show the same address.

**Refresh buttons** ([`tests/t_refresh.js`](tests/t_refresh.js)): fills in boxes on the desktop and on an iPhone 13, presses Refresh on every screen that has one, and checks that the boxes are empty and that the records, the names, the settings and the activity log are **exactly** the same as before (compared as whole saved data, not just counts). It also checks the Records filters and the Settings name box, that scanning still works afterwards, and that the records survive a reload.

**Camera** ([`tests/t_camera.js`](tests/t_camera.js)): Chromium plays a video of four barcode labels as if it were the phone's camera, and the page is opened from its file.

- the camera is **off by default** (button hidden, setting off);
- the four labels fill Cable ID, S/N, Fiber length and Fiber count in order, and the record saves (about 13 seconds from the first frame in the test video, which shows each label for 2 seconds with gaps);
- the camera closes, is released, and the keyboard is not forced open afterwards; **Close camera** stops the camera;
- with a stand-in of Chrome on Android's barcode reader: QR text is read, the same label is taken once and read again only after looking away, and a non-number is refused for a number box;
- camera permission refused, and a browser with no camera at all, both give a clear message; the iPhone-sized screen has no sideways scroll.

**Barcode reader** ([`tests/t_decoder.js`](tests/t_decoder.js), with [`make_barcodes.py`](tests/make_barcodes.py), [`stress_random.py`](tests/stress_random.py), [`stress_negative.py`](tests/stress_negative.py)): feeds pictures to the page's own reader, the same code the camera uses.

- 24 hand-made cases: Code 128 and Code 39 with letters, digits, mixed case and long values, plus noise, blur, low contrast, tilt, upside down, sideways, uneven light, small size and off-centre; four of them (blank, noise, random bars, a bad checksum) must read as nothing. **24 of 24** correct;
- 300 random barcodes with heavier noise, blur and tilt: **267 read correctly, 0 read wrongly**, and the 33 misses were all no-read, mostly very blurry pictures;
- 200 pictures with no barcode (random bars, text, fences, grids, noise): **200 of 200 read as nothing**.

The code tables were checked against an independent barcode library (ReportLab), which also drew the test pictures.

**What was not tested:** a real iPhone or Android phone running the app from a web address, GitHub Pages itself (so also the fixed address there, and how soon real phones notice a new version), a real phone camera reading the printed QR code, a real phone camera (focus, glare, motion blur), the real share menu and the real Mail or Gmail apps, whether the `mailto:` link opens an email app (the test browser has none), a Bluetooth scanner paired to a phone, Home screen installs, and a real weak-signal connection.

**Desktop version** ([`tests/t_desktop.js`](tests/t_desktop.js)): opens the desktop page from its file in Chromium. The phone files it imports are **made by the real phone app** (an emulated iPhone 13 using its own Send button), so the two programs are tested against each other.

- **Import:** a first import of 3 records (values, dates, times, names, a comma and quotes inside a value, the activity-log line, the Records tab, the name list); the same file again, after a reload, under another file name, and together with other files (nothing doubled); two files at once; unmatched columns as new boxes, put in a chosen box, skipped, and two columns into one box (refused); a repeat of a cable ID counted but imported; the Excel export of imported records;
- **Odd files:** a missing Record ID, a bad date, a bad time, an empty row, a short row, a Record ID twice in one file, Excel-style dates and times (`12/8/2026`, `2:05 PM`, `12 AM`, two-digit years, day-first), a line break and a comma inside quotes, a byte-order mark, `;`, tab, LF and CR files, a `sep=` line, differently capitalised headers;
- **Files that cannot be imported** are named with a reason while the good file in the same import still goes in: the desktop's own CSV, an empty file, a file not from the phone app, a missing Date column, an Excel workbook;
- the CSV reader against **400 random files** (commas, quotes, line breaks, byte-order mark, both line endings) with the exact cells back each time, and a **6,000-record** file (about 0.2 s to preview and 0.15 s to import in the test);
- Record IDs kept through **backup and restore**; deleting an imported record and importing again; data saved by v1.1 opens, scans and imports in the newest version;
- **Templates:** export (file name, contents, passes the phone's checker, next steps shown); importing both sample templates; boxes with the same name keep their data; other boxes kept as extra columns; going back revives them with no repeated column names; "changed by hand since"; six kinds of bad file explained, each changing nothing; Cancel changing nothing; the template line kept after a reload and in a backup;
- **both ways:** a template made on the desktop (with a list, a suffix and a prefix) loads on the phone with identical boxes, and a template exported on the phone loads on the desktop with identical boxes;
- the import window stays inside the screen at 1280×800 and 1024×620, and ordinary scanning, the duplicate warning and undo still work.

Not tested: a file from a real phone's email app, a file saved again by a real Excel, the *linked save file* (the browser's file picker cannot be driven by the test), Edge, Safari.

**Both versions together** ([`tests/t_parity.js`](tests/t_parity.js)): serves the repository folder and opens both programs. The files it uses are made by the real programs through their own **Send** buttons (a stand-in share menu catches the file), so each program is tested against the other.

- **Phone imports files:** a CSV sent by the desktop (2 records) and one sent by another phone (3 records, with a comma and quotes inside a value): values, dates, times and names exact; each record's Record ID kept as its id; marked shared and left out of *Not shared yet*; a repeat of a cable ID counted; the same file again, and after a reload, adds nothing; the phone's next **Send** carries every Record ID unchanged;
- **Phone odd files:** unmatched columns as a new box, skipped, and two columns into one box (refused with the reason); bad rows named by row number; Excel-style dates and PM times; four kinds of file refused with a reason (no Record ID, empty, not from this program, an Excel workbook) and nothing added; the import window on a 360×560 phone keeps its button in view with no sideways scroll;
- **Phone template file:** a template exported by the desktop loads on the phone (preview, Cancel changes nothing, apply, kept after a reload); four kinds of bad file are explained and change nothing;
- **Phone Records filters:** *This week* (Monday to today) and *Custom dates…* (both dates, and a From date only) show the right records;
- **Desktop camera:** off by default; on, it reads the fake-camera video into four boxes and saves under the chosen name; Esc and **Close camera** release the camera; keyboard scanning still works afterwards; turning it off hides the button and is kept after a reload; with a stand-in for Chrome's barcode reader, QR text is read, the same label is taken once, and a non-number is refused; camera blocked and no camera at all give plain messages;
- **Desktop send:** the header **Send** button and the Scan-tab card; the share menu gets a CSV with a Record ID column; records are tagged *shared*; *Not shared yet* follows; Cancel keeps them unshared; a failing share menu falls back to the three steps, which have to be done in order and reset when the choice changes; the pre-filled email link and its length cap; *Email as text*; the activity log; imported records are not *Not shared yet* and keep their Record IDs when sent;
- **Desktop templates:** *Load template* from a web address lists, confirms and applies the two sample templates; from a saved file it explains why it cannot and points to *Import template file…*;
- **Upgrade:** data saved by v1.2 opens in the newest version; imported records count as shared, the computer's own do not;
- **Same result in both programs:** three files (two real ones and one with Excel-style dates) imported into each program give identical boxes, identical records (date, time, name and every value) and identical preview counts; the same template file gives identical boxes (type, required, duplicate warning, keep value, prefix, suffix, choices); a template written by the phone loads on the desktop with identical boxes.

The barcode reader test ([`t_decoder.js`](tests/t_decoder.js)) was also run on the **desktop** page: it gives the same answer as the phone page on every one of the 27 + 300 + 200 pictures.

**To run the tests yourself:** install Playwright (`npm i -g playwright`) and have Chrome installed (the tests use `/usr/bin/google-chrome`; change `executablePath` at the top of each script if yours is elsewhere), then from the repository folder:

```
python3 cable-scan-log/tests/make_barcodes.py                       # test pictures and video, written to the temp folder
node cable-scan-log/tests/t_decoder.js                              # reader on the 24 hand-made cases
node cable-scan-log/tests/t_camera.js                               # fake camera, end to end
node cable-scan-log/tests/t_templates.js                            # box templates (starts its own server)
node cable-scan-log/tests/t_refresh.js                            # the Refresh buttons: boxes cleared, records never touched
node cable-scan-log/tests/t_desktop.js                              # desktop: import of phone files, templates
node cable-scan-log/tests/t_parity.js                               # both together: import, camera, send, templates (starts its own server; needs the camera video)
node cable-scan-log/tests/t_fixed.js                                # the fixed address: first visit, offline, updates, release step (starts its own server)
python3 cable-scan-log/tests/t_qr.py                                # reads the QR files back (needs cv2, numpy, pdftoppm; ImageMagick for the SVG)
python3 tools/make_downloads.py --check                              # the fixed address is in step with the newest phone page
python3 -m http.server 8765 --directory cable-scan-log/programs/mobile &
node cable-scan-log/tests/t_mobile.js                               # phone screens and sending
python3 cable-scan-log/tests/stress_random.py && node cable-scan-log/tests/t_decoder.js /tmp/csl-random
python3 cable-scan-log/tests/stress_negative.py && node cable-scan-log/tests/t_decoder.js /tmp/csl-negative
```

The test pictures and the camera video are made on the fly and are not stored in the repository (the video alone is over 100 MB). The tests find whichever app version is in `programs` and `programs/mobile`.

## Repository layout

```
cable-scan-log/
  README.md
  CHANGELOG.md
  programs/
    Cable_Scan_Log_v1.4.html            desktop version
    index.html                          a copy of the newest desktop version (what the permanent web address opens)
    mobile/
      Cable_Scan_Log_Mobile_v1.4.html   phone version (the whole app)
      index.html                        a copy of the newest phone version (what the fixed address opens)
      manifest.webmanifest              install details (used on a web address)
      sw.js                             offline copy (used on a web address)
      icon-180.png, icon-192.png, icon-512.png
      templates/
        README.md                       how to add and write templates
        index.json                      the list of templates
        cable-scan.json                 sample template
        cid-sn-p-conntype.json          sample template (cable ID, S/N, part number, connector type)
  qr/
    Cable_Scan_Log_QR_Sheet.pdf         printable page with the code and steps
    Cable_Scan_Log_QR.png, .svg         the code for the fixed address
  tests/
    t_mobile.js                         phone screens and sending
    t_refresh.js                        the Refresh buttons: boxes cleared, records never touched
    t_templates.js                      box templates (phone)
    t_desktop.js                        desktop: import of phone files, templates
    t_parity.js                         both versions together: import, camera, send, templates, same results
    t_fixed.js                          the fixed address: first visit, offline, updates, release step
    t_qr.py                             reads the QR files back
    t_camera.js                         camera, end to end
    t_decoder.js                        barcode reader on pictures
    make_barcodes.py                    makes the test pictures and the camera video
    stress_random.py                    300 harder barcodes
    stress_negative.py                  200 pictures with no barcode
```

Downloads for the front page, and the fixed address (`index.html` and `sw.js`), are rebuilt by `tools/make_downloads.py`. The QR files are made by `tools/make_qr.py`.

## Ideas for later

Not built, and not started until asked for:

- **Undo an import** (in either version).
- **Import the phone's Excel file** (it has no *Record ID* today, so it cannot be told apart from records already imported).
- **QR codes on iPhones** (a built-in QR reader, since Safari has none).
- **Sync to a server** (a container on an on-site server), with a write-only drop box in the cloud for people off site. Needs somewhere to host it.
