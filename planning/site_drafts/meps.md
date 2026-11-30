<!-- Briefs for pdt-meps's site (Task 81, "several linked files per release"), written on 2026-11-29 from pdt-meps's
records, dataset.yaml, sources.yaml, build/, its converted files and AHRQ's documentation (the codebook and
documentation PDFs as text in data/interim, read 2026-11-29), without reading the current pages. -->

# The MEPS reader

A health economist, health-services researcher, policy analyst or student studying health care use, spending,
payment sources or insurance, in Stata, SAS, R (survey) or Python. They download AHRQ's files year by year (HC-256 and
others), merge event files with the person file on DUPERSID, and use Taylor-series variance with VARSTR and VARPSU.
Their questions:

- Which file and which year's name (TOTEXP24, PERWT24F: the year is in the name)?
- How do I attach person characteristics to visits?
- Which weight: the person weight, or the SAQ weight for the self-administered questions? Why are some weights 0?
- What do -1, -7, -8, -15 mean?
- Which values did AHRQ edit or impute (names ending X; IMPFLAG on events)?
- Can I compare years? (Names change with _Myy when AHRQ alters a question; panels overlap.)

How MEPS differs, for the site:

| | NSFG | GSS | CPS ASEC | NHANES | MEPS |
|---|---|---|---|---|---|
| A release | a cycle | a revision | an ASEC year | a cycle | a data year (2022, 2023, 2024) |
| Files per release | three | one | three, a hierarchy | four, all → DEMO | person (full-year consolidated, fyc) and office-based visits (ob) |
| How files connect | pregnancy → female | (none) | hierarchy | on SEQN | each visit → its person, on DUPERSID; persons with no visits have no ob rows |
| Variables | selected | all | selected | four files whole | fyc: 37 selected; ob: the file whole |
| Names across releases | constant | constant | constant | constant | the year's two digits in many names (TOTEXP24); _Myy when AHRQ alters a question |
| Missing values | numeric | Stata extended | NIU | 7/9, "." | reserved negative codes: -1 inapplicable, -7 refused, -8 don't know, -15 cannot be computed, and others |
| Weights | one | one | per file | interview, MEC, phlebotomy | PERWTyyF (person, on both files; 0 for persons not in scope all year); SAQWTyyF for the SAQ items |
| Design | SEST, SECU | none | none public | SDMVSTRA, SDMVPSU | VARSTR, VARPSU, on both files |
| Special | | ballots | implied decimals | top codes | panels overlap (two per year; three in 2022, with Panel 24 extended); ages top-coded at 85; imputed expenditures (IMPFLAG) |

Facts checked in the converted files (2026-11-29):

| Year | Person rows | PERWT 0 | PERWT sum | Visit rows | Visits with PERWT 0 | Panels |
|---|---|---|---|---|---|---|
| 2022 | 22,431 | 684 | 333,053,243 | 151,263 | 1,684 | 24, 26, 27 |
| 2023 | 18,919 | 456 | 334,530,273 | 135,096 | 1,361 | 27, 28 |
| 2024 | 19,140 | 457 | 339,797,630 | 145,818 | 1,612 | 28, 29 |

Every visit's DUPERSID is in that year's person file; DUPERSID is unique in fyc and EVNTIDX in ob. AHRQ's 2024
documentation gives the same figures: 18,683 persons with a positive weight, totaling 339,797,630; 145,818 visit
records, 144,206 for persons with a positive weight.

From AHRQ's documentation (read 2026-11-29):

- **Person weight:** PERWTyyF for "each Key in-scope person who responded to MEPS for the entire duration that they
  were in scope" (HC-256 3.3.1). On the visits file, AHRQ: "Estimates of total visits are the sum of the weight
  variable (PERWT24F) across relevant event records, whereas estimates of other variables must be weighted by
  PERWT24F" (HC-254G 4.1).
