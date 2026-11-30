<!-- Brief for pdt-yrbss's site (Task 81), written on 2026-11-29 by blue from pdt-yrbss's records, dataset.yaml,
build/slice.yaml, the build script, CDC's combined-datasets guide and 2023 user's guide, and the converted files,
before reading the current pages. -->

# The YRBS reader

A public-health researcher, epidemiologist or student studying adolescent health behaviors (sadness and suicidal
thoughts, substance use, violence, sexual behavior), usually for trends across survey years, in SAS, Stata, SUDAAN, R
or Python. Many use CDC's combined datasets so they don't have to stack single-year files. Their questions:

- Which years asked this question, and was it worded the same way?
- The question number changed (Q26 in 2023 is Q25 in 2021). Which variable is mine?
- What's the difference between q26 and qn26?
- How do I set up the design (weight, stratum, PSU), and can I pool years?
- CDC released a new combined dataset. What changed for my variables?

How the YRBS combined datasets differ from the GSS, BRFSS and NHIS, for the site:

| | GSS | BRFSS | YRBS combined datasets |
|---|---|---|---|
| A release | a revision of one cumulative file | one annual file | one release of the combined datasets (sadc-2021, sadc-2023), each holding every national survey to date |
| Years | 35 in the file | one per file | 17 survey years, 1991-2023, odd years, in the `year` column |
| Names | stable | change sometimes | question numbers follow the release year's questionnaire: q26 in sadc-2023 is q25 in sadc-2021 |
| Recodes | | calculated variables | qn variables: CDC's dichotomous versions of questions, with numerator and denominator in the guide's Appendix C |
| Files | one | one | national, district, and states in seven groups; pdt-yrbss covers the national file |
| Weights | | sum to the population | scaled to sum to each year's sample size |
| Design | | strata recur across years | stratum codes recur across years (15 of 2021's 16 in 2023); PSUs don't |

Facts checked in the 2023 release's national file (2026-11-29): 254,675 records, `record` unique; by year from 12,272
(1991) to 20,103 (2023). The weights sum to each year's record count, except 1999 (15,364 for 15,349). CDC: "The
overall weights were scaled so that the weighted count of students equals the total sample size" (2023 National YRBS
Data User's Guide).

Words: *survey year* (not wave), *release* (CDC's combined datasets of a given year), *question number*, *the qn
variable* (CDC's dichotomous recode), *national survey*.

# Inputs fixed before reading the pages

- `short_title: YRBS`, `publisher.short_name: CDC`, `scope`.
- Description: "pdt-yrbss covers the national file, from the national surveys, which CDC conducts" (user's guide).
- Terms: the summary mixed CDC's policy, the FAQ and an unsourced "There is no data-use agreement". Now `summary`
  quotes the policy and the FAQ (checked on CDC's page, saved as a source), and `basis` says why they apply: the
  national survey is conducted by CDC; the state and district surveys, conducted by health and education
  departments, aren't covered. reviewed_on stays 2026-11-19 (Allen's review); the basis wording is new, for main.
- Design note: the weight scaling (CDC's words and the counts), stratum codes recurring across years.
- stratum and PSU are categorical, not identifiers.
- Links: rule explanations and CDC's numerator/denominator definitions moved from link notes to the origins' notes;
  the raw "Changed: ..." diffs dropped (the build report keeps them).
- README: no task number, no person named, no "slice".

# Review log

## Internal review, pass 1 (Sonnet, 2026-11-29)

Checked against the data, CDC's guides and content document, and the generator:

| Finding | Verified? | Done |
|---|---|---|
| 1 same name, different item across releases (q26 2021 is 2023's q27); the rule's definition | Yes; the page says the same-named variable isn't connected but not what it is | Generator, sent |
| 2 examples without year, stratum, PSU | Generator (as for BRFSS and NHIS) | Sent earlier |
| 3 "Each release holds every year, 1991-2023" | Wrong for sadc-2021 (1991-2021). Using's text is the generator's; the wave note said "One release ... holds every year" | Wave note fixed; generator text sent |
| 4 missing kinds can't be told apart in the data | Yes: one blank code carries no_answer, uncodeable, not_asked | Generator (several kinds per code; sent with BRFSS M4) |
| 5 qn codes 1 and 2 without labels | Yes; the guide defines them: 1 "when the student responds with an answer that is in the response(s) of interest (ROI)", 2 "respond otherwise" | Labeled in CDC's words |
| 6 q43 years 2017-2023 vs the content document | No: the document has the sex-specific item as Q44 in 2017 (worded without "within a couple of hours"), folded in by the build; data has 13,675 answers in 2017 | Declined |
| 7 weight scaling per year from the 2023 guide; 1999 gap | The 1999 gap (15,364 for 15,349) is the same in the 2021 release, so it's CDC's | Note says so |
| 8 "CDC releases the data several times, correcting it each time"; releases compared on documentation only | The home page's sentence is the generator's (GSS wording). I compared the data: 1991-2021 rows and weight sums agree year by year; record IDs don't | Generator, sent; the record note was already there |
| 9 "Notes beyond CDC's documentation in 1 variable: record" but the record page shows no note | The note is on the sadc-2021 → sadc-2023 link | Generator, sent |
| FAQ sentence on public-domain questionnaires | Checked on CDC's page (saved 2026-11-29): "YRBS questionnaires in English and Spanish are in the public domain." | Declined |
| 10-17, lows | q78/q80 are different items (not in each other's selection); label changes without old and new text, ✓ without counts, notice wording, "--waves" without "--table": generator or by design | Sent or declined |

## Internal review, pass 2 (Sonnet, 2026-11-29)

The reviewer couldn't reach CDC's pages (403), so it checked the pages against themselves. Applied, after checking:

- The scope named sadness, suicidal thoughts and substance use, but the selection also has fighting (q16), sexual
  activity (q56, q59), social media (q80) and sleep (q85, qn85). Rewritten to match.
- The design note's "The variables have the same names in both releases" meant weight, stratum and PSU; it now says
  so. "15 of 2021's 16" is about survey years, not releases; it now says so.
- The basis's "every file" is now "every file it uses".

Declined: q43's earlier 5+ drinks item (1991-2015) is a different row of CDC's content document, not part of q43,
whose years (2017-2023) match the data; the missing-value rule's source (the 2023 user's guide's data edits) is
cited on the pages as the single-year guide; age's 1991 top-code label is in its code history. Its other high
items (same name across releases without naming the other item; examples without year, stratum and PSU; several
missing kinds per code; "each release holds every year"; the record note's display) are generator items 26-29,
and the earlier examples item, in main's v0.2.7 batch.

Status: pdt-yrbss ab49f2a, 3dda6d7, d3c48fe, 64240f3; pdt check 0 failures. Nothing high-priority left in the repo's
inputs; the rest waits on v0.2.7.
