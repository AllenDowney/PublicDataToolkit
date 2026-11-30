<!-- Briefs for pdt-pulse's site (Task 81, "several linked files per release"), written on 2026-11-29 from
pdt-pulse's records, dataset.yaml, sources.yaml, build/, its converted files and Census's user notes and Source and
Accuracy Statements (data/raw, as text, read 2026-11-29), without reading the current pages. -->

# The Household Pulse reader

A social scientist, public-health or policy researcher, journalist or student tracking how households fared from 2020
to 2024: food sufficiency, anxiety and depression symptoms, employment, by state and group. They use R (survey with
SDR replicate weights), Stata or Python, and often stack many weeks. Their questions:

- Which weeks or cycles have the variable, and did the question change (the reference period, the race and gender
  items)?
- Which weight: PWEIGHT for adults, HWEIGHT for households (from week 13)? How do I use the 80 replicate weights?
- What do -99 and -88 mean?
- Who was asked (adults, by birth year)?
- Can I stack weeks? (Each week is a separate cross-section; phases revised the questionnaire.)

How the Household Pulse Survey differs, for the site:

| | NSFG | GSS | CPS ASEC | NHANES | MEPS | Household Pulse |
|---|---|---|---|---|---|---|
| A release | a cycle | a revision | an ASEC year | a cycle | a data year | a week (week01-week63, 2020-2023) or a two-week cycle (cycle01-cycle09, 2024): 72 |
| Files per release | three | one | three | four | two | respondents (puf) and person replicate weights (repwgt), one row per respondent in each |
| How files connect | | | hierarchy | on SEQN | on DUPERSID | repwgt → puf on SCRAM, one to one |
| Variables | selected | all | selected | whole files | selected + whole | about 25 selected in puf; PWEIGHT1-80 in repwgt |
| Missing values | numeric | extended | NIU | 7/9, "." | -1, -7, -8, -15 | -99 "question seen but category not selected", -88 "missing / did not report" |
| Weights | one | one | per file | three | person, SAQ | PWEIGHT (adults); HWEIGHT (households, from week 13); 80 SDR replicate weights for PWEIGHT; HWEIGHT's replicates not in the slice |
| Design | SEST/SECU | | | strata/PSU | strata/PSU | none public: replicate weights only |
| Between releases | links | links | links | links | links | 71 consecutive pairs; Census's user notes state some changes |

Facts checked in the converted files (2026-11-29), for a sample of releases:

| Release | puf rows | repwgt rows | PWEIGHT sum | HWEIGHT sum |
|---|---|---|---|---|
| week01 | 74,413 | 74,413 | 249,170,916 | (none) |
| week13 | 109,051 | 109,051 | 249,170,916 | 121,520,180 |
| week34 | 64,562 | 64,562 | 250,265,449 | 122,798,192 |
| week63 | 79,371 | 79,371 | 254,966,752 | 127,544,730 |
| cycle01 | 68,544 | 68,544 | 256,311,560 | 129,870,928 |
| cycle09 | 51,280 | 51,280 | 256,311,560 | 129,870,928 |

In each, every puf SCRAM is in repwgt and the row counts are equal.

From Census's documentation (read 2026-11-29):

- **Variance** (Source and Accuracy Statement, Phase 4.2 cycle 9): "The Census Bureau uses successive difference
  replication"; "Eighty replicate weights were created for the HPS"; Var = 4/80 Σ(θi − θ̂)²; 90-percent confidence
  intervals.
- **Household weight:** "Starting in week 13, the microdata file also contains a household weight for creating
  estimates of household-level characteristics."
- **Person weights:** housing-unit weights times the number of adults, raked to ACS and population estimates by state.
- **Changes stated by Census:** the mental-health items' reference period (week 34, from 7 days to two weeks); INCOME's
  year (week 46); race and Hispanic origin combined (week 58), then split again (week 61); gender (week 61).
- **Terms:** Census's Open Government page: "freely available for use and re-use by the public"; the files are federal
  works (17 U.S.C. 105). The current notice's "not endorsed or certified" sentence comes from the Data API's terms,
  which this repo doesn't use: **to main**.

