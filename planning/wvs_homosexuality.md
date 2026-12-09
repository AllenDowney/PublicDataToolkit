# Attitudes toward homosexuality in the World Values Survey

Task 95. Written 2026-12-09 by Claude (main), from a brief Allen passed on (written with GPT), with the plan to use CultureWar's models. For review before any work starts.

## Goal

Describe how attitudes toward homosexuality changed across countries, survey years and birth cohorts, using the World Values Survey (WVS), possibly with the European Values Study (EVS). The aim is to tell apart two mechanisms:
- **Cohort replacement:** younger cohorts hold different attitudes from older ones.
- **Within-cohort change:** the members of a cohort change their attitudes over time.

This phase is discovery:
- acquire and document the data;
- map which countries and years have the questions;
- compare outcome definitions;
- reproduce Our World in Data's indicator;
- write a modeling plan.

No Bayesian model is fitted in this phase.

## How it fits PublicDataToolkit

This is the next alpha test, after Task 94, and the first with a cross-national dataset. It follows the same pattern: a dataset repo the analysis reads through `pdt.load`, and an analysis repo that files issues.

- **pdt-wvs**, a new dataset repo, local only.
  - WVS data are free, but downloading requires registration and acceptance of a non-redistribution licence. So, like pdt-ncvs, it has no remote and no data release.
  - What can be published (metadata, documentation) is decided when the terms are recorded.
