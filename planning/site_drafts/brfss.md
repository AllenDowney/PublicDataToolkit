<!-- Brief for pdt-brfss's site (Task 81), written on 2026-11-29 by blue from pdt-brfss's records, dataset.yaml,
build/slice.yaml, the build scripts and its converted 2011-2023 files, before reading the current pages. -->

# The BRFSS reader

An epidemiologist, public-health analyst or student working on health behaviors, chronic conditions or preventive
care in US adults, by state or nationally, in SAS, Stata, R or Python. They often stack several years and compare
states. Their questions:

- Which years asked this question, and in which states (core questionnaire or an optional module)?
- What does code 7, 77, 88, 777 or 888 mean here: an answer, "none", or don't know?
- Which variables did CDC calculate (the leading underscore), and from what?
- Which weight do I use, and how do I set up the survey design?
- The name changed (SEX → SEX1 → SEXVAR; INCOME2 → INCOME3). Is it the same item?
- Why are some states missing in some years?

How the BRFSS differs from the NSFG, GSS and CPS ASEC, for the site:

| | NSFG | GSS | CPS ASEC | BRFSS |
|---|---|---|---|---|
| A release | a survey cycle | a revision of one cumulative file | one ASEC year | one annual file (2011–2023 here) |
| Files per release | 3 | 1 | 3 linked | 1 (the landline and cell-phone file) |
| Variables | selected | all | selected | selected: 23 concepts, 22–23 variables a year |
| Names across years | mostly stable | stable | stable | change: SEX → SEX1 (2018) → SEXVAR; ALCDAY5 → ALCDAY4 (2022); _RACEGR3 → _RACEGR4 (2022 only) |
| Where asked | everyone eligible | ballots | everyone | core items in every state; optional-module items only in the states that chose them (LSATISFY) |
| Missing values | numeric codes | Stata extended missing | NIU codes | codes by width: 7/9, 77/99, 777/999 for don't know/refused; blank = not asked or missing |
| Numbers | | | implied decimals in weights | _BMI5 has 2 implied decimals; PHYSHLTH/MENTHLTH 88 = None (zero days); ALCDAY codes 1xx = days per week, 2xx = days in the past 30 |
| Calculated variables | recodes | | recodes, allocation flags | CDC's calculated variables, named with a leading underscore |
| Design | | | | _LLCPWT (raked), _STSTR strata, _PSU; module weights in version files, not covered |
| Coverage | | | | states and territories vary by year (see below) |

Facts checked in the converted files (2026-11-29):

| Year | Rows | _LLCPWT sum | _STATE codes | Missing states | Territories |
|---|---|---|---|---|---|
| 2011 | 506,467 | 238.0 M | 53 | | GU, PR |
| 2012 | 475,687 | 243.1 M | 53 | | GU, PR |
| 2013 | 491,773 | 246.0 M | 53 | | GU, PR |
| 2014 | 464,664 | 248.5 M | 53 | | GU, PR |
| 2015 | 441,456 | 251.3 M | 53 | | GU, PR |
| 2016 | 486,303 | 254.2 M | 54 | | GU, PR, VI |
| 2017 | 450,016 | 255.7 M | 53 | | GU, PR |
| 2018 | 437,436 | 258.1 M | 53 | | GU, PR |
| 2019 | 418,268 | 252.4 M | 52 | NJ (34) | GU, PR |
| 2020 | 401,958 | 260.4 M | 53 | | GU, PR |
| 2021 | 438,693 | 246.0 M | 53 | FL (12) | GU, PR, VI |
| 2022 | 445,132 | 264.8 M | 54 | | GU, PR, VI |
| 2023 | 433,323 | 254.1 M | 52 | KY (21), PA (42) | GU, PR, VI |

_LLCPWT is a weight in the file's own units (no implied decimals). _BMI5 ranges 1,200–9,995 as stored (12.00–99.95).

