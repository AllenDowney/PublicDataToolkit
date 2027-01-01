# pdt-yrbss on CDC's single-year national files

Task 103. Written 2027-01-01 by main, at Allen's request, after issue [pdt-yrbss #9](https://github.com/AllenDowney/pdt-yrbss/issues/9) found that CDC's combined file leaves out the national answers on sexual identity before 2021. Revised the same day after a cold review; the triage is at the end. Status: decided (Allen, 2027-01-01); nothing is built.

## The proposal

Rebuild pdt-yrbss on CDC's single-year national files, one release per survey year from 1991 to 2025, linked across years by the toolkit. CDC's combined file (the "SADC" national file) stops being a data source. It stays as evidence for links and as the reference for checks. Task 103's request, sexual identity for 2015 to 2019, arrives with the whole rebuild, in one data release (Allen, 2027-01-01).

## Why

- The combined file is a convenience product. CDC chooses which items go in and which years each item covers. Sexual identity before 2021 is one gap; the 2025 combined file also drops binge drinking for every year and blanks 2023's transgender answers. The single-year files have each year's whole questionnaire as CDC released it.
- Linking renumbered questions across releases is what the toolkit does. pdt-yrbss already does it for the combined file's releases, which renumber every question, and pdt-brfss and pdt-nhanes are built one release per survey year.
- Where the two overlap, they mostly agree. The review compared 2015, 2017 and 2019. Every slice item the combined file has for those years has the same distribution of answers in a single-year column, and the weights, strata and PSUs agree as sets. The exceptions found so far are in the table of expected differences below.

## What CDC publishes

