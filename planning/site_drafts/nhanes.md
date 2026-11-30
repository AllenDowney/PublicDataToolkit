<!-- Briefs for pdt-nhanes's site (Task 81, pilot of the "several linked files per release" group), written on
2026-11-29 from pdt-nhanes's records, dataset.yaml, sources.yaml, build/, its converted files and NCHS's
documentation pages (the .htm codebooks in data/raw, read 2026-11-29), without reading the current pages. -->

# The NHANES reader

An epidemiologist, nutrition or public-health researcher, or student, using R (often the `survey` package or
nhanesA), SAS-callable SUDAAN, Stata or Python. They usually download NCHS's XPT files cycle by cycle and merge
files on SEQN. Their questions:

- Which file has the variable, in which cycle, and under which name (the file suffix changes: _I, P_, _L)?
- How do I merge the demographics file with an exam or lab file?
- Which weight goes with which variable: interview, MEC exam, or a subsample weight (here, the 2021-2023
  phlebotomy weight)?
- Can I combine cycles? (2017-March 2020 is a special combined file; 2021-2023 follows a 15-month gap and a new
  design, and NCHS urges caution.)
- Who was eligible (age ranges, examined only, no proxies), and why is a value missing?
- What do top codes (age 80, income ratio 5) and comment codes mean?

How NHANES differs, for the site:

| | NSFG | GSS | CPS ASEC | NHANES |
|---|---|---|---|---|
| A release | a survey cycle | a revision of one cumulative file | one ASEC year | a cycle: 2015-2016; 2017-March 2020 (pre-pandemic, combined); August 2021-August 2023 |
| Files per release | female, male, pregnancy | one | household, family, person | demographics (DEMO), depression screener (DPQ), body measures (BMX), glycohemoglobin (GHB): one row per participant in each, taken whole |
| How files connect | pregnancy → female | (none) | a hierarchy | every file → DEMO on SEQN; no hierarchy |
| Which rows | everyone interviewed | everyone | households, families, persons | DEMO: everyone screened; DPQ: examined adults 18+ who didn't need a proxy or interpreter; BMX: examined; GHB: examined 12+ |
| Weights | one per cycle | one | one per file | in DEMO: interview (WTINT2YR, WTINTPRP) and MEC exam (WTMEC2YR, WTMECPRP); GHB 2021-2023 carries its own phlebotomy weight WTPH2YR |
| Design | SEST, SECU | none | none public | SDMVSTRA, SDMVPSU (masked variance units) in DEMO |
| Missing values | numeric codes | Stata extended missing | NIU codes | 7/77/777 Refused, 9/99/999 Don't know, "." Missing (no reason: skips and nonresponse) |
| Special | | ballots | implied decimals, allocation flags | top codes (RIDAGEYR 80, INDFMPIR 5); comment codes (BMIWT); status codes (RIDSTATR, BMDSTATS); MEC weight 0 for the interviewed-only |
| Between cycles | links | links | links | no links in pdt-nhanes |

Facts checked in the converted files (2026-11-29):

| Cycle | DEMO | DPQ | BMX | GHB | Interview weight sum | MEC weight 0 (interviewed only) |
|---|---|---|---|---|---|---|
| 2015-2016 | 9,971 | 5,735 | 9,544 | 6,744 | 316,481,044 (WTINT2YR) | 427 |
| 2017-2020 | 15,560 | 8,965 | 14,300 | 10,409 | 322,324,172 (WTINTPRP) | 1,260 |
| 2021-2023 | 11,933 | 6,337 | 8,860 | 7,199 | 327,013,551 (WTINT2YR) | 3,073 |

Every DPQ, BMX and GHB row's SEQN is in that cycle's DEMO; SEQN is unique in DEMO. The MEC weight sums to the
same total as the interview weight in each cycle. BMX rows = RIDSTATR 2 (examined) in DEMO.

From NCHS's documentation (read 2026-11-29):

- Weights: BMX "examination sample weights should be used" (BMX_I, BMX_L); DPQ_I "WTMEC2YR should be used"; the
  P_ files use the special 2017-March 2020 weights, "not appropriate for independent analyses of the 2019-2020
  data" (P_DEMO, P_DPQ, P_BMX, P_GHB). GHB_L: "The phlebotomy weight should be used for analyses that use
  variables derived from blood analytes"; WTPH2YR is 0 for those eligible who gave no blood.
  **pdt-nhanes's 2021-2023 design note says GHB uses the examination weight: wrong.**
- DEMO_L: no person-level oversampling by race, Hispanic origin or income (fewer participants in some groups);
  a 15-month gap before the cycle; "users are urged to proceed with caution before combining August 2021-August
  2023 with previous cycles". Marital status for 20+, pregnancy for women 20-44.
- DPQ: asked at the MEC; adults 18+ only in the public file (12-17 at the RDC); no proxies or interpreters.
  2021-2023 used ACASI (self-administered); before, a face-to-face MEC interview.
