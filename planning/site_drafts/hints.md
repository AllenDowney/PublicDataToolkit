<!-- Brief for pdt-hints's site (Task 81), written on 2026-11-29 from pdt-hints's records, dataset.yaml,
sources.yaml, build scripts, its converted files and NCI's Survey Overview & Data Analysis Recommendations for each
cycle, without reading the current pages. The NSFG, GSS and CPS ASEC briefs (site_drafts/) set the generic
structure; this file records what a HINTS reader needs that differs. -->

# The HINTS reader

A health-communication or cancer-control researcher, a public-health student, or an analyst at a health agency,
usually in SAS, Stata, SPSS or R, often comparing two cycles or pooling them. They know HINTS by its item numbers and
variable names (SeekCancerInfo, A1). Their questions:

- Which cycles asked this item, and was it worded the same way?
- What do -1, -2, -5, -6, -7 and -9 mean, and which do I drop? (NCI's own examples drop most of them.)
- Replicate weights or Taylor series, and which variables do I use?
- How do I combine two cycles? (NCI gives merge code that makes new weights.)
- Who was asked (the codebook's "Criteria to receive Question")?

How HINTS differs, for the site:

| | NSFG | GSS | CPS ASEC | HINTS |
|---|---|---|---|---|
| A release | a survey cycle | a revision of one cumulative file | one ASEC year | one HINTS cycle: HINTS 5 Cycle 4 (2020), HINTS 6 (2022), HINTS 7 (2024) |
| Files per release | three | one | three | one, one row per respondent |
| Variables | selected | all | selected | all of NCI's public file: 433, 477, 470 |
| Missing values | numeric codes | Stata extended missing | not in universe | negative codes: -1 inapplicable, -2 answered in error, -4 unreadable, -5 multiple responses, -6 filter missing, -7 web partial (never seen), -9 not ascertained |
| Who was asked | | | universe | the codebook's "Criteria to receive Question" and its description |
| Design | | weights, strata, PSUs | weights, implied decimals | PERSON_FINWT0, 50 jackknife replicates (PERSON_FINWT1-50), VAR_STRATUM and VAR_CLUSTER for Taylor series |
| Combining releases | | | | NCI's merge code makes a new final weight and 100 replicates for two cycles |
| Changes between releases | | NORC's notes | the dictionary | none listed by NCI; same-name links compare the codebooks |

Facts checked in the converted files (2026-11-29): rows 3,865 (HINTS 5 Cycle 4), 6,252 (HINTS 6), 7,278 (HINTS 7);
PERSON_FINWT0 sums to 253.8, 258.4 and 262.3 million; VAR_STRATUM has 2 values in 2020 (1, 2), 4 in 2022 (1 to 4) and
4 in 2024 stored as text (7_HR, 7_HU, 7_LR, 7_LU); VAR_CLUSTER runs from 1 to 50; 50 replicate weights in each.

From NCI's overviews (in each cycle's zip; read 2026-11-29): PERSON_FINWT0 for population estimates,
PERSON_FINWT1–50 for jackknife standard errors, VAR_STRATUM and VAR_CLUSTER for Taylor series; HINTS 5 Cycle 4 was a
single-mode mail survey, HINTS 6 and 7 used paper and web; data collected every two years from HINTS 6; the merge
code "will match up variables that have the same name and format" and makes Merged_NWGT0 and 100 replicates. The
overviews give no citation; NCI's reuse policy asks to credit NCI as the source.

Words for this reader: *cycle* (NCI's word) and *year fielded*, *who was asked* (from the codebook's criteria),
NCI's code labels as written, *replicate weights*, *Taylor series*.

---

# Home page

**Brief.** Reader: as above. Problem: "Is this worth using instead of NCI's files, its codebooks and my own code?"
After reading, they can say what pdt-hints covers (every variable of three cycles), what it does (missing codes
typed, who was asked, how items changed between cycles, a checked conversion), and what stays theirs (weights,
merging). Order: the work → what it does → what stays with you → what HINTS is → start here → cycles → changes →
source and terms. Leave out: the experiments embedded in HINTS 6 and 7 (one sentence at most).

# Release page (HINTS 7)

**Brief.** Facts: cycle, year fielded, rows, weight and design (replicates and Taylor series; strata as text in this
file), changes from HINTS 6, the long-list treatment (more than 300 variables). Leave out: a table of all 470.

# Variable pages

- An answer with a universe (CancerLotOfEffort: "Criteria to receive Question: SeekCancerInfo=1"; -1, -2, -6, -9).
- An answer without a filter (SeekCancerInfo).
- The weight (PERSON_FINWT0), the ID (HHID), a derived variable (AgeGrpA, IncomeRanges_IMP).

# Changes pages

NCI lists no item changes between cycles. Same-name links compare the codebooks; a link that lists differences
says NCI kept the name and what changed, not that the items can be combined.

# About and Using

Generic. HINTS inputs: terms `summary` already quotes NCI's provisions as recommendations; the `notice` states them
as requirements ("Users must not ..."), which NCI doesn't (asked of main); no `basis` yet (NCI's reuse policy,
"free of copyright and may be reused", covers text in NCI products; the files were prepared by Westat; asked of
main).

## Review log

**Inputs fixed before the review (pdt-hints c9ac1c0, 2026-11-29):** short names, description, citation pattern
(NCI gives none; its reuse policy asks for credit), design notes from NCI's overviews with facts checked in the
data. Links: STANDARD §5.2 now allows a shared-name link for a changed item if it lists every difference; the rule
(`hints_same_name` 0.2) links 296 more pairs that way, never as same_item, quoting both versions; an
item-number-only label difference no longer counts as `labels_changed`; identifiers aren't linked. The missing-code
rule's note uses words, not type names.

