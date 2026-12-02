# Task 89 — Two follow-ups from moving the sites to v0.3.1

## Description

Noticed while moving all 19 sites to v0.3.1 (Task 88, 2026-12-02):

1. **GSS check time.** `make check` on pdt-gss with v0.3.1 took about 40 minutes, one core at full CPU with the data file (`data/processed/gss-7224r3a.parquet`) open. [Task 72](task-72.md) had the full GSS check under 2 minutes. The only change to `lib/pdt/check.py` since v0.2.15 is 546f815 (the derived-variable checks C2 and C3); the slowdown may also be elsewhere (`derive`, `load`, lineages).
2. **The `missing_by` example.** USING.md's Details give `missing_by={"EVRCHILN": {"inap": 0}}` on every site; EVRCHILN is an NSFG variable. It should name a variable from the site's own examples.

## Progress

- 2026-12-02 (Allen): hand both to red.