Words for this reader: *week* and *cycle* (Census's), *phase*, *respondent*, *person weight* (PWEIGHT),
*household weight* (HWEIGHT), *replicate weights*, *SCRAM*.

---

# Home page

**Brief.** Problem: "Does this save me reading 72 data dictionaries and tracking which week changed which
question?" After reading: the scope (about 25 variables in all 72 files, and the person replicate weights), what pdt
does (codes, changes between consecutive files with Census's statements, checked conversion), what stays theirs.

# Release page (cycle09, puf)

**Brief.** Facts: rows, key SCRAM, connects to repwgt one to one, PWEIGHT and HWEIGHT, replicate weights in repwgt
(SDR, 4/80), no strata or PSU.

# Variable pages

- **ANXIOUS** (an answer): the question, who was asked (born in 2006 or earlier), -99 and -88, the reference period
  change in week 34.
- **PWEIGHT** (a weight), **SCRAM** (the ID), **TBIRTH_YEAR** (a number; top or bottom code?), **RRACE** (changed by
  Census twice), **INCOME** (the income year changed).

# Using page

Generic, plus Link the files (repwgt on SCRAM) and Weights (SDR with 80 replicates, the 4/80 factor; HWEIGHT for
household estimates; its replicates not included).

# Inputs to fix

- `publisher.short_name: Census`; `short_title`; `scope`.
- Description: one paragraph, no list of phases after a colon.
- Citation (none now): Census's citation guidance.
- Terms: `summary` (what Census says), `basis` (federal works; the open-data statement), `notice` (to main).
- Design: HWEIGHT from week 13; the replicate-weight note in plain words, without the variance formula's symbols if
  they don't render.
- Table labels: no file names ("Public use file (HPS_Week01_PUF_CSV.zip: the PUF CSV)").
- Build: `universe_plain` from Census's universe text ("All persons born before 2003", "TBIRTH_YEAR<=2006");
  availability counts from the data (none now); the link rule's name and note in plain words
  (`hps_same_name_same_dictionary` reads as if it links only identical dictionaries).

---

# Findings and decisions

## Before the review (2026-11-29)

Applied to the inputs (20c3ddef):
- plain universes;
- counts from the data, where there were none;
- the TBIRTH_YEAR bottom code;
- the link rule renamed from hps_same_name_same_dictionary to hps_same_name;
- table labels without zip names;
- the terms summary and basis split.

## Review 1 (Sonnet, 2026-11-29; 12 pages)

Applied, after checking each against the dictionaries, Census's user notes and the data:

| # | Finding | Checked | Change |
|---|---|---|---|
| 2 | RRACE "not a recode" | the dictionary's question number is "Recode of D3" (or "Recode of 4"), for RRACE and RHISPANIC in all 72 releases | variable_type recode, from that column |
| 5 | "." added and -88 dropped in week 55, even on TBIRTH_YEAR | week 55 is Census's SAS file: "." is SAS's missing value (8,524 in ANXIOUS, where other weeks have -88); 0 in TBIRTH_YEAR and RRACE | "." listed only where it occurs. The week-55 counts were wrong (ANXIOUS 72,262, counting "." as an answer): fixed, 63,738 |
| 6 | Bottom code checked in 3 releases only | | Checked in each release's data (the earliest year at least twice the next), with that release's counts in the note: all 72 |
| 7 | Cycles 1-3: universe ≤2006 but range ≤2005 | Phase 4.0 dictionaries: Range 1935:2005, but their own note says "Topcoded 1936-2006"; the data run 1936-2006 | Two verified corrections (min and max), cycles 1-3, not filed with Census |
| 10 | Replicate-weight file's SCRAM "not connected" | no links were built for repwgt | Links for its key (SCRAM, WEEK, CYCLE) |
| 12, 13 | "Census says so" next to the rule's note; "notes beyond Census's documentation in 14 variables" | every link carried the rule's explanation as a note | The rule's explanation moved to the link's origin; links carry no note |
| 18 | Timeline | Phase 2 notes: two-week collection from week 13 "but ... call these collection periods Weeks"; Phase 3.10: two weeks on, two off from Phase 3.3 | Description rewritten |

Sent to main (generator): 1 ("must carry this notice": the notice question already sent); 8 and 19 (stacking and merge examples: no release column, weights pooled, replicate columns not extracted, `validate` overstated); 11 ("the rest of the 47,841 rows", as nhanes item 5); 16 (file counts); 20, 22, 25 (wording); 23 (HWEIGHT for household-level estimates: the per-variable weight question); 24 (Census's typo "All person's" counted as a universe change).

Declined:
- 3, RRACE in weeks 58-60: Census's notes for 58 and 61 are quoted on the links ("Census says so"); the notes I read don't say how RRACE was derived from the combined question.
- 4, "Selected Choice" fragments shown as wording changes: Census's dictionary text did change; the rule reports differences in Census's text, not judgments about them.
- 9, SCRAM's "cycles 1-12": Census's own note, quoted; pdt-pulse covers cycles 1-9, and the pages say "latest release in pdt-pulse".
- 14, INCOME's year: the question text on each page names the year, and Census's week 46 note is quoted.
- 15, -88 and -99: the page says the kinds come from a rule reading the labels.
- 17, sample sizes vary: a fact of the data; no Census statement found that explains it.
- 21, the legal reading: terms, with main.

## Decisions from main and Allen (2026-11-29)

- The basis is approved as a dated judgment, and the notice is dropped: Census requires none.
- HWEIGHT is back as `{name, waves}` (C2 fixed in v0.2.7).

## Review 2 (Sonnet, 2026-11-29; v0.2.7 pages)

Applied (d463658e):
- #2: releases are compared after corrections, so Census's cycle 1-3 range error no longer shows as a change at cycle04.
- #3: the TBIRTH_YEAR links note where the bottom code moves.
- #6, "separate sample". Checked in all 72 files: 238,296 SCRAMs repeat, all in weeks 2-12 (Phase 1), and none from week 13 on. The description says so.
- #9: the description quotes the Source and Accuracy Statement: "an experimental data product", weighted response rates of 4.7 to 6.8 percent in 2024, and answers "edited or imputed".
- #5: the replicates note quotes Census's rule for pooling weeks (divide each week's weights by the number of weeks).
- #12: Census's six documented changes carry a one-line note (for ANXIOUS etc., the reference period changed from 7 days to two weeks).
- #18: the citation follows Census's guidance (file name, product, vintage, URL, date accessed), with a citation_note. The summary quotes Census's public-use statement.

To main (generator):
- #1: corrections of other releases not shown on the latest variable page.
- #5, #14: replicate weights in the examples.
- #8: "nothing is lost or changed"; implied decimals.
- #19: the garbled "weights cover different weeks ... HWEIGHT (week13, week14, ...)" sentence.
- #10: universe text compared where only the typo or the rolling cutoff differs.

Declined:
- #4: RRACE weeks 58-60 now carry Census's note in plain words.
- #7: cycles 1-3 have only -99 in the data (checked); the dictionaries list no -88.
- #11, #13, #15, #16, #17, #21: Census's text or data facts.
