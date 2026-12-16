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

## pdt-evs, yellow

Built 2026-12-09: ~/pdt-evs `cefd588`, local only, from the template at v0.6.1. One release, `v3.0.0` (kind cumulative, key S007): 36 variables, 224,434 rows, 160 surveys (country × wave) in 49 countries. `make data` round-trips exactly (17 s, 0.8 GB). `pdt check` v0.6.1: 0 failures, C13 0 inferred, 0 unresolved codes.

### What the variables turned out to be

| Variable | What it is |
|---|---|
| F118 | "Justifiable: Homosexuality", 1 Never justifiable to 10 Always justifiable; one master wording for all five waves (Q315, Q565, Q65, Q68, Q44). Not in Malta 1984 (all -4); Italy 2008 not integrated, because Italy asked about "homosexual behaviour". In the core of the EVS 2017 matrix design, so every matrix group was asked it. |
| A124_09 | "Neighbours: Homosexuals", 0 Not mentioned / 1 Mentioned; EVS 1990-2017; Hungary 1999 not integrated (asked item by item). |
| S001 | Study, 1 (EVS) in every row. |
| S002EVS | The EVS wave, 1-5 (1981-1984 ... 2017-2021): the wave dimension. The Dictionary spells it `S002evs`. |
| s002vs | Lowercase in the file: the waves among the WVS's, 1, 2, 4, 5, 7. |
| S003 | ISO 3166-1 numeric, labels with a leading space (" Germany"). 826 is " Great Britain" (S009 GB-GBN; Northern Ireland is 909); the WVS file labels 826 "United Kingdom". Unassigned codes for Northern Ireland 909, Kosovo 915 and Northern Cyprus 197. |
| S020, S022, S023 | Fieldwork year, and start and end year/month. A wave's surveys span up to five years (EVS 2017: 2017-2021). |
| S021, S024, S025 | Survey ids: country-wave-study-set-year, country-wave, country-year. The data labels S021 for only 2 of 160 surveys; the Variable Report labels them all (and prints Latvia 2021 as 42804112021 where the data has 42805112021). |
| S006, S007 | Original and unified respondent numbers; S007 is unique. |
| S017 | Each survey's own weight. 1 ("No weighting") for every row of 31 surveys; 0 ("dropped by weighting") for 296 rows in EVS 2008. |
| S018, pwght | Rescale each survey to 1,000, and to population; the Variable Report says pwght "must be applied" across countries (recorded as `pooling`). There is no S019, and no strata or PSU. |
| mode, mm_* | Mode per respondent: "Face to face" for 1981-1999, then CAPI, PAPI, CAWI, mail, CATI. The mm_* variables describe the EVS 2017 mixed-mode and matrix design (7 countries). |
| X001, X002, X003 | Sex; year of birth, bottom-coded at 1937 in EVS 2017; age, top-coded at 82 in EVS 2017, and "constructed for EVS 1999, EVS 2008, EVS 2017 from year of survey (S020) and year of birth (X002)". |
| X025, X025A, X025A_01, X025R, X025CSEVS | Education: 8 harmonized categories (1999-2017), ISCED 97 (2008), ISCED 11 (2017), 3-level recode, and country-specific codes (2008-2017; the Variable Report also lists 1999). X025 -3 is "Not applicable; No formal education", typed [inap, other]. |

