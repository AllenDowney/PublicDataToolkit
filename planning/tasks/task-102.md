# Task 102 — Toolkit batch after v0.6.1

**Status:** `DOING (pdt-gss)`. v0.7.0 tagged on 2026-12-31 with the Task 94 fixes and what was on `main`; the terms field waits for GESIS (Task 96), and pdt-brfss's key is that repo's change. Next: move the sites. Collected on 2026-12-30 from notes in other tasks.

## Fixes noted in Task 94

- C6's implied-decimals warning: skip variables whose labels state the scaled value (NSFG ADDEXP 1982-1995, a false positive).
- C6's U+FFFD warning: skip provenance notes that quote the source as printed (pdt-brfss 2024, 21 records).
- C14's blank-labels warning: skip identifiers, weights and plausible values (PISA).
- C14: skip free-text "other, specify" variables (HINTS CaOther_OS, ReasonTest_Other_OS).
- C14: compare '09' (text) and 9 as the same value (Pulse week55 EST_ST).
- `pdt package`: include superseded releases by default, since `load(releases=...)` accepts them.
- `load(table=...)`: print a caution when a cross-table concept's releases are in another table and are skipped, and list a cross-table concept's tables in `agent/index.md`.
- pdt-brfss declares no key, so `load` warns; it could declare SEQNO with the year.

## From other tasks

- Already on `main`, unreleased: the experimental `similar` filter, `pdt embed` and the `embed` extra (Task 98), and the change to STANDARD.md §8 and the schema on terms that are silent or ambiguous.
- A terms field for AI processing of data files, separate from `llm_processing`, which covers documentation (Task 96, after GESIS's answer).

## Then

Tag, and move the sites still on v0.6.0 (Allen, 2026-12-09: at the next sweep).

## Log

- 2026-12-31 (Allen): do the Task 94 fixes, then tag v0.7.0, without the terms field.
- 2026-12-31 (pdt-gss thread): v0.7.0. Each fix has a test, and each was run on the repo that reported it:
  - C6, implied decimals: skipped when the labels that state a number state each code divided by 10^d, in digits or words ("One and one half"). pdt-nsfg: no warning (ADDEXP gone); a variable whose labels state the unscaled code still warns.
  - C6, U+FFFD: `provenance` isn't scanned. pdt-brfss 2024: 2 records, down from 23; both real (INCOME3's and DIABETE4's question text quote as printed).
  - C14, labels blanked: skips identifiers, weights, continuous variables and members of `plausible_values` groups. pdt-pisa: no warning.
  - C14, links in the data: free text (string, no labeled valid codes, not categorical or ordinal) is skipped as identifiers are; a whole number stored as text compares as the number. pdt-hints: 244 links compared, no warning; pdt-pulse: 1,025, no warning.
  - `pdt package`: by default the current and superseded releases; `--all` adds withdrawn ones; the refusal for a missing file says to name releases with `--release`. STANDARD.md §8 changed to match. Only pdt-yrbss ships data and has superseded releases, and it already ships them; pdt-gss's data are build-only.
  - `load(table=...)`: a caution when a concept's releases are skipped because its member is in another table (pdt-nhis `obese` with `table="adult"`: 2016-2018 in samadult). `agent/index.md` lists such a concept's tables with their releases.
  - STANDARD.md's C14 row says what's skipped.
- Not done here: pdt-brfss declaring SEQNO with the year as its key, a change in that repo for its owner; the terms field for AI processing of data files (Task 96, after GESIS).