**First review (Sonnet, 11 pages), verified 2026-11-29. Applied (pdt-hints add1234):**
- H6: HINTS 7's codebook gives Caregiving_Spouse a palliative-care universe, but no respondent has -1 and 6,954 of
  7,278 answered; it gives Sunburned_DayToDay "All Survey Participants", but its own -1 label is "Inapplicable,
  coded 0 in TimesSunburned" and 4,270 have it. HINTS 6 gives the expected universes. Two proposed corrections
  (`inferred`, not filed with NCI). Universes are compared only when both cycles give one (a blank in HINTS 6 isn't a
  change).
- H7: no links for HHID, VAR_STRATUM, STRATUM and VAR_CLUSTER (their values mean something only within a cycle).
- H3: the link note quotes NCI's merge code as matching "the same name and format", and names a storage-type
  difference (HHID, APP_REGION) when there is one.
- H5: HINTS 7 has 482 respondents with Age -7 and HINTS 6 none (checked); a dated note on the Age, AgeGrpA and
  AgeGrpB links, without a cause (NCI's documents give none).
- M7: weights and recodes have no question text, so their labels aren't compared as wording.
- M10: the listed ranges are the values that occur (C5 checks the codebook's counts), recorded as observed; the
  build's own sentence moved out of `notes` (publisher text only).
- M12: NCI's codebooks print a missing code only where a respondent has it (CancerLotOfEffort -5), so the data
  sources say `lists_only_occurring_codes`.

**Declined or not mine:**
- H4 IncomeRanges_IMP: the label ("Imputed IncomeRanges variable via PROC HOTDECK in SUDAAN") is NCI's and says it's
  imputed; its -9 typed `skipped` by the rule is a fair point for a derived variable, left for the rule's next
  version (the rule doesn't know which variables are derived).
- H2 APP_REGION: the blank code (" " = Non-Appalachia, 6,876 in HINTS 7) and -9 = Non-Appalachia in HINTS 6 are
  NCI's (codebook and Stata labels); the build report records the difference. Whether an extract trims the blank to
  an empty, missing-looking cell is the extractor's: sent to main.
- M8 paired renames (AccessOnlineRecord2 → 3 ...): NCI states no renames, so they stay unpaired.
- M1–M3 terms, notice and citation wording, H1 extract commands without ID and weights, M5 the missing summary
  listing "inapplicable" three times, the "-6" two-kind extract, "replaces" (L2), "Kind of value/answer" (L3):
  sent to main.

**Terms (Allen, 2026-11-29), pdt-hints 5c9e487:** basis as NCI's publication, Westat's role a caveat; no notice; the
provisions as NCI's recommendations; `citation_note`.

**v0.2.7 recheck:** "who is included changed in 38 variables" was mostly NCI copy errors in HINTS 7: all seven
caregiving "who" items carry a palliative-care universe and all ten sunburn follow-ups say "All Survey Participants";
the data contradict both. 17 corrections (each checked); the link rule compares corrected universes; the page now
counts 18, all real (pdt-hints 9034994).

**Second review (Sonnet, 12 pages), verified 2026-11-29. Applied (pdt-hints ae86e94):**
- #6: NCI's HINTS 7 instrument confirms the corrections (J4: "(IF 0 THEN GO TO K1 on the next page)"; F1's "never
  heard of it" goes to F3 and everyone else reaches F3 through F2), so all 17 are `verified`, quoting it; the
  sunburn corrections explain -1 against -2.
- #1: the design note gives NCI's variance guidance: replicate weights "compute the correct variance estimates",
  Taylor series tends to give larger standard errors, 49 denominator degrees of freedom per cycle.
- #12: the summary adds the download page's advice to report standard errors and coefficients of variation; the
  citation note says the reuse policy covers NCI's text.

**Declined or not mine (second review):** #5 (CancerLotOfEffort's wording "change" is the codebook label's missing
stem, as NCI printed it; the comparison reads NCI's labels), #10 (-9 on derived variables, for the rule's next
version), #11 (Age -7 in HINTS 7: noted on the links; NCI's 70 partials don't explain 482, left open), #14 (successor
items: NCI states no renames). Generator, sent to main: #1 commands without the replicate weights or HHID; #2 the
combine example stacks VAR_STRATUM of different types and NCI's merge code makes new weights; #3 HHInc's code 5
changed meaning ("$75,000 or More" to "$75,000 to < $100,000") but appears as "code added"; #4 occurrence-only missing
codes and continuous values listed as code changes (the codebooks are `lists_only_occurring_codes`); #7 commands
without the filter or source variable; #9 About's rule wording; #13, #15–19.

**Third review (v0.2.8), repo-side findings applied (pdt-hints 3ebd4bc):** NCI's methodology report defines -9 as
"Missing data. Not ascertained. Question should have been answered, but no response was recorded", and the history
document shows some -9s come from editing, so -9 is `no_answer`, not `skipped`, and -6 is inapplicable or no answer
(rule hints_missing_types 0.2). A HINTS 6 release note: APP_REGION's Stata file stores 1 and -9 ("Non-Appalachia",
a valid answer) where the codebook prints A and a blank. Strata described as stored and as printed. HHID is marked as
the identifier (v0.2.8 note above). Generator items (the replicate command without PERSON_FINWT0, NCI's merged
weights, ddf, -6 in extract commands, IncomeRanges_IMP as imputed, typo-only and occurrence-only code changes) go to
v0.2.9.
