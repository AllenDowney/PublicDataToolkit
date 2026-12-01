# Task 87 — NSFG pregnancy files for the earlier cycles

The plan: [`../nsfg_pregnancy_files.md`](../nsfg_pregnancy_files.md).

## Description

pdt-nsfg has pregnancy files for 2017–2019, 2022–2023 and 2024–2025 only. The earlier cycles were added for MarriageNSFG, which doesn't need them. NCHS publishes a pregnancy file for every cycle pdt-nsfg has, 1982 through 2015–2017; 1982's are records in the same data file as its respondents. Add a `pregnancy` table to each of those releases, with the variables the recent releases have, through a new data release.

## Progress

- 2026-12-01 (Allen): add a task and a plan. Plan written; NCHS's files listed from its FTP site. Not started.
- 2026-12-01 (Allen): the recent releases' variables are enough; include every cycle, 1982 through 2015–2017.
- 2026-12-01 (red): done in pdt-nsfg ca5eab9, committed locally; not pushed, no data release. `make data`: every table round-trips exactly; `pdt check` (0.3.0, the same lib as tag v0.3.0): 0 failures. Views regenerated with v0.3.0 (USING.md pins it).

## Files added (sources.yaml, fetched 2026-12-01, sizes match NCHS's FTP listing)

| Release | Data | Setup program | Codebook |
|---|---|---|---|
| 1982 | none: 1982NSFGData.dat (nsfg-1982-female-dat), records with rec_type not 0 | 1982PregSetup.sas | none |
| 1988 | 1988PregData.dat (fixed 3,553-byte records) | 1988PregSetup.sas | none |
| 1995 | 1995PregData.dat | 1995FemPregFile.sas | none |
| 2002 | 2002FemPreg.dat | 2002FemPregInput, ValueLabel, VarLabel.sas | Cycle6Codebook-Pregnancy.pdf, for codes the setup program doesn't label, as the respondent files use Cycle6Codebook-Female |
| 2006-2010 to 2015-2017 | 2006_2010_FemPreg.dat, 20xx_20xx_FemPregData.dat | 20xx_20xx_FemPregSetup.sas | none |

The respondent files from 2006-2010 on and before 2002 are documented by their setup programs alone, so the pregnancy files follow that. NCHS's Cycle5Codebook-Pregnancy.pdf exists but isn't needed: the 1995 setup program labels every code that occurs except the blank.

## Variables per release

| Release | Key | Outcome | Sex, birthweight | Before first marriage | Design |
|---|---|---|---|---|---|
| 1982 | CASEID, BPREC | OUTCOME, ORDER1, AGEPREG | B20_1 | FMAROUT | none in the records (blank): the respondent's |
| 1988 | SEQNUM, PREG_NUM | OUTCOME, AGEPREG | B12_1, LOW1 | FMAROUT | W_5 |
| 1995 | CASEID, PREGORDR | OUTCOME, OUTCOMEI, AGEPREG | KIDSSEX1, LBW1 | FMAROUT2 | POST_WT, RELIGION |
| 2002 | CASEID, PREGORDR | OUTCOME, OUTCOME_I, BIRTHORD, AGEPREG | BABYSEX, LBW1 | PMARPREG | FINALWGT, SEST, SECU_P, RELIGION |
| 2006-2010 to 2015-2017 | CASEID, PREGORDR | OUTCOME, OUTCOME_I, BIRTHORD, AGEPREG | BABYSEX1, LBW1 | PMARPREG | WGTQ1Q16 / WGT20xx_20xx, SEST, SECU, RELIGION |
| 2017-2019 | as before | as before | LBW1 added (its public file has no baby's sex) | PMARPREG | as before |

Choices:
- Birthweight: 2022-2023's BIRTHWGT is "BC-7 Birthweight of live birth from this pregnancy (if singleton)", 1 "weighed at least 5 1/2 pounds", 2 less. The nearest earlier variable is NCHS's low-birthweight recode, LBW1 (1995 to 2017-2019; 1 low, 2 not) and LOW1 (1988; 1 low, 0 not). Pounds and ounces (BIRTHWGT_LB1/OZ1 and earlier names) aren't in the recent tables, so they're left out. 1982 has no recode, only B29_1, a don't-know follow-up.
- Before first marriage: PMARPREG from 2002; before that, NCHS's formal marital status at the outcome in two categories (1 never, 2 ever married), the same meaning and codes.
- Baby's sex: the first baby's for every live birth; 2022-2023's BABYSEX is for single births only (in the concept's note).
- 1988's OUTCOME has single outcomes 1-5 in the data. The double and triple outcomes are in OUTCOME1 to OUTCOME3, each baby's outcome for 115 multiple pregnancies, left out.

## Corrections and build changes