Words for this reader: *year* (the annual file; not wave), *core* and *optional module* (CDC's words),
*calculated variable* (CDC's word for the underscore variables), *don't know/not sure*, *refused*, *not asked or
missing* (CDC's label for blank), *state* (including DC and the territories, by _STATE FIPS code).

---

# Home page

**Brief.** Reader: as above. Problem: "Is this worth using instead of CDC's SAS transport files and codebooks?"
After reading, they know the scope (23 concepts, 2011–2023, the combined landline and cell-phone file), what pdt
adds (codes typed as missing or valid, the year-to-year name changes linked, module availability by state, checked
conversion), and what stays theirs (the analysis, the design). BRFSS-specific facts: names change between years;
optional modules are asked only in some states; states and territories vary by year.

# Release page (2023)

**Brief.** Problem: "Is this my file, which weight and design, and what is in it?" Facts: rows; the weight _LLCPWT
with _STSTR and _PSU; the states covered that year (2023 lacks Kentucky and Pennsylvania); interviews continue
into the next year, so IYEAR isn't the file year.

# Variable pages

- **PHYSHLTH** (an answer, a count with a labeled value): 1–30 days; 88 means none (zero days), 77 don't know,
  99 refused. An analysis of days must recode 88 to 0.
- **ALCDAY4/ALCDAY5** (an answer with packed codes): 101–107 days per week, 201–230 days in the past 30, 888 none,
  777/999 don't know/refused.
- **_BMI5** (a calculated number with implied decimals): stored 2345 for 23.45; an extract divides by 100.
- **_LLCPWT** (a weight), **_STSTR** (design): "who is included", not "who was asked".
- **_RFBING6** (a calculated classification) and **LSATISFY** (an optional-module item, by state).

# Inputs to fix (dataset.yaml and build)

- `publisher.short_name: CDC`; `short_title: BRFSS`; `scope` (the 23 concepts).
- `terms.summary` names a person and mixes CDC's policy with the decision: split into `summary` (what CDC says) and
  `basis` (CDC's Use of Agency Materials, its four conditions), as pdt-nsfg does; keep the notice (the policy's
  attribution and disclaimer conditions ask for it).
- `citation`: `[year]` placeholder made a readable fill-in.
- `design.note`: say the module weights aren't included, plainly.
- Release labels or descriptions: the states missing in 2019, 2021 and 2023.
- Records (build/build_records.py, rule brfss_missing_from_labels 0.2): 2011–2022 labels write "Don´t" with an acute
  accent and 2023 writes " - Go to Section ..."; both kept SMOKDAY2 7, SMOKE100 7/9 (2023) and ALCDAY4 777/999
  (2023: 2,711 and 1,785 rows) as valid answers. _BMI5's "Has 2 implied decimal places" wasn't recorded as
  implied_decimals. Weights and design variables carried the codebook's "Question" field as question text.
  All fixed 2026-11-29.

# Review log

## Before the review (reading the pages, 2026-11-29)

- Scope said "23 concepts in each annual file"; LSATISFY isn't in 2018-2021. Rewritten as a scope phrase.
- Wave note's internal wording ("isn't the wave; the data has no wave column"); basis said CDC's files "ship". Fixed.
- PHYSHLTH, MENTHLTH, DRNK3GE5: 88 means none, outside the range; ALCDAY codes pack a unit and a number. A dated
  description (hand, build/slice.yaml) says how to read the codes; no recode is prescribed.
- Link rule text was stored as link notes, so the changes page listed "Notes beyond CDC's documentation" for 15
  variables. Moved to the rules' origin notes; CDC's rename sentences became evidence.
- The availability provenance note's internal wording ("as `geography`"). Fixed.
- Generator gaps 1-10 sent to main (1 later withdrawn: CDC's policy does say its requirements "must be followed").

## Internal review, pass 1 (Sonnet, 2026-11-29)

Findings, checked against the records, the data, CDC's saved pages and the generator:

| Finding | Verified? | Done |
|---|---|---|
| H1/H2 same-name pairs not connected (ALCDAY4, SMOKE100, SMOKDAY2, SEXVAR, INCOME3, _STATE, IYEAR) | Partly. The link comparison didn't strip the 2023 " - Go to" skips or read "´" as an apostrophe: SMOKE100 and SMOKDAY2 2022-2023 differed only by that. The others differ for real (ALCDAY4 2023 adds the 40-ounce-beer sentence; SEXVAR's derivation names LANDSEX2; INCOME3's punctuation; _STATE lacks KY and PA; IYEAR's years) | Rule brfss_identical_documentation 0.2 (302 links, +2). The unexplained "not connected" listing: generator, sent (11) |
| H3 recodes "unchanged" while inputs change | Yes: the comparison looks at the recode's own documentation | Generator sentence, sent (13) |
| H4 _BMI5 example "255212", "divides by 1000.01-99.99", release footnote 392,788 | Yes, all generator | Sent (3, 6, 12). BMI units: declined, CDC's codebook gives none |
| H5 _PSU missing from examples; pooling | _PSU: generator (2). Pooling facts checked: _PSU begins with the year (26,444 in 2023, none shared with 2022), _STSTR recurs (2,024 of 2,146), _LLCPWT sums to each year's adults | Facts added to the design note, no method prescribed. "_PSU is a record number": wrong, declined |
| H6 "nothing in the documentation" for weights over 13 years | The pages already say identical documentation doesn't mean the same measure; raking began in 2011, the start of the scope | Declined |
| H7 ALCDAY4 "a count", packed codes | Yes | The dated description explains the codes; the measure stays count (the valid values are counts once decoded) |
| H8 LSATISFY counts blank, state columns as "geography N", "not asked in 2018-2021" | Counts and state names: generator (5, 14). "Not asked": imprecise | Scope says "not in the 2018-2021 files" |
| H9 "must carry this notice" | No: CDC's policy says its requirements "must be followed" (saved page) | Declined; withdrew my own request 1 |
| M2 codebook rows without size and hash | sources.yaml has both; the page doesn't show them | Generator, sent (15) |
| M3 split-version claim | CDC's 2023 overview: "up to three split versions ... the optional modules and state-added questions may have been different" | Kept, with the overview named |
| M5 --missing makes numeric columns text | Yes | Generator, sent (16) |
| M7 _RACEGR3/_RACEGR4 lineage | The release page implies continuity through 2022 that the links don't make | Generator, sent (17) |
| M8 _STSTR "an identifier" | Yes: a stratum isn't an ID | _STSTR and _PSU measure categorical. The judgment's date still reads 2026-11-19 (the build stamps one date for all measures) |
| M9 judgments without reasons | Yes, for measure | The measure judgment now says how it was made |
| M10 missing states' reason; territories | CDC's overviews (2019, 2021, 2023) say each state couldn't collect enough data to meet the minimum | Description names the territories; the reason was already attributed to CDC |
| M1, M4, M6, lows | M1: the checks paragraph is about the converted file, which is exact. M4: generator behavior with several kinds per code, not a page error. M6: DRNK3GE5's label is CDC's; its description now says it is a count | Declined or covered |

Terms question to main: CDC's policy says works of state and local governments may be copyrighted; BRFSS is
collected by state health departments.

## Internal review, pass 2 (Sonnet, 2026-11-29)

No new high-priority finding in pdt-brfss's own inputs. Its high items are generator issues already sent to main
(the implied-decimals example and "divides by 1000.01-99.99", _PSU missing from the examples, the _RACEGR3/_RACEGR4
lineage, codes with several missing kinds), plus the pooling note, fixed. Applied, after checking:

- CDC's 2023 data page (saved as a source): the 2023 file "has been modified to comply with President Trump's
  executive orders", with missing values that "may appear to be inconsistencies"; the files pdt-brfss uses are
  that version. Now in the description, quoted.
- The pooling note: weights sum to the adults of the states and territories in each year's file; the PSU and
  stratum facts are for 2022 and 2023 (checked: all 2022 PSUs begin with 2022).
- "The BRFSS public files have no data use agreement" was unsourced; removed.

Declined: the notice as "pdt-brfss's wording" (CDC's requirements "must be followed"; the generator text stands);
ALCDAY4 "a count" (the description decodes it); _BMI5 units and the formula's inputs (CDC gives neither on the
page we quote); "who judged" (the site's convention: dated judgments, author in the records). Generator, newly
sent: the "same name in 2016-2022" span for ALCDAY4 and INCOME3, which counts the years of the earlier name (ALCDAY5,
INCOME2) in a renamed lineage.

Status: pdt-brfss 825392a and the pass-2 commit; pdt check 0 failures. Done on the repo side; the remaining
high-priority items wait on main's generator batch.

# Main's read, 2026-11-30

- ALCDAY4's measure: categorical, as a dated judgment with its reason (each code packs a unit with a number: 101–107
  days per week, 201–230 days in the past 30, 888 none), set in build/slice.yaml (`measure_judgment`).
- The ALCDAY4 (2023) contradiction: the history builder joined same-name consecutive years without a link, so
  2023's ALCDAY4 was put in the 2016–2022 history although no CDC statement connects them. Rule 0.2 joins years only
  through links. The 2023 page still showed the 2016–2022 code table on v0.2.8, because the generator keys histories
  by name; fixed for v0.2.9 on v029-blue (eb3b12a), which picks the history whose names cover the release.

Status: pdt-brfss f6012ec, regenerated on v0.2.8, `pdt check` 0 failures.
