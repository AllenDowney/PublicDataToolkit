<!-- Brief for pdt-nlsy97's site (Task 81, pilot for panels and time use), written on 2026-11-29 from pdt-nlsy97's
records, dataset.yaml, sources.yaml, build/, the converted 1997-2023 files and NLS's pages (read 2026-11-29), before
reading the current pages. The NSFG, GSS and CPS ASEC briefs set the generic structure; this file records what an
NLSY97 reader needs that differs. -->

# The NLSY97 reader

An economist, sociologist or demographer studying the transition to adulthood (schooling, work, earnings, family
formation, health, risky behavior), working in Stata, R or Python, almost always longitudinally: following the same
people across rounds. Many have downloaded extracts from NLS's Investigator, with its R-numbers (reference numbers)
for column names, and written code that renames and reshapes them. Their questions:

- Which rounds asked this question, and what is its reference number in each?
- How do I get one row per person and round instead of one column per question and round?
- What do -1 to -5 mean, and which rows are people who weren't interviewed that round?
- Which weight goes with which round, and what do I do across several rounds? Where are the strata and PSUs?
- Is this a question someone answered, or a variable NLS created from several answers?
- What month or age does an answer refer to, when rounds are a year or two apart and people miss rounds?

How the NLSY97 differs from the NSFG, GSS and CPS ASEC, for the site:

| | NSFG | GSS | CPS ASEC | NLSY97 |
|---|---|---|---|---|
| A release | a survey cycle | a revision of one cumulative file | one ASEC year | NLS's cohort file through the latest round: 1997-2023, rounds 1-21 (one release here) |
| Time inside a release | none | 35 survey years, `year` column | none | 21 rounds, each a survey year: annual 1997-2011, every two years 2013-2023 |
| Who | different people each cycle | different people each year | different people each year | the same 8,984 people every round (a panel) |
| Files | female, male, pregnancy | one | household, family, person | NLS publishes one wide file (305,325 columns, one per question and round); pdt-nlsy97 makes two: `person` (one row per person) and `person_year` (one row per person and round) |
| How files connect | pregnancy → respondent | (none) | person → household, family | `person_year` → `person` on PUBID |
| Not interviewed | n/a | n/a | noninterviewed households, weight 0 | a person not interviewed in a round has a `person_year` row with -5 in every question and weight 0; RNI gives the reason |
| Missing values | numeric codes | Stata extended missing | NIU codes | NLS's reserved codes -1 refusal, -2 don't know, -3 invalid skip, -4 valid skip, -5 non-interview |
| Kinds of variable | answers, recodes | answers, a few created | answers, recodes, flags | answers (YHEA-100), created variables (CV_*, made by NLS from several answers), symbols (KEY!*, set by survey staff to route the interview), event-history arrays (MAR_STATUS, one created variable per month) |
| Weights | one per file | several, by years | one per file, implied decimals | one weight per round (SAMPLING_WEIGHT_CC, 2 implied decimals, 0 for a round the person missed); VSTRAT and VPSU are per person, in the other file |

## Facts checked (2026-11-29)

