# Alpha testing round 2: new releases and an analysis for each

Task 94. Written 2026-12-08 by Claude (main).

## Why

The NSFG round turned up more problems than any review had. It worked because of two things. First, NCHS had just published a new release (2024–2025, Task 86), so pdt-nsfg had to ingest it. Second, a real analysis used the result: MarriageNSFG's divorce post read the NSFG only through pdt-nsfg and filed issues when something was wrong or missing. Those issues led to:

- `pdt.load` across releases (Task 85);
- typed missing codes (Task 84);
- the pregnancy files for every cycle (Task 87);
- lineage and concept fixes (Tasks 90 and 93, pdt-nsfg #9 to #12).

This round repeats that with a few more datasets. Each candidate has a release newer than what its site holds, and a question that could make a blog post.

## What each site holds and what's newer

Checked on 2026-12-08.

| Site | Holds | Newer from the publisher |
|---|---|---|
| pdt-brfss | 2011–2023 | 2024 and 2025: 2025 posted August 2026, 356,158 records ([CDC](https://www.cdc.gov/brfss/annual_data/annual_2025.html)) |
| pdt-nhis | 2016–2024 | 2025: September 2026; adds social connection, menopause and caregiving questions ([NCHS](https://www.cdc.gov/nchs/blog/posts/2026/09/new-2025-national-health-interview-survey-public-use-files.html)) |
| pdt-cps-asec | 2019–2025 | 2026: summer 2026; new disclosure avoidance in the public files ([Census](https://www.census.gov/data/datasets/2026/demo/cps/cps-asec-2026.html), [techdoc](https://www2.census.gov/programs-surveys/cps/techdocs/cpsmar26.pdf)) |
| pdt-yrbss | SADC 2023 (2021 superseded) | 2025 survey; national and site data 2019–2025 in a combined dataset ([CDC](https://cdc.gov/yrbs/data/index.html), [MMWR](https://www.cdc.gov/mmwr/volumes/75/su/su7501a1.htm)) |
| pdt-pisa | 2012–2022 | 2025: results published 2026-09-08 ([OECD](https://www.oecd.org/en/publications/2026/09/pisa-2025-results-volume-i_5265bfb1.html)) |
| pdt-gss | 1972–2024 R3a | none (R3a, July 2026, is current) |
| pdt-atus, pdt-nsduh, pdt-meps, pdt-ces, pdt-fars, pdt-anes-cdf | latest | none found |
| pdt-nhanes | through 2021–2023 | none |
| pdt-pulse | ended | none: the survey ended |
| pdt-ncvs | 2022, local only | 2023 and 2024 exist; ICPSR's terms keep the site local, so it can't be published |
| pdt-chicago-crimes | a snapshot | updated daily |

## Candidates

### 1. BRFSS 2024–2025: is adult obesity falling? (recommended)

The question: obesity prevalence by age, sex, income and state from 2011 to 2025. Does it turn down after GLP-1 drugs spread, from about 2023? The slice already has `bmi`, `bmi_category` and the demographics.

What it tests:
- Two new releases at the end of a 13-year sequence.
- The largest annual files we have, about 400,000 rows a year. That tests the build under the 6 GB cap and the size of a data release.
- Concepts whose names change by year (sex, race).
- A self-reported measure. The site should say what BMI is computed from.

Blog angle: obesity and GLP-1 drugs are widely discussed. One caution: BRFSS BMI is self-reported, and a decline could be small next to the year-to-year noise. The analysis should say how big a change it can detect.

### 2. CPS ASEC 2026: marriage and living arrangements of young adults (recommended)

The question: among 25- to 34-year-olds, the shares who are married, cohabiting, or living with parents, by sex. This follows the divorce post: the NSFG gives marriage histories, and the CPS gives a much larger annual sample of where people are now. The slice has `A_MARITL`, `A_AGE`, `A_SEX`, `PEPAR1`/`PEPAR2` and the household, family and person tables.

What it tests:
- Joining household, family and person records through `load`.
- Replicate weights (v0.5.0's `replicates`).
- 2026's disclosure avoidance change, which a release page should state.
- Possibly a long trend before 2019. Earlier years are one hierarchical fixed-width file, a format no site reads yet. That would be a large extension, so decide it after the 2019–2026 analysis.

Blog angle: it follows directly from the post that did well, so the readers who liked it are likely to read this one.

### 3. YRBS 2025: did teen mental health turn around? (recommended)

The question: persistent sadness or hopelessness and suicidal ideation, by sex, from 2015 or earlier to 2025. CDC reports that sadness fell from 39.7% to 33.3% between 2023 and 2025 ([CDC press release](https://www.cdc.gov/media/releases/2026/cdc-data-show-encouraging-progress-in-youth-health.html)). The slice has the mental-health items (q26–q29) and their `qn` recodes.

What it tests:
- A combined dataset that supersedes the previous edition: sadc-2025 replaces sadc-2023.
- Question numbers that shift every survey.
- CDC's dichotomous `qn` recodes beside the questions they recode.
- A trend across many years in one file. The slice holds only 2021 and 2023, so the analysis will ask for more years.

Blog angle: a turnaround after a decade of decline is news. The question of whether phones or social media explain it draws readers, and the data can show the timing.

### Alternates

- **NHIS 2025 with ATUS: are Americans lonelier?** NHIS 2025 adds social-connection questions, and the slice already has `LONELY_A` and `SUPPORT_A`. ATUS 2003–2025 has time spent alone (`TRTALONE`). Two datasets answering one question would test whether the sites work side by side. The weakness: ATUS has no new release, so only half of it tests ingestion.
- **PISA 2025.** The release is new and its results made headlines, but the files are very large and use plausible values and replicate weights. It is a heavier round, better after these.
- **GSS:** no new release. It would test analysis only.

## How a round works

This is the NSFG pattern, written down so it repeats:

1. **Ingest.** A worker adds the new release to the dataset repo from the publisher's files, rebuilds, and checks with the current tagged toolkit (v0.5.0). The work is committed locally. Main gets Allen's OK, then pushes and makes a data release.
2. **Analyze as a client.** The analysis lives in its own repo, outside PublicDataToolkit. It reads the data only through `pdt.load` and the site's USING.md, never the publisher's files. Each thing it needs and can't get becomes an issue on the dataset repo, as MarriageNSFG's did.
3. **Triage.** Main sorts the issues:
   - site fixes, made in the dataset repo;
   - toolkit fixes, collected on a branch and tagged at the end of the round, not one tag per issue.
4. **Record.** Each finding goes in this task's file, with what it changed. A blog draft, if Allen wants one, lives in the analysis repo.

## Decisions

Allen, 2026-12-08:

- BRFSS 2024–2025, YRBS 2025, and NHIS 2025 with ATUS. Not CPS ASEC or PISA for now.
- One analysis repo per dataset, like MarriageNSFG: ~/ObesityBRFSS, ~/TeenMentalHealthYRBS, ~/Loneliness, local only.
- Work autonomously: decisions through a planning document reviewed by an agent; only questions of judgment go to Allen.
- In parallel: one worker thread per dataset.
- Feature requests and problems go to the dataset repos as GitHub issues, as MarriageNSFG's did; each analysis repo logs its issues in planning/issues.md.
- The analysis repos go on GitHub later.

Still open:

- Whether to extend CPS ASEC before 2019 if that round happens and the trend calls for it.