From [National YRBS Datasets and Documentation by Year](https://www.cdc.gov/yrbs/data/national-yrbs-datasets-documentation.html), read on 2027-01-01. Like the rest of www.cdc.gov, it accepts urllib's default User-Agent.

| Years | Data | Programs | Guide |
|---|---|---|---|
| 1991–2015, every odd year | `yrbsYYYY.dat` (and a zip) | `YRBS_YYYY_SAS_Input_Program.sas`, `YRBS_YYYY_SAS_Format_Program.sas`, SPSS syntax | `YRBS_YYYY_National_User_Guide.pdf` (2015: `2015_yrbs-data-users_guide_smy_combined.pdf`) |
| 2017–2025, every odd year | `XXHYYYY_YRBS_Data.dat` (and a zip) | `YYYYXXH` SAS input and formats programs, SPSS syntax (none listed for 2025) | a Data User's Guide for each year |

That's 18 surveys, all fixed-width ASCII read by CDC's SAS input programs. Three are in `data/raw` (2015, 2017, 2019), and 15 are still to download. 1995 also lists the National College Health Risk Behavior Survey (`nchrbs1995.dat`), a different survey, which is out of scope.

What the programs show, checked for 1991, 2005 and 2019:

| | 1991 | 2005 | 2019 |
|---|---|---|---|
| Record length | 130 | 400 | 500 |
| Input style | column ranges, with `@` for the design variables | mixed: ranges, and `@` for height, weight and the design variables | `@` with informats throughout |
| CDC's yes/no variables (QN) | none | 100 | present |
| Design variables | WEIGHT, PSU, STRATUM | Weight, PSU, Stratum | weight, stratum, psu |
| Other derived variables | GREG (region) | BMIPct, QNOVWGT, QNROVWGT, Q4ORIG, ETHORIG, RACEORIG | raceeth, bmipct, qnobese |
| Record identifier | none | none | none |

The combined file has derived variables that the single-year files lack: race4 and race7 (race/ethnicity harmonized across years), sexid and sexid2 (sexual identity, with and without the 2021 options collapsed), and the QN variables for years whose single-year file has none (sadc-2023 has 1991 values for qn27–qn30 and qn42). The Questionnaire Content document (`YRBS_Questionnaire_Content_1991-2023_508`, in `data/raw`) gives each year's question numbers for each item, through 2023.

## Design

### Reading the files (a toolkit change first)

`pdt.readers.parse_sas_input` reads only column ranges. It fails on the 2015–2019 programs ("no column ranges in an input statement"). On 1991 and 2005 it succeeds but silently drops every `@` column: the design variables in both, and height and weight in 2005. So the first step is in the toolkit:
- read `@` pointers with informats, including SAS's implied decimals (`12.7` applied to a field with no decimal point);
- fail on any column in the input statement that wasn't parsed, instead of dropping it;
- add tests on all 18 programs.

Then tag a toolkit release. pdt-yrbss pins that tag, which also moves it off v0.6.0 (Task 102).

### Table, releases and keys

- One table, `national`, with one release per survey year: `yrbs-1991` … `yrbs-2025`, read with CDC's programs.
- `year` is added at build time as the wave dimension.
- The files have no record identifier, so the key is year plus row number in CDC's file. It's labeled as ours, not CDC's.
- The design variables get one spelling in every release: `weight`, `stratum` and `PSU`, as now. Their case differs across CDC's years. The design facts in `dataset.yaml` (PSU nested in stratum, stratum codes recurring across years, weights scaled to the sample size) are rechecked on the new files and carried over.

### Names

The public names stay, because client code depends on them (STANDARD §5.5): every lineage name and alias in the current `metadata/lineages.jsonl`, such as `sad_or_hopeless`, `sexual_identity`, `age`, `sex`, `grade`, `race4` and `sexid2`. Each year's raw question (`q1` for age in the single-year files) links to those lineages.

### Variables

- The first build is everything in the current `build/slice.yaml`, across all years in which each item was asked. That's 41–42 variables per release, including the QN versions, bullying, transgender identity, current mental health, binge drinking and screen time, which TeenMentalHealthYRBS uses. Sexual identity for 2015–2019 is added.
- More variables are added when an analysis needs them.

### Derived variables, by rule

The combined file's derived variables are rebuilt from the single-year answers with recorded rules (`origin: rule`, `derived_from`). Each is checked against the combined file's per-code counts for every year. Matching records one to one isn't an option: the row order differs, and a match on design, demographics and slice items is unique for only about 95% of rows.
- **QN variables** for years whose file has none, using CDC's published definitions. Which years lack them between 1991 and 2003 is still to be checked.
- **sexid and sexid2** for 2015–2025.
- **race4 and race7.** This is its own step. The race questions change in 1991–93, 1995–97, 1999–2003 and from 2005, and in 2025 one question adds Middle Eastern or North African. For 2015–2019, race7 is a straight recode of raceeth (6 and 7 to 4, 4 to 5, 5 to 6, 8 to 7), and the counts match exactly. Other eras may be harder. If a year can't be reproduced, its derived value is left missing, with a note, and the raw answers remain.

### Links

- Links across years come from the Questionnaire Content document, with the combined file's mapping as a second source.
- The content document has several rows per concept with different wordings. Which wordings to join is a hand decision, as the current build already makes for age, grade and others (Task 29). These decisions are listed in one place in the build, each with its reason.
- The build checks each year's link against that year's SAS label, because questionnaire numbers and data columns can diverge for multi-part items.
- 2025 is after the content document. Its links come from the 2025 Data User's Guide and the combined file's 2025 mapping, as sadc-2025 does now.
- Sexual identity: the 2015–2019 item and the 2021–2025 item are linked with a caution. In 2021 CDC added "I describe my sexual identity some other way" and "I do not know what this question is asking", and reworded "not sure". The share answering anything but heterosexual goes from 15.6% in 2019 to about 25% in 2021.

### Checks in the build

- For each variable and year, the full per-code counts (unweighted and weighted) are compared with the combined file's. The reference is sadc-2025, with sadc-2023 for what 2025 dropped. Any difference must be in a listed table of expected differences, or the build fails.
- Known expected differences so far:

| Variable | Years | Difference | Handling |
|---|---|---|---|
| grade | at least 2015–2019 | single-year files keep code 5 ("ungraded", 35, 30 and 39 students); the combined file sets it to missing | keep code 5: it's CDC's answer in its own file; note the combined file's recode |
| binge drinking | all | dropped from the 2025 combined file | reference is sadc-2023 |
| transgender | 2023 | blank in the 2025 combined file | reference is sadc-2023 |

- The figures in [task-103.md](tasks/task-103.md) (sadness by identity, and the LGBQ+ share, for 2015–2019) are fixed checks.
- `pdt check`, with 0 failures.

Builds run under the 6 GB memory cap. Code that reads the files prints structure and aggregates, never individual records.

### Retiring the combined-file releases

This happens once the new table serves every variable and year the sadc releases serve now, or lists what it deliberately doesn't. Retiring means:
- rewriting `dataset.yaml`'s title, description, scope, citation, terms basis, design note and wave note, which all describe the combined file;
- keeping the combined files in `sources.yaml` as evidence and check references, with their `releases:` fields updated;
- moving the current hand notes (record renumbering across sadc releases, 2023 transgender) to the links or sources they concern;
- keeping the existing GitHub data release (`data-2026-12-08.1`) downloadable, so anything pinned to it keeps working.

## Order of work

1. **Toolkit:** the reader change, tests, and a tagged release (main).
2. **Start with 2015–2019:** in pdt-yrbss, build the `national` table for the three years already downloaded, with the slice and sexual identity, and get their checks passing. This tests the design before the other years. Nothing is published at this point.
3. **The other 15 years:** download, record in `sources.yaml`, read, check against the combined file, and build the derived variables, with race as its own step.
4. **Retire the sadc releases** as described above. Then regenerate, publish one data release, and report its tag on issue #9.
5. **TeenMentalHealthYRBS** (in that repo): move off `releases="sadc-2023"`, `releases="current"`, the `year.max()` assertions and the "sadc-2025 equals sadc-2023" check. Then compare each estimate before and after. This is a code change, not just a new pin.

Step 1 is toolkit work for main. Steps 2–4 go to one worker in `~/pdt-yrbss`, and step 5 to the TeenMentalHealthYRBS thread.

## Decisions (Allen, 2027-01-01)

1. **Staging:** everything ships at once, in one data release. The analysis waits for the whole rebuild. 2015–2019 are still built first internally, to test the design.
2. **The sadc releases:** retired once the conditions above are met.

Decided in the triage: keep grade code 5; rebuild derived variables by rule, not by matching records; derive missing QN variables; the key is year plus row; public names carry over.

## Review triage (cold review, 2027-01-01)

A Sonnet agent reviewed the first draft against the repo, CDC's programs and the data. It printed aggregates only. All 14 findings are accepted. main confirmed findings 1 and 2 directly.

| # | Finding | Decision |
|---|---|---|
| 1 | Blocking: the toolkit's SAS reader fails on `@` syntax, or silently drops `@` columns | New toolkit step first; pin its tag, not v0.7.0 |
| 2 | Blocking: the slice is 41–42 variables, not 29; TeenMentalHealthYRBS uses the additions | First build is the current `slice.yaml` |
| 3 | Blocking: leaving QN to users loses published values (1991 QN in sadc-2023) | Derive missing QN by CDC's definitions, checked |
| 4 | Blocking: no record key; lineage names and design-variable spellings not addressed | Key is year plus row; names carry over; one spelling for design variables |
| 5 | "Match exactly" is false (grade code 5; 2025 drops) | Per-code comparison against named references, with a table of expected differences |
| 6 | Record matching isn't workable | Dropped; rules only |
| 7 | Race rules differ by era | Race is its own step; years that can't be reproduced are left missing, with notes |
| 8 | Inventory table partly wrong (derived variables in 1991 and 2005) | Fixed |
| 9 | pdt-gss isn't one release per year | Cites pdt-brfss and pdt-nhanes |
| 10 | Migration is more than a pin | Old data release stays; step 5 is a code change with before-and-after estimates |
| 11 | Retiring touches dataset.yaml, sources and notes | Listed under "Retiring" |
| 12 | Links need more than question numbers | Hand decisions listed; each link checked against the year's SAS label |
| 13 | Order delays Task 103 behind all 18 years | Put to Allen: he chose one release for everything |
| 14 | Retiring needs written conditions; key and grade should be questions | Conditions written; key and grade decided in triage |
