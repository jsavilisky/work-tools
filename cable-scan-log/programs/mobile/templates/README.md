# Box templates for Cable Scan Log (phone and desktop)

A template sets up the scan boxes in one tap (Settings → Box templates → Load template). The phone app and the desktop version (v1.3 and later) both read this folder from the web address they are opened from, so **Load template** works when the app is opened from GitHub Pages or any other web address, not from a saved file. (From a saved file, use **Import template file…**, which reads a template `.json` from the device.) The desktop version looks for the folder at `mobile/templates/` next to its own file, which is how this repository is laid out.

A template sets **only the boxes**: names, order, type, required, duplicate warning, keep value, strip prefix, add suffix and list choices. It never touches a person's name, the email address, the records or the other options. Techs can still change their boxes afterwards.

## Files here

| File | What it is |
|---|---|
| `index.json` | The list. One line per template file. |
| `cable-scan.json` | A template: Cable ID, S/N, Fiber length (adds `m`), Fiber count (adds `f`). |

## Add a template

The easy way: set the boxes up the way you want in the app, then **Settings → Box templates → Export template**, give it a name, and save the file. The desktop version has the same buttons under **Settings → Box templates** (**Load template**, **Import template file…**, **Export template**) and makes and reads the same files, which is easier to do on a computer.

1. Upload that file to this folder (`cable-scan-log/programs/mobile/templates/`) on GitHub.
2. Open `index.json` and add the file name on its own line, with a comma between names:

```json
{
  "templates": [
    "cable-scan.json",
    "connector-clean.json"
  ]
}
```

Phones show the new template the next time they open the list with a signal. If a phone has no signal, it shows the last list it saw. The desktop version reads the list each time it is opened.

To change a template, edit its file here and save. Phones that load it again get the new version. Phones that already loaded it keep their boxes until they load it again.

## Write or edit one by hand

```json
{
  "format": "cable-scan-log-template",
  "version": 1,
  "name": "Cable scan",
  "description": "Cable ID, S/N, fiber length (m) and fiber count (f)",
  "boxes": [
    {"name":"Cable ID","type":"text","required":true,"warnDuplicate":true,"keepValue":false,"stripPrefix":"","addSuffix":""},
    {"name":"Fiber length","type":"number","required":true,"warnDuplicate":false,"keepValue":false,"stripPrefix":"","addSuffix":"m"},
    {"name":"Result","type":"list","required":true,"warnDuplicate":false,"keepValue":false,"choices":["Pass","Fail"]}
  ]
}
```

| Setting | Meaning |
|---|---|
| `format`, `version` | Always `"cable-scan-log-template"` and `1`. |
| `name` | Shown in the list. Up to 40 characters. |
| `description` | Optional. One line, up to 120 characters. |
| `boxes` | 1 to 20 boxes, in scanning order. |
| `name` (box) | The box name. Up to 40 characters. Names must be different. |
| `type` | `"text"` (default), `"number"` or `"list"` (pick from a list). |
| `required` | `true` or `false`. The record saves when the last required box is filled. |
| `warnDuplicate` | `true` asks before saving a value that is already logged. |
| `keepValue` | `true` keeps the value in the box after saving. |
| `stripPrefix` | Text a scanner adds in front, removed before saving. Text and number boxes only. |
| `addSuffix` | Text added to the end, such as `m`. Text and number boxes only. |
| `choices` | The choices for a `"list"` box, as a list of text. Required for `"list"`, not allowed otherwise. |

Keys that start with `_` are ignored, so you can leave a note, such as `"_note": "for the Tampa crew"`.

The app checks every file. If something is wrong, the list shows the file name with a plain sentence saying what to fix (for example `unknown setting "requierd"`), and the other templates still work. Open **Load template** on your own phone after an edit to check it.

## What happens to records already on a phone

- A template box with the **same name** as an existing box takes it over, so old records stay lined up under it.
- A box that was removed earlier and comes back under the same name takes its old data back.
- Existing boxes that have records and are **not** in the template stay in the saved files as extra columns, named as they were. The Records screen marks them "(old)". Nothing is deleted.
- Boxes with no records are simply replaced.
