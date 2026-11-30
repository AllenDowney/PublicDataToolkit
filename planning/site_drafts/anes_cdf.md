<!-- Brief for pdt-anes-cdf's site (Task 81, pilot for cumulative files), written on 2026-11-29 from pdt-anes-cdf's
records, dataset.yaml, sources.yaml, build/slice.yaml, ANES's saved terms pages and the codebook (PDF, as text), and
the 2026-02-05 Stata file, without reading the current pages. The GSS brief (gss.md) is the closest; this file
records what an ANES CDF reader needs that differs. -->

# The ANES CDF reader

A political scientist or student studying American public opinion and voting over time: partisanship, ideology,
feelings toward groups and parties, turnout and vote choice. They use the ANES Time Series Cumulative Data File in
Stata or R, often for trends across many presidential and midterm studies. They know variables by their VCF numbers
(`VCF0301`, `VCF0803`) and ANES's labels. Their questions:

- Which study years asked this question? Before or after the election? In person, by phone or on the web?
- How is it coded, and which codes are not answers? (ANES packs several reasons into one code: 0 = "NA; DK; RF;
  no Pre IW".)
- What does a thermometer's 97 mean? (97–100 degrees: a top code.)
- Which weight do I use? (VCF0009z for the full sample; VCF0009x and VCF0009y for the face-to-face and web samples
  of 2012, 2016 and 2024; 1.0 for everyone in years without a study weight.)
- Is a respondent in more than one year? (Panel cases: the same person in several studies.)
- ANES issued a new version of the file. What changed? (Errata and data alerts are on ANES's study page.)

How the ANES CDF differs from the NSFG, GSS and CPS ASEC, for the site:

| | NSFG | GSS | CPS ASEC | ANES CDF |
|---|---|---|---|---|
| A release | a survey cycle | a revision of one cumulative file | one ASEC year | a version of one cumulative file (ANES's word: "version"); one here, February 5, 2026 |
| Years | one per cycle | 35 survey years, in `year` | one per release | 33 study years, 1948–2024, in `VCF0004` (presidential and midterm years; none after 2004 except presidential years) |
| Part of the study | | ballots from 1988 | | pre- and post-election interviews; modes (face-to-face, telephone in 2000, web from 2012); face-to-face and web samples in 2012, 2016 and 2024 |
| Files per release | three | one | three, linked | one |
| Rows | | one per respondent | | one per respondent per study (73,745); the key is (`VCF0004`, `VCF0006`): VCF0006 is unique only within a year |
| Same person, several years | | | | panel cases (VCF0016 flags them, VCF0006a is the cross-year ID); neither is in the slice |
| Variables | selected | all 6,943 | selected | selected: 39 of the file's 1,030 |
| Missing values | numeric codes | Stata extended missing | not-in-universe codes | numeric codes listed under "Missing" in the codebook (0, 8, 9, 98, 99), often with several reasons in one label; Stata system missing `.` for years a question wasn't asked ("INAP. question not used"); -1 and -8 in 2024, not in the codebook (corrections, inferred) |
| Weights | per file | several, by year range | per file, implied decimals | VCF0009z (full sample); VCF0009x and VCF0009y (face-to-face and web samples of 2012, 2016, 2024), equal to VCF0009z in other years, empty in 2020; 1.0 for everyone in 17 years; sums near the year's respondents except 1958, 1960, 1974 |
| Design variables | | strata and clusters from 1975 | replicate weights (not included) | the codebook lists none for variance estimation (checked 2026-11-29); VCF0170b is a county code for 1964–1976, not a stratum |
| Changes between releases | many | few, from NORC's notes | some, by comparison | none to show: one version |
| Groups | none | batteries, subjects | none | none |
| Corrections | | 4 | | 12: years the codebook's Sources list omits (7, verified against the data) and codes the codebook doesn't list (5, inferred) |
| Documentation | NCHS codebooks | gssrdoc | Census dictionaries | ANES's codebook (HTML and PDF); electionstudies.org blocks scripts, so files were saved by hand |

Facts checked in the 2026-02-05 Stata file (2026-11-29): 73,745 rows; 33 study years, 1948 (662 respondents) to
2024 (5,521): 1948, every second year 1952–2004, then 2008–2024 every four years; VCF0006 unique within each year.
Weights, year by year: the three are equal in every year but 2012, 2016, 2020 and 2024. In 2012 and 2016 VCF0009x and
VCF0009y give the other sample weight 0; in 2024 they leave it empty (1,042 face-to-face, 2,063 web respondents);
in 2020 both are empty for everyone (their labels name 2012, 2016 and 2024). All 1.0 in 17 years (1948–1956,
1962–1972, 1978–1990). A year's weights sum to about its respondents, except 1958 (1,822 for 1,450), 1960 (1,954 for
1,181) and 1974 (2,523 for 1,575). (A first draft of this brief said the sums always matched and guessed that 2020
was "web-only" for VCF0009x/y; both were wrong, and the check caught them.) VCF0704a keeps VCF0704's codes 1 and 2,
codes its 3 as 0, and isn't in 2024.

Words for this reader: *study year* (not wave), *pre-election* and *post-election interview*, *face-to-face* and
*web* (ANES's modes), *version* (ANES's word for a release of the file), *the cumulative file* or *the CDF*, *INAP*
(question not used, or not applicable), *DK*, *NA*, *RF* (ANES's own abbreviations, explained once), *thermometer*
(0–100 degrees).

---

# Home page

**Brief.** Reader: as above. Problem: "Is this worth using instead of ANES's Stata file and my own code?" After
reading, they can say what pdt-anes-cdf covers (39 selected variables of 1,030, 1948–2024), what it does (codes,
years and phases, checked conversion, corrections) and what stays theirs (weights, which reasons to drop). Order: the
work → what it does → scope → what stays with you → what the CDF is → start here → the version → corrections →
source and terms. Leave out: a changes section (one version); groups.

# Release page (20260205)

**Brief.** Reader: has ANES's Stata file. Problem: "Is this my version? What's in it? Which weight?" Facts: version
and date, rows (one per respondent per study), the key (VCF0004 and VCF0006), years, phases and modes, weights with
what each covers, the design (no strata or clusters listed), corrections. Variables: 39, short enough to list.

# Variable pages

**Brief.** Reader: has a VCF number. Problem: what was asked, which years (and pre or post), the codes, which codes
are not answers, and the top code on thermometers. Kinds to sample: an answer (VCF0803, liberal-conservative scale),
a thermometer with a top code (VCF0201), a weight (VCF0009z), the year (VCF0004), the ID (VCF0006), a derived
summary (VCF0704a, vote for president, major parties, built from VCF0704).

# About and Using

Generic. Inputs to fix in pdt-anes-cdf (2026-11-29):

- `publisher.short_name: ANES`; `short_title`; `scope` (39 of 1,030 variables, all 33 study years); `description`
  without a colon list.
- `terms.summary`: what ANES's pages say (Data Center: research or statistical use, no use of identities, cite;
  FAQ: datasets created from public-release data may be disseminated with a link back; citation format). No person
  named. `terms.basis`: the FAQ's answer on disseminating datasets created from ANES data, for the converted file
  and records; open for main: whether it covers quoting the codebook's text, which the pages don't address.
- `citation`: ANES's format from the FAQ; already filled.
- `design.note`: what the three weights cover, the 1.0 years, the sums, no variance-estimation variables listed;
  drop "Not in this slice".
- The build: `anes_phase` sets years as well as phase; rename to say so. Provenance notes in plain words.

# Review log

**Inputs fixed before the review (2026-11-29),** pdt-anes-cdf:
- `dataset.yaml`: `short_title` (ANES CDF), `publisher.short_name` (ANES), `scope`, a description in sentences;
  `terms.summary` as ANES's pages say it (no person named, no internal source id), and a `basis` drafted and sent to
  main (the FAQ covers datasets created from public-release data; quoting the codebook rests on pdt-anes-cdf's
  decision); the design note rewritten from the data (above), without "not in this slice".
- `sources.yaml`: a note that the data file's fetched date (2026-02-04) is the downloaded copy's date.
- Build: rule `anes_phase` renamed `anes_years_and_phase` (it sets years too); the storage-type note in plain words;
  the codebook's "Question" entry for the weights, the ID, the year and VCF0704a goes in `description`, since nobody
  was asked it; `variable_type` (administrative, weight, recode) as a dated judgment with its evidence.
- README: the scope and the rebuild steps.
- `make build data views check` under the cap: 39 records, data round trip exact, 0 failures.

**Generator gaps sent to main (2026-11-29, before the review):** the doubled publisher ("ANES's ANES CDF", "ANES's
ANES Time Series … Codebook"); "per file" and plural files for a one-file release; examples use VCF0009x, not
design.weights[0], and omit VCF0004 (VCF0006 is unique only within a year; a one-file release can't declare a key);
"✓ means asked on that form" and "Numbers are nonmissing values" without forms or counts; availability labeled
"Nonmissing count"; the release list's years ignore corrections (VCF0006: 32, corrected 33); availability
corrections printed as Python lists; "not_filed" raw; the footer's "corrected / proposed correction" against
Confirmed/Proposed; a question about codes with several missing types (VCF0704a code 0); "A weight; a survey weight".

**Internal review, pass 1 (2026-11-29),** a fresh Sonnet subagent with the prompt in
[site_review_prompt.md](../site_review_prompt.md). Each finding checked against the data (the 2026-02-05 file), the
codebook text or the generator before any change.

Applied, in pdt-anes-cdf:
- **H3** (my bug): the `variable_type` judgment carried VCF0704a's evidence onto VCF0004, VCF0006 and the weights.
  `build/slice.yaml` now has one note per type, and the build attaches the matching one.
- **H4**: the design note now says the weights from 1992 on are post-stratified to a mean of 1 (codebook), the sums
  match the codebook's weighted Ns for 1958, 1960 and 1974, and for 1976 the codebook gives 2,869.5 while the data sum
  to 2,248 (two values, 1.175 and 0.783, averaging 1). "About its number of respondents" is now "or within 0.2%"
  (largest gap 0.11%, 1992).
- **H5**: in 1970 VCF0009z is the weight for "type 0" variables (1.0 for all 1,507); VCF0010x-z and VCF0011x-z weight
  the "type 1" and "type 2" variables. The 17 all-1.0 years are called unweighted, matching the codebook's "–" for
  their weighted N. VCF0009x/y's Sources lists leave out 2020, which matches their being empty that year.
- **H6** (in part): the codebook's group-thermometer introduction (by year) and its general notes (DK coded 50 in
  1964–68, DK and non-recognition combined from 1978, the 1970–76 DK/NA ambiguity) are copied into the notes of the
  ten thermometer records, to which their own note points ("See thermometer question text and notes preceding
  VCF0201"). Rule `anes_text` is now version 0.2, which also reads "1996-LATER NOTE:" headings.
- **M4**: the description now uses the codebook's wording ("almost always" three or more studies, recoded to be
  consistent over time) and its warnings on wording, placement and incomplete notes; the README too. The design note
  gives the FAQ's "always use the weights" advice and the technical report's title, and says the file alone gives no
  design-based standard errors.
- **M6**: the Stata file's 2026-02-04 date is its internal time stamp (13:20), saved by ANES the day before the
  version date; the note says so and that the download date wasn't recorded. The HTML codebook is the February 5,
  2026 version, like the PDF.
- **M7** (in part): the terms summary now includes the Data Center's no-responsibility clause. The basis and
  "ship" wait for main's answer.
- **M9** (in part): ANES's updates page and errata page are now sources of the release, so the release page lists
  them. Where to show ANES's own list of what changed in this version went to main.
- **M10**: the scope names abortion, gay rights, the death penalty, government health insurance and aid to Black
  Americans.
- Not a finding, caught while checking H5: the mode note said telephone only in 2000. VCF0017's Sources show
  telephone interviews in 1984 and 1992–2002, and the codebook gives the 2020 and 2024 modes; rewritten.

Checked, no change:
- **M8**: VCF0201 has no data in 1978 (0 nonmissing; 1,811 in 1976, 1,354 in 1980), so "not in this study year"
  is right.
- **M3** (records): VCF9236 and VCF9237 do list -8 and -9 with missing types; the Using table leaves them out (a
  generator issue, sent to main). The `inap` (2024's -1) versus `not_asked` ("INAP. question not used") split is
  deliberate: one is a skip within a year's interview, the other a year without the question.
- **H6** (range): the code table shows 97 "97-100 Degrees" right above "Valid range 0–96", in ANES's words; no
  change in the records.
- **M2**: VCF0803's code 9 is Valid in the codebook; the records follow ANES. VCF0824 and VCF0849 aren't in the
  slice.

Generator (sent to main): **H1** and **H2** (examples: weight and key), **H7** (release list ignores
corrections), **H8** ("a source confirms" when the evidence is pdt-anes-cdf's tabulation of ANES's data, and
"not_filed"), **M1** (codes with several missing types in an extract), **M3** (Using table), **M5** ("see the note
on the data file above" for any note), **M8** (study-years table wording), **M9**, **L2** (rule names, "Kind of value
… administrative", raw correction lists), "many more" without the count.
Declined: **L5** (VCF0201/0202 versus VCF0218/0224: their labels already say "Democrats" versus "Democratic Party");
**L6** (1950 has no study; the study-years list shows the gaps); **L7** (an ID's range is the generator's).

**Internal review, pass 2 (2026-11-29),** a new Sonnet subagent, same prompt, on the revised pages.

Applied:
- **#5** (high, my error): the codebook describes VCF0170b as "Sampling PSU-county code 1964-1976", so "the codebook
  lists no stratum or cluster variables" overclaimed. The design note now says the codebook lists no stratum variable,
  names VCF0170b as its only sampling variable (not covered), and limits the standard-error caveat to most years. The
  brief's table above is right that VCF0170b is not a stratum, but wrong to imply it isn't a cluster code.
- **#4**: the 1976 note now says pdt-anes-cdf hasn't found why the data's sum differs from the codebook's 2,869.5,
  so 1976 weighted totals won't reproduce the table.
- **#15** (in part): VCF0009z's hand-added years (Task 17) said the weight "is defined there and is uniform"; now
  "counts the weight as present there; it weights no one more than anyone else", with the codebook's "–".
- **#16**: "equal in every other year except 2020" now "equal in every year but 2012, 2016, 2020 and 2024".

Checked, no change:
- **#8**: VCF0878's 2024 code 2 isn't lost: the proposed correction labels it "No (2024; coded 5 in other years)",
  valid. The -1 and -8 readings are already proposed (inferred, not confirmed by ANES), with their counts.
- **#6**: the 1964–68 DK note is now in the thermometer records' notes (pass 1); where it shows on the page and the
  range beside the top code are the generator's.
- **#15** (rest): the HTML and PDF codebooks are the same version (both dated February 5, 2026); the data file's date
  is explained on the release page.

Generator, already sent to main: #1 (examples' weight), #2 (key), #3 (release list's counts), #7 (codes with several
types), #10, #11 (code 9 inside a scale: ANES lists it as Valid), #12, #13, #14. **#9** waits for main's terms answer.

Stopping rule: the high-priority findings left in pass 2 are all generator issues; the dataset side has none. A
final pass follows when main tags the generator fixes and the site is regenerated.

**Terms (2026-11-29).** Allen's decision, approved in this session: ANES's FAQ covers the records and the converted
file as datasets created from public-release data; the basis quotes the FAQ and says how the link-back condition is
met (README, home page and About page link to ANES's cumulative-file page; each record names its codebook entry).
reviewed_on 2026-11-29. ANES's "Current Release" list is quoted in the release's `note` (new in v0.2.7).
Regenerated on v0.2.9; Pages workflow pinned at v0.2.9. READY at 129ce6c; main pushed it.
