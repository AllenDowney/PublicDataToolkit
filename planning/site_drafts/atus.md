<!-- Brief for pdt-atus's site (Task 81, panels and time use, second site), written on 2026-11-29 from pdt-atus's
records, dataset.yaml, sources.yaml, build/, the converted 2003-2025 files and BLS's User's Guide (September 2026,
the local copy in data/raw; bls.gov refuses scripted access), before reading the current pages. -->

# The ATUS reader

An economist, sociologist or public-health researcher studying how people spend their time (paid and unpaid work,
childcare, eldercare, sleep, leisure, commuting), in Stata, R or Python, usually pooling years. Many have used
ATUS-X (IPUMS) or BLS's own published tables. Their questions:

- Which activity codes add up to the category I care about, and did the codes change between years?
- How do I get minutes per day on an activity for each respondent, from the summary file or from the activity file?
- Which weight, and why do the weights add up to person-days rather than people?
- What happened in 2020?
- How do I join the activity file to respondent characteristics, and the respondents to their replicate weights?
- Which variables come from the respondent's last CPS interview rather than the ATUS interview?

How the ATUS differs from the sites so far:

| | NSFG / GSS / CPS ASEC | NLSY97 | ATUS |
|---|---|---|---|
| A release | a cycle, a revision, a year | the cohort file through round 21 | BLS's multi-year files, 2003-2025 (one release here) |
| Time inside a release | none, or the year column | rounds | the diary year (TUYEAR); each respondent reports one day, once |
| Who | different people each wave | the same people each round | different people each year: one person aged 15+ from a household that finished its eighth CPS interview |
| Files | one or a hierarchy | person, person-round | respondent, activity summary (one row each), activity (one row per diary activity), replicate weights (one row each) |
| How files connect | ids | PUBID | TUCASEID in all four; the activity file's key adds TUACTIVITY_N |
| What a value is | an answer | an answer or a created variable | answers, CPS variables carried over, and minutes on each activity code computed by BLS from the diary (t010101 ...) |
| Codes | per variable | per variable | the activity lexicon: 6-digit codes and two tiers, shared by TRCODEP, TRTIER2P, TRTIER1P and the summary columns; BLS revised it over the years |
| Weights | people | people, per round | person-days: TUFNWGTP (2006 method) every year but 2020, TU20FWGT in 2020 (and 2019, for pooling); 160 replicate weights (Fay's method, from the CPS) |

## Facts checked (2026-11-29)

In the converted files: respondent and summary 258,954 rows each, activity 4,994,172, replicates 258,954 (BLS's
Repl0325_info.txt: "one record for each respondent to the ATUS"). TUFNWGTP is -1 for all 8,782 respondents of 2020
and positive in every other year; TU20FWGT has values in 2019 (9,435) and 2020 (8,782) only. Each year's TUFNWGTP
summed and divided by 365 gives 225 million (2003) to 278 million (2025), the population aged 15 and over, as person-
days should. From the User's Guide: the ATUS universe is the CPS's (civilian, noninstitutional population in occupied
households); one person 15 or older per household, interviewed once about the previous day, by telephone; weights
"indicate the number of person-days the respondent represents" (§7.1); multi-year users use TUFNWGTP, and TU20FWGT
for 2020 (§7.2); collection was suspended March 18 - May 9, 2020; the replicates are Fay's modified balanced
half-sample method, variance 4/160 times the sum of squared differences (§7.5).

Words: *diary day*, *activity*, *activity code* and *lexicon* (BLS's), *first-tier and second-tier categories*,
*person-days*, *respondent*, *the CPS interview* (eighth month), *replicate weights*.

---

# Pages

- **Home:** what pdt-atus covers (selected respondent and summary variables, every activity column, the activity
  file's codes), what it does (the lexicon as shared code lists, codes by year, checked conversion), what stays with
  the reader (which activity codes make a category, how to aggregate, weights).
- **Release page (summary file):** one row per respondent; minutes on each activity code; joins on TUCASEID;
  weights by year and 2020; person-days.
- **Variable pages:** an answer (TELFS?), the weight (TUFNWGTP), an ID (TUCASEID), an activity column (t010101,
  sleeping: minutes, computed by BLS, its lexicon code), the activity code (TRCODEP, a code list), a CPS variable
  (PEEDUCA), a top-coded number (TRERNWA, weekly earnings).
- **Using:** joining activity to respondent; weights as person-days; 2020; replicate weights.

# Inputs to check in pdt-atus

- dataset.yaml: short title (ATUS), publisher short name (BLS), scope, description, terms summary (BLS's copyright
  page as read 2026-11-20; no basis yet, as for the NLSY97), notice, citation, design notes (a person's name in the
  replicate note), table labels and descriptions, references.
- Build: provenance notes in plain words, rule names, variable types (summary columns computed; CPS variables).

## Done in pdt-atus before the review (1773d47, 2026-11-29)

- TRERNWA's label says "(2 implied decimals)" but the record had none: an extract gave 288461 for $2,884.61. Checked in
  the data: maximum 288461 every year to 2023 (the dictionary's top code), 1,195,253 in 2024 and 1,325,823 in 2025
  (BLS's June 2024 rule). The build now reads implied decimals from a label and marks a top code from the dictionary's
  note.
- The 431 activity columns are `computed`, not `recode`: Sum0325_info.txt calls them "the total number of minutes
  that each respondent spent doing each 6-digit activity".
- dataset.yaml: short title (ATUS), short name (BLS), scope, description checked against the User's Guide, short table
  labels with descriptions (rows, 2020's weights and replicates checked), terms summary without the robots sentence,
  no notice, no personal name in the replicate note.

## Review

**First pass (Sonnet, 2026-11-29),** on home, About, Using, three release pages and 8 variable pages: 7 high, 8
medium, 6 low.

Verified and applied:

| Finding | Checked | Change |
|---|---|---|
| TRCODEP "nonmissing" counts include the codes the page calls missing | data: 51,467 rows have tier-50 data codes | availability leaves out codes the record or its code list classifies as missing: 4,942,705 (also TRTIER1P, TRTIER2P) |
| Pooling 2019 and 2020: TU20FWGT also has 2019 values | User's Guide §9.2: made for 2019 "to facilitate analyses with 2019 data"; no annual estimates from 2020 | weight notes say so |
| No standard-error guidance | User's Guide §7.5 | design note: 160 replicates per final weight; here TUFNWGTP's, 2020 all -1 |
| The 4 a.m. diary day | User's Guide, interview section S4 | description |
| 2013 and 2025 shutdowns | User's Guide | wave note |
| "Every respondent has a row in the replicate weights file" hides 2020 | data | respondent file description adds that 2020's replicates are -1 |

Sent to main as generator requests: A1-A6 (before the review) and A7-A13 (extract commands with year-specific
weights, the checksum sentence for manual sources without `convert`, the "whole sample" column heading, the merge
example's validate and the activity file, the codes table's run-together "Column:", the missing-values table against
the code lists, `--accept-terms` where the publisher states no terms).

Declined: links to TTOT, TTWK, TTHR and TRWERNAL (not in the selection); -1 "Blank" as unspecified (BLS gives no
reason); TUELDER's "[REF_MONTH]" (BLS's label, verbatim); TELFS as derived (the type follows BLS's naming rule);
nominal dollars (no claim made); zero minutes (the unit says minutes).

**Second pass (Sonnet, 2026-11-29, toolkit v0.2.7 pages):** 6 high, 6 medium, 1 low. The v0.2.7 batch fixed A1 (weights
as objects), A7 (commands with both weights and TUYEAR), A3/A8 (manual downloads, the checksum sentence).

Verified and applied in pdt-atus:

| Finding | Checked | Change |
|---|---|---|
| TU20FWGT's 2019 count includes non-positive weights; range starts at 1 | data: 1,466 respondents of 2019 have 0, all with diary dates 2019-03-18 to 2019-05-09; the dictionary's note says positive values only outside that window; none in 2020 | code 0 labeled "No weight: diary day from March 18 to May 9" (rule atus_tu20_zero) |
| No rule for combining the two weights | | design note: TU20FWGT where TUYEAR is 2020, TUFNWGTP otherwise |
| "4 files" while BLS publishes about ten | | scope names the files not included |
| TU20FWGT's standard errors | User's Guide (pandemic replicate weights file, 2019-2020) | design and replicate notes say where they are |
| Shutdowns unsourced on the page | User's Guide, local PDF | the two BLS notices linked |

Sent to main: G13 on Using ("nothing is lost or changed in conversion"), "see the note on the data file above" (both
sites), A12 (tier code 50 under four kinds), A10 (merge example; no activity-file example), the activity page's
example without TUACTDUR24.

Declined: tier-50 codes as "missing" in TRCODEP (the code is unknown; the duration and the summary minutes stay
values, and no rows are dropped); -1 Blank as unspecified (BLS gives no reason); nominal dollars (no claim made);
"Pooled" (BLS's own label).

Next round in pdt-atus: a reason on the measure judgments (as in pdt-nlsy97); whether activity columns should carry
the years a code was in use where the lexicon dates it, since a 0 in an early year may mean the code didn't exist.
