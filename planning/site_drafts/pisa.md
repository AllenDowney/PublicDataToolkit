<!-- Brief for pdt-pisa's site (Task 81), written on 2026-11-29 from pdt-pisa's records, dataset.yaml,
sources.yaml, build/report.md and the converted data, without reading the current pages. The NSFG (separate
cycles, each its own release) is the closest in structure; what differs is the analysis machinery PISA needs:
replicate weights and plausible values. -->

# The PISA reader

An education researcher, economist or student comparing countries or tracking change over PISA cycles: reading
scores, socio-economic status (ESCS), sense of belonging at school. They work in R, Stata or SPSS, often with the
OECD's IDB Analyzer or packages that handle PISA's design (intsvy, EdSurvey, repest). They know the OECD's variable
names (`ESCS`, `BELONG`, `PV1READ`, `W_FSTUWT`, `ST034Q01TA`). Their questions:

- Which cycles have this item, and under what name? (The belonging items are ST87 in 2012 and ST034 from 2015.)
- How do I use the plausible values? (All of them: estimate with each, average, and combine the variances; never
  average the values first or use only one.)
- Which weights? (`W_FSTUWT` for estimates; the 80 replicate weights, Fay's BRR with factor 0.5, for standard
  errors.)
- Can I compare ESCS or BELONG across cycles? (Not directly: the OECD re-estimates them, `rescaled`.)
- Can I compare reading scores across cycles? (They are on the PISA reading scale, but trend comparisons carry a
  link error the OECD publishes.)
- Which countries are in the converted file? (Four: USA, GBR, DEU, JPN; the OECD's files have all participants.)

How PISA differs from the NSFG and CES, for the site:

| | NSFG | CES | PISA |
|---|---|---|---|
| A release | a survey cycle | four separate datasets | a cycle: 2012, 2015, 2018, 2022 (2021 delayed to 2022); each its own database, all current |
| Rows | | | one per student; the converted files keep four countries (28,989; 33,020; 30,216; 29,400 rows) |
| Key | | | 2012: (`CNT`, `SCHOOLID`, `StIDStd`); 2015 on: `CNTSTUID` (checked unique) |
| Weights | per file | weight, weight_cumulative | `W_FSTUWT`, which sums to each country's population of 15-year-old students (USA about 3.5 million), not to the sample size; 80 replicate weights (`W_FSTR1–80` in 2012, `W_FSTURWT1–80` after) |
| Design | | none | Fay's BRR, factor 0.5 in 2012, 2015, 2018 (sources given); 2022 not given by any source here |
| Scores | | | plausible values: 5 per domain in 2012, 10 from 2015 (`PV1READ`…); computed, not answers |
| Indices | | | ESCS and BELONG, computed by the OECD, re-estimated each cycle (`rescaled`) |
| Questionnaire forms | | | 2012 rotated forms A, B, C and a one-hour form (`QuestID`); ST87 on forms B and C only |
| Missing values | numeric codes | | the OECD's codebooks give .V/.N/.I/.M (Valid Skip, Not Applicable, Invalid, No Response); the data files use 5/7/8/9 (or 95…99) |
| Question text | NCHS | guides | the OECD's 2022 questionnaire; for 2012–2018 the US versions from NCES (the OECD's are behind a bot check) |
| Terms | | CC0 | the OECD's Terms and Conditions: data "for any purpose, even for commercial use", and users "must give appropriate credit to the OECD by using the citation associated with the relevant Data" |

Facts checked in the converted data (2026-11-29): the rows above; the keys are unique; `W_FSTUWT` sums by country
(2022: DEU 681,399; GBR 731,225; JPN 1,021,370; USA 3,661,328).

Words for this reader: *cycle* (not wave or release), *plausible values*, *replicate weights*, *index* (ESCS,
BELONG), *country* (CNT, ISO 3-letter codes), *questionnaire form* (2012).

---

# Home page

**Brief.** Problem: "Is this worth using instead of the OECD's files and the IDB Analyzer?" After reading, the reader
can say what pdt-pisa covers (about 24 variables in each of four cycles; four countries' rows), what it adds (codes,
the cycles each item is in and under which name, a checked conversion) and what stays theirs (plausible-value and
replicate-weight estimation, cross-cycle comparisons). Order: the work → what it does → scope (including the four
countries) → what stays with you → what PISA is → start here → cycles → changes → groups (plausible values,
belonging) → source and terms.

# Release pages

**Brief.** Facts per cycle: database and file, rows (four countries), key, `W_FSTUWT` and what it sums to, the
replicate weights with Fay's factor and its source, the plausible values group and how to use it, forms (2012).

# Variable pages

Kinds to sample: a plausible value (`PV1READ`, 2022), an index (`ESCS` 2018, rescaled), an item (`ST034Q01TA`
2022, and `ST87Q01` 2012 with its form), the weight (`W_FSTUWT`), an ID (`CNTSTUID`), sex (`ST004D01T`, whose
missing codes differ between codebook and data).

