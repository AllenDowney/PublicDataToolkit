# Task 82 — v0.3: declare instead of infer, a site model, snapshot tests

The design, with Allen's decisions: [`../v03_refactor.md`](../v03_refactor.md).

## Progress

- 2026-12-01 (Allen): start, after Task 85 (`load`) and the derived variables.
- 2026-12-01: phase 1, step 1 done, locally:
  - **Fixtures:** `lib/tests/fixtures/sites/` holds copies of six sites' records (NSFG, GSS, CPS ASEC, NLSY97, FARS, CES), 5.5 MB, made by `lib/tests/fixtures/make_site_fixtures.py`. Five are copied whole. GSS is trimmed to 37 variables covering its kinds: key and design, ballots, a correction, two batteries, a rename, data_revised, a cumulative variable built from yearly items, and a shared code list.
  - **Snapshots:** `lib/tests/test_site_snapshots.py` builds each and compares 63 pages, reduced to text with version numbers and hashes blanked, with `lib/tests/snapshots/` (620 KB). `pytest --update-snapshots` accepts a reviewed change. The snapshots are taken from v0.2.19, the current generator, not v0.2.9 as the design first said, since the sites have moved on.
  - **Tests:** 491 in all.
- Noticed in the snapshots, to fix after the refactor as reviewed diffs: a derived variable's page says pdt-nsfg "lists what changed in NCHS's documentation" across releases, which doesn't fit a variable the repository defines.

- 2026-12-01: phase 1, step 2a done, locally (branch v03-split, 2ff28fe):
  - `site.py` (4,349 lines) is split into `sitecommon.py` (helpers), six page modules (`site_home`, `site_about`, `site_using`, `site_release`, `site_variable`, `site_changes`) mixed into `Site`, and the `Site` core (1,614 lines).
  - The source moved as is; all 63 snapshots match, and all 491 tests pass.
  - `GENERATOR_MODULES` now lists every module the views depend on. It had missed using.py, lineages.py, derive.py, universe.py, design.py and names.py.
- Also on the branch: `remote.parse_spec` no longer mistakes a cache folder under the working directory for a local repo (4b25070).

- 2026-12-01: phase 1, step 2b, first stage done, locally (v03-split, c87a057):
  - **The model:** `lib/pdt/sitemodel.py` holds `SiteModel`, the state built from the records (lineages, page paths, code lists, histories) and 35 fact methods (designs, examples, changes, links, same-name reasons, paths, the kinds of release). `Site` inherits it.
  - **Standalone:** `SiteModel(root)` builds no page.
  - **Fact tests:** `lib/tests/test_sitemodel.py` checks facts without wording. NLSY97 person_year's weight is local and its strata and PSU are in person, on PUBID; FARS's releases are waves with no revisions; CPS ASEC's person key is (PH_SEQ, P_SEQ).
  - **Sizes:** site.py is 1,160 lines, sitemodel.py 606.
  - **Checks:** snapshots unchanged; 497 tests.

## Next

Phase 1, step 2b, later stages: the three large page methods (`using` 451 lines, `variable_page` 362, `release_page` 331) still compute facts inline. Pull those into the model (VariableFacts, ReleaseFacts, the examples) one page at a time, each checked by the snapshots, until the page modules only format.
