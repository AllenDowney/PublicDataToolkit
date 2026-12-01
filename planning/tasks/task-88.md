# Task 88 — Generator fixes after v0.3 phase 1

## Description

Small fixes to the site generator and `load`, noticed during Tasks 80, 82, 83 and 85 and held until v0.3.0 (phase 1 of Task 82) left every page unchanged. Each fix should show up as a reviewed snapshot diff.

| # | Fix | Where it was noticed |
|---|---|---|
| 1 | CPS ASEC: the site doesn't show the dataset's wave caution ("only fifty percent of the sample is included in two consecutive years") when the waves are releases | [task-85.md](task-85.md), step 8 |
| 2 | Redirects for merged names: pages for names merged by harmonization (case-only differences, lineage names) should redirect from the old paths | [task-83.md](task-83.md) |
| 3 | `load`'s report doesn't relay CPS ASEC's noninterview households (HTOTVAL 0, weight 0), which the household table's description warns about | [task-85.md](task-85.md), step 10 |
| 4 | Concepts in the site index: declared concepts are in index.md and USING.md but not the site's index | [task-85.md](task-85.md), step 8 |
| 5 | NLSY97's example | [task-85.md](task-85.md) (v0.2.16's picker fix) |
| 6 | A derived variable's page says the repo "lists what changed in NCHS's documentation", which doesn't fit a variable the repository defines | [task-82.md](task-82.md) |
| 7 | NSFG's Using page takes its first example, MAREND01_H, from the derived variables; a publisher's variable is a better first example | [task-82.md](task-82.md) |

## Progress

- 2026-12-01 (Allen): hand the generator fixes to red.
