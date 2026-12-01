# Task 83 — Harmonize differences between releases

The design: [`../harmonization.md`](../harmonization.md).

## Description

Releases of a dataset differ in ways from trivial (the NSFG's `CASEID` and `CaseID`) to real (a question reworded). Keep what the publisher published as published, and add consistency beside it, labeled as ours, in four tiers: representation (a rule, no judgment), identity across releases (one name per chain of links), recodes (derived variables with a recipe and author), and real changes (documented only).

## Progress

- 2026-11-30: Allen, working on pdt-nsfg, asked that trivial differences such as name case be harmonized, as part of the point of the project, and for a general approach. Main proposed the four tiers; Allen asked for the design and this task. Design written; Allen answered its three questions the same day.

- 2026-11-30: tier 1 done for the NSFG, locally (toolkit 0.2.10, f94b9df; pdt-nsfg 863583c). Tier 2 (one name per lineage) done as Task 85 step 1, `metadata/lineages.jsonl`.

- 2026-12-01: tier 3 designed: [`../derived_variables.md`](../derived_variables.md). Derived variables have a recipe from a small vocabulary, are computed at `make data`, are stored in the common-format files and checked by recomputation, and can be concepts' members. The first set for pdt-nsfg is decoded month-unknown dates, 1988's first-marriage date, `EVRMARRY_PDT` and `MAREND01_PDT`. Allen's decisions (2026-12-01): the suffix `_H`; computed at `make data`; 1982's +9000 dates decoded as a hand judgment.

- 2026-12-01: tier 3, phase 1 done in toolkit 0.2.19 (local, not tagged):
  - **The vocabulary:** `pdt.derive` has five operations: copy, subtract_above, compare, recode and coalesce. The design's `flag` is a `compare`.
  - **Records:** in `derived_variables.jsonl`, read by `Repo.load` beside the source records. A file's identity hashes both files, unchanged where there are none.
  - **Values:** `make data` computes derived columns from the publisher's values; the reader is asked only for the inputs.
  - **Checks:** C2 (recipe shape, inputs in the release, no cycles, the suffix) and C3 (each stored column equals its recipe recomputed).
  - **Labels:** `load` reports each derived column as `derived`, with the recipe in words. The site's page opens with "Derived by …, not NCHS's variable", the recipe and links to its inputs.
  - **Lineages:** one derived name in a table is one variable across releases.
  - **STANDARD:** §5.7.

  Five sites regenerated with it give unchanged pages and agent files, apart from version stamps and remote-dependent lines. Tests: 427.

- 2026-12-01: tier 3, phase 2 built in pdt-nsfg (branch `derived-variables`, b5aacbe; not pushed). It has 39 derived records, defined in build/slice.yaml `derived:` and written by the build:
  - **Month-unknown dates, decoded, each with a `_MONTH_UNKNOWN_H` flag:** 1982 CMBIRTH, R7_CM, F21_1CM, F22_1CM (9000 + cm, below 10000, by judgment from the data) and 1988 F15MO, F19M1MO, F26M1MO, F27M1MO (90000 + cm, below 99000, by analogy with QDICMO's labels). QDICMO and A_3 have no such values in the data, so they aren't decoded.
  - **FIRST_MARRIAGE_CM_H (1988):** F19M1MO, else F15MO where FMARNO = 1.
  - **EVRMARRY_H (every release):** FMARITAL ≠ 6 in 1982–1995, then EVRMARRY.
  - **MAREND01_H (every release):** F18_1 and F23M1 recoded by their labels, then MAREND01.
  - **Concepts:** 1982's interview_date and birth_date now use R7_CM_H and CMBIRTH_H; first_marriage_date gains 1988.

  Checks:
  - EVRMARRY_H gives 4,651, 5,290 and 6,844 ever married in 1982, 1988 and 1995, MarriageNSFG's validator counts;
  - first_marriage_date covers every ever-married woman except 26 in 1988 (the replication run's 26 with no usable date);
  - `pdt check` 0 failures (C3 recomputes every derived column);
  - pdt-nsfg's tests pass.

  Toolkit additions: `subtract_above` takes an optional `below`, and `describe` reads better (0.2.19, local; 428 tests).

- 2026-12-01 (Allen): phase 2 published:
  - toolkit v0.2.19 tagged and pushed;
  - pdt-nsfg regenerated with it and pushed (e2d2d8a, 9fcfe09);
  - data release `data-2026-12-01.1` (49 assets, derived columns included), with USING.md and the README pinned to it.

  Checked from GitHub with an empty cache: EVRMARRY_H and first_marriage_date across all eleven releases, no warnings. pdt-nsfg #6 closed; #4 commented (the derived half done; the divorce and separation date concepts still open). marriagensfg-56 told.

## Decisions

- 2026-11-30 (Allen): the NSFG's names now, as v0.2.10; the extract writes standard names by default; derived variables take a per-dataset suffix.

## Findings

- 2026-11-30: of the published sites, only pdt-nsfg has names that differ by case alone between releases of one table: 20 (`CASEID`/`CaseID`, `CMINTVW`/`cmintvw`, `EVRMARRY`/`evrmarry`, `AGEBABY1`/`agebaby1`, …). Its links already join them ("same name, ignoring case"), but the 2022-2023 records, extracts and the page title use `CaseID`, while the page says "always under this name".
- pdt-nsfg's `metadata/derived/` holds derived properties (scale signatures), not derived variables; derived variables would be new.
