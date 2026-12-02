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

- 2026-12-01 (red): started in a worktree, `~/pdt-toolkit-v031`, branch `v031` from 1a742d5, version 0.3.1.
- 2026-12-01, fix 5, what's still wrong before fixing it: pdt-nlsy97's USING.md example (v0.2.16) is

  ```python
  load("path/to/pdt-nlsy97", ["MAR_STATUS_1994.01", "MAR_STATUS_1994.02"], table="person", waves=[1997])
  ```

  - It fails: `KeyError: no variable 'SURVEY_YEAR'`. The picker passes `waves=` whenever the dataset has a wave column, but SURVEY_YEAR is only in person_year.
  - It picks the person table, because the two tables tie on releases and person has more variables. person_year has the wave column, the key (PUBID, SURVEY_YEAR) and the weight.
  - Its variables are two months of the event-history array (January and February 1994), when most respondents were 12 to 16. They come first because the person table's records count 1997 and XRND as waves.
  - It has no weight, since the person table has none.
- 2026-12-01 (red): all seven done, locally, on branch `v031` (toolkit 0.3.1, in `~/pdt-toolkit-v031`); not merged, pushed or tagged.

  | # | Commit | What changed | Snapshot pages changed |
  |---|---|---|---|
  | 1 | c7ac82f | `SiteModel.releases_caution` gives the wave caution when each release is one wave. About's Releases section and Using's Combine releases show it. | pdt-cps-asec about, using |
  | 2 | 08a9a7b, 56c67f7 | Lineage aliases (CMBIRTH@1982) get alias pages. A new `404.html` sends older paths to the variable's page, from `SiteModel.old_paths`. | pdt-nsfg 404 and CMBIRTH@1982 (both new) |
  | 3 | 0ca82cd | `load`'s report has a `rows` caution quoting the table's declared `description` (CPS ASEC: noninterviewed households, weight 0, HTOTVAL 0). | none (tested in test_load.py) |
  | 4 | 38d0e93 | `SiteModel.concepts`; the home page lists the concepts, and the search index has a row per concept. | pdt-nsfg index |
  | 5 | 6be9988, 62eebf7 | The USING.md picker takes the table with the wave column. `load` joins design columns from the table the design declares. | pdt-nlsy97 USING.md (USING.md snapshots added in 6be9988) |
  | 6 | 3819ee8 | `SiteModel.is_derived`; a derived variable's Across releases speaks of its own label and codes. | pdt-nsfg EVRMARRY_H |
  | 7 | 21393d7 | Examples on the site and in USING.md rank derived variables after the publisher's. | pdt-nsfg using |

- Findings:
  - **Fix 2, which old URLs break.** I listed every variable page deleted in each site's git history (rename detection off) that doesn't exist now under its decoded name; `%40` and `@` are the same URL. I checked the ones from harmonization live, and all 379 returned 404:
    - pdt-nsfg: 8 publisher spellings that differ only in case (`CaseID`, `agebaby1`, `mar1diss`, `pregnancy/agepreg` and others), 3 lineage aliases, and 115 older `NAME@release` pages from lineages joined since;
    - BRFSS 4, CES 1, CPS ASEC 3, FARS 8, NHIS 1, PISA 17 and Pulse 219 older `NAME@release` pages.

    A spelling that differs only in case can't be a file beside the page: the two collide in a checkout on macOS or Windows. So the redirect is a JavaScript `404.html`, which GitHub Pages serves for a missing path. Run in node, the 404 pages built from v031 send all 379 to pages that exist. Not covered: about 6,500 pages deleted for other reasons, such as variables dropped from a scope and an older per-release layout. Pulse has 5,760 of them.
  - **Fix 3:** many datasets declare a table description that says what a row is (MEPS persons with weight 0, NLSY97's missed rounds, Chicago's one row per murder victim). So the caution relays any table's description, not just CPS ASEC's.
  - **Fix 4:** the concepts were missing from all three places. The home page didn't list them, the search index had no rows for them, and a variable list exists only for long-list sites, which NSFG isn't.
  - **Fix 5:** with person_year, the example's `design=True` raised `KeyError: 'VSTRAT'`. NLSY97 declares its strata and PSU in the person table (`design.table`, `design.key`), and `load` didn't read them from there. Now it does, and a LoadError replaces the KeyError when no table is declared. The new example runs on the local build: 17,968 rows for 2021 and 2023, and the design weight sums to 19,378,452 in each round, which matches NLS's Table 1.
  - **Fix 6:** the "how connected" column ("not connected directly") and the "nothing in the documentation" note also assumed the publisher's documentation. They're reworded too. The recipe isn't compared, and the page now says so.
