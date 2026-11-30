<!-- Briefs for pdt-cps-asec's site (Task 80, third dataset), written on 2026-11-29 from pdt-cps-asec's records,
dataset.yaml, sources.yaml, build/slice.yaml and its converted 2025 files, without reading the current pages. The
NSFG pages (site_drafts/nsfg_*.md) set the generic structure for a dataset with one release per year and separate
files; this file records what a CPS ASEC reader needs that differs.
Built into lib/pdt/site.py and lib/pdt/extract.py on 2026-11-29. Differences from these briefs: the short name is
"Census" ("Census Bureau" read as "from Census Bureau"); a variable without a question says "who is included" and
"valid values" (weights, IDs, flags, recodes), on every site; changes pages exist only for year pairs where the
comparison finds a change (2019 → 2020 and 2021 → 2022), and drop the "Name in" column when no name differs; the
missing-values table lists Census's codes (shown when a dataset has few distinct missing codes); a reference can
carry a `description` (schema, STANDARD §2.1), used for PEPAR1 and PEPAR2. -->

# The CPS ASEC reader

An economist, demographer, policy analyst or student working on income, poverty, work or living arrangements, usually
in Stata, R or Python, often stacking several ASEC years. Many have used IPUMS-CPS. Their questions:

- Which ASEC year has income for which calendar year?
- How do I put household, family and person variables on one row?
- Which weight goes with which file, and why are the weights so large?
- Which values did Census fill in (allocate) rather than collect?
- Can I compare these years? (The 2019 processing change; a few variables changed codes.)
- What does code 0 or -1 mean here: an answer, or not in universe?

How the CPS ASEC differs from the NSFG and the GSS, for the site:

| | NSFG | GSS | CPS ASEC |
|---|---|---|---|
| A release | a survey cycle | a revision of one cumulative file | one ASEC year (2019–2025 here) |
| Files per release | female, male, pregnancy | one | household, family, person: a hierarchy |
| How files connect | pregnancy → female respondent | (none) | family → household; person → household and family; person → parent's row in the same file |
| Reference period | the interview | the interview | income and work: the calendar year before the ASEC year |
| Variables | selected | all 6,943 | selected: 32, and the allocation flags of 9 of them |
| Missing values | numeric codes | Stata extended missing | "not in universe" codes (0 or -1, depending on the variable); noninterviewed households |
| Special | | ballots | weights with two implied decimals; allocation flags; 160 replicate weights (not included) |

Facts checked in the 2025 files (2026-11-29): 88,932 household rows, of which 33,170 are noninterviewed households
(H_NUMPER coded "Noninterview household", household weight 0, no family or person rows); 64,529 family rows;
142,125 person rows. MARSUPWT sums to 33.8 billion as stored, 338 million after dividing by 100; HSUP_WGT to 135
million households after dividing.

Words for this reader: *ASEC year* and *income year* (never one for the other), *household, family and person files*
(Census's own record types), *not in universe* (Census's NIU), *allocated* (Census's word for imputed), *weight*.

---

# Home page

**Brief.** Reader: as above. Problem: "Is this worth using instead of Census's CSV files, IPUMS, or my own code?"
After reading, they can say what pdt-cps-asec covers (a selection of variables, 2019–2025), what it does (codes,
universes, links between files, changes between years, checked conversion), and what stays theirs. Order: the work
→ what it does → the scope → what stays with you → what the ASEC is (and the income year) → start here → releases →
changes → corrections → source and terms. Leave out: replicate-weight formulas; the 2014 redesign (before the scope).

The generic page does this once `scope` and `publisher.short_name` are set. The CPS-specific fact on it: "income,
poverty and work experience refer to the calendar year before the ASEC year", from the wave note.

# Release page (2025, person file)

**Brief.** Reader: has Census's 2025 CSV files. Problem: "Is this my file, how does it connect to the other two, and
which weight do I use?" Order: what the page is → facts (release, file, rows, key, connects to, weight and design,
changes, corrections) → variables → Census's files → pdt's file. The CPS-specific facts:

- **Connects to,** said with the column names on both sides: "Each row belongs to the household whose H_SEQ equals
  this row's PH_SEQ"; "PEPAR1, when it is 1–16, is the A_LINENO of the person's first parent, in the same household".
  The current wording ("with the same PH_SEQ") is wrong when the names differ.
- **Weight and design:** the file's weight; two implied decimals (an extract divides); no strata or PSU in the
  public file; replicate weights published by Census, not included.
- **Household file only:** noninterviewed households are rows here, with weight 0 and no family or person rows.

# Variable page (MARSUPWT, A_AGE, AXAGE)

**Brief.** Reader: has a variable name. Problem: "What is it, who is in its universe, how is it coded, can I compare
it across years, and was it imputed?" CPS-specific facts:

- **Implied decimals** (MARSUPWT): "Stored without its decimal point: 255212 means 2552.12. An extract divides by 100;
  `--original` keeps Census's number."
- **Allocation flag** (A_AGE): "Census filled in some values; AXAGE says which." On the flag's page: "The allocation
  flag for A_AGE."
- **Universe** (Census's): shown as "Who is included", as the NSFG shows its universe.

# Using page

Generic, as reviewed on the NSFG, plus:

- **Link the files** (new, for any dataset whose files reference each other): which columns match, with a short
  Python example that merges person and household extracts.
- **Weights:** two implied decimals; what an extract does.
- **Allocated values:** what an allocation flag is, and that pdt keeps allocated values as answers.
- **Combine releases** keeps its generic text; the income-year point goes in its first paragraph.

# dataset.yaml inputs to fix

- `publisher.short_name: Census Bureau`.
- `terms.summary` names a person and mixes the decision with what the sources say: split into `summary` (what Census
  asks: Title 13 obligations, the credit) and `basis` (federal works, 17 U.S.C. 105), keeping the 2026-11-19 review.
- `scope`: the selection, so the pages say pdt covers selected variables.
- `citation`: Census's form has `<year>` and `<date>` placeholders; make them readable fill-ins.
- `design.note`: drop "not in this slice"; say what the reader needs.
- Household table `description`: the noninterviewed households.

---

# Calibration review's findings, verified (Task 81, red, 2026-11-29)

Checked against the converted and raw files (2019–2025) and cpsmar25.pdf. Applied in pdt-cps-asec f7c746a; `pdt check` 0 failures, every file's round trip exact.

| Finding | Verified | Applied |
|---|---|---|
| Households interviewed for the basic CPS but not the ASEC (about 8,700 in 2025) | Yes: cpsmar25.pdf, Appendix H, Table 1 gives 8,700 to 12,500 a year (2025 back to 2019). They're in the file as interviewed households; their people have FL_665 = 2 ("Some supplement response but not enough for interview"): 24,383 people in 9,210 households in 2025, 35,551 in 13,197 in 2019. Supplement-item flags mark them 9, "Full record imputation (FL_665 ≠ 1)" (I_HRSWK) | FL_665 added to the slice; each year's person-file description gives Census's count and the data's |
| Replicate-weight join (PPPOS vs. P_SEQ) | Yes: every year's asec_csv_repwgt file is keyed by h_seq and PPPOS (41–56); P_SEQ = PPPOS − 40 in every year, so a join on P_SEQ matches nothing, and on PPPOS all 142,125 (2025). pwwgt0 = MARSUPWT / 100 | PPPOS added; person design notes say how to join and that the replicate file has no implied decimals |
| Top coding and swapping of income totals | Partly: the "Data Disclosure Avoidance Techniques" chapter swaps (rank proximity) and rounds income components above thresholds; its tables list components, not PTOTVAL, PEARNVAL, HTOTVAL or FTOTVAL | Person descriptions say so, without claiming how the totals are affected |
| 2023 disclosure-avoidance changes | Yes: phased in from May 2023, complete April 2024: geographic synthesis of substate codes, and rounding and a dynamic top code for hourly and weekly earnings | 2023–2025 person descriptions say so, and that none of the slice's variables is among those listed (GESTFIPS is a state, not substate) |
| Vintage 2024 controls | Not checked: the comparison can't show weighting controls, and cpsmar25.pdf's statement about them wasn't located | Declined (nothing claimed) |
| FTYPE = 3 | Yes: the dictionary's FPOVCUT entry says "If FTYPE = 3 then value comes from primary family"; in 2025 FPOVCUT equals the primary family's for all 2,050 related subfamilies, while FTOTVAL and FPERSONS are the subfamily's own. The build's parser glued that note to the label | FTYPE added; family descriptions explain it; the parser now records a note under a label as `notes` (FPOVCUT's label is the label again) |
| PEPAR1/2 -1 | Yes: -1 "No Parent 1 present" is an answer, not missing (kept valid), but the range included it; the dictionary labels 1 and 16 "Min Value" and "Max Value" | Range 1–16 when the dictionary gives Min and Max; -1 a labeled value outside it |
| Military members | Yes: the overview says Armed Forces members are included when a civilian adult lives in the household, and aren't asked the monthly labor force questions (476 in the 2025 file, its table of counts) | Person descriptions say so |
| The citation is the repository's | Yes: Census's citation guidance recommends citing; no citation string for the ASEC files was found | The citation line says Census gives none, then an example |
| Pooled weights and overlapping samples in the combine example | Not in this batch (the Using page is the generator's) | Left to main |

Also: label whitespace from the PDF collapsed (PPPOS's label).
