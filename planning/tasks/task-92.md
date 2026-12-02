# Task 92 — load: missing_by on a concept leaks onto its members

## Description

[pdt-nsfg #8](https://github.com/AllenDowney/pdt-nsfg/issues/8) (2026-12-01): with `load(..., ["TIMESMAR", "number_of_marriages"], missing_by={"number_of_marriages": {"inap": 0}})`, the plain TIMESMAR column also comes back with inapplicable read as 0. The same happens to EVRCHILN with number_of_biological_children. `missing_by` should apply only to the name it's keyed by. MarriageNSFG works around it by masking the zeros back to NaN.

A toolkit fix, on the held branch v042 (batched for the end-of-phase-2 tag).

## Progress

- 2026-12-02 (Allen): assigned to yellow.
