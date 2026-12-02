# Task 89 — Two follow-ups from moving the sites to v0.3.1

## Description

Noticed while moving all 19 sites to v0.3.1 (Task 88, 2026-12-02):

1. **GSS check time.** `make check` on pdt-gss with v0.3.1 took about 40 minutes, one core at full CPU with the data file (`data/processed/gss-7224r3a.parquet`) open. [Task 72](task-72.md) had the full GSS check under 2 minutes. The only change to `lib/pdt/check.py` since v0.2.15 is 546f815 (the derived-variable checks C2 and C3); the slowdown may also be elsewhere (`derive`, `load`, lineages).
2. **The `missing_by` example.** USING.md's Details give `missing_by={"EVRCHILN": {"inap": 0}}` on every site; EVRCHILN is an NSFG variable. It should name a variable from the site's own examples.

## Progress

- 2026-12-02 (Allen): hand both to red.
- 2026-12-02 (red): both done on branch v032 (worktree ~/pdt-toolkit-v032), version 0.3.2. Commits: 0e6b025 (version), f3d0885 (check speed), a9964a0 (missing_by example). Not merged, pushed or tagged; no dataset repo regenerated.

## 1. GSS check time

**Where the time went.** Outside the data checks, the full GSS check takes about 14 s (C1 12 s, C2 1 s). The rest was `check_data`, which reads the 13,879-column parquet file one column at a time through `LazyFrame`. Each read took 165 ms, and almost all of it was `to_pandas()`. pyarrow attaches the file's whole pandas metadata (2.2 MB of JSON: an entry per column, plus `pdt_tokens` for every column) to each column read, and `to_pandas` parses all of it every time. Reading the column itself takes 4 ms.

**Not a regression in check.py.** `LazyFrame` hasn't changed since Task 58 (6a181dd). v0.2.15 on pdt-gss ran past 15 minutes, where I stopped it. Task 72's 27 s was with GSS's data files stale, so the data checks were skipped. Once the data matched the records, the data checks ran and the slow read showed up.

**Fix (f3d0885).** `LazyFrame` parses the pandas metadata once. Each read gives `to_pandas` only the read columns' entries, and their `pdt_tokens` (both in the pandas metadata's `attributes` and in `PANDAS_ATTRS`, which newer pandas writes). That's 9 ms a column, with the same dtypes and attrs. A file whose index is stored as a column keeps the whole metadata. The test is `test_lazy_frame_converts_only_the_columns_read` in `test_check_speed.py`: it checks dtypes, values, filtered attrs, masked reads, and that the converted table carries only the read columns' entries. It fails without the fix.

| pdt check | v0.3.1 | v0.3.2 |
|---|---|---|
| pdt-gss | 2,944 s | 131 s |
| pdt-ncvs | 86 s | 25 s |
| pdt-hints | 44 s | 17 s |
| pdt-atus | 136 s | 120 s |
| the other 15 | 3–59 s | about the same or less |

**Same results.** On all 19 repos, the check output under v0.3.1 and v0.3.2 is identical apart from C8. C8 fails under v0.3.2 only because the generator modules changed (using.py), until the views are regenerated.

## 2. The missing_by example (a9964a0)

`examples()` now returns `missing_by`: the first of the site's two example variables whose latest record has a missing type. It prefers inap, then not_asked, dk, refused and no_answer, and takes another type only if neither variable has one of these. The value is 0 for inap on a `measure: count` record, the case `missing_by` exists for. Otherwise it's the type's name in capitals, like `missing=`'s `{"dk": "DK"}`, since 0 can be a real answer. With no example variable that has a missing type, the Details give the form alone: `missing_by={name: {type: value}}`. Test: `test_missing_by_example_names_an_example_variable`.

| Site | Example |
|---|---|
| anes-cdf | `{"VCF0104": {"not_asked": "NOT_ASKED"}}` |
| atus | `{"TESCHENR": {"refused": "REFUSED"}}` |
| brfss | `{"EDUCA": {"not_asked": "NOT_ASKED"}}` |
| ces | `{"pid3": {"dk": "DK"}}` |
| chicago-crimes | the form alone (no example variable has a missing type) |
| cps-asec | `{"HRSWK": {"inap": "INAP"}}` |
| fars | `{"RUR_URB": {"no_answer": "NO_ANSWER"}}` |
| gss | `{"age": {"inap": "INAP"}}` |
| hints | `{"AsInd": {"not_asked": "NOT_ASKED"}}` |
| meps | `{"EKG_M18": {"inap": "INAP"}}` |
| ncvs | `{"V4013": {"inap": "INAP"}}` |
| nhanes | `{"DMDEDUC2": {"dk": "DK"}}` |
| nhis | `{"ANXFREQ_A": {"dk": "DK"}}` |
| nlsy97 | `{"YHEA-100": {"inap": "INAP"}}` |
| nsduh | `{"ADDPREV": {"inap": "INAP"}}` |
| nsfg | `{"AGEBABY1": {"inap": "INAP"}}` |
| pisa | `{"ST004D01T": {"inap": "INAP"}}` |
| pulse | `{"MS": {"no_answer": "NO_ANSWER"}}` |
| yrbss | `{"q16": {"not_asked": "NOT_ASKED"}}` |

Snapshots: USING.md for the six fixture sites, reviewed and accepted.

## Checks

- Full suite: 520 passed, 1 skipped.
- 19 sites built with v0.3.1 and v0.3.2 (docs/, agent/ and USING.md), with versions blanked: 16,057 files, none added or removed. 57 changed: each site's USING.md (only the missing_by line), and agent/ and docs/ manifest.json (only `pdt_version` and `generator_sha256`). agent/SKILL.md is unchanged: it has no missing_by example.
- 2026-12-02 (Allen): release and move all sites. v032 merged into main (ad2c8a7), tagged v0.3.2 and pushed; 520 tests pass on the merge. All 19 sites regenerated from the tag and pinned to v0.3.2; `pdt check` 0 failures each, GSS's in 91 s. The only change on each site is USING.md's `missing_by` line (and the manifests). 18 pushed and deployed, each live site serving 0.3.2; pdt-ncvs committed locally (fc5dc06).
