# Task 90 — pdt-nsfg issues #9 and #10: men's MAR1DISS and MARDIS01

## Description

Filed on pdt-nsfg on 2026-12-02 from MarriageNSFG's divorce analysis (its Task 25):

- [#9](https://github.com/AllenDowney/pdt-nsfg/issues/9): men's MAR1DISS is months between the first marriage and its end through 2013-2015, and five categories from 2015-2017 (1 = 0-12 months, ..., 5 = more than 4 years). Every release has `measure: continuous`, the releases form one lineage, and `load` stacks months and category codes in one column with no warning.
- [#10](https://github.com/AllenDowney/pdt-nsfg/issues/10): men's MARDIS01, "Year of dissolution of R's marriage to 1st wife", is in NCHS's 2022-2023 male codebook but in no male release of pdt-nsfg. It may exist in other male releases too. The women's MARDIS01 is there.

## Progress

- 2026-12-02 (Allen): check both; hand to a helper thread. Assigned to red.
- 2026-12-02 (red): both fixed in pdt-nsfg 2c47d09 (local; not pushed; issues not commented on or closed; no data release). Records rebuilt, `make data` rerun, views made with v0.4.0, `pdt check` 0 failures (C13 warnings only), pdt-nsfg tests pass (new `tests/test_units.py`).

## #9: men's MAR1DISS

**What NCHS publishes.** The setup programs give men's MAR1DISS 3 columns through 2013-2015 (months, 0 to 995 in the codebooks) and 1 column from 2015-2017 (five categories: 1 = 0-12 months, 2 = 13-24, 3 = 25-36, 4 = 37-48, 5 = more than 4 years). The 2017-2019 recode codebook, the 2022-2023 and 2024-2025 codebooks agree (the last two label it "(categorical)"). The 2002 male file has MAR1DISS too (months), but the slice never included it for men.

**Why it was one lineage with no warning.** Every release had `measure: continuous` (slice.yaml sets measure by name), and link rule `nsfg_identical_documentation` 0.8 allowed codes 1-5 as "in 2013-2015's range 0-388", so the 2013-2015 -> 2015-2017 link was `same_item`. `load` cautions only on links beyond same_item and renamed, so it stacked months and codes silently.

**Fix.**
- slice.yaml: a table can override `measure` for its names, with its own author and date. Men's MAR1DISS is `ordinal` in 2015-2017, 2017-2019, 2022-2023 and 2024-2025 (by hand, Task 90).
- Rule `nsfg_identical_documentation` 0.9 (count and same-name rules 0.4): a code inside the other release's range is the same value only when both records have the same measure; a change of measure is `codes_changed`, and the note says so. Only this one link changed; no other linked pair differs in measure.
- The 2013-2015 -> 2015-2017 link is now `codes_changed`, so the site shows the change and `load` adds a caution. The lineage stays one (STANDARD §5.5: a lineage spans changes and its links mark them).

| release | men's MAR1DISS (load, `data/processed` rebuilt) |
|---|---|
| 2006-2010 | months 0-325, n = 3,735 |
| 2011-2013 | months 0-302, n = 1,684 |
| 2013-2015 | months 0-388, n = 1,611 |
| 2015-2017 | 1: 196, 2: 158, 3: 157, 4: 113, 5: 1,146 |
| 2017-2019 | 1: 197, 2: 215, 3: 163, 4: 115, 5: 1,271 |
| 2022-2023 | 1: 143, 2: 134, 3: 97, 4: 97, 5: 1,151 |
| 2024-2025 | 1: 154, 2: 112, 3: 139, 4: 138, 5: 1,062 |

**The same unit change in the date recodes.** MARDAT01 and MARDIS01 are century months through 2013-2015 and years from 2015-2017, in both tables. The rule saw only a label change (`labels_changed`, which the site treats as the same meaning). Hand links in slice.yaml (`changes` for 2015-2017) now give `codes_changed, labels_changed` with a note on the unit, for women and men. The concepts already stop at 2013-2015 for this reason.

**Women's MAR1DISS** changes the same way at NCHS (1 column, five categories from 2015-2017; the 2017-2019 codebook lists them), but this repo carries it for women only through 2013-2015, so nothing mixes. If it's added later, it needs the same measure override.

**Still a caution, not a refusal.** `load(["MAR1DISS"], table="male")` across all releases still gives one column, with a caution in the report. Two stronger options, for Allen:
- Split the lineage (no link at 2015-2017). Under §5.5 the name MAR1DISS is then retired; `load` refuses it and names the successors (MAR1DISS@2013-2015 and MAR1DISS@2024-2025). Clients that load MAR1DISS by name would break.
- A derived variable, MAR1DISS_H: months collapsed to NCHS's five categories in 2006-2010 to 2013-2015, MAR1DISS as it is from 2015-2017, one unit throughout. The cut points are NCHS's own labels, so the mapping is the publisher's. `pdt.derive`'s `recode` maps code by code, so it would need a map of about 1,000 months or a new range operation in the toolkit. Not built. Whether 0 months ("less than 1 month") goes in category 1 is clear from NCHS's "0-12 months".

## #10: men's MARDIS01

**Cause: the slice spec**, not a parser gap. The male lists in slice.yaml follow MarriageNSFG's male columns (`nsfg/marriage.py`), which have `mar1diss` and `cmdivw` but no `mardis01`. NCHS publishes MARDIS01 in every male release: 2002 (CM, VARLABEL "CM DATE WHEN R'S FIRST MARRIAGE ENDED"), 2006-2010, 2011-2013, 2013-2015 (CM), 2015-2017, 2017-2019, 2022-2023 (VARNUM 89, 416 cases), 2024-2025 (years).

**Added** to all eight male releases. Links follow the women's exactly, pair by pair (labels_changed, same_item, codes_changed, the new hand link at 2015-2017, codes_changed, universe_changed with labels_changed, labels_changed). No concept: the women's MARDIS01 has none. Three inferred blank-is-inapplicable corrections came with it (2011-2013, 2013-2015, 2015-2017), as for women. `load` gives it for men: n = 705, 1,236, 592, 545 (century months), then 617, 718, 416, 443 (years).

**Other female-list names NCHS also publishes for men but the male lists leave out** (by name in the male documentation; not added): AGEBABY1 (2002 to 2017-2019), NCHILDHH (2006-2010 to 2022-2023), DEGREES (2002, 2006-2010), HAVEDEG and MAR1DISS (2002), and in the later releases CURRPRTS, FMARIT, RMARIT, HIEDUC_I, RSCRAGE, SAMLIFENUM, SSMARCOH. A name match may be a mention in another variable's text, so each would need checking before adding.

**Noticed, not changed.** The 2017-2019 -> 2022-2023 MARDIS01 link (both tables) lists `universe_changed` because the universe text changed "GT" to ">": a false positive of the text comparison.
- 2026-12-02 (Allen): keep MAR1DISS as one variable with the `codes_changed` caution; no split, no derived MAR1DISS_H. Published: pdt-nsfg 2c47d09 pushed; data release [data-2026-12-02](https://github.com/AllenDowney/pdt-nsfg/releases/tag/data-2026-12-02) (64 assets, packaged with v0.4.1); examples point to it (dfdd4f9, views with v0.4.1). `load` from GitHub with an empty cache gives men's MARDIS01 in all eight releases (416 in 2022-2023) and the MAR1DISS caution in the report. #9 and #10 commented on and closed.
