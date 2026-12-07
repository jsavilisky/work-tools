# Cable Scan Log

**Just want to download?** Go to the [front page](../README.md).

A barcode-scanner entry log for the cables people worked on. Scan the cable ID, the serial number, the fiber length and the fiber count; each scan fills the next box, and when the last box is filled the record saves itself and the boxes clear for the next cable. The date, time and the person's name are added automatically.

There are two programs. Each is **a single `.html` file**.

| Program | Version | For | What it does |
|---|---|---|---|
| [Cable Scan Log](#desktop-version) | **v1.1** | One shared Windows or Mac computer, with a USB or Bluetooth scanner | Everyone at one station picks their name and scans. Saves in the browser, optionally also to a CSV file on the computer. Exports Excel or CSV. |
| [Cable Scan Log Mobile](#phone-version) | **v1.2** | iPhones, iPads and Android phones, each person on their own device | The same log on a phone. Scan with a Bluetooth scanner or, if turned on, the phone's **camera**. **Box templates** set up the boxes in one tap. Sends the log by email in a few taps. Works with no signal. **On an iPhone it has to be opened from a web address** (see [below](#getting-it-onto-each-phone)). |

The programs are in [`programs/`](programs/). The version is in the file name, the page title, the page header and the top of every log file.

**The two versions do not share data.** Each keeps its own records in its own browser. There is no import of phone files into the desktop version yet (see [Ideas for later](#ideas-for-later)); today the phone's CSV opens in Excel and can be pasted into the main sheet.

---

## Contents

- [What the two versions have in common](#what-the-two-versions-have-in-common)
- [Desktop version](#desktop-version)
- [Phone version](#phone-version)
- [Box templates (phone version)](#box-templates-phone-version)
- [Sending the log by email (phone version)](#sending-the-log-by-email-phone-version)
- [Camera scanning (phone version)](#camera-scanning-phone-version)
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
- **Beeps** (sound can be turned off). The phone version can also vibrate on Android.
- **Excel and CSV export.** Dates and times are real Excel date and time values, number boxes are real numbers, and values with a suffix (`1500m`) are text. CSV opens in Excel with the right characters.
- **Full backup** to a `.json` file, **restore** from one, and a downloadable **activity log**.
- **Version number** shown on screen and written at the top of the logs.

## Desktop version

**File:** [`programs/Cable_Scan_Log_v1.1.html`](programs/Cable_Scan_Log_v1.1.html)

1. Copy the file to the computer and double-click it. It opens in Chrome or Edge.
2. Pick your name from the list at the top, or **+ Add name**. The scan boxes stay locked until a name is picked, so every record carries a person.
3. Click in the first box and scan. The cursor jumps to the next empty box. After the last required box, the record saves, beeps and clears. **F2** saves by hand, **Esc** clears the boxes.
4. The right side of the page has a how-to panel, and a Records tab lists, filters, exports and deletes records.

The scanner must be in **keyboard (HID) mode** and send **Enter** after each scan (a Tab also works).

**Where records live.** Every scan is saved in the browser right away. For a second copy, go to **Settings → Saving and backups → Link a save file**, pick a place once, and every scan rewrites that CSV (Chrome or Edge only; after a browser restart click **Reconnect** once). Do not clear the browser's site data for this file.

**Added in v1.1:** the *Add suffix* setting, and a fix for a scan being split across two boxes when the cursor was moved by the program in the middle of a scan.

## Phone version

**File:** [`programs/mobile/Cable_Scan_Log_Mobile_v1.2.html`](programs/mobile/Cable_Scan_Log_Mobile_v1.2.html)

The app is that one file. Beside it in [`programs/mobile/`](programs/mobile/) are `manifest.webmanifest`, `sw.js` and `icon-*.png` (they let a phone keep an offline copy and add an icon to the Home screen when the app is on a web address) and the [`templates/`](programs/mobile/templates/) folder.

### Getting it onto each phone

**Use a web address. This is required on an iPhone or iPad.** When an `.html` file is opened from the Files app on an iPhone, iOS only shows a preview of the page. The preview does not run the page's program, so the app appears as a still picture and does nothing. (This is what was seen on a real iPhone.) Others report that iOS does not offer to open a saved `.html` file in Safari either. The same page works when it is opened from a web address.

**GitHub Pages is a free way to get a web address** for a public repository, with no server of your own:

1. In the repository on GitHub: **Settings → Pages**. Under the source, choose to deploy from the **main** branch, folder **/ (root)**, and save.
2. After a minute or two GitHub shows the site's address at the top of that page. The app is at that address followed by `/cable-scan-log/programs/mobile/Cable_Scan_Log_Mobile_v1.2.html`. For this repository that should be `https://jsavilisky.github.io/work-tools/cable-scan-log/programs/mobile/Cable_Scan_Log_Mobile_v1.2.html`.
3. Send that link to each phone (a text or email is fine).

The page is public, because the repository is public: anyone with the link can open the app. The app holds no data. The scan records stay on each phone and never go to GitHub.

**On each phone:**

1. Open the link in **Safari** (iPhone, iPad) or **Chrome** (Android).
2. **Add it to the Home screen before the first scan.** iPhone: Share, then *Add to Home Screen*. Android: the ⋮ menu, then *Install app* (or the button in Settings). On an iPhone the Home screen icon keeps its own storage, separate from a Safari tab, so records scanned in a Safari tab are not seen by it. Pick one way and use it every time.
3. Open it from the Home screen, enter your name once, and type the **email address to send to** in Settings.
4. Open it once with a signal so the phone keeps a copy. Settings then shows *Offline mode: ready*, and the app opens with no signal. Load a [box template](#box-templates-phone-version) while you have a signal.

**Android: a saved file may also work** (not checked on a real phone). Save the `.html` file to the phone (Files or Downloads) and open it with Chrome. Box templates cannot load this way, and on some phones the share menu and the camera are not offered. The web address is the better way for everyone.

### Updating the app

Each version has its own file name, so a new version has a new address. The old address keeps working but does not change. Send the new link, and have people add it to the Home screen again. **Records belong to the icon or browser they were saved in, and on an iPhone a new Home screen icon may start with an empty log.** Send the log (or use Backup) before switching. The box templates are in one folder shared by all versions. If you want one fixed address that always opens the newest version, that is a small change that has not been made.

### Scanning on the phone

- With the **on-screen keyboard** on (the default) you type in the box and tap **Next** (or the keyboard's Next/Return key). Number boxes open a number pad.
- With a Bluetooth scanner, turn the on-screen keyboard **off**. The boxes then ignore the keyboard but still take what the scanner types, and the program keeps a box selected for you.
- To use the phone's own camera instead, turn on [camera scanning](#camera-scanning-phone-version) in Settings.
- The big status bar at the top says what to scan next and turns amber if no box is selected.
- Screens: **Scan**, **Records** (filter, search, export, delete), **Settings**, **Help**.

## Box templates (phone version)

A template sets up the scan boxes in one tap, so every phone uses the same ones. **Settings → Box templates → Load template** shows the list. Tap one to see the boxes it sets up, then **Use this template**. Techs can still rename, move, add or remove boxes afterwards, and Settings says when the boxes were changed after a template was loaded.

- A template sets **only the boxes** (names, order, type, required, duplicate warning, keep value, strip prefix, add suffix, list choices). It never changes the person's name, the email address, the records or the other options.
- **Records are kept.** A template box with the same name as a current box takes it over, so its old records stay lined up. Current boxes with records that the template does not have stay in the saved files as extra columns. Nothing is deleted.
- **Needs a web address.** The templates are files in [`programs/mobile/templates/`](programs/mobile/templates/) and are read from the app's own address. The first time needs a signal; after that the phone keeps the last list it saw and it opens with no signal. A saved-file copy cannot load them.
- **You make the templates.** Set the boxes up in the app, then **Export template**, upload the file to the `templates` folder on GitHub and add its name to `templates/index.json`. The folder has a [how-to](programs/mobile/templates/README.md) with the file format. A sample, [`cable-scan.json`](programs/mobile/templates/cable-scan.json), has Cable ID, S/N, Fiber length (adds `m`) and Fiber count (adds `f`).
- **Mistakes are caught.** Every file is checked. A wrong one is listed with its name and a plain sentence on what to fix, and the others still work.

## Sending the log by email (phone version)

A web page cannot attach a file to an email by itself, and it cannot see inside the email app. So sending is a short, honest hand-off. Tap **Send** (top right) or **Send by email** on the Scan screen and choose what to send: *Not shared yet*, *Today's records* or *Everything*.

**If the phone offers its share menu** (it needs an https page and a browser that supports it), the screen shows one **Share by email** button. It opens the share menu with the log attached as a **CSV file**; pick Mail, Gmail, Outlook or any other email app.

**Otherwise**, the screen shows three steps:

1. **Save the file.** Saves the CSV on the phone.
2. **Open the email.** Opens a new email in the phone's email app with the address, subject and the first records in the body already filled in. Attach the saved file to it and send.
3. **I attached it and sent it.** Tap this when it is done. Only then are the records tagged **shared**, so the next send defaults to *Not shared yet*.

Notes:

- The **address** is filled in from Settings. The phone's email app may not obey the pre-filled parts; the Send screen also shows the address with a **Copy** button.
- *Shared* means "I said I sent it". The app cannot see whether the email was really sent, so check the email app's Sent folder. Nothing is deleted by sending.
- **Email as text (no attachment)** puts the records in the body of the email instead. The body is cut off at roughly 1,800 characters, so a long list ends with a note that the rest is in the file.
- With no signal, the email app holds the message and sends it when the phone is back online.
- The Records tab also has **Save Excel file** and **Save CSV** (use *Save to Files* on an iPhone if the share menu opens, otherwise it just downloads).
- Each send step is written to the activity log (`SEND FILE SAVED`, `SEND EMAIL OPENED`, `SHARED`, `EMAIL AS TEXT`).

## Camera scanning (phone version)

**Off by default.** Turn it on in **Settings → Camera scanning**. A **Scan with camera** button then appears on the Scan screen.

1. Tap **Scan with camera**. The phone asks for permission to use the camera the first time.
2. The screen says which box it is filling (*Scan Cable ID*, then *Scan S/N* and so on). Hold the barcode in the middle of the screen, along the red line.
3. Each barcode fills the next box and shows what it read. After the last box the record saves, the camera closes, and the boxes clear. A number box that gets letters is rejected with a message, and the camera keeps waiting for the right label.
4. **Close camera** stops it at any time. It also stops if you switch apps. The torch button appears where the phone allows it.

What it reads:

- **Everywhere:** **Code 128** (all three types) and **Code 39**, with a reader built into the page. It needs no download and no internet.
- **Also where the browser offers it** (Chrome on Android): QR codes, EAN and the other types that browser's own barcode reader supports. Settings lists them.
- **iPhones and iPads:** Safari has no built-in barcode reader, so only Code 128 and Code 39 are read. **QR codes are not read on an iPhone.**

Two safeguards: a code has to be seen twice before it counts, and the same label held in front of the camera is taken once, not into every box.

Limits: a **blurry, out-of-focus or very small** barcode will not read (the reader would rather read nothing than read wrong); glare and curved labels make it harder; and the camera may not be offered at all when a page is opened from a saved file on some phones, in which case Settings says so. A Bluetooth scanner is faster and more reliable for heavy use.

## Using a Bluetooth scanner

- Pair the scanner in the phone's Bluetooth settings and put it in **keyboard (HID)** mode. Make it send **Enter** after each scan.
- On **Android**, turn the app's *On-screen keyboard* option off so the keyboard stops opening. On iPhones and iPads, the on-screen keyboard normally hides while a hardware keyboard is connected.
- Keep a box selected (blue outline). If scans go nowhere, tap the box.

## The columns in the saved files

`Date, Time, Operator, <your scan boxes in order>, Record ID` in the CSV (the phone Excel file leaves out *Record ID*). A box that was removed in Settings, or left out by a template, still appears as a column at the end, under its own name, for records that have data in it, so nothing is lost. The *Record ID* is a unique code for each record, so files from several phones can be told apart and later merged.

## Limits and known issues

- **Not tested on a real iPhone or Android phone with the web address.** All automated testing used Chromium on a computer, pretending to be an iPhone 13 and a Pixel 7. See [Testing](#testing). The one real-phone finding so far: opening the saved `.html` file on an iPhone shows a still picture (see [Getting it onto each phone](#getting-it-onto-each-phone)). Try one iPhone and one Android phone on the web address before handing it out.
- **GitHub Pages has not been tried with this app.** Everything was tested on a local web server. The app's offline copy and the templates folder depend on the files being served from the same folder, which they are in this repository.
- **Camera and share menu** are more likely to work on the web address (https), but they have not been seen on a real phone.
- **Shared does not mean delivered.** See above.
- **Records live in the phone's browser**, for one web address. Clearing Safari or Chrome website data, or using a private tab, loses them. Send often and keep a backup. iPhones may also remove website data for sites not used for a while. The page asks the browser to protect its storage, and Settings says whether it did.
- **Every page on the same GitHub Pages address shares one browser storage.** The app keeps its records under its own name, so other pages do not collide, but any other page on that address could read them. Only an issue if other pages are added there.
- **No automatic sync.** Nothing is sent by itself, and there is no server.
- **QR and non-Code-128/39 barcodes** are read only where the browser has its own barcode reader (Chrome on Android).
- **Vibrate** works on Android only.
- **Records tab** shows the newest 200 matches. Saving or sending always includes all of them.
- **Desktop version:** the *linked save file* needs Chrome or Edge, and the file cannot be written if the browser has lost permission (click **Reconnect**).
- **Data is separate** between the desktop and phone versions, and between different web addresses, copies or browsers on the same phone.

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
- a phone with **v1.1 records and settings** opens v1.2 with all of them kept;
- the screens fit an iPhone-sized window.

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

**What was not tested:** a real iPhone or Android phone running the app from a web address, GitHub Pages itself, a real phone camera (focus, glare, motion blur), the real share menu and the real Mail or Gmail apps, whether the `mailto:` link opens an email app (the test browser has none), a Bluetooth scanner paired to a phone, Home screen installs, and a real weak-signal connection.

**Desktop version:** tested during development with Chromium (scanning, suffixes, duplicates, exports opened in Excel-compatible readers, upgrade from v1.0 with data kept). Those scripts are not in this repository because they point at files on the build machine.

**To run the tests yourself:** install Playwright (`npm i -g playwright`) and have Chrome installed (the tests use `/usr/bin/google-chrome`; change `executablePath` at the top of each script if yours is elsewhere), then from the repository folder:

```
python3 cable-scan-log/tests/make_barcodes.py                       # test pictures and video, written to the temp folder
node cable-scan-log/tests/t_decoder.js                              # reader on the 24 hand-made cases
node cable-scan-log/tests/t_camera.js                               # fake camera, end to end
node cable-scan-log/tests/t_templates.js                            # box templates (starts its own server)
python3 -m http.server 8765 --directory cable-scan-log/programs/mobile &
node cable-scan-log/tests/t_mobile.js                               # phone screens and sending
python3 cable-scan-log/tests/stress_random.py && node cable-scan-log/tests/t_decoder.js /tmp/csl-random
python3 cable-scan-log/tests/stress_negative.py && node cable-scan-log/tests/t_decoder.js /tmp/csl-negative
```

The test pictures and the camera video are made on the fly and are not stored in the repository (the video alone is over 100 MB). The tests find whichever app version is in `programs/mobile`.

## Repository layout

```
cable-scan-log/
  README.md
  CHANGELOG.md
  programs/
    Cable_Scan_Log_v1.1.html            desktop version
    mobile/
      Cable_Scan_Log_Mobile_v1.2.html   phone version (the whole app)
      manifest.webmanifest              install details (used on a web address)
      sw.js                             offline copy (used on a web address)
      icon-180.png, icon-192.png, icon-512.png
      templates/
        README.md                       how to add and write templates
        index.json                      the list of templates
        cable-scan.json                 sample template
  tests/
    t_mobile.js                         phone screens and sending
    t_templates.js                      box templates
    t_camera.js                         camera, end to end
    t_decoder.js                        barcode reader on pictures
    make_barcodes.py                    makes the test pictures and the camera video
    stress_random.py                    300 harder barcodes
    stress_negative.py                  200 pictures with no barcode
```

Downloads for the front page are rebuilt by `tools/make_downloads.py`.

## Ideas for later

Not built, and not started until asked for:

- **A fixed address** that always opens the newest phone version, so people do not need a new link or Home screen icon after an update.
- **Import phone CSV files into the desktop version**, merged by *Record ID* so a file sent twice does not make duplicates.
- **QR codes on iPhones** (a built-in QR reader, since Safari has none).
- **Sync to a server** (a container on an on-site server), with a write-only drop box in the cloud for people off site. Needs somewhere to host it.