- GHB_L: the lab instrument changed mid-cycle (Tosoh G8 to Bio-Rad D-100); NCHS found no correction needed.
- Citation (https://wwwn.cdc.gov/nchs/nhanes/NhanesCitation.aspx): "Centers for Disease Control and Prevention
  (CDC). National Center for Health Statistics (NCHS). National Health and Nutrition Examination Survey Data.
  Hyattsville, MD: U.S. Department of Health and Human Services, Centers for Disease Control and Prevention,
  [appropriate year][web URL]." The same page: "Generally, data and materials produced by Federal agencies are in
  the public domain and may be reproduced without permission."
- Terms: the NCHS Data User Agreement, still dated September 17, 2024.

Words for this reader: *cycle* (NCHS's), *file* (DEMO, DPQ, BMX, GHB, with NCHS's file names DEMO_L etc.),
*participant*, *MEC exam* and *examined*, *interview weight*, *MEC exam weight*, *phlebotomy weight*, *SEQN*,
*eligible* (NCHS's word for who could be asked), *top code*.

---

# Home page

**Brief.** Reader: as above. Problem: "Does this save me merging and weight-picking, compared with nhanesA or the
XPT files?" After reading, they know the scope (three cycles, four files each, every variable of those files),
what pdt does (codes, eligibility, weights per file, checked conversion), and that cycles aren't linked here.
NHANES-specific: the three cycles' character (2017-March 2020 combined; 2021-2023 after a gap, with NCHS's
caution) belongs in the description or wave note.

# Release page (2021-2023, GHB)

**Brief.** Reader: has GHB_L.xpt. Problem: "How does it join to DEMO, and which weight?" Facts: rows (7,199), key
SEQN, connects to DEMO by SEQN (same name both sides), weight WTPH2YR (in this file; 0 for those who gave no
blood), strata and PSU from DEMO. The lab instrument change, briefly.

# Variable pages

- **DPQ020** (an answer): the question, eligibility (18+, MEC, no proxy), Refused/Don't know codes, the mode change
  in 2021-2023.
- **WTMEC2YR** (a weight): not an answer; 0 for interviewed-only participants; which files to use it with.
- **SEQN** (an ID): the key in every file.
- **INDFMPIR** (derived, top-coded): a ratio, 5 = 5 or more; computed by NCHS.
- **RIDAGEYR** (top-coded): 80 = 80 and over; "Age in years at screening".
- **BMIWT** (a comment code) or **LBXGH** (a lab value with code 0 "No Lab Result").

# Using page

Generic, plus Link the files (merge on SEQN with DEMO, every row matches) and Weights (which weight for which
file; MEC weight 0; the 2017-2020 weights not for 2019-2020 alone; WTPH2YR for 2021-2023 blood analytes).

# Inputs to fix (dataset.yaml, build)

- `publisher.short_name: NCHS`; `short_title: NHANES`; `scope` (three cycles, four files, taken whole).
- Description: one paragraph, what NHANES is, the cycles' character.
- Citation: NCHS's form with readable fill-ins for the year and URL.
- Terms: `summary` restates NCHS (no names, no "Allen decided"); `basis` is a terms decision: to main (the
  NHANES citation page's public-domain sentence is a candidate source).
- Design notes per release, and per table where the weight differs: DPQ, BMX, GHB use the MEC exam weight from
  DEMO (2015-2016, 2017-2020); GHB 2021-2023 uses WTPH2YR, in its own file. Strata and PSU are in DEMO.
- Table labels and descriptions: who is in each file.
- Build: weights, SEQN, strata and PSU, status and comment codes aren't answers: their English Text ("Full sample 2
  year MEC exam weight.") isn't a question. Give them a description instead, and variable types. A plain universe
  from NCHS's Target ("Both males and females 0 YEARS - 150 YEARS" → everyone in the file). LBXGH 0 "No Lab
  Result" is a missing value, not a measurement. Rule names and notes in plain words.

---

# Findings and decisions

## Review 1 (Sonnet, 2026-11-29; 13 pages)

Applied in the repo, after checking each against NCHS's .htm files in data/raw and the data:

| Finding | What was checked | Change |
|---|---|---|
| H2: DPQ weight advice attributed to NCHS | DPQ_L names no weight (refers to the Analytic Guidelines); DPQ_I names WTMEC2YR; P_DPQ "examination sample weights in the demographic data file"; GHB_I and P_GHB name none; BMX_I, P_BMX, BMX_L "examination sample weights" | Design notes per table and cycle: NCHS quoted where it says so; DPQ 2021-2023 and GHB 2015-2016 and 2017-2020 are dated judgments |
| H6, M5: top codes inside/outside the range | INDFMPIR 5 "greater than or equal to 5.00", RIDAGEYR 80 "and over" | Rule nhanes_top_code: range ends at the top code, `top_coded: true` (also DMDHHSIZ, DMDHRAGE); page shows "0–5, top-coded" |
| H6: INDFMPIR's derivation | DEMO_L, P_DEMO: "INDFMPIR was calculated by dividing ..." | variable_type computed, with NCHS's sentence |
| H9: WTPH2YR zeros | data: 6,750 positive, 449 zero, 35 positive with no LBXGH | In the GHB 2021-2023 design note |
| M1: instrument change size | GHB_L: Tosoh 2.3% higher on average, r 0.999, not adjusted | In the GHB note and the LBXGH link note |
| M2: one cycle-wide note on 51 variables | | Notes only on the variables they concern (DPQ items, LBXGH, SEQN); the design change stays in the release note, with age-group oversampling added |
| M3: DPQ eligibility | DPQ_L adds "English or Spanish" and interpreters; DPQ_I and P_DPQ mention only proxies | DPQ descriptions per cycle, with the mode (CAPI, then ACASI) |
| M4: WTMEC2YR 2015-2016 not connected | the rule linked consecutive cycles only | Rule nhanes_same_name 0.2 links to the latest earlier cycle with the name; interviewed-only share (4%, 8%, 26%) in the 2021-2023 release note |
| M7: SEQN across cycles | data: no SEQN in two cycles | Note on SEQN's links |
| L4: evidence lists one file | | Evidence cites both cycles' documentation |
| H1: mode change invisible | DPQ_L vs P_DPQ | Link note quotes both (the table column is a generator request) |

Sent to main as generator requests (2026-11-29): H3 extract commands without the design table's weight, strata and PSU; H4 stacking weights with no warning; H5 the changes page's weight paragraph (only weights[0]); H1 link notes not shown in "What changed", and "nothing in the documentation" overstates; H9 "the rest of the 6,715 rows" footnote; H10 codes added with zero cases in "Check first"; M2 "notes beyond NCHS's documentation" wording; H8, M6 "inapplicable" and `--missing` text; L1–L3 wording. Also the scope wording ("selected variables" for whole files) and "must carry NCHS's notice".

Asked main: may `flag_for` name the measurement a BMX comment code annotates (BMIWT → BMXWT)? Its schema description covers allocation, imputation, top-code and swapping flags.

Declined:

- H7, "." in BMIWT means "no comment", not missing: NCHS labels it "Missing", and no NCHS text found says otherwise. Reclassifying a code needs the publisher's word (instructions/09, step 5).
- H8, "No Lab Result" as `no_answer`: STANDARD §4.2 defines `no_answer` as "no answer recorded, reason unknown", which fits a missing lab result with no reason given.
- M5, the weighted mean age 85 for the top-coded group: in DEMO_L's file notes, linked from the page; the top code itself is now marked.
- M8, terms: with main since the first report (the DUA and CDC policy were read on 2026-11-29; the reviewer's fetches were blocked).
- L5, standard errors: NCHS's files point to the Analytic Guidelines; the pages name strata and PSU and don't add a method.

## Decisions from main and Allen (2026-11-29)

- The terms basis is approved as a dated judgment, and the notice stays (CDC's policy: its conditions "must be followed").
- BMI* comment codes are described as "a comment on BMX…" (rule nhanes_comment_target), not with flag_for.
- `scope_unit: files` (v0.2.7).

## Review 2 (Sonnet, 2026-11-29; v0.2.7 pages)

Applied (cda3016):
- #5, #6 strata and PSUs: the reviewer said stratum numbers aren't unique across cycles. The data say they don't repeat: 119-133, 149-172 and 173-187. Notes on the SDMVSTRA and SDMVPSU links give the ranges and counts, and quote DEMO_L's design change.
- #16: the GHB instrument note now quotes NCHS's conclusion ("No substantial differences"; below the 3% allowable error; "did not have to be adjusted").
- #21: the GHB 2021-2023 design note says why WTPH2YR exists (phlebotomy nonresponse by age and race/ethnicity: 67% of children, 95% of adults).
- #3: a `citation_note` says the fill-ins for NCHS's "[appropriate year][web URL]" are pdt-nhanes's.

To main (generator):
- #4: "NCHS's weight for each file" when a design note is a judgment.
- #7: the "0–4 the number itself" row for a top-coded continuous range.
- #9: "WTINT2YR is the file's weight" on WTMEC2YR's own page; positive-weight counts.
- #11: a hyphen counted as a description change.
- #13: a link note's source and date not shown; no "Check before combining" box for a note.
- #18: "implied decimals" shown where no variable has them; "nothing is lost or changed".
- #15, #17: per-variable weights and zero-case codes (v0.2.8).

Declined:
- #1 notice: Allen's decision.
- #2 DUA wording: checked on 2026-11-29 against the DUA.
- #8 INDFMPIR missing reasons: in DEMO_L, linked.
- #10 WTMEC2YR's link across 2017-2020: true on both pages, for different pairs.
- #12 BMIWT blank: NCHS labels it Missing; Allen's decision on comment codes.
- #14, #19, #20, #22, #23: low, wording.