In the converted files: `person` 8,984 rows; `person_year` 188,664 rows (8,984 × 21). SAMPLING_WEIGHT_CC summed by round
and divided by 100 gives 19,378,453 in every round, as NLS's Table 1 says (Sample Weights & Design Effects page);
weights are 0, never -5, for people not interviewed (598 in 1998 rising to 2,415 in 2023). The count of positive
weights matches Table 1 in 14 rounds and is 1-2 lower in the other 7; Table 1's counts stay off the pages.
CV_AGE_INT_DATE holds exact ages in every round (2023: 38-44); the codebook's "29: Age 29 or greater" (2008) and
"30 TO 31: Age 30 or greater" (2009) are display bins, not top codes. CV_INCOME_FAMILY is top-coded each round at the
2% level, with the top 2% given their average (NLS's note in the codebook entry); 120-179 people per round sit at the
maximum. CV_INTERVIEW_CMONTH counts months from January 1980 = 1 (NLS, Codebook Supplement Appendix 7).

From NLS's pages: weights have two implied decimals and are 0 for a round the person didn't take part in; weights are
specific to one round, and NLS points users who need several rounds to its custom weighting program; NLS suggests
weighting descriptive statistics and not, in general, regressions; VSTRAT and VPSU are given for every round-1
respondent, two VPSUs per VSTRAT. Created variables start with CV_ (by round) or CVC_ (cross-round); symbols with
KEY! (round 1); all event-history variables are created. NLS's suggested citation ends "Columbus, OH: 2026."

Words for this reader: *round* and *survey year* (NLS's; round 1 is 1997), *reference number* (NLS's column id, such as
R0320600), *question name* (YHEA-100), *created variable*, *event history array*, *non-interview*, *valid skip*,
*invalid skip*, *weight* (never "the" weight: one per round).

---

# Home page

**Brief.** Problem: "Is this worth using instead of the Investigator and my own reshaping code?" After reading, the
reader can say what pdt-nlsy97 covers (a selection of questions and created variables, all 21 rounds), what it does
(one row per person and round, each question's reference number in every round, NLS's codes and missing values,
checked conversion), and what stays theirs (which round's answer to use for a year or an age, weights across rounds).
NLSY-specific fact: the same people every round; rounds annual to 2011, then every two years.

# Release page (1997-2023, person_year)

**Brief.** Problem: "What's in this file, how do I join it to the person file, which weight?" Facts: one row per
person and round (21 per person, 188,664), key PUBID + SURVEY_YEAR; joins to `person` on PUBID; a round the person
missed is a row with -5 and weight 0 (RNI says why); the weight is per round, two implied decimals; strata and PSU in
`person`. Leave out: "Years" as if different people answered each year.

# Variable pages

- **An answer** (YHEA-100): question, who was asked (NLS's universe), codes; rounds asked, reference number by round.
- **A created variable** (CV_HGC_EVER_EDT, CV_INCOME_FAMILY): NLS's definition, not "the question"; "who is included";
  income's 2% top code and its implied average.
- **The weight** (SAMPLING_WEIGHT_CC): per round, implied decimals, 0 for a missed round; no "who was asked".
- **An ID** (PUBID); **a symbol** (KEY!SEX); **an array month** (MAR_STATUS_2010.06); **a status** (RNI: its codes
  changed meaning between rounds, see below).

# Using page

Generic, plus: rows for rounds a person missed; one weight per round and what NLS says about several rounds; strata
and PSU joined from `person`; NLS's created variables and the CVC_ cross-round versions; which round holds an answer
about a given year (pdt.panel), without choosing for the reader.

# Inputs to fix in pdt-nlsy97

- `dataset.yaml`: `publisher.short_name` (NLS), `short_title` (NLSY97), `scope`, description in plain words, terms
  `summary` as NLS states it (no basis until Allen decides; nothing named), `notice` only if NLS requires one (it
  suggests a citation; it requires nothing), citation as NLS gives it, table labels and descriptions, the reference's
  description with PUBID on both sides, the design note.
- Build script: created variables (CV_*, MAR_STATUS) keep NLS's text as `description`, not as a question, with
  `variable_type` from NLS's types page; symbols (KEY!*); the weight and design variables; RNI as administrative.
  Reserved codes never used by a variable come off its values. The age bins' labels aren't code labels. Income's top
  code is recorded. The weight's label isn't "ROUND 21 ...". Provenance notes in plain words.
- RNI: NLS reused codes with new meanings between rounds (92 "Technical problem" until 2002, "Gatekeeper Refusal" from
  2003; 98 "NIR/Deceased", then "OOS/Deceased"; 80 "OOS/Deceased", then "Prior Deceased Blocked"). The record keeps
  the latest label per code, so an extract labels 2001's 92 as a gatekeeper refusal. To fix in the record.

## Done in pdt-nlsy97 before the review (213d43d, 2026-11-29)

Records: `variable_type` from NLS's Types of Variables page (rule nlsy_variable_type); the text of weights, design
and administrative variables, and of created variables without a reference period, as `description`; reserved codes
a variable never uses left out; the weight's 0 labeled from NLS's weights page; age bins not code labels (the data
hold exact ages, 2023: 38-44); CV_INCOME_FAMILY top-coded; RNI codes carry each round's label (92 "Technical problem"
1998-2002, "Gatekeeper refusal" from 2003); a title that differs only in its round number without it (rule
nlsy_round_title); notes we wrote moved from `notes` to provenance. Inputs: dataset.yaml short names, scope,
description, NLS's citation, terms summary (no basis; with Allen), no notice, tables, reference, design note;
AGENT_NOTES names no tool or task (its 44% and 4.8% re-measured: 44.3%, 4.8%).

Created variables whose text states a reference period ("as of the interview date", "in the previous year") keep it
as `questions`, because pdt.panel reads `questions[].reference_period`; their pages say "Question" until the
generator handles `variable_type: computed` (G5).

## Review

**First pass (Sonnet, 2026-11-29),** on home, About, Using, both release pages and 7 variable pages: 7 high, 13
medium, 8 low.

Verified and applied in pdt-nlsy97:

| Finding | Checked | Change |
|---|---|---|
| "The same people were interviewed every year" overclaims | 6,569 interviewed in 2023 | description: NLS tries to interview all of them each round; not everyone is |
| RNI contradicts "-5 in every question" | data: RNI empty in 1997, -4 for interviewed in 1998, 60-69 from 1999 | person_year description and AGENT_NOTES say RNI is the exception |
| Standard errors not mentioned | NLS's weights page | design note quotes NLS on VSTRAT and VPSU |
| "about 19.4 million" unsourced; weight 0 ⇔ non-interview | data: 30,500 rows with weight 0, the same 30,500 with -5 | sum given as 19,378,453 from Table 1, checked; pooling rounds counts a person once per round |
| Income's range includes the reserved codes | codebook note | the top-code note quotes NLS's sentence on -1 to -5 |
| Judgments without reasons | | the measure judgments say what they were chosen from |
| MAR_STATUS -4 unexplained | NLS Appendix 6 | group note quotes the array's span (age 14 to last interview) |
| AGENT_NOTES example and variables not in the repo | | `Panel(".")`; CV_INTERVIEW_DATE~M/~Y and CVC_RND marked not in this repository |
| "the same as .dat" unverified | | "a .dat version" |

Sent to main as generator requests: G1-G10 (before the review) and G11-G19 (merge example without SURVEY_YEAR,
`KEY!SEX` unquoted in shell commands, extract-versus-conversion wording, range note on every page, the footer's
"Terms of use" label, the missing-values table's counts and the meaning of not_asked for -5, About's
multi-release wording, "20–377 variables per file", person_year versus "person-round").

Declined: the citation's year (NLS's page gives "Columbus, OH: 2026." for 1997-2023); "aged 12 to 17" (NLS's cohort
page says so); RNI's code meanings beyond the per-round labels (NLS's documentation read doesn't say whether
definitions or only wording changed); YHEA-100's direction (its labels show it).

