# Changelog

Newest first. The version number is in each program's file name.

## EXFO Exchange Job Builder v1.6 - 2026-12-18

- Shared code update (the new log tick helper). This program saves no log file, so there is nothing to untick here; nothing you will notice.
- **Retired:** v1.5 is in [`retired/exfo-tools/`](../retired/README.md).

## EXFO Exchange Job Builder v1.5 - 2026-12-18

- **An "i" next to every setting and every result.** Press it and a small box explains it in plain words; Esc, a tap outside or a second tap closes it. The step-by-step panel on the right stays.
- **Retired:** v1.4 is in [`retired/exfo-tools/`](../retired/README.md).

## EXFO Exchange Job Builder v1.4 - 2026-12-16

- Shared code update (the Columns tick boxes and result tabs added elsewhere). Nothing you will notice here: the job file has no Columns button, because EXFO Exchange needs that exact column order. **Retired:** v1.3 is in [`retired/`](../retired/README.md).

## EXFO Exchange Job Builder v1.3 - 2026-12-15

- Shared code update, nothing you will notice. **Retired:** v1.2 is in [`retired/`](../retired/README.md).

## EXFO Exchange Job Builder v1.2 - 2026-12-14

- **Look: light and dark** (Auto, Light, Dark), remembered.
- **Name the files:** a name box for the Excel / CSV and one for the project file, remembered. The job file's contents and column order are unchanged and there is no Columns button, because EXFO Exchange needs that exact layout.
- **Drop to open:** drag a saved project (`.json`) or an Exchange CSV onto the page.
- Tests: `tests/t_exfo.py` now also checks the names, that the CSV is the same whatever the name, dropping a project and a CSV, and the Look button. **Retired:** v1.1 is in [`retired/`](../retired/README.md).

## EXFO Exchange Job Builder v1.1 - 2026-12-10

- **The version number is now on screen** (header badge).
- **A Refresh button on every tab.** It clears the boxes you typed in but did not add, and draws the tab again from what is saved. Saved jobs, lists and columns are never touched.
- **The Tabby Technologies look,** shared with every program in the repository.
- A permanent web address with no version number: `open/exfo-job-builder/` on the project's web page.
- New test `tests/t_exfo.py`. **Retired:** v1.0 is in [`retired/`](../retired/README.md).

## EXFO Exchange Job Builder v1.0 - 2026-12-08

First version in this repository. Added exactly as uploaded, with no changes to the program. It had no version number, so it starts at 1.0. Its screen does not show the number yet, so for now the number is in the file name only.