- Checks: 529 tests pass, 1 skipped. I built all 19 sites with main's code (1a742d5) and with v031, 13,304 files each, and compared them with version numbers blanked. Every site gains `404.html` (the GSS's is the largest, 319 KB). pdt-nsfg also gains three alias pages. Beyond that, only these files differ:
  - pdt-cps-asec: about and using;
  - pdt-nlsy97: USING.md;
  - pdt-nsfg: index, search-index.js, using, EVRMARRY_H, and MAREND01_H in female and male.

  Nothing else changed.
- 2026-12-01 (Allen), on red's four questions:
  - Fix 2 (redirects): dropped. The sites are new and probably have no outside links to the old pages, so a page that disappears with no links to it can stay gone. Revert 08a9a7b and 56c67f7: no 404.html and no alias pages.
  - Fix 5: accepted. With design=True, `load` joins the design columns from the table the design declares, and raises an error when none is declared.
  - Fix 3: accepted for every dataset. The report quotes each table's declared description.
  - The ~6,500 other deleted pages: left as 404s.
- 2026-12-01 (red): fix 2 reverted on v031 (e66c44c, 62ffc3f): no 404.html, `old_paths` or alias pages for lineage aliases. Fixes 4, 6 and 7, which came after it, are kept; resolving the revert's conflicts in sitemodel.py and test_sitemodel.py kept `is_derived` and `concepts`. Checks:
  - 518 tests pass, 1 skipped. The snapshots match without an update, apart from fix 2's two deleted pages (nsfg 404 and CMBIRTH@1982).
  - All 19 sites rebuilt and compared with 1a742d5, version numbers blanked: 13,304 files, none added or removed. The only files that differ are cps-asec about and using; nlsy97 USING.md; nsfg index, search-index.js, using, EVRMARRY_H, and MAREND01_H in female and male.
  - Internal links on all 19 rebuilt sites: 170,132, none broken.
- 2026-12-01 (Allen): release v0.3.1. Merged into main (cbb8175), tagged v0.3.1 and pushed; 518 tests pass on the merge. No dataset site has moved to it yet: CPS ASEC, NLSY97 and NSFG are the ones whose pages change.
- 2026-12-01 (Allen): CPS ASEC, NLSY97 and NSFG moved to v0.3.1: views regenerated from the tag (`_commit: v0.3.1` in CPS ASEC and NLSY97), `pdt check` 0 failures, pushed (pdt-cps-asec 9ff0c3e, pdt-nlsy97 37ef3df, pdt-nsfg 424a2c4) and deployed; the live sites serve 0.3.1. Pages changed only where the fixes apply, apart from CPS ASEC's and NLSY97's USING.md, which also gained the `load` details from 0.2.16–0.3.0. pdt-nsfg's local clone lacked tag data-2026-12-01.3 (made by `gh release create`), so its first regeneration pointed the examples at .2; fetching tags fixed it. Fetch tags before `make views`.
- 2026-12-02 (Allen): the other 16 sites moved to v0.3.1. Views regenerated from the tag, the pin set to v0.3.1 (`_commit` or the workflow's tag line), `pdt check` 0 failures each (NHIS after `make export-daaf`, as before). 15 pushed and deployed, each live site serving 0.3.1; pdt-ncvs committed locally only (cd10dc0; ICPSR's terms), up from v0.2.1, so it gained USING.md, lineages.jsonl and issue forms. Elsewhere the only changes are USING.md's `load` details from 0.2.16–0.3.0 and token counts off by one. All 19 sites are now on v0.3.1.
- Noticed, for later:
  - GSS's full `pdt check` took about 40 minutes, at full CPU reading the data file; Task 72 had it under 2 minutes. The only check.py change since v0.2.15 is the derived-variable checks (546f815); not yet profiled.
  - USING.md's `missing_by` example names NSFG's EVRCHILN on every site.
