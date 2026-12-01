# Task 82 — v0.3: declare instead of infer, a site model, snapshot tests

The design, with Allen's decisions: [`../v03_refactor.md`](../v03_refactor.md).

## Progress

- 2026-12-01 (Allen): start, after Task 85 (`load`) and the derived variables.
- 2026-12-01: phase 1, step 1 done, locally:
  - **Fixtures:** `lib/tests/fixtures/sites/` holds copies of six sites' records (NSFG, GSS, CPS ASEC, NLSY97, FARS, CES), 5.5 MB, made by `lib/tests/fixtures/make_site_fixtures.py`. Five are copied whole. GSS is trimmed to 37 variables covering its kinds: key and design, ballots, a correction, two batteries, a rename, data_revised, a cumulative variable built from yearly items, and a shared code list.
  - **Snapshots:** `lib/tests/test_site_snapshots.py` builds each and compares 63 pages, reduced to text with version numbers and hashes blanked, with `lib/tests/snapshots/` (620 KB). `pytest --update-snapshots` accepts a reviewed change. The snapshots are taken from v0.2.19, the current generator, not v0.2.9 as the design first said, since the sites have moved on.
  - **Tests:** 491 in all.
- Noticed in the snapshots, to fix after the refactor as reviewed diffs: a derived variable's page says pdt-nsfg "lists what changed in NCHS's documentation" across releases, which doesn't fit a variable the repository defines.

## Next

Phase 1, step 2: move the facts into `lib/pdt/sitemodel.py` and the prose into page modules, page by page, until every snapshot matches.