- 1982: the pregnancy records' FINALWT, PSUCODE and PSEUDOST are blank in all 13,768 records, so the table declares no design; its description says to join female on CASEID.
- AGEPREG implied decimals (2 places): NCHS's labels state the scale for 2002, 2006-2010 and 2011-2013 ("0-1999 UNDER 20 YEARS") and 1988 (each value labeled with its year); by hand for 1982 (1008-4267), 1995 (1108-4442) and 2013-2015 (825-4350). 2015-2017 on: whole years.
- 1988 AGEPREG's 3,398 per-value labels are collapsed into 34 labeled ranges (a build rule for runs of ten or more). NCHS's labels skip 2060, which doesn't occur.
- 2002 LBW1's code 2 (8,370) was unresolved because the codebook prints one space before the count; the supplement reader now takes that form. This also gives 2002 female HAVEDEG's blank NCHS's label "inapplicable" (3,430), replacing an inferred correction.
- Blanks that the setup programs don't label get the build's inferred "inapplicable" correction, as in the respondent files: 28 new ones (75 in all).

## Links judged by hand (rule links, checked against the setup programs)

- OUTCOME 1988 -> 1995: codes_changed, labels_changed. Right: 1982 and 1988 code 3 miscarriage, 4 stillbirth, 5 current pregnancy; from 1995, 3 stillbirth, 4 miscarriage, 5 ectopic, 6 current. The counts confirm it.
- OUTCOME 1982 -> 1988: labels_changed (5 "Current pregnancy" vs "Currently pregnant"). Right.
- FMAROUT and AGEPREG 1982 -> 1988: codes_changed (1982's 9 "Not ascertained" and 9999). Right.
- RELIGION 1995 -> 2002: codes_changed (1995: 0 none, 1 Protestant, 2 Catholic; 2002: 1 none, 2 Catholic, 3 Protestant). Right.
- BABYSEX 2002 -> 2022-2023, across the BABYSEX1 releases: codes_changed, labels_changed ("1st liveborn baby" vs "if singleton"). The same name, but the universe narrowed; the note quotes both labels.
- AGEPREG 2013-2015 -> 2015-2017: same_item, though NCHS moved from hundredths of a year to whole years. The rule doesn't compare implied_decimals. AGEBABY1 (female) has the same link. Reported to main.
- Not linked: different names (BPREC, PREG_NUM, PREGORDR; ORDER1, BIRTHORD; LOW1, LBW1; the sex variables). The concepts cover the ones whose codes agree.

## Concepts

Added for the pregnancy table, following the female and male pattern (one variable per release, one unit, from NCHS's labels): case_id (1988 SEQNUM), pregnancy_number (1982 BPREC, 1988 PREG_NUM, then PREGORDR), birth_order (1982 ORDER1, 2002 on BIRTHORD), baby_sex, pregnancy_before_first_marriage. Not added: pregnancy_outcome and age_at_pregnancy_end, because OUTCOME and AGEPREG have one name in every release and their lineages already give one column. A concept would also hide OUTCOME's code change. Not added for low birthweight: it's coded three ways. Checked with `pdt.loader.load` across all eleven releases.

## Follow-up: Allen's decisions on the two link flags (2026-12-01), pdt-nsfg a149623

- Implied decimals: rules nsfg_identical_documentation 0.8, nsfg_count_labels_reworded 0.3 and nsfg_same_name 0.3 record a pair whose implied decimals differ as `codes_changed`, never `same_item`. STANDARD.md §5.2 defines `codes_changed` as "The value set changed". `range_changed` requires "every code kept its meaning", and a stored number doesn't keep it (AGEPREG 2408 is 24.08 years in 2013-2015; 24 is 24 years in 2015-2017). The link's note says so.
- BABYSEX 2002 -> 2022-2023: a hand link (Claude, 2026-12-01) with codes_changed, labels_changed and universe_changed, quoting both labels. slice.yaml hand links can now name `from_release` to join releases across a gap.
- Links whose relations changed (3 of 452; no link added or removed):
  - female AGEBABY1 2013-2015 -> 2015-2017: same_item -> codes_changed
  - pregnancy AGEPREG 2013-2015 -> 2015-2017: same_item -> codes_changed
  - pregnancy BABYSEX 2002 -> 2022-2023: codes_changed, labels_changed -> + universe_changed (rule -> hand)
- Other notes that changed: 8 count-rule links cite rule 0.8 instead of 0.7. The 5 existing hand links' origin note now says "both releases' NCHS documentation" instead of "both cycles' codebooks". Records, corrections and lineages are unchanged, so `make data` wasn't rerun. `pdt check`: 0 failures. Views made with v0.3.0.
- 2026-12-01 (main): published, with Allen's OK. pdt-nsfg pushed (a149623, then 6a05086, the examples on the new version). Data release [data-2026-12-01.3](https://github.com/AllenDowney/pdt-nsfg/releases/tag/data-2026-12-01.3): 64 assets, packaged with v0.3.0. `load` from GitHub with an empty cache gives 139,833 pregnancies across all 11 releases.
