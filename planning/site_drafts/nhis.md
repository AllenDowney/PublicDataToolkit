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

(Filled in after the internal review.)
