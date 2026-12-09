# Attitudes toward homosexuality in the World Values Survey

Task 95. Written 2026-12-09 by Claude (main), from a brief Allen passed on (written with GPT), with the plan to use CultureWar's models. Revised after a cold review ([review_5.md](review_5.md)).

## Goal

Describe how attitudes toward homosexuality changed across countries, survey years and birth cohorts, using the World Values Survey (WVS) and the European Values Study (EVS). The aim is to tell apart:
- **cohort replacement:** younger cohorts hold different attitudes from older ones;
- **within-cohort change:** a cohort's attitudes change over time.

The results may become a series of blog posts.

**Phase 1** is discovery:
- acquire and document the data;
- map which countries and years have the question;
- compare outcome definitions, including a reproduction of Our World in Data's indicator;
- run the exploratory analysis;
- account for aggregate change descriptively.

**Phase 2** writes and reviews the modeling plan. No model is fitted in phase 1.

## Structure

This is also the next alpha test of PublicDataToolkit, and its first cross-national data. STANDARD §1 keeps one dataset per repo, so the work is split:

| Repo | Holds |
|---|---|
| **pdt-wvs** | The WVS trend (time series) file, 1981–2022: the publisher's records for the slice |
| **pdt-evs** | The EVS trend file, 1981–2017 (GESIS ZA7503) |
| **HomophobiaWVS** | The analysis: it builds the Integrated Values Surveys (IVS) from the two files with the publishers' merge script, chooses outcome definitions and the rule for duplicate surveys, and files issues |

Both dataset repos are local only until their terms are read and recorded. `terms.data` stays `unknown` until then.

Shapes the toolkit hasn't met before:
- countries as a dimension, with a survey per country and wave;
- fieldwork years that differ from the wave;
- harmonized names whose measurement may still differ by survey;
- a merged file that no publisher distributes.

## Step 1: acquire and document

**Files** (Allen downloads them; the list is in task-95.md):
- WVS Trend File, the current version (v4.1, 2024-06-30), plus v4.0.0 if it is still offered, since that is what OWID used;
- EVS Trend File ZA7503 v3.0.0 (doi:10.4232/1.14021);
- the IVS merge syntax (Stata), the Common EVS/WVS Dictionary, the participating-countries list and the IVS Conditions of Use.

**The Common EVS/WVS Dictionary** is the build input for both repos' records.

**Terms:** read the Conditions of Use for each publisher, record them separately, and decide what may be published.

**Variables** to document from the Dictionary, per survey where they differ:
- the outcome, F118 (justifiability of homosexuality, 1–10);
- country and the WVS and EVS waves: S003, S002VS, S002EVS. Check whether S003 is ISO 3166 numeric;
- survey id and year: S025, S020. Check both;
- weights: S017, S018, S019, with what each is;
- strata and PSU, if any survey has them;
- age, year of birth and sex: X003, X002, X001. Record whether X002 is derived from age;
- education: X025, and the country-specific versions;
- interview mode, per survey;
- wording and translation, where the publishers give them.

A124_09 (homosexuals as neighbours) is recorded now and analysed later.

Also check whether the joint EVS/WVS 2017–2022 surveys are already inside the trend files.

## Step 2: coverage

One machine-readable table per outcome, with a row per country × survey:
- respondents, valid responses and their share;
- not asked, kept separate from item nonresponse (DK, no answer);
- cohorts represented and the age range;
- effective sample size from S017;
- mode;
- WVS or EVS.

**Figures:**
- countries by year;
- countries and respondents over time;
- surveys per country;
- age and cohort coverage.

**Duplicates:** where the WVS and EVS both have a survey of the same country and wave, it is found and resolved by a recorded rule, in the analysis repo.

**Country rule:** at least 4 surveys spanning at least 20 years, with overlapping age ranges. A few further countries can be added for the blog series, and are labeled as chosen.

## Step 3: outcome definitions and the OWID reproduction

