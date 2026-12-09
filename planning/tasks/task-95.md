# Task 95 — Attitudes toward homosexuality in the World Values Survey

The plan: [`../wvs_homosexuality.md`](../wvs_homosexuality.md).

## Description

Investigate changes in attitudes toward homosexuality across countries, time periods and birth cohorts with the World Values Survey (WVS), possibly with the European Values Study (EVS), to distinguish cohort replacement from within-cohort change. The first phase establishes data availability, explores the data and writes a modeling plan; it doesn't fit the full model. It's also an alpha test of PublicDataToolkit on a cross-national, integrated file.

## Progress

- 2026-12-09 (Allen): start the task, from a brief written with GPT; use the time and time/cohort models from ~/CultureWar. Plan written by main. CultureWar has an ordinal model after all (Task 170, period-only; its period-cohort version retired 2026-10-25), noted in the plan.
- 2026-12-09 (Allen): the analysis repo is ~/HomophobiaWVS, possibly a series of blog posts. Allen downloads the files (list given 2026-12-09) into ~/pdt-wvs/data/raw/.
- 2026-12-09: plan reviewed cold ([review_5.md](../review_5.md)), every finding accepted: OWID's exact definition and versions (F118 1-4, DK in the denominator, S017, wave end year, WVS v4.0.0 + EVS v3.0.0); terms read, not assumed (the WVS page says no registration); a defined descriptive accounting; models pooled across countries with age bands, in phase 2; separate pdt-wvs and pdt-evs, with the IVS merge in HomophobiaWVS.

## Files for Allen to download (2026-12-09)

Into `~/pdt-wvs/data/raw/`, from https://www.worldvaluessurvey.org/WVSEVStrend.jsp (Data Download > WVS/EVS Trend 1981-2022):
- WVS_Trend_1981_2022_v4.1, Stata version; and v4.0.0 too if it's offered (OWID used it);
- EVS_WVS_MergeSyntax_Stata.zip;
- Common_EVS_WVS_Dictionary_IVS.xlsx;
- EVS_WVS_ParticipatingCountries.xlsx;
- IVS_ConditionsOfUse.pdf, and the WVS Conditions of Use text if the page shows it.

