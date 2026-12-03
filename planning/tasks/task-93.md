# Task 93 — pdt-nsfg #11 and #12: when the first marriage ended

## Description

From MarriageNSFG's divorce analysis (its Task 25), filed 2026-12-02:

- [#11](https://github.com/AllenDowney/pdt-nsfg/issues/11): a female concept for the date the first marriage ended: DISFIRST (1982, 1988) and MARDIS01 (1995 on; a year from 2015-2017). The MARDIS01 and MAR1DISS lineages start at 2002 though 1995 has both. Women's MAR1DISS stops at 2013-2015 though NCHS publishes it in categories after. `first_separation_date`'s members are asked of different women in 1982 and 1988 (separated) than in 1995 (divorced).
- [#12](https://github.com/AllenDowney/pdt-nsfg/issues/12): men's 2002 MAREND01_H is recoded from MARREND4, which misses 129 men whose only marriage ended in separation; NCHS's MAREND1 (column 2738) types 703 of the 705 men with MARDIS01. Men's 2002 MAR1DISS (column 2743) isn't in the lineage.

## Progress

- 2026-12-02 (Allen): assigned to red.
- 2026-12-02 (red): done locally, pdt-nsfg a71fc70 (on 085e7d9). Built with the tagged v0.4.1 and checked after `make data`: 0 failures, C13 0 inferred, 14 repo tests passing.

### #11 (female)

- **New concept `first_marriage_end_date`**, in century months: DISFIRST (1982), DISFIRST_H (1988), MARDIS01 (1995 to 2013-2015).
  - 1982's DISFIRST has no month-unknown codes: its values run 642 to 995, plus 9999 "Missing". So it's used as it is.
  - 1988's DISFIRST has 310 values of 90000 plus the century month. They're decoded like the other 1988 dates (DISFIRST_H, with DISFIRST_MONTH_UNKNOWN_H marking them).
  - From 2015-2017, MARDIS01 is a year. Those releases are left out, as in first_marriage_date, and the MARDIS01 lineage links them with codes_changed.
  - The note gives NCHS's definition (2022-2023 recode specifications) and the issue's checks against the component dates.
- **Counts per release,** with `pdt.load`: 1982 1,507; 1988 1,995; 1995 2,537; 2002 1,550; 2006-2010 2,047; 2011-2013 995; 2013-2015 953. MARDIS01 in years: 2015-2017 1,039; 2017-2019 1,095; 2022-2023 739; 2024-2025 725.
- **Lineages:** 1995's MARDIS01 and MAR1DISS added (6,844 MAR1DISS values in 1995). The rule links both to 2002 with labels_changed.
- **Women's MAR1DISS from 2015-2017:** ordinal, five categories, in all four releases. The 2013-2015 → 2015-2017 link has codes_changed, as for men.
- **first_separation_date:** a note, not a split. It says who each member is asked of: separated women in 1982 and 1988 (346, 308), divorced women in 1995 (1,230). A divorced woman's separation date in 1982 and 1988 is in F20_1CM and F25M1MO, not in the repo. The note points to first_marriage_end_date for pooling.
  - Why a note: splitting would leave three one-release concepts with nothing to join. The repo doesn't have the other half of each population (F20_1CM, F25M1MO) to make the members alike. What a user needs across releases is first_marriage_end_date.
- **Roles:**
  - DISFIRST (1982 and 1988) is a recode by hand: it sits in NCHS's recodes in each file's layout.
  - 1995's MARDIS01 and MAR1DISS are recodes by nsfg_role_by_name.
  - The new derived variables are derived.
- **Left alone:** 1988 DISFIRST's format labels 0 "Never been married" and 99595/99696 (a shared format's labels), which the build reads as valid codes. None of them occurs in the data, so no correction is needed.

### #12 (male, 2002)

- **MAREND01_H** for 2002 now copies NCHS's recode MAREND1 ("How R's first marriage ended", column 2738). Its codes are MAREND01's: 1 divorced or annulled, 2 separated, 3 widowed. The note says why it changed from MARREND4.
  - Before: 576 typed (507 divorced, 58 separated, 11 widowed), and 129 of the 705 men with MARDIS01 had none.
  - After: 703 (582, 109, 12), and 2 of the 705 have none.
  - MAREND1 and MARREND4 disagree for 17 men who have both: 11 have MARREND4 separation and MAREND1 divorced, 5 the reverse, and 1 MARREND4 death and MAREND1 divorced. MARREND4 is the interview item about the first former wife; MAREND1 is NCHS's recode.
- **MAREND1** itself is in the male 2002 records (a recode by hand, from the layout: after AGER in column 2622).
- **Men's 2002 MAR1DISS** (1,754 values) has joined the lineage, linked to 2006-2010 as same_item.
- 2026-12-02: done; see task-82.md (the phase 2 sweep).
