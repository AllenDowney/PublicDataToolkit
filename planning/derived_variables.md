# Derived variables

A design for review (Task 83, tier 3; Task 85's open items; pdt-nsfg issues #4 and #6). No code until Allen has read it.

## Why

Three tests and one client now point at the same gap. After the concepts and the decimal fixes, a client still builds a few things by hand from NCHS's variables, release by release:
- the discovery test;
- research runs A and B;
- MarriageNSFG's refactor.

| What | How each release has it | Who built it by hand |
|---|---|---|
| Dates whose month is unknown | 1988 writes 90000 + the century month (QDICMO's labels say so: "1988 (Month unknown)"); 1982 seems to write 9000 + the century month, undocumented | every run, and MarriageNSFG (`_decode_month_unknown`); issue #6 |
| 1988's first-marriage date | F19M1MO, except for a woman still in her first marriage, whose date is in F15MO | runs A and B, MarriageNSFG; issue #4 |
| Ever married | 1982: FMARITAL ≠ 6 ("Never formally married"); 1988 and 1995: FMARNO > 0; 2002 on: EVRMARRY | every run, MarriageNSFG |
| How the first marriage ended | 1982 F18_1: 3 death, 4 divorce, 5 separation. 1988 F23M1: 1 death, 2 divorce, 3 separation. 1995 on MAREND01: 1 divorced, 2 separated, 3 widowed | MarriageNSFG ("the marend01 orderings"); issue #4 |

None of these is a concept: the values need a transformation, not just a different variable per release. Each is reusable knowledge about the survey, so the dataset repo should own it. The researcher still decides whether to use it (the principle in [`client_access.md`](client_access.md): PDT owns the operation, not the decision).

## What a derived variable is

A variable the repository computes from the publisher's variables in the same release, by a written recipe, labeled as the repository's:

- **Its name** ends with the dataset's declared suffix (`naming.derived_suffix`; Allen's decision, Task 83), so it can never be mistaken for a publisher's name: `FMARITAL` is NCHS's, `EVRMARRY_PDT` is ours.
- **Its record** is a full variable record (label, values, valid range, missing codes), so the site, the search index and `load` treat it like any variable. It also carries `derived: {recipe, inputs, origin, evidence, note}`. The record lives apart from the source records (STANDARD rule 6): `metadata/releases/<release>/<table>/derived_variables.jsonl`, beside `variables.jsonl`.
- **Its values** are computed by `make data` and stored in the release's common-format file, as their own columns. `load` and `extract` read them like any column. The data release ships them, so a client never runs recipe code.
- **Its lineage:** derived variables with one name in several releases are linked by the same rules as any variable, so `load(..., ["EVRMARRY_PDT"])` stacks every release.
- **Concepts can use them.** A concept's member in a release can be a derived variable. `interview_date` in 1988 would then be QDICMO decoded, not the raw codes. That fixes the units today's concepts only warn about in their notes.

## Recipes: a small vocabulary, not code

The values must be computable and checkable without running a dataset repo's own Python on a client's machine. So a recipe is data, from a short list of operations the library implements (`pdt.derive`):

| Operation | Does | Used for |
|---|---|---|
| `copy` | one input as is | a concept member that needs only a new name |
| `subtract_above` | where the input is at least `threshold`, subtract `offset` | month-unknown dates: 90000 + cm → cm |
| `coalesce` | the first input with a valid value, each optionally `when` a condition holds | 1988's first-marriage date: F19M1MO, else F15MO when FMARNO = 1 |
| `recode` | a code map from the input's codes to the derived variable's, with labels | how the first marriage ended, on one code set |
| `compare` | a condition (`!=`, `>`, `in`, ...) as a 0/1 value, null where the input is null | ever married: FMARITAL ≠ 6, FMARNO > 0 |
| `flag` | 1 where a condition held in another operation, 0 elsewhere | whether a decoded date's month was unknown |

A condition (`when`) compares one input to a value. Operations compose in order. Missing codes in the inputs stay missing, typed as in the input, unless the recipe says otherwise.

Anything the vocabulary can't express stays out of the repository: it's either an analysis choice for the client, or a case to extend the vocabulary deliberately.

## Origin and evidence

Each derived variable records where its rule comes from, like any fact:
- **publisher** when NCHS's documentation states the rule. QDICMO's labels state the 90000 convention, and the F18_1, F23M1 and MAREND01 labels state what each code means;
- **hand** (author, date), with the evidence, when it's a judgment. Applying the 90000 rule to 1988's other dates is a judgment by analogy, and 1982's +9000 rests on the data alone (21 birth dates, one interview date).

The page of a derived variable says first that it's the repository's, gives the recipe in words, and links its inputs. Their pages link back. `load`'s report lists it as a transform (`derived`), with the recipe.

## Checks

`pdt check` gains:
- **C1:** the recipe validates against the vocabulary.
- **C2:** inputs exist in the release, and the name has the declared suffix.
- **A data check (C3–C5):** the stored column equals the recipe recomputed from the stored inputs, row for row. The common format's round trip against the publisher's file doesn't apply to derived columns; this check replaces it.

## The first set, for pdt-nsfg

| Derived variable | Releases | Recipe | Origin |
|---|---|---|---|
| `QDICMO_PDT`, `A_3_PDT`, `F15MO_PDT`, `F19M1MO_PDT`, `F26M1MO_PDT`, `F27M1MO_PDT` | 1988 | `subtract_above` 90000 by 90000, and a `..._MONTH_UNKNOWN_PDT` flag | QDICMO: publisher (its labels); the others: hand, by analogy |
| `CMBIRTH_PDT`, `R7_CM_PDT`, `FMAR1MO_PDT`, `F21_1CM_PDT`, `F22_1CM_PDT` | 1982 | `subtract_above` 9000 by 9000, and the flag | hand: the data only; the note says NCHS doesn't document it |
| `FIRST_MARRIAGE_CM_PDT` | 1988 | `coalesce`: F19M1MO_PDT, else F15MO_PDT when FMARNO = 1 | hand: the labels ("Date of first marriage", "Date of current/only marriage") and the counts (issue #1) |
| `EVRMARRY_PDT` | all ten | 1982: `compare` FMARITAL ≠ 6; 1988, 1995: FMARNO > 0; 2002 on: `copy` EVRMARRY | 1982–1995: hand, from the labels; 2002 on: publisher |
| `MAREND01_PDT` | 1982–2022-2023 | `recode` F18_1 {4→1, 5→2, 3→3}, F23M1 {2→1, 3→2, 1→3}, MAREND01 as is: 1 divorced or annulled, 2 separated, 3 widowed | publisher: each release's labels |

The concepts then point at these. In 1988, `interview_date` and `birth_date` become QDICMO_PDT and A_3_PDT. In 1982 they become R7_CM_PDT and CMBIRTH_PDT. `first_marriage_date` gains 1988 (FIRST_MARRIAGE_CM_PDT), and its 1982 member becomes FMAR1MO_PDT. That answers issue #6 and the derived half of #4. The other half, concepts for the divorce and separation dates, uses the decoded dates in the same way.

## What this doesn't do

- **No imputation.** A decoded month-unknown date keeps NCHS's assigned month, and the flag says it was unknown. Drawing a month, or using mid-year, is the client's choice.
- **No pooled or cross-release derivations.** A derived variable comes from one release's inputs.
- **No analysis choices.** For example, MarriageNSFG's FMARITAL remap and its treatment of informal marriages stay in the client.

## Related, not part of this design

MarriageNSFG wants two male variables (TIMESMAR, EVRCHILN) both plain and with inapplicable as 0, in one request. `missing_by` is keyed by name, so one request can't give both. A request like `"EVRCHILN as EVRCHILN_0"` with its own `missing_by` would. Neither variable ever answers 0, so MarriageNSFG works around it for now. A later `load` change, if more clients need it.

## Phases

1. **Library:** the schema, `pdt.derive`, `make data` computing derived columns, the checks, and `load`'s and the site's labels. Tests on fixtures. A minor version.
2. **pdt-nsfg:** the first set above; concepts updated; a new data release; issues #4 (derived half) and #6 closed.
3. **MarriageNSFG:** its refactor can drop `_decode_month_unknown`, the 1988 coalesce and the per-release ever-married and marriage-end code. The expected result is no change in its cohort tables. That's the test.

## Questions for Allen

1. **The suffix:** `_PDT` (unmistakable, and says whose it is), or `_H` (shorter, as in the Task 83 example)?
2. **Storage:** compute at `make data` and ship the values in the data release (this design), or compute in `load` from the recipe at read time (no data release needed for a new derived variable, but every client recomputes)?
3. **The 1982 +9000 dates:** decode them by hand judgment from the data alone, as the table says, or leave 1982 raw until NCHS's documentation is found?
