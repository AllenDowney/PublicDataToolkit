# Task 92 — load: missing_by on a concept leaks onto its members

## Description

[pdt-nsfg #8](https://github.com/AllenDowney/pdt-nsfg/issues/8) (2026-12-01): with `load(..., ["TIMESMAR", "number_of_marriages"], missing_by={"number_of_marriages": {"inap": 0}})`, the plain TIMESMAR column also comes back with inapplicable read as 0. The same happens to EVRCHILN with number_of_biological_children. `missing_by` should apply only to the name it's keyed by. MarriageNSFG works around it by masking the zeros back to NaN.

A toolkit fix, on the held branch v042 (batched for the end-of-phase-2 tag).

## Progress

- 2026-12-02 (Allen): assigned to yellow.
- 2026-12-02 (yellow): fixed on the held branch v042 (worktree ~/pdt-toolkit-v042), on top of 53b8cd7.
  - **Cause:** `load` reads each source column once into a frame keyed by the source record's name, and `missing_by` overwrote that frame column in place. A concept (number_of_marriages) and its member asked for by name (TIMESMAR) read the same source column, so both output columns got the concept's replacements.
  - **Fix:** the replaced values are kept apart and used only for the column `missing_by` names. The report's missing_by transform names that column. `missing=` still applies to every column.
  - **Test:** `test_missing_by_a_concept_stays_off_its_member` in test_load.py, with a concept over MARITAL. It fails without the fix and checks `missing_by` on the concept, on the member, and with `missing=` for both. Full suite: 530 passed, 1 skipped (the data-dict CLI); snapshots: 69 passed.
  - **Local pdt-nsfg, 2002 male, with `missing_by={"number_of_marriages": {"inap": 0}}`:** at 53b8cd7, TIMESMAR has 2 NaN and 3,174 zeros, the issue's numbers; with the fix, TIMESMAR keeps 3,176 NaN and number_of_marriages has 2 NaN and 3,174 zeros. EVRCHILN and number_of_biological_children behave the same.
- 2026-12-02: done; see task-82.md (the phase 2 sweep).
