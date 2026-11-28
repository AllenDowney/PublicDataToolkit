<!-- Briefs and drafts for pdt-gss's site (Task 80, second dataset), written from scratch on 2026-11-28
from pdt-gss's records, sources.yaml, dataset.yaml and NORC's release notes, without reading the current pages.
The NSFG pages (site_drafts/nsfg_*.md) set the generic structure; this file records what a GSS reader needs that
differs, and the drafts the generator's output is checked against.
Built into lib/pdt/site.py on 2026-11-28, gated on a wave column (`Site.waves_in_file`) so the NSFG pages keep their
text. Differences from these drafts: abany is in 29 of the 35 years (the draft said 30); the release page's "In
releases" column is empty for variables in every release rather than dropped; the Using page's "Combine releases"
becomes "Years, ballots and releases" (use the latest release; --waves to pick years; ballots); the missing-values
table lists NORC's codes; "data revised" (a link relation NORC's notes state) is now shown as a change, with NORC's
reason on the changes page; weights and IDs, whose gssrdoc "question" repeats the label, show no Question section;
a hand-downloaded data file's checksum is described as the file pdt-gss stores, not NORC's zip. -->

# The GSS reader

A sociologist, political scientist, student or journalist who uses the GSS cumulative file, usually from Stata or R, often for trends over decades. They know the GSS by its variable names (`abany`, `polviews`, `wrkstat`). Their questions:

- Which years, and which ballots, asked this question? How many answered each year?
- What exactly was asked, and how are the answers coded?
- What do `.i`, `.d`, `.n`, `.y`, `.s` mean, and which of them should I drop?
- Which weight do I use?
- NORC released a new version of the cumulative file. What changed, and does it affect my variables?
- Which other items belong with this one (the battery it's part of)?

How the GSS differs from the NSFG, for the site:

| | NSFG | GSS |
|---|---|---|
| A release | a survey cycle, with its own files | a revision of one cumulative file (Release 3, Release 3a), each holding 1972-2024 |
| Years | one release per cycle | 35 survey years inside each release, in the `year` column |
| Part of the sample | (none) | ballots A–D from 1988: many items asked on some ballots only |
| Files per release | female, male, pregnancy | one |
| Variables | selected (11–40 per file) | all of NORC's file: 6,943 in Release 3a |
| Missing values | numeric codes (97, 98, 99) and blanks | Stata's extended missing values (`.i`, `.d`, `.n`, `.y`, `.s`, ...) |
| Changes between releases | many (new cycle, new questionnaire) | few, listed by NORC in its release notes (Release 3 → 3a: 28 connections, 20 with revised data) |
| Groups | none | 654: 485 batteries (items with a shared stem) and 168 subjects |
| Documentation | NCHS codebooks and questionnaires | GSS Data Explorer, through the gssrdoc package (it documents Release 3; Release 3a's records use it too) |

Words for this reader: *year* (not wave), *ballot* (not form), *release* for NORC's releases of the cumulative file (NORC's word), *the cumulative file* (not table or file of release X), *don't know*, *no answer*, *inapplicable (IAP)*, *not available in this year* (NORC's own label for `.y`).

---

# Home page

**Brief.** Reader: as above, arriving from a search or a link. Problem: "Is this worth using instead of NORC's file and my own code?" After reading they can say what pdt-gss documents, what it leaves to them, and go to a variable, the data, or the changes between NORC's releases. Order: the work → what pdt-gss does → what stays with you → what the GSS is → start here → NORC's releases → changes → groups → corrections → source and terms. Leave out: a 654-row table of groups (link to a groups page); "across releases" as the burden (for the GSS the burden is years and ballots).

## Draft

# General Social Survey

Working with the GSS takes a lot of repetitive work: finding a variable among thousands, finding the years and ballots it was asked in, looking up what each code means, and keeping up as NORC revises the cumulative file. Researchers often write their own code for this, or adapt code written for earlier projects, and then maintain it as new releases come out.

**pdt-gss does that work once, in the open.** It converts NORC's 1972–2024 cumulative data file to one file format, and documents each of its 6,943 variables: the question, the response codes, the years and ballots it was asked in, and how it changed between NORC's releases of the file, with each fact traced to NORC's documentation or data. You can look up a variable, see where it was asked, and make an extract, as a CSV file for Python, R or anything else, with a single command.

**Research decisions stay with you.** pdt-gss keeps NORC's response codes and classifies the kinds of missing data (such as “don't know”, “no answer” and “inapplicable”). It doesn't choose weights, years, ballots or recodes for you.

The General Social Survey is a repeated cross-sectional survey of US adults, conducted by NORC at the University of Chicago since 1972: 35 survey years through 2024. From 1988 on, the sample is split across ballots, so many questions were asked of only part of the sample in a given year.

## Start here
- **Find a variable** by name, label or question text: [search box]
- **Get the data:** download it from NORC, convert it, and make an extract with missing values handled the way you choose.
- **What changed between NORC's releases:** Release 3 → Release 3a.
- **Groups of related variables:** 485 batteries (items that share a question stem) and 168 subjects.
- **Using this site.**