Into `~/pdt-evs/data/raw/`, from GESIS (https://search.gesis.org/research_data/ZA7503):
- EVS Trend File 1981-2017, ZA7503 v3.0.0 (doi:10.4232/1.14021), Stata version;
- its documentation (variable report or codebook) and terms of use.
- 2026-12-09: Allen downloaded the files; main copied them into ~/pdt-wvs/data/raw (WVS Trend v4.1, re-issued 2026-02-14; Dictionary; countries; merge syntax; conditions) and ~/pdt-evs/data/raw (ZA7503 v3.0.0 and its documentation). v4.0.0, which OWID used, wasn't offered. The IVS Conditions of Use: non-profit use only, data files not redistributed, citations required and sent to EVS and WVS. So both repos are local for data, with no data release; each blog post must cite both files and send the citation. Assigned: orange builds pdt-wvs, yellow pdt-evs, sharing a Dictionary parser approach.
- 2026-12-09: main created ~/HomophobiaWVS (a85519e; pdt v0.6.1; README carries both citations; CLAUDE.md: no microdata, issues logged locally since the dataset repos have no remote). Blue prepares the OWID reproduction spec from OWID's code while orange and yellow build the dataset repos.
- 2026-12-09 (blue): OWID reproduction spec ready (HomophobiaWVS e0dbdb5, owid/etl 59cc3b8), reviewed cold. OWID pools duplicate surveys as respondents (plan corrected). Its "v4.0.0" is probably the file we have: the merge syntax calls Trends_VS_1981_2022_stata_v4_1.dta "v4.0.0 (2024-06-24)". Needs from the dataset repos sent to orange and yellow.

## pdt-wvs, orange (2026-12-09)

pdt-wvs is built, local only: a slice of 30 variables from the WVS Trend File, made from the v0.6.1 template and checked with v0.6.1. `make check` reports 0 failures and C13 0 inferred, and the data round-trips exactly (442,473 rows). Commits are in ~/pdt-wvs; it has no remote.

### What the files turned out to be

| Variable | What it is |
|---|---|
| F118 | "Justifiable: Homosexuality", 1 "Never justifiable" to 10 "Always justifiable". The Dictionary gives its name in each wave (V197, V307, V197, V208, V202, V203, Q182). It's not asked (all -4) in 15 of the 306 surveys, including Egypt 2008-2018, Iraq 2004-2006, Turkey 1996-2001 and Morocco 2001-2007. -4 occurs 26,070 times, but the .dta has no label for it |
| A124_09 | "Neighbours: Homosexuals", 0 not mentioned, 1 mentioned; not asked in 29 surveys |
| S001 | Study: 2 "wvs" for every respondent |
| s002, S002VS | The WVS wave, 1-7; the two are equal in this file. S002VS is labeled "Chronology of EVS-WVS waves". The file has no S002EVS. Its s002 is lowercase, which the merge syntax renames to S002 |
| S003 | "Country (ISO 3166-1 Numeric code)", 108 countries. 826 is "United Kingdom" here but "Great Britain" in S021, S024 and S025, and in the EVS file. Northern Ireland is 909, not an ISO code. Kosovo isn't in the WVS file |
| S020 | "Year survey", 1981-2023. One year per survey. In wave 3 it reaches 1999, and in wave 7 2023 |
| S022, S023 | Fieldwork start and end, YYYYMM. In 36 surveys they fall outside S020's year or span two years; Moldova 2002's fieldwork is 2000-2004 |
| S024 | Country-wave. It doesn't identify a survey: Colombia's 1997 and 1998 surveys share 1703 |
| S025 | Country-year, 306 codes: the survey id. Used as `design.domains` |
| S021 | Country-wave-study-set-year. The .dta labels 6 of its codes; the merge syntax lists the rest, because Stata can't attach labels to codes over 9 digits. 2 codes have no label anywhere |
| S004 | "Set": 1 or 2 in wave 3, -4 elsewhere. 1 and 2 have no labels |
| S007 | Unique respondent number: the key |
| S017 | "Weight". It sums to the survey's size in 304 of 306 surveys, and is 1 ("No weighting") for every respondent in 174. No zeros in the WVS file |
| S018, S019 | Equilibrated to 1000 and to 1500 per survey (303 and 290 surveys match). S019 is 0 for 1,934 respondents, in GB 2022, NI 2022 and Mexico 2018 |
| pwgt | "Population size weight". The Dictionary and the EVS file spell it pwght |
| mode | 6 "Face to face" for every respondent in waves 1-6. Wave 7 records CAPI, PAPI, web, mail and telephone; 6 surveys mix modes |
| X001, X002, X003 | Sex, year of birth, age. In 103 of 300 surveys, S020 - X002 - X003 is 0 for every respondent, so one was probably computed from the other. X002 is missing in 6 surveys, X003 in 3 |
| X025, X025R, X025A_01, X025CSWVS | Education: 8 categories (asked in waves 2-6), 3 groups, ISCED 2011 (wave 7 only), and the country-specific codes (1,086 labels). X025's -3 is "Not applicable; No formal education" |
| versn_w | Each wave's data version (WVS7 v.5.0; the others dated 2018-2020) |

- **Strata and PSU:** the file has none, so no survey's sampling design can be set up from it.
- **Question wording:** neither the Dictionary nor the data has any, so all 30 records lack question text. The WVS master questionnaires would supply it; they weren't among the downloaded files.

**The version.** The file is named v4_1, but its `version` column says "4-0-0 (2026-02-14)" and its `doi` is 10.14281/18241.27, the DOI the Conditions cite for v4.0.0. The merge syntax calls it "v4.0.0 (2024-06-24)". The "v4.1" in the syntax's changelog is the syntax's own version. WVS's copy of the syntax (2026-02-14) differs from GESIS's (2024-09-20) only in naming ..._v4_1.dta instead of ..._v4_0.dta, so HomophobiaWVS can use either. No release notes for the data were found, so what changed from v4.0.0 isn't known.

**Missing codes.** The merge syntax (3.4)-(3.6) recodes -1 to -5 in every numeric variable of both files. pdt-wvs types them by the EVS Variable Report's Table 6 (p. 17), as pdt-evs does, with origin hand: the WVS defines none of them.

| Code | Types |
|---|---|
| -1 | dk |
| -2 | no_answer, refused |
| -3 | inap |
| -4 | not_asked |
| -5 | not_available, other |

`load` recodes a code only when all its types are mapped. So `missing={'dk': -1, 'no_answer': -2}` leaves -2 as NA; `refused` has to be named too.

**Terms as recorded:**
- `data: build-only`: the Conditions say "Data files are not redistributed".
- `documentation: unknown` and `metadata: unknown`: the Conditions speak only of data files. My reading: they don't restrict the Dictionary or records built from it, and the WVS posts its documentation openly. But silence isn't a basis (STANDARD §8), and nothing here is published, so the question stays open for a person.
- `llm_processing: allowed`, with a dated basis: building metadata is a non-profit use, and it redistributes nothing.
- reviewed_by: Claude (Task 95), 2026-12-09.

**The Dictionary parser,** agreed with yellow: openpyxl with cached formula values; columns found by header text; rows keyed by ID; wave cells kept verbatim; WVS rows where WVS Trend = 1. Each repo keeps its own copy (`build/dictionary.py`).

### What the toolkit lacked for a cross-national cumulative file

1. **`read_stata` couldn't read this file.**
   - It handles `.gz` but not a `.dta` inside a zip.
   - Its latin-1 fallback catches `UnicodeDecodeError`, but pyreadstat raises `ReadstatError` ("Unable to convert string to the requested encoding") on this file's header.
   - pdt-wvs reads it as latin-1 itself and re-decodes the labels (rule `dta_labels_utf8`), in `build/wvs.py` and `scripts/build_data.py`.
2. **Country as a dimension.** I used `dimensions.geography` (column S003): availability is by wave, with countries listed only in waves where some surveys lack the variable. It validates, but:
   - C5 skips all 1,075 country counts ("the data file doesn't say which rows each qualifier covers"), though `dimensions.geography.column` names the column;
   - F118's page says "Every WVS wave, 1–7", ignoring the 15 surveys without it;
   - the Years table has a column for each of the 108 countries;
   - the label "WVS wave" renders as "Wvs waves".
3. **A survey per country and wave has no place of its own.** S025 identifies a survey. The nearest field was `design.domains`. Per-survey facts went into `repo_note` and `build/report.md` as text, where a client can't query them:
   - fieldwork dates and year;
   - mode;
   - whether an item was asked;
   - whether the survey is weighted, and how its weights sum.

   A table of surveys (key S025: wave, country, year, fieldwork, mode, n) would fit the standard's `tables`, but there's no metadata-only kind of table.
4. **Fieldwork year vs wave.** There is one wave dimension. S020 and S022-S023 are ordinary variables, so `load(waves=...)` and availability can't use a survey's year.
5. **A code's origin can't be split.** Which codes are missing comes from the merge syntax, and their types from the EVS report applied by hand. A code has one `origin`, so the hand origin carries both in its note.
6. **The publisher's name in each wave** (V197, V307, ... Q182) has no field. `source_columns` is for wide files, so it went into `notes` as text.
7. **C12 doesn't check a release-level `key`** when the release has no tables. S007's uniqueness was checked in the build instead.
8. **The file's own version string** has no field. The release id comes from the file name (`v4_1`), and the version is in `repo_note`. The load report prints the note's first sentence, which names the version.