**Reproduce OWID first, exactly as it computes the indicator.** That is "share of people who think homosexuality is never or rarely justified", `never_just_agg_homosexuality`, from OWID's code (`owid/etl`, `snapshots/ivs/2025-06-27/ivs_create_file.do`, pinned to a commit):
- F118 in 1–4;
- DK and no answer in the denominator;
- weighted by S017;
- year = the last year of the wave, with EVS waves mapped through S002EVS;
- duplicate surveys in a country-wave pooled as respondents into one weighted mean, with no deduplication (blue, from owid/etl 59cc3b8; the review said "averaged");
- the IVS built from WVS Trend v4.0.0 and EVS v3.0.0.

Stopping rule: within 1 point of OWID wherever the country-wave N is over 500. Each larger difference is explained.

**Then vary one choice at a time:**
- fieldwork year in place of wave year;
- DK and no answer dropped;
- duplicates resolved by the recorded rule;
- OWID's other thresholds: 7–10, exactly 1, exactly 10, and 5–6.

**The ordinal view.** Look at the full distributions:
- mass at 1 and 10;
- heaping;
- shape differences between countries;
- whether changes at different thresholds move together, as one latent dimension would.

No outcome is chosen until these are seen.

## Step 4: exploratory analysis

All estimates are weighted, with intervals where the design allows, by fieldwork year. Mode changes are marked on every trajectory. For the countries step 2 selects:
- full response distributions by survey;
- each threshold over time;
- Lexis-style heat maps, age × year and cohort × year;
- attitudes by age within each survey;
- fixed-age comparisons across surveys. These are the comparisons that need no identifying assumption, and they are the main descriptive result.

## Step 5: descriptive accounting

Age, period and cohort are linearly dependent, and no prior separates them. In repeated cross-sections:
- a difference between cohorts within one survey is also an age difference;
- change within a cohort across surveys includes aging, period, composition, mortality and migration.

So the decomposition is labeled accounting, not mechanism. It is defined for consecutive survey pairs within a country, on the age range the two surveys share:
- change within the cohorts present in both;
- change from cohorts entering the age range;
- change from cohorts leaving it.

Each term gets an interval from the design. Its assumptions are stated, and phase 2 says what more would be needed to attribute change to aging or to period.

## Phase 2: the modeling plan, from CultureWar's models

Written after phase 1, with its own review. CultureWar's code is copied into the analysis repo with its source commit; CultureWar isn't changed.

| CultureWar model | Estimates |
|---|---|
| `time_model` | one RW2 series over survey years, binomial on cells |
| `cohort_model` | the same over birth cohorts; descriptive within one survey |
| `model10` | additive cohort + period RW2, with no age term |
| `model11` | model10 by sex, with smoothness scales pooled across sexes |
| `ordinal` (Task 170) | cumulative-logit time model with shared cutpoints, by sex and by sex × age band; its period-cohort version was retired (2026-10-25) |

What the review established for phase 2:
- **Pool across countries.** Most countries have 2–4 surveys, 5–10 years apart, so per-country RW2 series are barely identified. Pooling across countries, as model11 pools across sex, is the primary design. Per-country fits are for the long series only, as checks.
- **Include age.** model10 identifies period and cohort only by assuming no aging effect. Models carry an age-band term, as the ordinal model CultureWar kept does.
- **Test the shared scale.** Country-specific cutpoints, pooled, test whether countries use the 1–10 scale alike. The binary 1–4 results and the ordinal results can disagree where end-point mass differs.
- **Choose the pooling weights.** S017 is a within-survey weight. A pooled estimate needs a choice between equal-country and population weights.
- **Check identification first.** A synthetic check on the real WVS grid comes before any cohort claim, since CultureWar's ordinal period-cohort model recovered only about a quarter of a late-cohort change on a much denser grid.
- **Report in proportions.** Allen leans toward the ordinal model if it fits: one model can report any threshold's proportion, with intervals. The binary model is the simpler baseline.

## Deliverables of phase 1

**pdt-wvs and pdt-evs,** built and checked, with their terms recorded.

**HomophobiaWVS**, containing:
- the IVS build;
- the coverage table and figures;
- the OWID reproduction report;
- the comparison of outcome definitions;
- the exploratory notebook;
- the descriptive accounting.

**Task 95's findings for PublicDataToolkit.**