Open (Q1 to main): CV_INCOME_FAMILY's -3 count is 1,532 in 2019 against 662-672 in 2017 and 2021 (nonmissing 78% of
interviews that year); the 2017 and 2019 codebook entries are identical in text and note. A dated note for one
variable in one round within a single release has no place in the records yet.

**Second pass (Sonnet, 2026-11-29, toolkit v0.2.7 pages):** 8 high, 15 medium, 7 low. The v0.2.7 batch fixed G1
(reshape), G3/G12 (examples, shell quoting), G5 ("Definition") and G13 (conversion versus extract).

Verified and applied in pdt-nlsy97 (21f021b, fa1bf21): the weight sum as Table 1's range, 19,378,452 to 19,378,455
(the data agree); NLS's SAMPLING_PANEL_WEIGHT and MORTADJ_SAMPWEIGHT named as not included; the System Use
Notification linked (read 2026-11-29, quote exact); round 21's 6,569 interviews said to be counted in the data; KEY!
names described as NLS does (round-1 symbols that route the interview); the "-5 in every question" rule's exceptions
(the ID, the survey year, the weight). Also from v0.2.7: the release `note` quotes NLS's cohort page.

Every high-priority finding left is a generator item, sent to main: N1 (the weight sent to the person file; on every
person_year page the command `--table person --vars PUBID,SAMPLING_WEIGHT_CC,VSTRAT,VPSU` would fail), G11 (the merge
example still omits SURVEY_YEAR), G6 (switching advice for a reshaped file), P4 (RNI's pooled counts for codes whose
labels changed). Medium and low: P5 (the `__code` column described two ways), G2/G16 (pending), P6, P7.

Declined: redistribution permission versus practice (both statements hold); Appendix 7's worked examples (the 1997
interview months in the data start at 205, January 1997, as the stated rule gives); the self-measured percentages
(re-checked); KEY!SEX code 0 (no cases); CV_WKSWK_DLI_ALL's three rounds (the codebook's).

The site waits for v0.2.8 (N1, G11, G6) before a third pass.
