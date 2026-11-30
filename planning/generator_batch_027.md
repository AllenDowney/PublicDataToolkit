# Generator batch for v0.2.7 (Task 81)

The workers' requests from the first round of sites, grouped by theme. Each item names who asked (o = orange, y = yellow, g = green, p = purple, r = red, b = blue, with their numbering) and its status. Main owns `lib/` for this batch.

Status: **done**, **deferred** (with the reason), or blank (to do).

## 1. What a release is

| # | Item | Asked by |
|---|---|---|
| 1.1 | The "years inside each release, use the latest" text fires on any dataset with a wave column. It should fire only when a release's files hold several waves (GSS, ANES); FARS, the CES yearly files and Chicago hold one. | p1.1, o-ces U1 |
| 1.2 | Releases that are separate years or cycles (more than one current release) aren't revisions: no "it replaces X", no "(current)" on each, no "releases the data several times, correcting it", and "Each release is a data year". | p1.1, p2.8, b7, r-hints 7, o-ces 1 |
| 1.3 | `data_waves`: the converted file holds only some waves (Chicago 2024). Home and release pages say so, with the row count. | p3.1, p3.2 |
| 1.4 | A single release: About's checks and rules sentences that only apply across releases; About's releases section should say what the release is. | g17, g9, g-atus A5 |
| 1.5 | Optional `note` on a release (the publisher's list of changes in this version, quoted). Schema, STANDARD, release page. | o-anes 7 |
| 1.6 | "converts X's data files for 2024" names only the latest release when several are current. | p2 |
| 1.7 | The CES's cumulative file is built from the yearly files (`derived_from` links), not the release after 2024. | o-ces 2–5 |
| 1.8 | Panel: the person-round file is reshaped ("same rows, same order" is wrong); a wave outside `dimensions.wave.values` (NLS's XRND) isn't a survey year; Using has nothing on the panel. | g1, g2, g4 |

## 2. Examples

| # | Item | Asked by |
|---|---|---|
| 2.1 | Use `design.weights[0]` as declared; weights given as objects (`{name, waves, note}`) print as Python dicts, and every weight with its waves belongs in the command. | o-anes 4, g-atus A1, A7 |
| 2.2 | When the release declares no table key and has a wave column, the key includes the wave column (ANES VCF0004, VCF0006). | o-anes 4 |
| 2.3 | Include strata and PSU when the design has both. | b2, r2, y1, y13 |
| 2.4 | A table whose design is in another table (`design.table`): say where the weight is and how to join. | y1 |
| 2.5 | "Make an extract" chooses poor examples (only the ID; two metro codes; `--missing dk=… refused=…` on numeric columns or kinds the dataset doesn't use). | g3, g-atus A2, y8, b16 |
| 2.6 | Combine example: a release column, the strata and PSU, and a sentence on pooling weights (the publisher's guidance, see each release's design note). | y2, r1, y18 |
| 2.7 | Link example: the from-file's full key and its weight; `one_to_one` when both keys are equal; what `validate` does and doesn't catch. | g11, p4.2, g-atus A10, y19 |
| 2.8 | Shell quoting for names with `!` and other special characters. | g12 |
| 2.9 | A variable's imputation flag or target, and the full key, in "Get the data" (done in v0.2.6); IDs taken from the key, not the first identifier (MEPS DUID). | y13 |

## 3. Terms, notice, citation

| # | Item | Asked by |
|---|---|---|
| 3.1 | "must carry X's notice" only when the publisher requires one (Allen, 2026-11-29). New `terms.notice_required` (default true); when false, "X asks users to credit it as the source:". | y-G2, r3, b1 (retracted for CDC), p4.4, o-ces 7, y-meps |
| 3.2 | `citation_note`: what the citation is ("NHTSA's suggested citation for its FARS manual; it gives none for the data files"). | p1.4, r-hints 6 |
| 3.3 | The footer's "Terms of use" link and home's "The About page summarizes X's terms" when the publisher states none. | g15, p2.6 |

## 4. Wording

| # | Item | Asked by |
|---|---|---|
| 4.1 | Survey words on administrative and portal data: "response codes", "question text", "answers", weights where there are none, "don't know" vs "inapplicable" where those kinds aren't used. | p1.3, p4.6 |
| 4.2 | The publisher doubled: "ANES's ANES CDF", "CES's CES 2024 Guide", "The FARS's releases". | o1, o3, o-ces 6, p1.5 |
| 4.3 | "per file" and "data files" for one file; "20–377 variables per file" for two. | o2, g18, g-atus A6 |
| 4.4 | Table labels lowercased at the start ("chicago Police Department"). | p3.4 |
| 4.5 | "whole sample" column heading; "✓ means asked on that form" without forms or for recode-filled years. | p3.5, g-atus A9, o5, o-ces 6 |
| 4.6 | Footer and pages: "a source confirms" when the evidence is our own tabulation; the footer still says "corrected/proposed correction"; raw `not_filed`. | o9, o-anes 1, o8 |
| 4.7 | Corrections' Original and Corrected print Python lists. | o8 |
| 4.8 | The implied-decimal example (255212) on a variable with a different scale. | b3 |
| 4.9 | "A weight; a survey weight". | g10 |
| 4.10 | Group kinds as link text ("other", "sections"). | g8, r-nsduh 2 |
| 4.11 | Identifier ranges grouped with commas; documented-bounds sentence on every documented range; observed ranges labeled as observed. | p2.4, g14, r7 |
| 4.12 | "without changing their values" / "nothing is lost or changed" / "The same values" with missing codes moved; "(see the note on the data file above)" pointing at an unrelated note; "same rows" for a reshaped file. | p2.7, g13, r4, o-anes 3, g1 |
| 4.13 | `__code` example names a weight. | o-anes 5 |
| 4.14 | "Notes beyond X's documentation" for notes that quote the publisher. | p2.1, y7 |
| 4.15 | A link note is invisible in the changes table ("nothing in the documentation" with a note). | y4 |
| 4.16 | "Extensions" as raw JSON. | r1, b9 |
| 4.17 | Code history's raw rule token. | b10 |
| 4.18 | "one file format, the same for every release". | b22 |
| 4.19 | Recodes: the comparison covers the recode's own documentation, not its inputs. | b13, b23 |
| 4.20 | "connects each release to the next" where a variable skips releases; release counts with gaps ("2020 to 2024 (3)"). | b24, b21 |
| 4.21 | Created variables with question text: "Definition", not "Question". | g5 |
| 4.22 | "Make an extract: name the release, the data file, ..." with one file. | r8 |
| 4.23 | "make download ... fetches the rest" when every source is manual; the checksum sentence when a source has no `convert`; `--accept-terms` with no terms stated. | p1.5, g-atus A3, A8, A13 |
| 4.24 | Code-list sentence "the rest are this variable's own" when it has none; categorical variables with no values listed. | p4.1, p4.3 |
| 4.25 | A CSV loses types: name the text columns. | p4.5 |
| 4.26 | Provenance rows with the same origin, folded. | g-atus A4 |
| 4.27 | Code table: label and column run together. | g-atus A11 |
| 4.28 | A hand origin's note isn't printed. | y17 |
| 4.29 | Several flag_for targets: one row; record-level imputation status. | y11, y14 |
| 4.30 | Scope "selected variables" when whole files or every column are taken. | y-G1, p3.3 |

## 5. Counts and comparisons

| # | Item | Asked by |
|---|---|---|
| 5.1 | Release page footnote: "the rest of the N rows" uses the last variable's count. | y5, r5, b6, b25 |
| 5.2 | Missing-values table on Using: codes with several types; all codes or "and N more"; a codes column. | o-anes 2, p2.2, y16, g-atus A12 |
| 5.3 | Codes with several missing types: the codes table offers one `--missing` key; the summary line groups by code, not kind. | p2.3, o-anes 10, r-hints 3 |
| 5.4 | Changes page weight and design paragraph: check links (case-insensitive) before "doesn't connect them"; list every weight. | y3, y10, r3, o-ces 3 |
| 5.5 | Codes added or dropped with no cases on either side. | y6, y15 |
| 5.6 | Universe compared where one release gives none; universe wording-only differences. | r-hints 5, b19, y20 |
| 5.7 | Release list year counts ignore corrections (VCF0006 32 → 33). | o-anes 7 |
| 5.8 | Changes page counts link pairs as variables. | o-ces 3 |
| 5.9 | Same name not connected: say why (which attributes differ) on changes pages, release pages and "Other releases"; lineage spans that count an earlier name. | b8, b11, b17, b18, b20 |
| 5.10 | Availability by geography (BRFSS states): no total, columns "geography 1". | b4, b5, b14 |
| 5.11 | Sources: size and SHA-256 for every pinned source. | b15 |
| 5.12 | A valid range beside a labeled top code just outside it (ANES 0–96, 97 = "97-100 Degrees"). | o-anes 8 |

## 6. Library

| # | Item | Asked by |
|---|---|---|
| 6.1 | C2 fails on design weights with `waves`. | y-pulse |
| 6.2 | The extract trims a valid all-whitespace code (HINTS APP_REGION " "). | r-hints 2 |
| 6.3 | `--missing` with a code that has several types: which wins. | p2.3, o-anes 10 |

## Deferred, with reasons

- Per-variable weights (MEPS SAQ items, NHANES WTPH2YR): needs a design field; design notes carry it for now.
- Dated data observations on a record in a one-release repo (NLSY97 CV_INCOME_FAMILY 2019): needs a field; briefs carry them.
- A field for comment codes on a measurement (NHANES BMIWT): description for now.
- Each round's reference number on NLSY97 variable pages (g6): dataset-specific.
- The count of the publisher's whole file ("ANES's file has 1,030 columns"): needs a field.

## Status at v0.2.7 (2026-11-29)

**Done:** 1.1, 1.2, 1.3, 1.5, 1.6, 1.8 (the reshaped file; not yet XRND or a panel section on Using), 2.1–2.9, 3.1–3.3, 4.1–4.18, 4.20, 4.21, 4.22, 4.23 (not `--accept-terms`), 4.24, 4.29, 4.30, 5.1, 5.2, 5.3, 5.4, 5.6 (wording-only universes), 5.10, 5.11, 6.1 and 6.2 (blue), 6.3 (the pages state the extract's rule: a code with several kinds is replaced only when every kind is given the same value). Also found while checking the built pages: corrections printed raw values with an author string ("Claude (PublicDataToolkit Task N)") on pdt-nsfg, pdt-ncvs and pdt-anes-cdf pages; pdt-nsfg's rule links carried the rule's comparison as a note (moved to the origin, pdt-nsfg 05238a4).

**For v0.2.8:** 1.4 (single release on About), 1.7 (the CES cumulative file as built from the yearly files), 1.8's XRND and a panel section, 4.19, 4.25–4.28, 5.5, 5.7, 5.8, 5.9, 5.12, `--accept-terms` with no terms stated, and red's 38 HINTS universe changes (to recheck on v0.2.7).

**v0.2.8 in progress (2026-11-29):** blue owns lib/pdt/site.py on branch v028-blue for 5.9, 4.19, 4.20's release counts, 5.5, and blue's 30 (named geography in the availability summary) and 31 (YRBS home page wording). Main doesn't edit site.py until blue hands it back.

**For v0.2.8, main, after blue's branch (purple's batch 5, 2026-11-29):** two releases named as a pair ("2017 and 2024"), not a span; "Answer scale" on a derived flag; the INJ_SEV example gives both kinds of a code the same text; About's terms heading says "documentation" when the summary quotes only documentation; Using's "nothing is lost or changed" limited to the variables covered; Link the files: rows with no match (FARS VEH_NO 0) and a left join; the combine example puts no text into numeric columns; a caution beside a Years table when the dataset carries one, and a partial last wave; a code list's label rule shown as its origin; About's basis and "doesn't distribute" read as one sentence; "divides implied decimals" only when a variable has them. Also: green's N1 (design.table per variable) and red's citation heading went to blue.

**For v0.2.8, main (green's NLSY97 pass 2, 2026-11-29):** G11 again: Link the files' example uses the from-file's full key and weight, and for NLSY97 the worked join is the design join (VSTRAT, VPSU from person onto person_year); G6: "Switching from your own code" says a reshaped file can't take wide-file code unchanged (names and rounds); P4: a code whose label differs by wave (RNI 92, 93, 80, 98) shows its counts by wave or says the pooled count spans labels; P5: say which describes the converted file (the __code column) and which an extract (--codes); P6: "Text in <waves>" rather than "Wording N" under Definition; P7: the fold leaves "Valid range too." and a "Codes and labels" row for an ID with no codes; G16: the plain word for not_asked covers a missed round or interview.

## Status at v0.2.8 (2026-11-29)

**Done (blue):** 5.9 same-name reasons, 4.19 recode inputs, 4.20 release counts with gaps, 5.5 zero-case codes, geography summary, YRBS home wording, green's N1 (design variables split between a file and design.table), the "Suggested citation" heading.
**Done (main):** the link example (full key, weight, one_to_one, unmatched rows, overlap); a code's shared kinds get one text in examples; no missing texts for a numeric combine; case-variant names renamed in the combine example; replicate weights on Using, from any level of the design; notes on connections in Check before combining; the row-order pointer; reshaped files in Switching; the converted file's codes column vs an extract's --codes; "Text in <waves>" for computed variables; not_asked's plain meaning; About's rule and check wording for one release; waves outside the declared values (XRND); corrections from every release on a variable's page; weights' waves in short; two releases named as a pair; "divides implied decimals" only where a variable has them; a weight's own page uses it; no value table for float ranges; code-list origins in full; hyphen-only text differences; "What X says about using its data"; changes pages count variables, not link pairs; what --accept-terms means.
**For v0.2.9:** the CES cumulative file as built from the yearly files (1.7) and the redirect stub; per-variable weights (SAQ, WTPH2YR; needs a design field); counts by wave for a code whose label changes (NLSY97 RNI); a relabeled code beside an added one (HINTS HHInc) in Check first; release-list years after corrections (5.7); a caution beside a Years table and a partial last wave (Chicago); naming text columns for CSV; folding provenance rows (P7, A4); the codes-table separator (A11); positive-weight counts; codes the publisher lists only when they occur, reported as added or dropped; continuous values listed as codes.

**v0.2.9 in progress (2026-11-29):** blue owns lib/pdt/site.py on branch v029-blue for P4, HHInc, 5.7, text columns, folding provenance rows, the codes-table separator, codes listed only when they occur, and Chicago's caution and partial wave. Main keeps the schema items (per-variable weights) and the CES cumulative file, after blue's branch.

**For v0.2.9, main (purple's batch 6, 2026-11-30, low):** example commands include the variables a link note names (ROLLOVER's BODY_TYP, DRINKING's PER_TYP); a labeled value just outside the valid range (FARS AGE 0, "Less than One Year") named beside the range, as with ANES's 97 (5.12); Link the files: C12 checks only the rows that meet a conditional reference's condition.

**For v0.2.9 (yellow, 2026-11-30):** "converts selected files, each taken whole from the NHANES releases" needs a comma after "whole".

**For v0.2.9 (red's third passes, 2026-11-30):** the NSDUH stacking example states the publisher's divide-by-years rule and that a later release recoded the strata; the "data revised … from its release notes" heading follows the link's origin (a judgment isn't the publisher's notes); the replicate command includes the full-sample weight (PERSON_FINWT0); a `--missing` example maps only the codes whose kinds it names (HINTS -6); derived and imputed variables marked as such (IRAMDEYR, IncomeRanges_IMP); group sizes count variables, not release records; "each variable has a __code column" only where it has missing codes; "New in X" leaves out variables left unlinked on purpose (IDs, strata); typo-only relabels and continuous values aren't code changes.

## Status at v0.2.9 (2026-11-30)

**Done (blue):** P4 (counts by wave for a code whose label changes), codes relabeled as others were added (Check first, ranked with renumbering), release years from corrected records (5.7), text columns named for CSV readers, folded provenance rows (P7, A4), the codes-table column (A11), codes listed only when they occur aren't added or dropped, the Years table's caution and partial waves, the "module" group kind, a history chosen by the releases its names cover (BRFSS ALCDAY4).
**Done (main):** `dimensions.wave.caution` and a release's `partial_waves` in the schema and STANDARD; the NHANES comma; C12's wording for conditional connections; group sizes count variables; "data revised" says whose judgment; the __code sentence only for variables with missing codes; the replicate command includes the full-sample weight; labeled values outside the valid range named beside it.
**For v0.3** (the refactor proposed in task-81.md): per-variable weights; the CES cumulative file as built from the yearly files and its redirect stub; the variables a link note names in examples; stacking examples that state the publisher's pooling rule; derived and imputed variables marked; "New in X" without IDs and strata left unlinked on purpose; typo-only relabels and continuous values not counted as code changes; positive-weight counts; a link note's evidence. From PISA (orange, 2026-11-30): a rescaled link (ESCS) shown as "nothing in the documentation … OECD says so"; the index's "must carry this notice" applied to data as well as adapted text; "."-only label changes listed under Check before combining; "✓ means asked on that form" on weights, IDs and indices; examples without CNT and the replicate weights; the plural "plausible_valuess".