- **SAQ weight:** "When using the PSAQ variables in analysis, the weight specific to these questions should be used
  (SAQWT24F)"; persons without a positive SAQ weight have the SAQ variables set to -1 (HC-256). The slice has six SAQ
  variables (ADNERV42, ADHOPE42, K6SUM42, ADDPRS42, PHQ242, ADPCFL42) and not SAQWTyyF. **A gap to fix.**
- **Variance:** VARSTR and VARPSU, Taylor series most common; no replicate weights in the file (HC-254G 4.4).
- **Naming** (HC-256 2.4): edited variables end in X; a final 24 is the status on December 31; "_Myy" marks the year a
  variable's collection, universe or categories were altered.
- **Top codes:** AGE24X, AGE53X and AGELAST at 85.
- **Constructed** variables, per the appendix's Source column: PANEL, FAMINC, POVCAT, INSCOV, the use counts,
  PERWT, SAQWT, VARSTR, VARPSU; K6SUM42 and PHQ242 are sums of the SAQ items.
- **2022:** Panel 24 extended to Rounds 7-9, so 2022 has three panels; there are no Panel 25 persons in 2022.
- **Terms:** the data use agreement in each file's documentation; the MEPS copyright notice
  (https://meps.ahrq.gov/mepsweb/copyright.jsp, read 2026-11-29): "everything published ... is in the public domain
  ... free for use without specific permission, although it is requested that the user cite AHRQ and the Medical
  Expenditure Panel Survey as the source." ahrq.gov's own policy pages refuse automated reading (403).

Words for this reader: *data year*, *person file* (AHRQ's full-year consolidated file), *visits file* (office-based
medical provider visits), *DUPERSID*, *person weight*, *SAQ weight*, *panel*, *round*, *inapplicable* (AHRQ's -1),
*edited/imputed*, *constructed*.

---

# Home page

**Brief.** Problem: "Does this save me the year-suffix renaming, the merge and the weight choice?" After reading,
they know the scope (three years; 37 person-file variables; the visits file whole), what pdt does (codes, the
year-suffix links, which weight, checked conversion), and what stays theirs.

# Release page (2024, visits file)

**Brief.** Facts: 145,818 rows, key EVNTIDX, connects to the person file on DUPERSID (both sides named), the weight
PERWT24F on the file (sum it to count visits; 0 for 1,612 visits of persons not in scope all year), VARSTR and
VARPSU on the file, IMPFLAG marks imputed expenditures.

# Variable pages

- **ADNERV42** (an SAQ answer): weight SAQWT24F, -1 for persons without an SAQ weight.
- **PERWT24F** (a weight): not an answer; 0 for out-of-scope persons.
- **DUPERSID** (an ID): the key, the link to visits.
- **K6SUM42** (constructed): a sum of six items; -15 cannot be computed.
- **AGE24X** (edited, top-coded at 85).
- **IMPFLAG** (an imputation flag, visits file).

# Using page

Generic, plus Link the files (visits → persons on DUPERSID; persons with no visits have no visit rows) and Weights
(the person weight on both files; the SAQ weight; zeros).

# Inputs to fix (dataset.yaml, build)

- `publisher.short_name: AHRQ`; `short_title: MEPS`; `scope`.
- Description: one paragraph (panels, rounds, files).
- Citation: AHRQ asks to be cited; give a form with readable fill-ins.
- Terms: `summary` restates the data use agreement only; `basis` from the MEPS copyright notice (drafted, to main);
  the notice's "Source:" line answers AHRQ's request to cite it.
- Design notes: the person weight (both files), the SAQ weight for the SAQ items, zeros, VARSTR/VARPSU.
- Slice: add SAQWTyyF.
- Table labels and descriptions; reference description (DUPERSID both sides).
- Build: variable types from AHRQ's Source column (constructed, assigned in sampling, question numbers); ranges from
  the data (the codebook prints frequency bins, not ranges); top codes; IMPFLAG as the imputation flag for the
  expenditure variables; links compared with the shared library (the rule now records same_item without comparing).

---

# Findings and decisions

(Filled in as the work goes.)
