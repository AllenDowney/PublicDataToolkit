# Task 103 — pdt-yrbss on CDC's single-year national files

**Status:** `PLANNING (main)`. Rescoped 2027-01-01 (below). Requested by Allen, 2027-01-01. Issue: [pdt-yrbss #9](https://github.com/AllenDowney/pdt-yrbss/issues/9), which has the source URLs, item numbers and checks.

## What's wanted

`pdt.load` should return sexual identity, sex, sadness, considered suicide, a suicide plan, an attempt, and the design variables for the national survey in 2015, 2017 and 2019, in a data release that TeenMentalHealthYRBS can pin.

## What's in place

The files are in `~/pdt-yrbss/data/raw` (untracked), fetched from www.cdc.gov on 2027-01-01. They aren't in `sources.yaml` yet.

| Year | Data | SAS programs | Guide | Identity item |
|---|---|---|---|---|
| 2015 | `yrbs2015.dat` | `YRBS_2015_SAS_Input_Program.sas`, `YRBS_2015_SAS_Format_Program.sas` | `2015_yrbs-data-users_guide_smy_combined.pdf` | Q68 |
| 2017 | `XXH2017_YRBS_Data.dat` | `2017XXH_SAS_Input_Program.sas`, `2017XXH_Formats_Program.sas` | `2017_YRBS_Data_Users_Guide.pdf` | Q67 |
| 2019 | `XXH2019_YRBS_Data.dat` | `2019XXH-SAS-Input-Program.sas`, `2019XXH-Formats-Program.sas` | `2019_National_YRBS_Data_Users_Guide.pdf` | Q66 |

## To decide

- A separate table for the single-year files (suggested in the issue), or another way to add them. These are different source files from the combined one.
- Whether records can be matched to the combined file's. Not checked; the record counts are the same.
- How to link the identity item to `sexid`: the answer options changed in 2021, so the link needs a caution.

## Checks for the finished release

Weighted percentages computed from the raw files on 2027-01-01, among those who answered each item. LGBQ+ is any answer but heterosexual.

| Year | Records | Sad, all | Sad, LGBQ+ | Sad, heterosexual | LGBQ+ share |
|---|---|---|---|---|---|
| 2015 | 15,624 | 29.9 | 56.5 | 26.4 | 11.2 |
| 2017 | 14,765 | 31.5 | 58.3 | 27.5 | 14.6 |
| 2019 | 13,677 | 36.7 | 60.9 | 32.2 | 15.6 |

## Then

Report the new data release's tag on the issue. The analysis and the blog post are updated in TeenMentalHealthYRBS, not here.

## Progress

- 2027-01-01 (Allen, main): rescoped. Rather than add the 2015–2019 single-year files as a patch, rebuild pdt-yrbss on CDC's single-year national files for every survey year (1991–2025), linked across years, with the combined file kept as link evidence and a check. The identity request above becomes the first piece, and its checks stay. Plan: [yrbss_single_year.md](../yrbss_single_year.md), in cold review.
- 2027-01-01: the plan was cold-reviewed, and all 14 findings were accepted. The first step is a toolkit change: `parse_sas_input` can't read the `@` pointers in CDC's single-year programs. Allen decided that everything ships in one data release (identity for 2015–2019 comes with the whole rebuild) and that the sadc releases are retired once the new table covers them.
- 2027-01-01 (main): step 1, the reader, done on main (not yet tagged). `parse_sas_input` now reads both SAS input styles, column ranges and `@n NAME w.d` informats (`$w.`, `$CHARw.`, `w.`, `w.d`), with a formatted column without a pointer starting where the last one ended. `read_sas_input` applies implied decimals as SAS does (divide by 10**d only when the field has no point). It fails on anything in the input statement it can't read, and on a program with more than one input statement, instead of dropping columns. Statements end at the first `;` outside quotes, and `* ... ;` comment statements are skipped. Checked:
  - all 18 of CDC's single-year programs (1991-2025) parse whole, with no overlapping columns, the three design variables, and a label for every column;
  - 2015, 2017 and 2019: the weights read from the data sum to the record counts (15,624, 14,765, 13,677), as CDC scales them;
  - the other repos' programs: the combined-file and PISA programs give the same positions as before; their labels are now complete where a `;` inside a label had cut them off (45, 72 and 86 labels in the 2021, 2023 and 2025 combined programs, all QN variables). BRFSS's programs (2011-2022) and most of NSFG's now parse whole; before, they lost most of their columns. NSFG 1982 fails, correctly: it has two input statements, by record type;
  - tests: lib/tests/test_readers_sas_formatted.py; with PDT_SAS_PROGRAMS set to a folder of CDC's programs, one test checks them all. 617 pass.
  The implied decimals on the weights in the older years (8 in 1993, 10 in 1995, 7 in 2005 and 2007) are checked when the worker reads those files: their weights should sum to the record counts. The tag comes with the next toolkit release (Task 102's batch), before pdt-yrbss's views.
- 2027-01-01 (yellow): steps 2–3 built and committed in pdt-yrbss, not pushed. One exception to retiring the combined-file releases: `sadc-2025` stays, reduced to transgender identity, its key and the design variables. CDC's 2025 single-year file leaves out Q63, which its Data User's Guide documents, and the 2025 combined file has the answers (3,370 students). Allen chose to keep it rather than lose the item. `yrbs-2025` declares the item absent, with a note pointing to `sadc-2025`. It is `current`, and its file keeps only the 10,710 rows of 2025 (`data_waves: ["2025"]`), so a default `load` of transgender identity reads `yrbs-2023` and `sadc-2025`; a request for it with an item only the single-year files hold is refused, with a message to load them separately (pdt-yrbss 39f40f6; the load changes below). `sadc-2021` and `sadc-2023` are retired; data release `data-2026-12-08.1` still has their files.
- 2027-01-01 (main): two load changes for the rebuilt repo. The wave column and the key come back under their lineage names when a lineage joins them across releases (YEAR is `year`; ROW and sadc-2025's RECORD are `record`). With releases="current", two releases whose waves overlap are settled, not refused, when only one holds any of the variables asked for (the wave column and key don't count); the other is skipped, with the reason. So sadc-2025 can be `current` and serve transgender for 2025 by default, once its file keeps only the 2025 rows.
- 2027-01-01 (main): load's overlap rule also leaves out the design columns (weights, strata, PSU, replicate weights), which both 2025 releases hold; so a default load of sad_or_hopeless with weight, stratum and PSU reads the 18 yrbs releases (265,385 rows), and transgender with them reads `yrbs-2023` and `sadc-2025`.
- 2027-01-01 (yellow): published. Data release `data-2027-01-01` (19 common-format files, CDC's 19 data files, manifest and checksums; `data-2026-12-08.1` kept); pdt-yrbss main at 8b0888c, pinned to v0.8.1, site rebuilt; `pdt check` 0 failures; check_single_year.py no unexpected differences. From the published files with a fresh cache, task-103.md's 2015–2019 figures are reproduced. Note on issue #9 posted, issue left open. The TeenMentalHealthYRBS thread has been told the release, the changes it needs, and to report when it moves, so the Examples entry's data_release can follow.
- 2027-01-01 (main; Allen: fix it now): TeenMentalHealthYRBS found that 2025 transgender answers can't be broken down, since sadc-2025 holds no demographics and its rows don't match yrbs-2025. Toolkit: a release may declare `supplements` (schema, STANDARD §2.1, C2 checks the target); load's overlap rule reads the release that holds every variable asked for that the other holds, and more, and on a tie the one the other supplements. So once sadc-2025 adds sex, grade and race and declares `supplements: yrbs-2025`, load("sex") reads yrbs-2025, transgender with sex reads sadc-2025 for 2025, and transgender with sad_or_hopeless is still refused. pdt-yrbss's part is yellow's.
- 2027-01-01 (Allen): add the rest of the slice to sadc-2025, so any 2025 item can be broken down by transgender identity. Yellow did (pdt-yrbss 1e60af0): sadc-2025 holds every 2025 item in the slice, CDC's qn versions and race4, race7, sexid, sexid2, in the 10,710 rows of 2025; transgender with sad_or_hopeless reads yrbs-2023 and sadc-2025 (3,347 students in 2025 answered both); without transgender, 2025 comes from yrbs-2025; weighted sadness in 2025 is 33.29% from both. 7,340 of the 10,710 have no transgender answer, by school (41 of 55 PSUs), noted on Q63, in the README and the release note. Allen approved, in yellow's session, pushing pdt-yrbss and a new data release once v0.8.2 is tagged and pdt check passes.
- 2027-01-01 (yellow): data release `data-2027-01-01.1` published (pdt-yrbss 55895aa, pinned to v0.8.2, site rebuilt, `pdt check` 0 failures, check_single_year.py no unexpected differences). Only sadc-2025 changed from `data-2027-01-01`. Tested from the published files: transgender with sad_or_hopeless, sex, grade, race4 and weight reads sadc-2025 for 2025. TeenMentalHealthYRBS told to use it; the Examples entry waits for that repo to move on GitHub.
- 2027-01-02 (main, from yellow's triage of pdt-yrbss #4): `load` no longer prints a caution for a `same_item` link that also lists `labels_changed` when only the variable label changed and the codes and value labels are the same. Those go in the new `report.label_changes`. A `labels_changed` link without `same_item` still prints (pdt-nhis #2). Loading sadness, considered, plan and attempted from data-2027-01-01.1 now prints 2 cautions instead of 14, both where value labels changed (attempted suicide, 2007 to 2011). STANDARD §5.2 says so. Yellow closes #1–#3 and #5–#8 with Allen's approval; #4 can close once pdt-yrbss pins a tag with this change.
- 2027-01-02 (main, from yellow): `natural_code` breaks ties by the code's text, so pages listing codes that differ only in spaces ("1" and "1 ", pdt-yrbss raceeth and Q4) come out in the same order on every run. Before, `pdt views` gave different docs/ with different PYTHONHASHSEED values.