# About and Using

Inputs to fix in pdt-pisa (2026-11-29):
- `publisher.short_name: OECD`, `short_title: PISA`, `scope` (about 24 variables per cycle; four countries).
- `terms.summary` names a person ("Allen Downey decided ..."); rewrite as what the OECD's page says, now saved
  (`oecd-terms` in sources.yaml, 2026-11-29). Open for main and Allen: the notice under the new rule (the OECD
  requires credit by the dataset's citation, so a "must" in its words); the OECD's sub-licence clause; and
  whether the records' adaptation of codebook text needs the pre-July-2024 adaptation disclaimer.
- `citation`: missing; the OECD's citation for each database.
- Design notes: `W_FSTUWT` sums to the population; how to use replicate weights and plausible values, from the
  sources (the 2012 technical report, the NCES reports).
- README: names a person in the terms paragraph; "103-104 variables" in the status line means columns.
- The build: provenance notes in plain words; rule names.

# Review log

**Inputs fixed (2026-11-29 and 2026-11-30),** pdt-pisa:
- The OECD's Terms and Conditions page, which wasn't saved, saved with a headless browser (no bot check) as
  `oecd-terms` in sources.yaml. Its "Permitted Use" for data requires credit by the dataset's citation and passing the
  requirement on in sub-licences; written content before 1 July 2024 may be adapted with a fixed disclaimer.
- Terms, Allen's decisions (2026-11-30), approved in this session: the summary as the OECD's page says it, without a
  person's name; the credit requirement passes on to reusers (README and site, no LICENSE change); the records are an
  adaptation, so the notice carries the OECD's disclaimer in its words with the credit line; reviewed_on 2026-11-30.
- `citation`: the OECD's database pages give none (2012's has none; 2015–2022's are behind a Cloudflare check, where
  I stopped), so the OECD's fallback format, with the year of the student data file used (zip dates: 2015, 2017,
  2020, 2024), explained in `citation_note`. My decision under Allen's standing rule (2026-11-30).
- `short_title`, `publisher.short_name`, `scope` (naming the four countries).
- Design note: W_FSTUWT sums to the population of 15-year-olds (checked), the replicate weights in plain words, and
  the 2012 Technical Report's guidance on plausible values, quoted (Chapter 9, p. 147). Table descriptions without
  "`data_rows`"; the wave note in plain words.
- README: the terms section (credit, sub-licences, the notice), the status line (it gave column counts as variables),
  and the citations.
- `make views check` on v0.2.9: 0 failures.

**Internal review, pass 1 (2026-11-30),** a fresh Sonnet subagent with the prompt in
[site_review_prompt.md](../site_review_prompt.md); 15 pages, with the OECD terms, the 2012 Technical Report, the NCES
2015 and 2018 reports and the 2022 codebook sheet as text.

Applied:
- **H1:** the 2012 Technical Report (Chapter 3, Figure 3.2) says BELONG "has been extended from 6 to 9 items in
  2012. Trend analyses should only involve the 6 common items (i.e. ST87Q01 to ST87Q06)"; now quoted in the 2012
  release's `note`.
- **H3:** the design note now explains plausible values as draws, quotes NCES's 2018 report (p. 66: run 10 times,
  average, adjust tests; "a special provision" for standard errors), and says a standard error combines the
  replicate-weight variance and the variation between plausible values. The 2012-only quote ("five times") is gone.
- **H4:** the citation note said the OECD's pages "give no citation" though three couldn't be read; now "no
  citation was found", with the reason. The 2012 data's manual step pointed to the 2022 page and claimed the 2012
  page had a bot check (it loaded on 2026-11-30); now points to the 2012 page. A source note named a person; now
  "downloaded by hand".
- **H5:** "the files have no strata or cluster variables" was wrong: the 2022 codebook lists STRATUM. The note now
  says sampling variance comes from the replicate weights and names STRATUM as not covered.

Checked, no change:
- **H2** (ESCS shown as "nothing in the documentation … OECD says so"): the links are `rescaled` in the records; the
  page's wording is the generator's.
- **H6** (no links 2012→2015 for ST87→ST034, ST04Q01→ST004D01T, the IDs): a link needs a source, and none here maps
  the 2012 names to 2015's; the 2012 report's note on BELONG names ST87Q01–06 but not their 2015 counterparts.
  Recorded as a gap for a later task (a hand link with the wording compared would be the way).
- **M7**: ST004D01T's records already say the codebook gives .V/95 etc. while the data file codes 5 etc. (the build's
  note on each code).
- **M9** (2022 weight totals): checked in the converted data, 2026-11-29.

Generator (v0.3 list): H2, M1–M4, M5 (the index's "must carry" for data versus adapted text), M8, L1, L6.

Ready under the rule of 2026-11-30: no open high-priority finding in the repo's own inputs.
