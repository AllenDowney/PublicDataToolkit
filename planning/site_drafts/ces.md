<!-- Brief for pdt-ces's site (Task 81), written on 2026-11-29 from pdt-ces's records, dataset.yaml,
sources.yaml, build/slice.yaml and build/report.md, the cumulative guide (2026-07-14, V12) and the 2022 guide,
and the data files, without reading the current pages. The ANES CDF brief (anes_cdf.md) is the closest: a
cumulative file of one-year studies. What differs here: pdt-ces also documents three yearly files, and links each
cumulative variable to the yearly variables it is built from. -->

# The CES reader

A political scientist, student or journalist working on American elections and public opinion with the Cooperative
Election Study: vote choice, turnout, partisanship, approval. They use the cumulative file for trends across years,
and each year's common content for questions the cumulative file leaves out. They work in R or Stata and know the
yearly names (`CC22_320a`, `commonweight`, `caseid`) and the cumulative names (`approval_pres`, `weight`). Their
questions:

- Which cumulative variable comes from which yearly question, and what did the cumulative file change on the way
  (renamed, recoded, codes dropped)?
- How do I merge a yearly question into the cumulative file? (On `year` and `case_id`, against the yearly `caseid`.)
- Which weight: `weight` or `weight_cumulative`? `commonweight` or `commonpostweight` in a yearly file?
- What do the codes mean, and which are not answers?
- Is a respondent in more than one year? (The guide: possibly, under different IDs.)

How the CES differs from the GSS and ANES CDF, for the site:

| | GSS | ANES CDF | CES |
|---|---|---|---|
| A release | a revision of one cumulative file | a version of one cumulative file | the cumulative file (Dataverse V12, 2026-07-14) and three yearly common-content files (2020, 2022, 2024), each its own release |
| Years | 35 survey years in `year` | 33 study years in `VCF0004` | cumulative: 20 years, 2006–2025, every year, in `year`; yearly files: one year each |
| Rows | one per respondent | one per respondent per study | cumulative: one per respondent per year (718,955); 2020: 61,000; 2022: 60,000; 2024: 60,000 |
| Key | | (VCF0004, VCF0006) | cumulative (`year`, `case_id`): `case_id` repeats across years (19,441 repeats); yearly: `caseid` |
| Linking | | | the cumulative file's `case_id` is the yearly `caseid` (the guide; checked: every 2020, 2022 and 2024 row matches). Stored as text in the cumulative file and as numbers in the yearly files |
| Variables | all 6,943 | 39 selected of 1,030 | 22 cumulative, 18 per yearly file, selected; 90 links between them, from the cumulative file's build code |
| Weights | several | VCF0009x/y/z | cumulative `weight` (each year's own; checked: equal to `commonweight` in 2020, 2022, 2024) and `weight_cumulative` (each year scaled to the same total, 29,250, so odd years count as much as even years); yearly `commonweight` (pre-election; `commonpostweight` for post-election items, not in the slice) |
| Design | strata, clusters | VCF0170b, 1964–76 | none: an opt-in online panel matched to a target sample; no strata or PSUs |
| Changes between releases | NORC's notes | none | not versions of one file: links say how each cumulative variable relates to the yearly one (renamed, codes changed, labels changed) |
| Terms | | | CC0 1.0 on each Dataverse dataset; the build code on GitHub has no license and isn't redistributed |

Facts checked in the data (2026-11-29):
- The cumulative file has 718,955 rows, 20 years (2006–2025), and (`year`, `case_id`) is unique.
- In every year, `weight` sums to the year's respondents and `weight_cumulative` sums to 29,250. In 2020, 2022 and
  2024, `weight / weight_cumulative` is one constant per year (2.085, 2.051, 2.051), matching the guide's factors
  (2.09, 2.05, 2.05).
- The cumulative 2020, 2022 and 2024 rows match the yearly files one to one on `case_id` = `caseid`, and `weight`
  equals `commonweight` exactly.

The guide's words to keep:
- `weight` is "Only specific to each year"; in even years it is recomputed after vote validation.
- `weight_cumulative` "simply re-weights all years to have the same sample size … every even-year observation is
  down-weighted by a factor of about 2. For analyses that are done year by year, using weight and weight_cumulative
  are equivalent."
- The cumulative file "makes some modifications to the original CCES/CES datasets to maintain comparability across
  years", so readers should consult each year's guide for methods and the full question list.

Words for this reader: *year* (not wave), *common content* (the CES's word for the questions all respondents get),
*cumulative file*, *pre-election* and *post-election wave* (the CES's words), *case ID*, *validated vote*.

---

# Home page

**Brief.** Reader: as above. Problem: "Is this worth using instead of the guides and my own code?" After reading, they
can say what pdt-ces covers (22 cumulative variables, 18 in each of three yearly files), what it adds (how each
cumulative variable maps to the yearly ones, codes and missing values, a checked conversion) and what stays theirs
(weights, years, recodes). Order: the work → what it does → scope → what stays with you → what the CES is → start here
→ the releases (cumulative first, then the yearly files) → links between them → corrections (none?) → source and
terms.

# Release pages

**Cumulative.** Reader: has the cumulative .dta. Problem: "Which years, which weight, how do I merge?" Facts: version
V12 (2026-07-14), rows, key (`year`, `case_id`; `case_id` is text), 20 years, the two weights and what each is for,
no design variables, which yearly variables each comes from.

**2020, 2022, 2024.** Reader: has a yearly file. Problem: "Which of these feed the cumulative file, and under what
names?" Facts: Dataverse version, rows, key `caseid`, `commonweight` (and that post-election items need
`commonpostweight`, not in the slice), and for each variable the cumulative variable built from it.

# Variable pages

**Brief.** Reader: has a variable name. Problem: what was asked, how it is coded, and how it relates to the same
question in other releases. Kinds to sample: a cumulative recode (`gender`, from `gender4` with 3 and 4 set to
missing), a cumulative variable built from differently named yearly questions (`approval_pres` from `CC20_320a`,
`CC22_320a`, `CC24_312a`), the weights (`weight`, `weight_cumulative`, yearly `commonweight`), the IDs (`case_id`,
`caseid`), a yearly question (`CC22_320a`).

# About and Using

Generic. Inputs to fix in pdt-ces (2026-11-29):
- `publisher`: name "Cooperative Election Study" (not "(Harvard Dataverse)", which is the host); `short_name: CES`;
  `short_title`; `scope`.
- `description` in sentences, from the guide.
- `terms`: summary as the Dataverse pages say it; no person named in the README ("Allen Downey reviewed").
  `basis`? (CC0 needs none beyond the license; check what STANDARD.md asks.)
- `citation`: the cumulative guide's form (Kuriwaki 2026, doi:10.7910/DVN/II2DB6, V12) and each year's; the README's
  "How to cite" is a placeholder.
- The design note: in the guide's words, plus the checked sums; the yearly releases' notes on `commonweight`.
- README: the status line ("no records yet") is stale.
- The build: provenance notes in plain words; rule names.

# Review log

**Inputs fixed before the review (2026-11-29),** pdt-ces:
- `dataset.yaml`:
  - publisher "Cooperative Election Study" (Harvard Dataverse is the host), `short_name: CES`, `short_title`,
    `kind: survey`, `scope`;
  - a description from the cumulative guide's introduction, including its caution that the file modifies the
    yearly data to keep years comparable;
  - `citation`: the cumulative guide's form, and Dataverse's citation for each yearly file (authors, publication
    year and version from Dataverse's metadata, fetched 2026-11-29; versions match sources.yaml);
  - `terms.summary` rewritten as what the sources say (CC0 1.0 on all four datasets, no further terms; the guides
    are files in those datasets, checked in Dataverse's file lists), and a `basis` drafted (CC0 waives all rights;
    the build code, unlicensed, isn't shared). Sent to main to confirm, since terms aren't mine to decide;
  - the cumulative design note in the guide's words plus the checked sums; a note for each yearly release
    (commonweight against commonpostweight and vvweight, from "Using Weights"); dates for the yearly releases
    (Dataverse version release dates).
- Build:
  - `variable_type` (administrative: `year`, `case_id`, `caseid`; weight: `weight`, `weight_cumulative`,
    `commonweight`), a dated judgment with one note per type;
  - `guide_text` in `build/slice.yaml`: the cumulative guide's "Identifiers" paragraph as `case_id`'s description,
    and each yearly guide's "Using Weights" row and advice as `commonweight`'s, quoted with page numbers;
  - the guide's bracketed descriptions ("[Year of CCES Common Content]") without the brackets, noted in provenance;
  - the storage-type note in plain words.
- README: the status line (it said "no records yet"), the description, the terms paragraph without a person's name,
  and "How to cite" (it was a placeholder).
- Found while reading the pages (step 5), fixed: the cumulative `economy_retro` listed −2147483648 "NA" (R's integer
  NA, in the Stata value labels, never in the data) as a valid code; now missing (rule `ces_r_integer_na`). The
  cumulative `approval_pres` code 5 "Never Heard / Not Sure" was valid while every yearly "Not sure" is don't know;
  the label rule now reads labels with parts joined by " / " (`ces_missing_from_label` 0.2). Compared with the last
  commit, only these two codes changed kind.
- `make build data views check` under the cap: 76 records, 90 links, all four data files round trip exact, 0 failures.

**Internal review, pass 1 (2026-11-29),** a fresh Sonnet subagent with the prompt in
[site_review_prompt.md](../site_review_prompt.md); 13 pages, and the cumulative and 2022 guides as text. Each finding
checked against the data, the guides or the generator.

Applied, in pdt-ces:
- **#5** (high, my error): "an even-year respondent counts about half as much as an odd-year one" was wrong; the
  guide's factors run from 0.34 (2007) to 2.21 (2016), so the ratio is several-fold. The design note now gives the
  range, says the two weights are proportional within a year (shares and means agree), and adds the 141 respondents
  with weight 0 (all in 2010, checked).
- **#6**: the note quotes the guide that `weight` is "not necessarily to adjust post-election wave respondents" and
  that it points to `weight_post` (not covered).
- **#15**: "The data have no strata or cluster variables" claimed more than was checked; now "The guides give no
  strata or cluster variables" (checked: none in the cumulative guide or the three yearly guides).
- **#7** (in part): `weight_cumulative`'s links said `codes_changed`, which is for value sets; now `derived_from` and
  `renamed`, with the build code's division quoted in the note.
- **#1** (in part): the wave note (shown on About as the releases section) had stray backticks and said nothing
  useful; now it says the cumulative file holds 20 years and each yearly file one.
- **#18** (citation): the 2022 guide cites its dataset at V2; the citation now says Dataverse's are for the versions
  used here.

Checked, no change:
- **#3** (records): the yearly 8/9 (and 98/99, 998/999) codes are classified skipped and not asked, from their labels;
  the Using table's gaps are the generator's.
- **#17**: "Self-reported turnout (pre-election wave)" is the publisher's own label (the data file and the guide).
- **#8**: `approval_pres` code 6 is the publisher's code; the record's notes quote the guide ("only included in
  2007").
- **#4**: `gender`'s 2021-on recode is in the record's notes (the guide's) and on the link (`codes_changed`,
  `labels_changed` for 2022 and 2024); showing it as a plain rename is the generator's.
- **#11** (CC22_363): it is linked to the cumulative `intent_turnout_self`; yearly files aren't linked to each other
  under different names, by design.

Generator (sent to main): #1, #2 (CC0 and "CES's notice"), #3 (Using table), #7 (the contradictory weight sentence),
#9, #10, #11 (counts pairs), #12 (join type), #13, #14 ("CES says so" for the cumulative author's build code), #16
(the CC22_320a page redirects to CC24_312a's).

**Internal review, pass 2 (2026-11-29),** a new Sonnet subagent, same prompt, on revised pages (a different sample:
the 2024 release page, the 2022→2024 changes page, and the weight, faminc, voted_pres_20, economy_retro, hispanic,
commonweight, CC24_312a and presvote20post pages), with all four guides as text.

Applied:
- **#4** (high, my bug plus a guide error): voted_pres_20's description read "If reported voting] 2024: … [Post-election".
  The guide's own entry for voted_pres_20 repeats voted_pres_24's 2024 question, and my bracket stripping cut the
  outer brackets of a paragraph with two bracketed spans. The build now strips brackets only from a single bracketed
  span. A proposed correction (inferred) replaces the copied text with the variable's sources from the build code
  (CC20_410 in 2020, presvote20post in 2022 and 2024). The "." code of the cumulative voted_pres_* variables now
  quotes the guide's note on missingness (no turnout, no presidential vote, or no post-election wave).
- **#2** (high): checked hispanic by race in the three yearly files. 2020: the 5,180 race-Hispanic respondents have
  no value; 2022: 2,652 Yes, 65 No, 2,640 none; 2024: all 5,150 Yes. The documentation doesn't change, so the
  comparison can't see it. Each yearly record now has a dated note with these counts (`data_notes` in
  `build/slice.yaml`).
- Found while checking #2: the cumulative guide says hispanic "was asked to all respondents" from 2018 to 2022; the
  cumulative data contradict it (race-Hispanic respondents have no value in 2019–2021, half have none in 2022, and in
  2018 4,957 of 4,965 are No). A verified correction appends this to the record's notes.
- **#5**: the scope said "vote choice"; the only vote-choice variable is the 2020 presidential vote; now says so.

Checked, no change:
- **#12**: −2147483648 occurs 0 times in the data; the record says so.
- **#14**: CC22_363 and CC24_363 are each linked to `intent_turnout_self`; yearly files are linked to each other only
  where both map unchanged to one cumulative variable, which these don't (the build code merges their labels).
- **#15**, **#13**: faminc's and approval_pres's notes are the guide's; the president's name is in each yearly label.
- **#3** (in part): the hispanic notes say who wasn't asked; the "whole sample" tick and the example without `race`
  are the generator's.

Generator, already sent to main: #1, #3 (tick, example), #7, #8, #10, #11, #16, #17, #18. **#9**: the yearly
guides' citation forms differ from Dataverse's (author order, ICPSR style); the record gives Dataverse's, labeled as
such; main to say whether to show the guides' forms instead.

Stopping rule: the high-priority findings left are generator issues. A final pass follows the generator fixes.

**Terms (2026-11-29).** Allen's decisions, approved in this session: no notice (CC0 requires none; the citation
credits); the basis as a dated judgment (reviewed_on 2026-11-29). Regenerated on v0.2.9; READY at 4b5223a; main
pushed it. The cumulative file's presentation as built from the yearly files is planned for v0.3.
