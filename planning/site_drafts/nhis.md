<!-- Brief for pdt-nhis's site (Task 81), written on 2026-11-29 by blue from pdt-nhis's records, dataset.yaml,
build/slice.yaml, the build script, NCHS's 2016 survey description and the converted 2016-2024 files, before reading
the current pages. -->

# The NHIS reader

An epidemiologist, health-services researcher or student working on adult health, mental health or health
behaviors in the US, in Stata, SAS, R or Python, often comparing years across the 2019 redesign. Many have used IPUMS
Health Surveys. Their questions:

- Is this variable in the year I need, and did it change at the 2019 redesign?
- Which file is it in before 2019 (sample adult, person, family), and how do I put them on one row?
- Which weight and design variables go with the sample adult file?
- What do codes 7, 8, 9 (97, 98, 99) mean: refused, not ascertained, don't know?
- Can I pool years? (Appendix IV of the survey description; the 2016 design restarted PSTRAT and PPSU.)

How the NHIS differs from the NSFG, GSS, CPS ASEC and BRFSS, for the site:

| | CPS ASEC | BRFSS | NHIS |
|---|---|---|---|
| A release | one ASEC year | one annual file | one survey year, 2016-2024 |
| Files | household, family, person | one | 2016-2018: sample adult, person, family; 2019-2024: one sample adult file |
| How files connect | H_SEQ, FH_SEQ, PH_SEQ | | HHX + FMX (+ FPX for persons); 2019+: HHX only |
| The sample adult | | everyone | 2016-2018: one adult per family; 2019+: one per household |
| A big break | 2019 processing | 2011 raking | the 2019 redesign: questionnaire, files and weighting |
| Content | | core and modules | 2019+: content rotates, so variables appear only in some years |
| Weights | implied decimals | | WTFA_SA (2016-2018), WTFA_A (2019+); person and family weights not included |
| Design | none public | strata, PSU | PSTRAT and PPSU, masked public versions (survey description, "Variance Estimation") |
| Numbers | | _BMI5 implied | BMI 2016-2018 stored with 2 implied decimals |

Facts checked in the converted files (2026-11-29): sample adult rows 33,028 (2016), 26,742 (2017), 25,417 (2018),
31,997 (2019), 31,568 (2020), 29,482 (2021), 27,651 (2022), 29,522 (2023), 32,629 (2024); the sample adult weight
sums to 245-260 million each year (no implied decimals). 2016 person file 97,169 rows, family file 40,875.

Words: *survey year*, *sample adult* (NCHS's term), *person file*, *family file*, *redesign*, *refused*,
*not ascertained*, *don't know* (NCHS's labels).

# Inputs fixed before reading the pages

- `short_title: NHIS`, `publisher.short_name: NCHS`, `scope`.
- Citation: `<year>` → `[survey year]`.
- Terms: the summary quoted the NCHS Data User Agreement and then relied on its silence about redistribution, which
  isn't a basis. Now `summary` is NCHS's agreement and `basis` is CDC's policy on its materials, read as pdt-nsfg
  reads it (Allen, 2026-11-28, for NCHS's NSFG files). Flagged to main: the same reading applied to NHIS.
- Design notes: "not in this slice" replaced; the person file's note no longer repeats the sample adult's svyset
  guidance. The sample adult note checked against the 2016 survey description (masked design variables, Taylor
  series, Appendix IV for pooling).
- Records: IDs (HHX, FMX, FPX) carried their label as a "question"; now none. Rule links' raw comparison notes
  ("label differs only in text only", "codes only in 2019: [10.0]") dropped; NCHS's statements stay as link notes.
- README: status, terms, no person named.

# Review log

## Internal review, pass 1 (Sonnet, 2026-11-29)

Checked against the 2024 Survey Description (local copy), the records and the generator:

| Finding | Verified? | Done |
|---|---|---|
| 1, 2 pooling example and every Get the data block lack PSTRAT, PPSU, SRVY_YR; no pooling rule | NCHS: the pooled weight "MUST account for number of years of data pooled (i.e., ... dividing the sample weight by the number of years)" | Rule added to the 2019-2024 design notes; the examples are generator (sent with BRFSS item 2) |
| 3 weighting changed after 2019, hidden by "nothing in the documentation" | Yes: multilevel models 2019, RPMS 2021-2022, ctree 2023-2024, tenure 2020, CPS ASEC totals 2021, region 2022; NCHS: "the potential to impact comparisons" | Design notes 2019-2024 say so, quoted |
| 4 IMPINCFLG_A: imputation not explained; INCTOTAL_A and build/slice.yaml in the source row | Yes: the main file's poverty ratio uses "imputed income when missing"; 10 multiple imputations in separate files | Flag note rewritten; design notes name the imputed income files (not included) |
| 5 "who is included" and wording changes 2018-2019 for DEPFREQ_A etc. | The generator's comparison flags "Sample adults age 18+" vs "Sample adults 18+"; NCHS's links carry only `renamed` | Generator, sent |
| 6 DRKSTAT_A 10 "Drinking status unknown" an answer, SMKCIGST_A 9 "Unknown if ever smoked" missing | Yes, inconsistent | Rule nhis_missing_from_labels 0.2: a whole status unknown is `unknown`; partial ones ("Smoker, current status unknown", "Former, unknown frequency") stay answers |
| 7 notice "must" | CDC's policy requires attribution and a disclaimer (as for BRFSS) | Declined |
| 10 BMI example, top codes | Example: generator. 9995 "99.95+" is shown with its label | Example sent; top code declined |
| 13, 14, 15 "only in" lists across the file change; "2020 to 2024 (3)"; "same for every release" | Generator | Sent |
| 20 "as pdt-nsfg does" | Internal | Removed |
| 8, 9, 11, 12, 16-19, 21, 22 | Generator wording, NCHS's own text (HHSTAT_A, the PHQ note's typo), or checked and unchanged (BMI 2016-2018 documentation compares equal) | Declined or sent |

## Internal review, pass 2 (Sonnet, 2026-11-29)

The reviewer checked the weighting list, design variables, pooling rule, imputed income and the DUA against NCHS's
documents and found them right, apart from one overreach. Applied:

- 2021 calibration: NCHS substituted CPS ASEC totals only for housing tenure, education and MSA by division; the
  design notes said "CPS ASEC totals in place of ACS". Fixed.
- The change in how the sample adult is chosen (one per family 2016-2018, one per household from 2019) is now in
  each 2019-2024 adult table's description, so release and changes pages show it.

Checked and kept: the three NCHS quotes on the 2018-2019 links are in NCHS's 2019 redesign evaluation (source
nhis-2019-redesign-evaluation, with page locations); the notes beside them are the repo's summaries of it.

Its other high items are generator issues already sent (examples without PSTRAT/PPSU/SRVY_YR; "nothing in the
documentation" for the weight; same-name variables in both "only in" lists across the file change; a wording
difference counted as a change in who is included; the implied-decimals example), plus: recode pages don't list
their source variables or say whether the notes were compared, and "connects each release to the next" across a
gap in rotating content (PHQCAT_A 2019 → 2022). Sent to main.

Status: pdt-nhis 65349e4, 6ef634f, a8b3ad0; pdt check 0 failures. No new high-priority finding in the repo's inputs;
the rest waits on main's generator batch.
