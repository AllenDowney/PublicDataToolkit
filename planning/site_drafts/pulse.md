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

(Filled in as the work goes.)
