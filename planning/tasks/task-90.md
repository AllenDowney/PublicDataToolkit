# Task 90 — pdt-nsfg issues #9 and #10: men's MAR1DISS and MARDIS01

## Description

Filed on pdt-nsfg on 2026-12-02 from MarriageNSFG's divorce analysis (its Task 25):

- [#9](https://github.com/AllenDowney/pdt-nsfg/issues/9): men's MAR1DISS is months between the first marriage and its end through 2013-2015, and five categories from 2015-2017 (1 = 0-12 months, ..., 5 = more than 4 years). Every release has `measure: continuous`, the releases form one lineage, and `load` stacks months and category codes in one column with no warning.
- [#10](https://github.com/AllenDowney/pdt-nsfg/issues/10): men's MARDIS01, "Year of dissolution of R's marriage to 1st wife", is in NCHS's 2022-2023 male codebook but in no male release of pdt-nsfg. It may exist in other male releases too. The women's MARDIS01 is there.

## Progress

- 2026-12-02 (Allen): check both; hand to a helper thread. Assigned to red.
