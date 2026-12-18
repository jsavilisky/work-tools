# Cable ID formats (shared list)

OTDR Trace Tools (all four tabs), Test Times by Fiber Count and the combined **EXFO Tools** page can be told what a Cable ID looks like, and then use **only** the Cable IDs that match. The setting is the **Cable ID formats** button in each program.

Every program already has three **standard formats** built in, so they work from a thumb drive with no internet:

| Standard format | Example |
|---|---|
| Serial + R###-C#### | `39260002224-R133-C0022` |
| Serial number only | `39260002224` |
| MSG # to MSG # | `MSG 2 to MSG 1` (no serial number: the ID text names the cable) |

This folder is the **shared list**. A format added here shows up for everyone, with no new program version, the next time the **Cable ID formats** box is opened from the web address (GitHub Pages). From a saved file or a thumb drive the shared list cannot be loaded; use **Import formats file…** in the box to load a format file from the computer.

## Add a format for everyone

1. Make a file here, for example `abc-cables.json`:

```json
{
  "format": "cable-id-format",
  "version": 1,
  "name": "ABC cables",
  "example": "ABC-12",
  "pattern": "ABC-##",
  "note": "Optional. One line shown under the name."
}
```

2. Open `index.json` and add the file name to the list, with a comma between names:

```json
{
  "formats": [
    "abc-cables.json",
    "another-one.json"
  ]
}
```

To change a format, edit its file. To remove one, take its name out of `index.json`.

A person who ticked a shared format keeps it working on their computer even without the list, because the program remembers its pattern. If the pattern here changes, the remembered one is updated the next time the box is opened from the web address.

## Writing a pattern

A pattern describes the **whole** Cable ID. Capital and small letters do not matter.

| Write | It matches |
|---|---|
| `#` | one digit |
| `@` | one letter |
| `?` | any one character |
| `*` | any amount of text (including none) |
| `{serial}` | the serial number: 9 or more digits. Only one per pattern |
| `{digits}` | one or more digits |
| `{letters}` | one or more letters |
| a space | any run of spaces |
| `\` before a symbol | that symbol itself (`\#` is a real `#`) |
| anything else | exactly that text |

- A pattern **with** `{serial}` gives a serial number and a cable ID part: `{serial}-R#-C#` reads `39260002224-R1-C2` as serial `39260002224`, cable `R1-C2`.
- A pattern **without** `{serial}` names the cable by its own text: `MSG # to MSG #` makes `MSG 2 to MSG 1` and `MSG 3 to MSG 4` two different cables. Characters a file or folder name cannot hold (`\ / : * ? " < > |`) are replaced with `_` in folder and file names.
- Use the **Try an ID** box in the program to see which format an ID matches before you rely on it.

## What "use only these formats" does

When the setting is **on**, a Cable ID that matches none of the ticked or typed formats is **left out** and listed with the reason ("matches none of the Cable ID formats"). A Cable ID that is there but matches nothing is not rescued from the file name; the file-name setting only helps files that have no Cable ID inside. If the setting is on but nothing is ticked or typed, the program reads IDs the usual way, so an empty list never throws everything out. When it is **off** (the default), nothing changes.

## Files here

| File | What it is |
|---|---|
| `index.json` | The list. One line per format file. |
| `README.md` | This page. |
