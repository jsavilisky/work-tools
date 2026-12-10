# The Tabby Technologies look

One look for every program in this repository: a slate header with the mocha tabby-cat logo, teal buttons, a cream version badge, and a **Refresh** button at the top right of each tab or screen.

| Colour | Hex | Used for |
|---|---|---|
| Slate | `#1E2B33` | the header |
| Teal | `#0E7C8C` (hover `#0A5F6C`) | buttons, links, selected tabs |
| Mocha | `#8C6E55` (text `#6F5440`) | the logo, small accents |
| Cream | `#F0DEC4` and `#F8F0E0` | the version badge, the Refresh button |
| Background | `#F3F1EE` with lines `#DDD7CE` | the page |

The programs use the system font, so nothing is downloaded.

## What is in this folder

- `css/base.css` is the part every program shares. `css/teal.css`, `office.css`, `exfo.css` and `csl.css` are the small additions for each family of programs.
- `js/tt.js` is the Refresh button (`TT.btn`) and the question box it uses (`TT.ask`).
- `tabby-lockup.svg`, `tabby-lockup-dark.svg`, `tabby-tile.svg`, `tabby-tile-header.svg` and `tabby-icon-square.svg` are the logo files. The last one is the full-bleed square used for the phone app's Home screen icons.

## How the programs get it

Every program is one `.html` file, so the look is copied into each. `tools/brand.py` does the copying: each program's source has marked regions (`/*tt:css*/ ... /*/tt:css*/`, `/*tt:js*/`, `<!--tt:logo-->`, `<!--tt:icon-->`) that it rewrites from this folder.

```
python3 tools/brand.py apply     rewrite the marked regions in every program's source
python3 tools/brand.py check     stop with an error if any program is out of date
```

To change the look, change it here once, run `apply`, then rebuild the programs (`file-toolkit/build.py`, `otdr-trace-tools/build.py`, `folder-tools/duplicate-finder/build.py`, `node office-tools/source/build.js`). The programs that are edited by hand (Date Folder Creator, EXFO, both Cable Scan Logs) are rewritten in place by `apply`. To add a program, add it to the lists at the top of `tools/brand.py`.

## What Refresh does

Refresh starts one tab or screen over. It never touches the other tabs, and it never deletes saved data: in Cable Scan Log it clears only the boxes you were typing in, and in EXFO Exchange Job Builder the saved jobs, lists and columns stay. If a tab is busy it asks first and then stops that job. In the programs with one screen, Refresh reloads the page.
