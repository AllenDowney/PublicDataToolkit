# Task 102 — Toolkit batch after v0.6.1

**Status:** `TODO`. Collected on 2026-12-30 from notes in other tasks; nothing is built except where it says so.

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
