# Work Tools

The page is built by `hubs/build_hubs.py` from `hubs/src/shell_work.src.html` and the `work` entry of `hubs/hubs.json`; the finished file is `hubs/programs/Work_Tools_v1.2.html`. Everything about it (what is on it, the padlock, the Undo folder button) is in [`hubs/README.md`](../hubs/README.md#work-tools-every-tool-in-one-page-list-down-the-left).

| Folder | What it is |
|---|---|
| `tests/` | `t_worktools.py`: the page itself (list, Find, padlock, Undo folder button, phone layout); `t_undo.py`: the undo journal (rename, organize, gather, copy, split, stop part way, undo, undo after a change, folders asked for again, clearing old journals) |
| `file-toolkit/` | **File Toolkit 2.14**, Work Tools' own copy of File Toolkit (the 2.12 in `file-toolkit/` is not touched). Build: `python3 worktools/file-toolkit/build.py`. |

The older pages (EXFO Tools, Folder Tools, File Tools, Bid Tools) are not touched by anything in this folder.
