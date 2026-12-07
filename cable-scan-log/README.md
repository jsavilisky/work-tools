# Cable Scan Log

**Just want to download?** Go to the [front page](../README.md).

A barcode-scanner entry log for the cables people worked on. Scan the cable ID, the serial number, the fiber length and the fiber count; each scan fills the next box, and when the last box is filled the record saves itself and the boxes clear for the next cable. The date, time and the person's name are added automatically.

There are two programs. Each is **a single `.html` file** (the phone version also has a few small install files beside it).

| Program | Version | For | What it does |
|---|---|---|---|
| [Cable Scan Log](#desktop-version) | **v1.1** | One shared Windows or Mac computer, with a USB or Bluetooth scanner | Everyone at one station picks their name and scans. Saves in the browser, optionally also to a CSV file on the computer. Exports Excel or CSV. |
| [Cable Scan Log Mobile](#phone-version) | **v1.0** | iPhones, iPads and Android phones, each person on their own device | The same log on a phone, with a **Send by email** button that opens the phone's share menu with the log attached. Works with no signal. |

The programs are in [`programs/`](programs/). The version is in the file name, the page title, the page header and the top of every log file.

**The two versions do not share data.** Each keeps its own records in its own browser. There is no import of phone files into the desktop version yet (see [Ideas for later](#ideas-for-later)); today the phone's CSV opens in Excel and can be pasted into the main sheet.

---

## Contents

- [What the two versions have in common](#what-the-two-versions-have-in-common)
- [Desktop version](#desktop-version)
- [Phone version](#phone-version)
- [Sending by email (phone version)](#sending-by-email-phone-version)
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

**Files** in [`programs/mobile/`](programs/mobile/):

| File | What it is |
|---|---|
| `Cable_Scan_Log_Mobile_v1.0.html` | The whole app |
| `manifest.webmanifest`, `icon-*.png` | Lets the phone install it to the Home screen, with an icon |
| `sw.js` | Keeps a copy on the phone so it opens with no signal |

Keep all of these files together in one folder.

### Hosting it (needed for sharing, installing and offline)

The phone's **share menu**, **Add to Home screen** and **offline mode** only work when the page is opened from an **https** web address. Opening the `.html` file straight from the phone's storage is not enough. Any place that serves static files over https will do (a company web server, a small container on an on-site server behind an https address, or a static hosting service). Put the files from `programs/mobile/` in one folder there and open the address to the `.html` file on each phone.

If the page is opened without https, the app still scans and saves, but **Send** falls back to saving the file and opening a plain email (see below), and offline mode is not available. The Settings screen says which mode you are in.

### Set up each phone

1. Open the address in **Safari** (iPhone, iPad) or **Chrome** (Android).
2. **Add it to the Home screen before the first scan.** iPhone: Share, then *Add to Home Screen*. Android: the ⋮ menu, then *Install app* (or the button in Settings). On iPhones the Home screen app keeps its own storage, so records scanned in a Safari tab are not seen by it.
3. Open it from the Home screen, enter your name once, and type the **email address to send to** in Settings.
4. Open it once while online so the phone keeps a copy. Settings then shows *Offline mode: ready*.

### Scanning on the phone

- With the **on-screen keyboard** on (the default) you type in the box and tap **Next** (or the keyboard's Next/Return key). Number boxes open a number pad.
- With a Bluetooth scanner, turn the on-screen keyboard **off**. The boxes then ignore the keyboard but still take what the scanner types, and the program keeps a box selected for you.
- The big status bar at the top says what to scan next and turns amber if no box is selected.
- Screens: **Scan**, **Records** (filter, search, export, delete), **Settings**, **Help**.

## Sending by email (phone version)

Tap **Send** (top right) or **Send by email** on the Scan screen. Choose what to send (*Not shared yet*, *Today's records*, or *Everything*), then **Share by email**.

1. The phone's share menu opens with the log attached as a **CSV file** that opens in Excel. Pick **Mail**, **Gmail**, **Outlook** or any other email app.
2. The share menu passes the email app a subject (`Cable scan log - <name> - <date> (<n> records)`) and a short message. The **address cannot be filled in** by a web page, so the Send screen shows the address from Settings with a **Copy** button.
3. After the share menu finishes, those records are tagged **shared** so the next send defaults to *Not shared yet*. This only means the share menu was completed. It cannot know whether the email was actually sent, so check the email app's Sent folder. Nothing is ever deleted by sending.
4. Cancelling the share menu leaves the records **not shared**.
5. With no signal, the email app holds the message and sends it when the phone is back online.

**If the share menu cannot open** (an older browser, a page that is not https, or the phone refuses the file), the app **saves the CSV on the phone and opens a plain email** with the address, subject and the first records typed into the body, and asks you to attach the saved file. **Email as text (no attachment)** does the same without the file. The body is cut off at roughly 1,800 characters, so a long list in the body ends with a note that the rest is in the file.

The Records tab also has **Save Excel file** and **Save CSV**. These use the share menu too (choose *Save to Files* on an iPhone) or simply download.

## Using a Bluetooth scanner

- Pair the scanner in the phone's Bluetooth settings and put it in **keyboard (HID)** mode. Make it send **Enter** after each scan.
- On **Android**, turn the app's *On-screen keyboard* option off so the keyboard stops opening. On iPhones and iPads, the on-screen keyboard normally hides while a hardware keyboard is connected.
- Keep a box selected (blue outline). If scans go nowhere, tap the box.
- Scanning with the phone's **camera** is not part of this version.

## The columns in the saved files

`Date, Time, Operator, <your scan boxes in order>, Record ID` in the CSV (the phone Excel file leaves out *Record ID*). A box that was removed in Settings still appears as a column for records that have data in it, so nothing is lost. The *Record ID* is a unique code for each record, so files from several phones can be told apart and later merged.

## Limits and known issues

- **Not tested on real devices.** See [Testing](#testing). In particular, how **iOS Mail** and **Gmail** treat the attached CSV, and how the share menu looks on a real iPhone or Android, have not been seen.
- **File types in the share menu.** Browsers may refuse some file types for sharing. CSV is the type chosen because it is the one most likely to be accepted. If a phone refuses it, the app falls back to download plus a plain email.
- **Recipient address** cannot be filled in from a web page. A `mailto:` link can fill it in but cannot attach a file.
- **Shared does not mean delivered.** See above.
- **Records live in the phone's browser.** Clearing Safari or Chrome website data, or using a private tab, loses them. Send often and keep a backup. iPhones may also remove website data for sites not used for a while; the Home screen install protects against that. The page asks the browser to protect its storage, and Settings says whether it did.
- **No automatic sync.** Nothing is sent by itself, and there is no server. Sync to a server was discussed but not built.
- **iPhones cannot upload in the background.** Anything that syncs later would only run while the app is open.
- **Vibrate** works on Android only.
- **Records tab** shows the newest 200 matches. Saving or sending always includes all of them.
- **Desktop version:** the *linked save file* needs Chrome or Edge, and the file cannot be written if the browser has lost permission (click **Reconnect**).
- **Data is separate** between the desktop and phone versions, and between a Safari tab and the Home screen app on the same iPhone.

## Testing

**Phone version (automated, in this repository):** [`tests/t_mobile.js`](tests/t_mobile.js) runs the program in Chromium emulating an **iPhone 13** and a **Pixel 7** and checks:

- the name prompt, locked boxes, scanning by keyboard and by the **Next** buttons, bad numbers, suffixes, duplicate warning (cancel and save anyway);
- layout: no sideways scrolling on any screen, 16 px or larger inputs (stops iPhone zoom), tap targets at least 40 px, number pad for number boxes, and the bottom bar hiding while the keyboard is open;
- **share:** the file, its type, subject and message are handed to a **stand-in share menu**; records are marked shared only after it succeeds; cancel leaves them not shared; an error and a browser with no share menu both fall back to saving the file; the plain-email text is pre-filled with the address and cut down for long lists;
- the Excel file opens with real dates, times and numbers, and the CSV starts with the byte-order mark Excel needs;
- Records filter, search and delete; backup and restore; removing a box keeps its data in exports;
- the install files, and a **reload with the network off** still opening the app with its data.

**What was not tested:** real iOS Safari or WebKit (only Chromium was available), real Android Chrome, the real share menu and the real Mail or Gmail apps, whether the plain `mailto:` link opens an email app (the test browser has none), a real Bluetooth scanner paired to a phone, Home screen installs, and https hosting. Try one phone of each kind (an iPhone and an Android) before handing it out.

**Desktop version:** tested during development with Chromium (scanning, suffixes, duplicates, exports opened in Excel-compatible readers, upgrade from v1.0 with data kept). Those scripts are not in this repository because they point at files on the build machine.

To run the phone test yourself: serve `programs/mobile/` (`python3 -m http.server 8765 --directory cable-scan-log/programs/mobile`), install Playwright, set the Chrome path at the top of the test, and run `node cable-scan-log/tests/t_mobile.js`.

## Repository layout

```
cable-scan-log/
  README.md
  CHANGELOG.md
  programs/
    Cable_Scan_Log_v1.1.html          desktop version
    mobile/
      Cable_Scan_Log_Mobile_v1.0.html phone version
      manifest.webmanifest            install details
      sw.js                           offline copy
      icon-180.png, icon-192.png, icon-512.png
  tests/
    t_mobile.js                       phone browser test
```

Downloads for the front page are rebuilt by `tools/make_downloads.py`.

## Ideas for later

Not built, and not started until asked for:

- **Import phone CSV files into the desktop version**, merged by *Record ID* so a file sent twice does not make duplicates.
- **Sync to a server** (a container on an on-site server), with a write-only drop box in the cloud for people off site.
- Camera scanning on phones.
