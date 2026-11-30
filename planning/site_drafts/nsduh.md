<!-- Brief for pdt-nsduh's site (Task 81), written on 2026-11-29 from pdt-nsduh's records, dataset.yaml,
sources.yaml, build/slice.yaml, build/report.md, its converted files and SAMHSA's 2025 data-files page, without
reading the current pages. The NSFG, GSS and CPS ASEC briefs (site_drafts/) set the generic structure; this file
records what an NSDUH reader needs that differs. -->

# The NSDUH reader

A public-health researcher, epidemiologist, policy analyst or student working on substance use or mental health,
usually in SAS, Stata or R, often pooling two or three recent years for a subgroup. Many know SAMHSA's published
tables and its online Data Analysis System. Their questions:

- Which years can I compare or pool, and how? (SAMHSA: 2021 and later only; a break in 2020.)
- Which weight, stratum and PSU do I use for standard errors?
- What do 85, 91, 93, 94, 97, 98, 99 (and 985, 991, 994, ... for ages) mean, and which do I drop?
- Is this an answer to a question, a recode (RC-), or an imputation-revised variable (IR-)? Which raw items is a
  recode built from?
- Did a variable change between years? (SAMHSA's crosswalk chart says which are comparable.)
- Will my estimate match SAMHSA's published one? (No: PUF disclosure treatment; SAMHSA says comparable, not identical.)

How the NSDUH differs, for the site:

| | NSFG | GSS | CPS ASEC | NSDUH |
|---|---|---|---|---|
| A release | a survey cycle | a revision of one cumulative file | one ASEC year | one annual public use file (PUF): 2023 (v2), 2024, 2025 |
| Files per release | female, male, pregnancy | one | household, family, person | one, one row per respondent |
| Variables | selected | all 6,943 | selected | selected: 43 (2023, 2024), 47 (2025), of about 2,600 in each file |
| Missing values | numeric codes | Stata extended missing | not in universe codes | reserved codes in capitals: 85 BAD DATA, 91 NEVER USED, 93 DID NOT USE, 94 DON'T KNOW, 97 REFUSED, 98 BLANK, 99 LEGITIMATE SKIP (985, 991, ... for ages); `.` in some recodes, for out-of-universe ages |
| Kinds of variable | answers, recodes | answers | answers, recodes, allocation flags | answers (with question numbers), RC- recodes, IR- imputation-revised variables, a K6 score |
| Comparability | | NORC's notes | Census's dictionary | SAMHSA's PUF crosswalk chart (2021–2025): comparability numbers per year |
| Design | | weights, strata, PSUs | weights with implied decimals | ANALWT2_C, VESTR_C (50 strata), VEREP (2 PSUs per stratum) |

Facts checked in the converted files (2026-11-29): rows 56,705 (2023), 58,633 (2024), 50,400 (2025);
ANALWT2_C sums to 283.5, 288.2 and 290.5 million (no implied decimals: the civilian noninstitutionalized
population aged 12+); VESTR_C has 50 values, 40001–40050 in 2023 and 2024 and 50001–50050 in 2025; VEREP is 1 or 2.
The 2024 file writes most names in lowercase (verep, amdeyr); the codebooks and other years use capitals.

From SAMHSA's 2025 data-files page (saved in data/raw, 2025; read 2026-11-29): PUFs are "full datasets treated
with confidentiality protections" and "will generate comparable, but not identical, estimates to those published
by SAMHSA"; data from 2020 and later aren't comparable with 2019 and earlier, and 2020 isn't comparable with 2021;
the crosswalk chart says which variables are comparable across 2021–2025; a Data Users' Guide exists from 2023.
**Not read:** the Data Users' Guides (2023, 2024) are behind a bot check, so what SAMHSA says about pooling
weights, degrees of freedom and strata across years isn't checked. The pages must not say how to pool beyond
"SAMHSA's guide explains it"; asked of main.

Words for this reader: *year* or *survey year* (not wave), *public use file*, *reserved codes* is ours; SAMHSA's
labels are quoted (DON'T KNOW, LEGITIMATE SKIP), *recode* (SAMHSA's RC-), *imputation-revised* (SAMHSA's IR-),
*comparable* only as SAMHSA's chart uses it.

---

# Home page

**Brief.** Reader: as above. Problem: "Is this worth using instead of SAMHSA's files and my own code, or the DAS?"
After reading, they can say what pdt-nsduh covers (a selection of about 45 variables, 2023–2025), what it does
(codes typed, recodes' sources, comparability across years from SAMHSA's chart, a checked conversion), and what stays
theirs. Order: the work → what it does → the scope → what stays with you → what the NSDUH is → start here →
releases → changes → source and terms. Leave out: pre-2021 history beyond one sentence; DAS.

Inputs: `short_title: NSDUH`, `publisher.short_name: SAMHSA`, a `scope`, a description without a topic list after a
colon.

# Release page (2025)

**Brief.** Reader: has SAMHSA's 2025 Stata (or SAS) file. Problem: "Is this my file, what's in it, which weight?"
Facts: release, rows, key (QUESTID2: unique within a year, may repeat across years, as the codebook says), weight
and design (with the strata codes differing by year), comparability with the other years, changes.

# Variable pages

- An answer (CIGTRY: question CG04, ages 1–60, 985/991/994/997 reserved codes).
- A recode (ALCMON: RC-, built from IRALCRC; "who is included", no question).
- An imputation-revised variable (IRSEX: the codebook says no imputation was needed; IRAMDEYR, `.` for ages 12–17).
- The weight (ANALWT2_C), the ID (QUESTID2), a score (KSSLR6MON, 0–24).

# Changes pages

The comparability chart gives each variable a number per year; a link means the same number in both years. Say that
the chart is SAMHSA's statement and that the link doesn't check the data.

# About and Using

Generic. NSDUH inputs to fix in pdt-nsduh: terms split into `summary` (what SAMHSA states, which is nothing about
use or redistribution) and `basis` (a question for main and Allen: the files are a federal agency's, prepared by a
contractor; silence isn't a basis); the `notice` ("Source: ...") isn't required by SAMHSA (drop, as for the CPS
ASEC, if main agrees); the citation is the codebook's recommended citation for 2025 only (make it a pattern:
[year]); the design note without the 2024 spelling detail moved to the 2024 release; the build script's notes in
plain words; the parser's leftovers in question text (a section heading as ANALWT2_C's question, the previous
entry's header as VESTR_C's, a note as QUESTID2's).

## Review log

**Inputs fixed before the review (pdt-nsduh 8e74670, 2026-11-29):** short names, scope, description, wave and
design notes checked in the data, citation pattern, terms summary (without a person's name). The codebook parser put
a section heading into ANALWT2_C's question, the previous entry's header into VESTR_C's, a frequency table into
IREDUHIGHST2's and INCOME's, and notes into QUESTID2's and IRSEX's. Now question text needs item numbers and a
question mark, takes its lead-in, and stops at headings, entries, values and section notes; other paragraphs are
notes. SAMHSA's RANGE lines are the lowest and highest values in the data (checked for all 12 ranges), so they're
recorded as observed and a moving range isn't reported as a documentation change. NICVAPEVER and NICVAPMON added
for 2023–2024.

**First review (Sonnet, 12 pages), verified 2026-11-29. Applied (pdt-nsduh ea41849):**
- H1 "full sample": the 2023 codebook (Section 3) describes MASSC: substitution, subsampling ("a portion of the
  records was randomly removed"), recoding; the file is "slightly smaller". Description rewritten. SAMHSA's data page
  says "full datasets treated with confidentiality protections"; the codebook is more specific, so it's followed.
- H2/M8 pooling and standard errors: the 2023 codebook's Appendix F.6 says divide ANALWT2_C by the number of years
  pooled; Section 15, Taylor series linearization; Section 3, VESTR_C and VEREP are pseudo-strata and
  pseudo-replicates treated for confidentiality. In the design notes, cited to the 2023 codebook; the 2024 and 2025
  codebooks don't repeat it.
- H4: KSSLR6MON is built from the IRDST*30 items (its codebook entry); the six added.
- H5: SAMHSA's 2025 note says NICVAPEVER2 and NICVAPMON2 renamed the earlier variables after a correction to
  editing; linked 2024 → 2025 as renamed and data revised, quoting the note. The chart gives them separate rows,
  which the note explains.
- M2: wave note reworded ("the chart says, variable by variable, which are comparable").
- M6: no links between identifiers (QUESTID2 repeats across years, per the codebook).

**Declined or not mine:**
- H7 (50,400 rows in 2025 against 58,633 in 2024): true, and the counts are shown correctly; neither codebook says
  why. Asked of main (the Data Users' Guides are behind a bot check). Nothing claimed on the pages.
- The 2025 "break in comparability for adults" note applies to drug-availability and risk items outside the
  collection (DIFGET*, RSKYFQDGR2, EASEOBT*); no collected variable carries it.
- M7 ILLYR2: the youth break is the chart's note on the rename link, shown on the changes and variable pages.
- L2 (IRALCRC in labels), L5 (MHTRTPY lineage: the chart doesn't name a comparable variable), L6 (SAMHSA's typos,
  labeled as SAMHSA's text): left as SAMHSA wrote them.
- M3 notice: waiting on main (terms).
- Generator, sent to main: H2 the stacking example ignores pooled weights and design variables; H3 extract
  commands omit strata and PSU and related variables (CIGEVER for CIGTRY, the age recode for `.` = Aged 12-17);
  H6 the changes page's "Check first" says verep/VEREP aren't connected while the table connects them; M4 "the same
  values" and a dangling "(see the note on the data file above)"; M5 a footnote's denominator (41,588 adults, not the
  50,400 rows); M9/L1 derived and imputed variables unmarked, extensions as raw JSON; M1 the changes page says ranges
  are compared but observed ranges are skipped silently; L4 "Name the release, the data file" with no data-file
  argument for one-file releases.

**Terms (Allen, 2026-11-29), pdt-nsduh 6804fc1:** basis as SAMHSA's publication (17 U.S.C. 105), RTI's role a caveat; no notice.

**Second review (Sonnet, 13 pages, v0.2.7), verified 2026-11-29. Applied (pdt-nsduh c41969b):**
- H3: the NICVAPEVER/NICVAPMON → 2025 connection rested on a reading of SAMHSA's note, so it's now a dated judgment
  quoting the note, saying the chart gives the 2025 names their own row, and that a reissue of 2022–2024 data under
  the new names wasn't checked.
- H4 (part): the description gives the 2023 file's size, 56,705 of 67,679 completed interviews (2023 codebook), next
  to SAMHSA's "slightly smaller". The 2025 drop stays open (below).
- H5: the design notes say the codebooks read don't state whether the pooling advice holds across differently coded
  strata (2025: 50001–50050).
- M1: code 85 is listed only in a year a record has it (HEREVER 2024 only, checked), so the codebooks are marked
  `lists_only_occurring_codes`.
- M6: ICPSR distributes 1979–2014 only (SAMHSA's page), not the series.
- M7: the citation is the 2025 codebook's own; `citation_note` gives the other years' publication years.
- M9: the measure judgments say what they're based on.

**Declined or not mine (second review):** M3 (NEVER USED as inapplicable: the standard's meaning; CIGEVER answers ever
use) and M4 (85's type is the rule's, labeled as such); L6 (IRCIGAGE not confirmed as preferred). Generator, sent to
main: H1 the combine example concatenates columns spelled differently by year (irmarit/IRMARIT), omits VEREP and
doesn't divide the weight; H2 a rename link whose note says "not comparable" (ILLYR2, youth) isn't in Check first;
M5 derived and imputed status near the top; M8 "Only in 2024: QUESTID2 (the same name in 2025, not connected)" for
an identifier left unlinked on purpose; M10 conversion claims' scope; L1 rule names.

**Open:** the 2025 file has 50,400 rows against 58,633 in 2024 (ages 12–17: 11,334 → 8,812); neither codebook says
why. Waiting on the Data Users' Guides (Allen, by hand).

**Third review (v0.2.8), repo-side findings applied (pdt-nsduh 1f9ff7a):** no links for VESTR_C and VEREP (their
codes are labels within a year's design; 2025 recodes them to 50001–50050), so the changes page no longer calls them
unchanged; the ILLYR 2023→2024 link notes the 2024 inhalant revision (built from INHALYR in 2023, INHALYR2 in 2024;
the 2024 codebook: "not comparable to the one from years prior to 2024"), which the chart doesn't flag. Generator
items (the stacking example's weight and strata, "Data revised by SAMHSA" for a judgment link, derived and imputed
variables unmarked, group sizes counted per release, "each variable has a __code column") go to v0.2.9. The 2025
row drop stays open.