Missing codes: -1 to -5 in every numeric variable (GESIS's ZA7503_v3-0-0_missing.do). Their types come from the Variable Report's Table 6 (p. 17): -1 dk; -2 no_answer and refused ("refusal, wild codes, system missing ..."); -3 inap; -4 not_asked; -5 not_available and other. Agreed with orange, who applies the same table to the WVS file.

### Terms as recorded

- `data: build-only`: the IVS Conditions of Use say "Data files are not redistributed".
- `documentation: build-only`: GESIS category A, "Data and documents are released for academic research and teaching".
- `metadata: unknown`. My reading: the Conditions restrict the data files only, and the records are labels, codes and short quotations from freely downloadable documentation. But silence isn't a basis, and GESIS's Terms of Use (https://www.gesis.org/en/institute/data-usage-terms) answered curl and a headless browser with a Cloudflare check, so they're unread. A person needs to save that page.
- `llm_processing: allowed`: non-profit research use, and neither document mentions machine processing.
- `notice`: the required citation, and a copy sent to EVS and WVS.

### What the toolkit lacked for a cross-national cumulative file

1. **No country × wave survey as a unit.** The surveys (S024) carry their own fieldwork years, mode, weight status, sample size, data-file version (versn_w) and per-country notes. The standard has nowhere for per-survey facts. Availability entries `{wave, geography, n}` are the nearest thing (4,922 of them for 36 variables). Everything else went into the build report's survey table and a prose `repo_note`.
2. **C5 ignores geography.** `dimensions.geography.column: S003` is declared, but C5 reports "not run: 4,922 availability counts by form/geography/... because the data file doesn't say which rows each qualifier covers". The file does say: the column is named.
3. **`dimensions.<dim>.codes` is unused.** The waves are S002EVS codes 1-5, so the availability values must be 1-5 for C5 to work. Pages then say "Every EVS wave, 1–5" instead of 1981 ... 2017. The country table on each page does use S003's labels, so labels for a dimension's codes are possible.
4. **Pages for geography.** The variable page's count table has 49 country columns. The agent line form reads "geography 56 / geography 372 / geography 909 1-4; ...": countries treated like forms, by number, hundreds of characters per variable. The page heading for the wave dimension reads "Evs waves" (the label "EVS wave", capitalized).
5. **Fieldwork year vs wave.** There is no field for a wave's fieldwork span, or for a survey's own years; it's in `dimensions.wave.note` as prose.
6. **A cumulative release built from other datasets' releases.** The trend file is built from five integrated datasets (ZA4438, ZA4460, ZA3811, ZA4800, ZA7500), each versioned. `kind: compiled` with `built_from` only names releases of this repo. Those versions are in `repo_note` as prose.
7. **Per-wave source variables.** The Dictionary gives each variable's name in each wave's dataset. `source_columns` is for a wide file's own columns, and would make the pages read the table as reshaped. So the names are an extension, `evs.wave_names`, shown on the page as raw JSON. pdt-wvs puts them in notes. A candidate for the standard.
8. **One code, two documented meanings across sources.** The syntax and the data label -2 "No answer"; Table 6 says it also holds refusals. Typing it [no_answer, refused] is right, but `load` then recodes -2 only when both types are mapped (orange tested this). An analysis that maps `no_answer` alone silently loses the code. A warning in `load`, when a mapping covers some but not all of a code's types, would catch it.
9. **Crashes instead of a schema failure.** Group members written as plain names made `pdt views` and `pdt check` stop with a Python traceback (`'str' object has no attribute 'get'`), not a C1 failure. The failed `views` run also left an empty `agent/` that the next run refused to overwrite ("wasn't generated by pdt").
10. **Readers.** `pdt.readers.read_stata` reads `.dta` and `.dta.gz`, not a `.dta` inside a zip, which is how GESIS ships it. `scripts/build_data.py` unzips into `data/interim/` by hand.
11. **Template defaults.** `make build` in the template has no memory cap and no `PYTHONPATH`. The `data` target's comment tells you to wrap `make` itself in `systemd-run`.
12. **Codebook layout.** pdftotext drops the "ft" ligature in the Variable Report ("a er", "landwirtscha lich"). It can't be repaired by rule, so the build reports where it reaches the records' text (nowhere in this slice). Ligature characters such as "ﬀ" are replaced by a named rule (evs_codebook_layout 0.2).
13. **Documentation that labels more than the data.** S021's labels are in the Variable Report but only 2 of 160 are in the data file. §4.2 prefers the data file's labels; the build takes the Variable Report's label for a code the data doesn't label, with a per-code origin. Nothing in the standard says which to prefer when the data's label set is nearly empty.
14. **Sources for the release that aren't in it.** The Method Overview lists EVS 2008 Azerbaijan and EVS 2017 Greece (separate GESIS studies). `absent` is for variables; there's no way to say a release lacks a survey (a wave × country) that the publisher's documentation lists.
- 2026-12-09 (orange): pdt-wvs built (6c61c14; 442,473 rows, 30 variables; 0 failures). The file is v4.0.0 re-issued 2026-02-14 (its version column), named v4_1. Terms: data build-only; documentation and metadata allowed under the terms rule (main's decision, dated basis: the Conditions restrict only data files); repo stays local. Next toolkit batch: orange's 8 gaps above, plus `load(missing=...)` recoding a code only when all its types are mapped (WVS -2 is no_answer and refused), which surprises users.
- 2026-12-09 (yellow): pdt-evs built (cefd588; 224,434 rows, 160 surveys, 49 countries; 0 failures). Terms: data and documentation build-only (IVS Conditions; GESIS category A); metadata waits on GESIS's terms page, which is behind a Cloudflare check, so Allen saves it. Blue runs the OWID reproduction on both repos.
- 2026-12-09: STANDARD §8 and the schema said silence in the terms is not a basis, contradicting the standing terms rule (2026-11-30); both now say the repository proceeds where terms are silent or ambiguous, records a dated reading, and stops on a clear prohibition (orange's finding). pdt-wvs: documentation and metadata ship (7c2f0a7).
- 2026-12-09 (blue): OWID reproduction meets the stopping rule (HomophobiaWVS 3839dfd): 411 of 412 cells equal to 0.001 points. The exception, Sweden 1996 (WVS wave 3), equals OWID's value with F118 reversed (11 - F118), so the 2026-02-14 re-issue looks reversed for that survey (F118 rises with age there, unlike every other Swedish survey). Orange investigates in pdt-wvs; reporting it to the WVS is Allen's call. Confirmed OWID's method: DK and no answer in the denominator, S017, wave end years, duplicates pooled (37 cells), EVS's S036 ignored. Next toolkit batch: no documented way to get code labels from pdt (blue parsed a page); S025 is unique only within one file, so a survey across WVS and EVS is (S001, S025) and USING should say so.

### Sweden 1996's reversed battery (orange, 2026-12-09)

Blue's OWID reproduction found Sweden 1996's F118 equal to OWID's reversed (11 − F118). Checked in pdt-wvs's data file:
- **The whole justifiability battery asked in that survey is reversed,** not F118 alone: F114A, F115–F123 and F139.
  - For seven of these items, Sweden 1996's mean is the highest of all surveys, far above the next. F117 ("accepting a bribe") is 9.20, where no other survey exceeds 5.19; 694 of 1,009 respondents answered 10.
  - Eleven minus each mean is close to Sweden's 2006 and 2011 surveys.
- **The age gradient points the wrong way.** F118's correlation with age is +0.22, the highest of 288 surveys. Sweden's other WVS surveys are −0.28 and −0.08, and its five EVS surveys −0.15 to −0.24.
- **Reversed, the mean fits the trend.** F118's mean becomes 7.03, between EVS Sweden 1990 (4.55) and 1999 (7.72).
- **Other scales are fine.** The survey's other 10-point scales (A170, A173, E033, E035–E037, E039, F063) aren't reversed.

Recorded as a `repo_note` on F118 and in the release's `repo_note` (pdt-wvs 9b1d150). It's not a correction.

**Toolkit gap 9: data corrections.** `corrections.jsonl` targets a field of a record, so it can't say "in these rows (S025 = 7521996), recode 1–10 as 11 − x". `load` and `make data` therefore give the reversed values; a client has to apply the recode itself. A data correction would need:
- a row condition, like a table reference's `when`;
- a recode map;
- the same evidence, confidence and upstream fields;
- the common format applying it and listing it in the file's metadata, as it already does for record corrections.

It should probably be reported to the WVS: it's a clear error in a file that is widely used, and probably new in the 2026-02-14 re-issue. That's Allen's decision.
- 2026-12-09 (orange): Sweden 1996 (S025 7521996): the whole justifiability battery (F114A, F115-F123, F139) is reversed in the re-issue; other 10-point scales aren't. Evidence in pdt-wvs 9b1d150 (repo_note on F118 and the release). Not a correction yet: corrections target a record field, with no row condition or recode (toolkit gap 9: a data correction with a `when` and a recode map). HomophobiaWVS applies 11 - x itself meanwhile. Reporting it to the WVS: Allen's decision.
- 2026-12-09: correction: OWID matched the corrected (reversed back) Sweden 1996, so the re-issue is the reversed copy; with blue's 11 - x, 412 of 412 cells match. Allen will report the error; facts in ~/pdt-private/wvs_sweden1996_report.md. Blue (HomophobiaWVS): Step 3 done (outcome_variants.md, duplicate_rule.md, ordinal_view.md): a WVS/EVS house effect (EVS less accepting, +8 to +11 points in overlaps); answers concentrate at 1 and 10; thresholds move together, close to proportional odds; heaping at 6 in 26 surveys hints at other reversed cards. Step 2 done: 449 surveys ask F118 in 116 countries; the country rule selects 55. Next: Step 4. Orange checks issues #4 (partial code sets), #5 (no age) and the heaping-at-6 surveys.
- 2026-12-09: OWID didn't catch the Sweden reversal; its copy (accessed 2025-06-27) predates it. Its pipeline (owid/etl 59cc3b8: Stata do-file, meadow, garden) has no Sweden-specific change and no check that would catch one, and its published 1998-wave values for the whole Swedish battery are in line with Sweden's other waves (bribe never/rarely justified 92.5%, against 85.7-94.8%). OWID's next IVS update (planned January 2027) would pick up the error from the re-issue. Added to the report facts.

### Partial code sets, heaping, missing ages (orange, 2026-12-09; pdt-wvs 65396fe)

- **Partial code sets** (HomophobiaWVS #4). In all four surveys, every justifiability item uses the same code set as F118.

  | Survey | Codes | What the national documents say |
  |---|---|---|
  | India 2001 | 1, 3, 5, 7, 10 | Questionnaire Q81: a five-point spoken scale, coded 1, 3, 5, 7, 0 (that is, 10) |
  | India 2006 | 1, 4, 6, 8, 10 | Questionnaire Q71: the same scale, printed as 1–5; the mapping isn't documented |
  | Korea 1990 | 1, 6, 10 | No questionnaire found. The WVS's wave 2 results show the same three values |
  | Venezuela 2021 | 1, 3, 5, 8, 10 | The questionnaire prints the full 1–10 card, and the interviews were on paper. Undocumented |

  In both Indian questionnaires, F118's item reads "physical relations between people of the same sex".
- **No ages** (#5). Finland 1981, Hungary 1982 and South Korea 1982 have no age or year of birth, and Finland 1981 has no sex either. The WVS's own wave 1 results tables show 100% "Not asked" for each, so the trend file isn't at fault.
- **Heaping at 6:** none of those surveys looks reversed. The dishonesty items are mostly 1, F118 falls with age, and Slovenia's EVS surveys heap at 6 too. Haiti 2016 shows extreme responding, not a reversal.
- **Not recorded: F114A in Czechia 1991 and Slovakia 1990.** "Claiming government benefits to which you are not entitled" has more than half its answers at 10, while the rest of the battery looks normal. F114A isn't in the slice, and the EVS file has no F114A before 2017, so there's nothing to compare it with.
- **Documents:** eight national documents were fetched with a headless browser; the site's download needs its page script, and there was no bot check. Their source entries are in sources.yaml.
- 2026-12-09 (orange, pdt-wvs 65396fe): #4 partial code sets: India 2001 and 2006 asked a five-point scale (documented in their questionnaires; India's item reads "physical relations between people of the same sex"); Korea 1990 has three values in the original wave file; Venezuela 2021 is undocumented. #5: Finland 1981, Hungary 1982 and South Korea 1982 asked no age (and Finland 1981 no sex), per the WVS's own wave 1 results. Heaping at 6: no other survey looks reversed; a scan of all 306 found only Sweden 1996 (Czechia 1991 and Slovakia 1990 have one odd item, F114A, not in the slice). The WVS email is ready for Allen (~/pdt-private/wvs_sweden1996_email.md).
- 2026-12-09 (blue): Steps 4 and 5 done (HomophobiaWVS 75b6ed3, planning/exploratory_findings.md, 9 figures). The 1-4 share falls in 48 of 55 countries (median -10.7 points a decade), not in the post-communist east, Turkey, Nigeria or Peru; change runs through the middle categories; older people are less accepting in 313 of 320 surveys, by a shrinking gap; at a fixed age the decline is as fast at 55-64 as at 25-34; the accounting over 230 consecutive pairs gives 62% within cohorts, 38% replacement, with within-cohort change in both directions. Chosen stories: US, Spain, Japan, Poland, Russia, Peru. Next: a cold review of the findings, then Allen decides on phase 2. Yellow checks Hungary EVS 1999 (#6).
- 2026-12-09 (yellow, pdt-evs 6e57dc1): Hungary EVS 1999 isn't reversed (age gradient still negative), but its whole justifiability battery reads less accepting than EVS 1991, 2008 and WVS 1998 (all 14 and all 7 shared items lower); cause not established, recorded as a repo_note. The national questionnaire (GESIS ZA3797, login needed) is the next evidence, if wanted. HomophobiaWVS flags it and reports Hungary with and without it.
- 2026-12-11 (yellow, pdt-evs 0a1cc7f): S012 (interview date) added for HomophobiaWVS: valid for 146,627 rows (65.3%) in 99 surveys, EVS 1999 on. For 4,749 rows in 15 surveys its month is outside S022-S023 (Serbia 2018: S012 agrees with the Method Overview, S022-S023 don't; Hungary 2008: dates over all of 2008). S022 repo_note: France 1990 and Great Britain 1990 start 199906, after their end; the Method Overview gives June 1990 for both, so very likely 199006. No other survey has start after end. Recorded, not corrected. Built with v0.6.1 (pdt-evs is pinned there, not v0.6.0); 0 failures.
- 2026-12-09 (blue): findings reviewed cold and revised (83d1e57). A method bug fixed (the shared age range started below 15): within cohorts 56% (54-58% with DK bounds; 63% on the logit scale), replacement 44% (entry 26%, exit 17%). Mode changes in 59 of 189 pairs; 15 of the 28 reversals coincide with one, so reversals may reflect design. The age gradient within countries barely changes; at fixed ages the old change as fast as the young. Intervals: Kish/bootstrap, no clustering. Phase 1 done; phase 2 and the posts wait for Allen.
- 2026-12-09 (Allen): phase 2, the modeling plan, before any post. Blue writes HomophobiaWVS planning/model_plan.md, reviewed cold; Allen approves before any fit.
- 2026-12-09 (Allen): model plan approved (HomophobiaWVS fe9f2e4): the beta_age sweep as the product; equal-country pooling primary; the posts lead with the cohort/period split, presented as the sweep with its assumption stated; ordinal or binary decided after the checks. Blue fits in the plan's order, synthetic checks first, under the memory cap.
- 2026-12-09 (Allen): accepted blue's correction of the sweep. The within/replacement split is descriptive and assumption-free (56-61% within); the aging assumption controls the cohort/period split: about 40% cohort with no aging, about 0% if the whole age gap is aging. The headline is that split as a curve, with the descriptive split beside it; one APC fit, the sweep a reallocation of its linear terms.

**2026-12-09, phase 2 fits.** The first synthetic-check fits ran locally (nutpie, two lanes, MemoryMax=6G). Every fit diverged, 8 to 122 times in 4,000 draws, so the recovery results are provisional. Blue stopped the fits. It is diagnosing on S2 first: where the divergences sit, then centring each country's deviation over its observed years, the age-slope parameterization, funnels on near-zero scales, and tune 16000. The bar is r-hat ≤ 1.01, bulk ESS ≥ 400 and divergences under 0.5%; S1–S9 are rerun only after S2 passes. Allen: prefer Unity for fits, following CultureWar's unity_workflow.md. This machine has no Unity access yet (key not registered, no ssh alias).

**2026-12-09 to 12-11, phase 2 fits on Unity.** This machine now has Unity access: the alias and host key were copied from the Latitude, and its key was registered. The S2 divergences came from a redundancy between the global trend and the country deviations, plus a funnel in σ_T. They were fixed with centring and CultureWar's RW2 eigenbasis for the trend (408bb44). Allen accepted three prior changes: σ_T ~ Exponential(mean 0.01), Student-t (ν = 4) survey shocks, and tau_dev ~ HalfNormal(0.25). Each has a sensitivity fit.

Synthetic checks S1–S9: S1, S2, S4, S7 and S8 pass. S3 passes but overshoots: the late-cohort effect is 126% recovered and the interval misses the truth, so the posts claim direction only. S5 fails: about a third of a whole-survey error leaks into the nearby trend. S9 shows that cohort claims are about the pooled curve only.

Real data, APC, 55 countries, equal-country weights: the cohort share of the decline is 50.9 / 26.0 / 1.0% at f = 0 / 0.5 / 1. The age gradient is 0.28 logits per decade. Dropping Hungary EVS 1999 changes nothing. Next: M4 (ordinal) with S6, then the sensitivities, and UN WPP for population weights. Details are in HomophobiaWVS planning/model_results.md.

**2026-12-11, headline framing revised (Allen).** The data identify age, period and cohort through curvature: whether cohorts change together in calendar time or line up by age. Only the linear direction is unidentified. Allen's prior is that period and cohort dominate. So the headline becomes a prior-anchored estimate (f near 0), with the sweep over f as its sensitivity. Blue writes the revision with a cohort-over-time figure and an inflection test, then a cold review. Sensitivities so far: the f = 0 cohort share is 51% at baseline, 44% with DK counted as 5–10, and 38% with population weights (43% without India).

**2026-12-11, ordinal results and the headline model (Allen).** The binary 1–4 model is the headline. The ordinal models (M4 and M5) agree on the 1–4 trend and the age gradient, but they misfit the shape of the answers: 54–58% predictive coverage of the category shares, and no heaping at 6. Cross-validation rejects a single shared scale across countries. So there are no modeled claims at other thresholds. The "newest cohorts less far ahead" observation is dropped, since it flips when DK counts as 5–10. Interview dates: blue uses S012, and X002 where it is recorded (115 surveys). Yellow adds S012 to the pdt-evs slice and checks the France and UK 1990 S022 typos. Orange records Chile WVS 2012's S012/S022 conflict, a one-year mismatch, as a pdt-wvs note. Toolkit finding: the dataset slices left out interview date, which the analysis needed.

**2026-12-11, Chile WVS 2012's dates (orange, pdt-wvs c3a13c6).** The notes on S012, S022 and S023, and a line in the release note, record the conflict without picking a value. S012 gives real interview days, 1 to 19 December 2011, not one survey-level month. S022 and S023 are 201212, and S020 is 2012. The age offset doesn't settle it: S020 − X002 − X003 is exactly 1 for nearly everyone in 11 surveys, and in four of them (South Korea 2018, Nigeria 2018, Thailand 2018, Taiwan 2019) S012 puts the interviews in S020's year. The same scan found two smaller date oddities, not recorded: Brazil 2014's S012 starts at 20111231 while its fieldwork is 201405, and Guatemala 2020's S012 runs to 20200225 past S023's 201910.

**2026-12-11, Brazil 2014 and Guatemala 2020 dates (orange, pdt-wvs 66b0bdd).** Recorded in S012's note, with S022's and S023's pointers and the release note updated; evidence only. Brazil 2014: S022 and S023 are 201405; 1,444 of 1,486 are dated May 2014, 41 from 31 December 2011 to January 2012, and 1 has no date. Guatemala 2020: S022 201909, S023 201910; 1,153 of 1,229 are dated October 2019, 76 in January–February 2020 (to 25 February), and none in September 2019.

**2026-12-12, framing decided (Allen).** The cold review of the framing revision found that the bends identify nonlinear structure, not the steady aging slope. The 1999 period bend (+0.59) is shared across ages and both programs, and a power check confirms the test for age-specific bends had power. Allen: lead with "about half". The headline is f ≈ 0 (50.6%, clustered), and the sensitivity is a Beta(1, 4) prior on f (42% [24, 54]) plus priors that allow f < 0 (41–46%). The dated cells (S012 interview dates and recorded X002) are adopted as production data; results are unchanged.

**2026-12-12, post 1 drafted (blue, HomophobiaWVS 8f66e8a, ad8f8da).** The blog series is a Jupyter Book in HomophobiaWVS jb/. Post 1, "Acceptance of Homosexuality Has Increased Almost Everywhere", is drafted from a brief Allen approved. It covers the talk intro, data coverage (449 surveys in 116 countries; 55 countries in the analysis), per-country trends grouped by region, and notes. Late dips: a screen of all 55 countries finds four (Slovakia, Chile, Peru, Bulgaria). A notes figure puts each survey's points on the curve, with the curve refitted without the latest survey. None is clear on present data: the probability of a decline is 0.57–0.84, rising to 0.78–0.96 if a second survey showed the same. Albania's rise coincides with a switch from WVS to EVS. It is kept, with a note that the usual program gap would understate the rise. Bulgaria's WVS surveys read 12–17 points above the EVS surveys near them, which hasn't been examined. Allen will revise the intro himself.

**2026-12-13, F118's wording in India's other surveys (orange, pdt-wvs ca40234).** India 1990, 1995, 2012 and 2023 all ask "Homosexuality" on the full 1–10 scale, per the WVS's national questionnaires: English for all four, and Hindi too for 2012 ("समलैंगिता") and 2023 ("समलैंगिकता"). The Hindi end labels are "कभी भी सही नहीं है" and "हमेशा सही है" ("never right", "always right"). "Physical relations between people of the same sex" is documented only for 2001 and 2006, the five-point surveys. The questionnaires were fetched with a headless browser, with no bot check; the 1990 and 1995 ones are scans, read as images. Six source entries were added, and F118's note extended. The results books don't name the items, so they weren't used.

**2026-12-13, review figures and self-administered surveys (blue, HomophobiaWVS c18c24f, 9163a90, 5f2eec0).** Blue made per-country review pages (review/countries/, 55 PNGs plus an index) and built a hierarchical time model for them. That model finds self-administered surveys 0.37 logits more accepting, and 11 of the 15 are a country's latest survey. EVS 2017's parallel samples in six countries give only about −0.10 logits, which isn't clearly different from zero. In those surveys the face-to-face respondents alone sit −0.34 against the hierarchical curve, so the fit's estimate mostly reflects the curve lagging recent change. Allen chose to keep post 1's curves and add a note. India (orange, pdt-wvs ca40234): the four India surveys used ask "Homosexuality" on the 1–10 scale, so post 1's India sentence was dropped.
- 2026-12-16: the WVS Association Secretariat replied about the Sweden 1996 reversal. They are passing the script and details to their Data Archive team to verify the coding and will follow up. No action is needed until then; HomophobiaWVS keeps applying 11 - x.