- **An analysis repo**, `~/HomophobiaWVS` (Allen's topic-dataset naming), local and set up like the Task 94 repos. It may produce a series of blog posts (Allen, 2026-12-09), so step 4 picks countries that make good stories as well as good data.

New shapes this tests:
- **Countries as a dimension:** a cumulative file covering about 100 countries and 7 waves.
- **Fieldwork years** that differ from the wave.
- **An integrated file** built from two publishers' files, WVS and EVS, possibly with duplicate surveys.
- **Harmonized names** (F118, A124_09) whose measurement may still differ by survey.

## Step 1: acquire and document the data

Sources, with versions to confirm on the day:

| File | Publisher | Notes |
|---|---|---|
| WVS Time Series (trend file) 1981–2022 | WVS Association | A database page lists v5.0; the trend page lists the EVS/WVS trend file v4.1 (2024-06-30) |
| EVS Trend File 1981–2017 | GESIS (ZA7503) | Merged with the WVS file to make the IVS |
| Integrated Values Surveys (IVS) 1981–2022 | WVS and EVS | Built by a merge script from the two trend files |

Sources: [WVS trend](https://www.worldvaluessurvey.org/WVSEVStrend.jsp), [GESIS IVS](https://www.gesis.org/en/european-values-study/data-and-documentation/integrated-values-surveys-ivs-1981-2022), [EVS IVS](https://europeanvaluesstudy.eu/methodology-data-documentation/integrated-values-surveys/).

**Acquisition:** both sites ask for registration and acceptance of a licence. Accepting a licence with Allen's identity is his to do, so Allen downloads the files. pdt-wvs records each file in sources.yaml (URL, version, size, SHA-256, date) and quotes the licence terms. Its download script checks the files rather than fetching them.

**Variables to document**, with the wording, codes and missing codes of each survey, not just the harmonized name:
- justifiability of homosexuality (F118);
- homosexuals as neighbours (A124_09);
- country (S003, COW codes), survey year (S020), wave (S002) and survey id (S025);
- age (X003), year of birth (X002) and sex (X001);
- education (X025, and the country-specific versions);
- weights (S017, S018, S019);
- strata and PSU, if any survey has them.

The design information goes in `design`, per survey where it differs.

## Step 2: coverage

For each outcome, a machine-readable table with one row per country × survey year:
- respondents;
- valid responses and their share;
- not asked vs. item nonresponse, kept distinct, using the typed missing codes (`not_asked`, `dk`, `refused`);
- birth cohorts represented and the age range;
- the effective sample size from the weights.

Figures:
- countries with data by year;
- countries and respondents over time;
- surveys per country;
- age and cohort coverage within countries.

The table picks out the countries with enough repeated surveys for cohort analysis. Duplicate WVS and EVS surveys in the IVS (the same country and year from both) are found and resolved, with the rule recorded.

## Step 3: outcome definitions

The primary outcome is F118, 1 (never justifiable) to 10 (always).

**Binary (option A).** First verify Our World in Data's definition from its own documentation and code: numerator, denominator, missing responses, weights, year assigned, and release. Then reproduce it for a selection of countries and years, and explain each discrepancy. Alternative thresholds to compare:
- exactly 1;
- 1–4;
- 6–10;
- exactly 10.

These are candidates, not assumptions about OWID.

**Ordinal (option B).** Look at the empirical distributions before choosing:
- mass at the end points;
- heaping;
- differences in shape between countries;
- whether changes at different thresholds agree with one latent dimension.

No commitment until these are seen.

## Step 4: exploratory analysis

All estimates are survey-weighted, with intervals where the design allows, and use fieldwork years, not waves. For a few countries with long coverage and contrasting histories:
- full response distributions by survey year;
- each threshold's proportion over time;
- attitudes by age within each survey year;
- attitudes by birth year within each survey year;
- each birth cohort's trajectory across successive surveys.

Then check whether the choice of outcome changes the conclusions. Repeat selected analyses for A124_09, treated as a related but distinct construct.

## Step 5: age, period and cohort

Age, survey year and birth year are linearly dependent, and priors don't resolve that. This phase separates four quantities:
- **differences between cohorts:** descriptive, estimable;
- **change within cohorts across surveys:** descriptive, estimable. Since the data are repeated cross-sections, this includes composition, mortality, migration and sampling as well as individual change;
- **aging:** needs assumptions;
- **period:** needs assumptions.

The first deliverable here is a descriptive decomposition of aggregate change into cohort replacement and within-cohort change. It treats cohorts entering and leaving the observed ages explicitly, and states the assumptions each further step would add.

## Step 6: modeling plan, from CultureWar's models

The models already exist in `~/CultureWar`, which this project reads and doesn't modify. Code is copied into the analysis repo, with its source commit recorded.

| CultureWar model | What it estimates | Use here |
|---|---|---|
| `time_model` (time_model_plan.md) | one smooth (RW2) series over survey years; binomial on cells | Period trajectory per country, binary outcome: the baseline |
| `cohort_model` (cohort_model_plan.md, Task 151) | the same with cohort in place of time; descriptive for one wave | Cohort series per country and survey |
| `model10` (model10_plan.md) | additive cohort + period RW2 on cohort × year cells, binomial | Period-cohort decomposition, binary |
| `model11` | model10 stratified by sex, with pooled scales | A template for stratifying by country (pooling across countries) |
| `ordinal` (ordinal_model_plan.md, Task 170) | cumulative-logit time model with shared cutpoints, by group and by age band | The ordinal version: period-only, by country |

On the ordinal model: Allen thought there isn't one, but Task 170 built one. It's period-only (and by sex × age band), with shared cutpoints. Its period-cohort version (`notebooks/ordinal/cohort.py`) was built and then retired on 2026-10-25. In a synthetic check it recovered only about a quarter of a departure confined to the newest cohorts, and with no age term a life-cycle effect splits between period and cohort. Both problems would recur here, so a cohort ordinal model is an open question for this phase, not a given.

The proposed sequence, each with:
- its estimand, likelihood and priors;
- how weights and design enter;
- its identifying assumptions;
- its posterior predictive checks.

The models:
1. The binary time model per country: the baseline.
2. The binary model10 per country: cohort plus period.
3. A hierarchical version across countries, with country-specific trajectories and pooled smoothness scales, as model11 pools across sex. It must not impose one common trajectory.
4. The ordinal time model per country. Cutpoints are shared within a country and checked across countries: a shared scale across countries is an assumption to test, since response-scale use differs.
5. An ordinal cohort-period model, only if the step 5 analysis and a synthetic check say it can recover what we ask of it.

On weights: point estimates and calibrated intervals are separate questions. The recommendation waits until step 1 shows what design information exists.

## Deliverables of this phase

- pdt-wvs, built and checked, with its terms recorded. Its issues are filed by the analysis.
- The analysis repo, containing:
  - acquisition notes;
  - the coverage table (CSV) and figures;
  - an exploratory notebook;
  - the comparison of outcome definitions;
  - the OWID reproduction report;
  - the modeling plan, with its open questions.
- Task 95's findings on PublicDataToolkit: what a cross-national integrated file needed that the toolkit lacked.

## Decisions

Recommendations, for review:
1. **Dataset:** acquire both the WVS trend file and the IVS. Choose after step 2 compares coverage, harmonization and design information. If EVS adds European surveys the WVS lacks, the IVS is likely better for cohort analysis.
2. **pdt-wvs scope:** the variables in step 1, not the whole file, as with the other slices.
3. **Terms:** local only, no data release. If the licence allows it, the metadata site could still be published; that is checked in step 1.
4. **Models:** copy CultureWar's code into the analysis repo rather than importing it, so CultureWar stays untouched and the analysis is reproducible.
5. **Order:** steps 1–4 first. The modeling plan (step 6) comes after the exploratory analysis and gets its own review.

For Allen:
- Downloading the files, once the plan is reviewed: which files, and from where, will be listed exactly.
