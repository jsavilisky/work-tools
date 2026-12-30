# Work Tools Fast

A separate page to compare with Work Tools. It is Work Tools 1.4 with faster file and folder tools; what changed, how moves by rename work and what is not changed are in [`hubs/README.md`](../hubs/README.md#work-tools-fast-the-same-page-with-faster-file-and-folder-tools).

The page is built by `hubs/build_hubs.py` from `hubs/src/shell_workfast.src.html` and the `workfast` entry of `hubs/hubs.json`; the finished file is `hubs/programs/Work_Tools_Fast_v1.0.html`.

| Folder | What it is |
|---|---|
| `file-toolkit/` | **File Toolkit 3.0**, Work Tools Fast's own copy of Work Tools' File Toolkit 2.15 (which is not touched). Build: `python3 workfast/file-toolkit/build.py`. |
| `tests/` | `compare_speed.py`: times Gather Files and Split into Batches in Work Tools and in Work Tools Fast on made-up files (not real-drive numbers). `t_fast.py`: made-up folders only, in headless Chromium with an in-memory folder; the browser's rename is counted, a browser without rename and a damaged copy are simulated. |

Run the tests: `python3 workfast/tests/t_fast.py`