## NORC's releases of the cumulative file
NORC releases the 1972–2024 cumulative file several times, correcting it each time. Each has a page listing its variables.
- **7224r3a:** GSS 1972-2024 Cross-Sectional Cumulative Data, Release 3a (current)
- **7224r3:** … Release 3 (superseded)

## Changes between releases
[as NSFG, one link]

## Corrections to NORC's documentation
[generic; 4 variables]

## Source and terms
[generic, with NORC's citation]

---

# Release page (7224r3a)

**Brief.** Reader: someone with NORC's Stata file, or about to download it. Problem: "Is this the file I have? What's in it? Which years and ballots does it cover? What does pdt-gss's converted file change?" Order: what the page is → facts (release, rows, years, ballots, weight and design, changes, corrections) → variables (6,943: too many for one table; the list is still the place to scan by name) → NORC's files → pdt-gss's file and NORC's. Leave out: "female respondents file"-style wording; "one file" (the GSS has one); an "In releases" column where every variable is in both releases (it says nothing); "Valid answers" as one number (the GSS's counts are by year).

## Draft

# 7224r3a: GSS 1972-2024 Cross-Sectional Cumulative Data, Release 3a

This page documents NORC's Release 3a of the 1972–2024 cumulative file: its variables, NORC's files they come from, and how pdt-gss's converted file compares with the original.

| | |
|---|---|
| Release | 7224r3a, current; it replaces 7224r3 |
| Rows | one per respondent, 1972–2024 (75,699) |
| Years | 35 survey years, 1972–2024, in the `year` column |
| Ballots | A, B, C from 1988 and D from 2002, in the `ballot` column; many items were asked on some ballots only |
| Weight and design | weights `wtssps`, `wtssnrps`, `wtssall`, `wtss`, `wtssnr`; variance strata `vstrat`, clusters `vpsu`. [note, rewritten:] Which weight suits an analysis is your choice. wtssps and wtssnrps cover 1972–2024 and 2004–2024; wtssall, wtss and wtssnr end in 2018. The 2024 follow-on items have their own weights (wtssps_next, wtssnrps_next). vstrat and vpsu start in 1975. |
| Changes | What changed from 7224r3. 7224r3a is the latest release in pdt-gss. |
| Corrections | 4 variables … |

## Variables
6,943 variables, in NORC's order. Name | Label | Years.

## NORC's files … ; pdt-gss's file and NORC's …

---

# Variable page (abany, 7224r3a)

**Brief.** Reader: has a variable name, wants to use it. Problem: "What was asked? How is it coded? Which years and ballots? Which of the missing codes do I drop? Is it part of a battery?" Order: what the page is → facts (release, years asked, kind of answer, battery) → question → codes (with what each missing code means and what an extract gives) → years and ballots, with counts → get the data → corrections → across NORC's releases (usually: nothing changed) → where each fact came from. Leave out: "Valid answers" as a single number (it's by year here); "who was asked" (the GSS's documentation doesn't give a universe; the ballots are the closest thing, and they come from the data).

## Draft

# abany
Abortion if woman wants for any reason

This page documents `abany` in NORC's 1972–2024 cumulative file (Release 3a): the question, the response codes, the years and ballots it was asked in, and how to load it. It also shows where each fact came from.

| | |
|---|---|
| Release | 7224r3a |
| Asked in | 30 of the 35 survey years, 1977–2024; on ballots A and C from 1988 |
| Kind of answer | categorical, yes or no |
| Group | the battery “Please tell me whether or not you think it should be possible for a pregnant woman to obtain a legal abortion if…” (7 items) |

Question, Codes (`.d` don't know, `.i` inapplicable (IAP), `.n` no answer, `.s` skipped on web: status and extract), Years and ballots (table), Get the data, Across releases (nothing changed between 7224r3 and 7224r3a), Where each fact came from.

---

# Changes page (7224r3 → 7224r3a)

**Brief.** Reader: has results from Release 3 and is moving to 3a. Problem: "Did any of my variables change?" Order: what the page compares → NORC's release notes → check first (data revised: which variables, which years; renamed; only in one) → the table of variables with a change (not 6,900 unchanged rows) → only in one. The generic changes page already does this; the GSS-specific fact is that NORC's notes give the reason for each revision (the link's note), and the years affected.

---

# Groups page (new)

**Brief.** Reader: wants the other items of a battery, or all variables on a subject. Problem: "What goes with this variable?" A list of groups by kind, each with its label and number of members, linked to its page. Home links to it instead of listing 654 groups.

---

# About and Using

Generic, as reviewed on the NSFG. GSS-specific inputs to fix in pdt-gss's dataset.yaml:

- `terms.summary` names a person and mixes what the terms require with why pdt-gss shares; split into `summary` (what NORC asks of users: citation, responsible use, no warranty) and `basis` (the codebook's license for the documentation; the data question is open, see below).
- `design.note` names who chose it and a task number; rewrite as above.
- `publisher.short_name: NORC`, so pages say “NORC’s documentation”, not “NORC at the University of Chicago’s documentation”.
- Open, for Allen: NORC's terms page doesn't address redistributing the public-use data files, and its website copyright notice forbids reproducing site content without consent. pdt-gss's `terms.data: ship` rests on a judgment (2026-11-19); no data release exists, so nothing has been distributed.
