# Task 84 — pdt-nsfg: what MarriageNSFG needs from it

## Description

On 2026-11-30 MarriageNSFG switched its 17 per-cycle readers to pdt-nsfg's common-format files, through `pdt.extract` (MarriageNSFG Task 22, commits `437fb76` and `f30073b`). Values and missing-code typing come from pdt-nsfg; MarriageNSFG keeps only its own recodes. Two things it needs from pdt-nsfg came out of that work. A third, one name for the case ID across releases, is Task 83.

1. **A data release.** MarriageNSFG finds pdt-nsfg's files in a sibling checkout (`../pdt-nsfg/data/processed`, or `PDT_NSFG`), which means building pdt-nsfg from NCHS's files first. Allen decided (2026-11-30) that MarriageNSFG should download a pdt-nsfg data release instead, checked against SHA-256 sums. That waits on pdt-nsfg publishing one: the ten female files, the seven male files from 2002 (the pregnancy files are not needed by MarriageNSFG).
2. **Codes labeled missing but typed valid.** pdt-nsfg's label rule did not catch these, so `pdt.extract` keeps them as values:

   | Release | Variable | Code | Label | In the data |
   |---|---|---|---|---|
   | 1982 | AGEBABY1 | 9999 | Missing | 6 |
   | 1982 | FMAR1MO | 99898 | Don't know, don't remember | 0 |
   | 1988 | QDICMO | 0 | Missing | 0 |
   | 1988 | F15MO, F19M1MO, A_3, F26M1MO, F27M1MO | 99898 | Don't know, don't remember | 0 |
   | 2017-2019 | fmarit | 0 | DON'T KNOW/REFUSED | 11 |
   | 2022-2023 | FMARIT | 0 | Don't Know/Refused | 22 |

   Found by scanning every record for a `valid` value whose label matches missing, refused, don't know, not ascertained or inapplicable. Only 1982 AGEBABY1 occurs among the variables MarriageNSFG reads; it nulls 9999 by hand, with a comment, until this is fixed. Some may be deliberate (a 9xxxx century month can mean "month unknown"); each needs a decision, not a blanket rule.

## Progress

- 2026-11-30: opened from MarriageNSFG, at Allen's request. Nothing changed in pdt-nsfg.
- 2026-11-30 (main, as Task 85 step 3): item 2 done in pdt-nsfg 525c02a. The missing-code rules are now version 0.2, and all ten codes are typed: dk for 99898, unspecified for "Missing", and dk and refused for FMARIT 0. A regression test is in `tests/`. MarriageNSFG can drop its hand null of 1982 AGEBABY1 9999 once it reads this version. Item 1, the data release, waits for `load` (Task 85 step 5).

- 2026-12-01 (main): done.
  - **Item 1, the data release:** published as `data-2026-11-30` and its successors (now `data-2026-12-01.1`). MarriageNSFG reads it through `pdt.load`.
  - **Item 2, the missing codes:** the ten codes and 1988's code 0 (issue #1) are typed.
  - **What came after:** later requests arrived as pdt-nsfg issues #1–#7. #1, #2, #3 and #6 are closed; #4 (the divorce and separation date concepts), #5 (male concepts) and #7 (documenting MARDAT01 vs CMMARRHX) are open.

- 2026-12-01: pdt-nsfg #4, #5 and #7 answered and closed (data release `data-2026-12-01.2`):
  - female `first_divorce_date` and `first_separation_date`;
  - six male concepts and a male `MAREND01_H`;
  - `first_marriage_date`'s note on MARDAT01 vs CMMARRHX, with the issue's counts reproduced.

  All seven of MarriageNSFG's issues are closed.

## Findings

- From the switch, for the record: comparing pdt-nsfg's `original=True` values with MarriageNSFG's old readers found them identical except that `read_fwf`'s fast float parser was one ULP off on 2002 and 2006-2010 weights (pdt-nsfg is right), and that the old SAS and fixed-width reads had silently dropped `CaseID` and 2022-2023 male `mar1diss` because of their case. pdt's case-insensitive lookup is what fixed those.
