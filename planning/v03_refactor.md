# The v0.3 refactor: declare, model, snapshot

A design for review (Task 82). No code until Allen has read it.

## Why

Task 81 rewrote 18 dataset sites in three generator batches (v0.2.7, v0.2.8, v0.2.9), about 150 changes to `lib/pdt/site.py`. Most of them weren't wording. They were the generator guessing at something `dataset.yaml` doesn't say, and guessing wrong for a new kind of dataset:

| What the generator guesses | How | Where it went wrong |
|---|---|---|
| What a release is | `waves_in_file` (39 uses), `revised_releases` (7), from wave columns and statuses | FARS's years read as revisions ("use the latest"); CES's cumulative file read as the release after 2024 |
| What a variable is | `is_asked`, `survey`, `measure`, `variable_type` | weights "who was asked"; FARS "response codes"; ALCDAY4 "a count"; PERLIS "who was asked" |
| Where design variables live, and which variables a weight covers | `design.table` for all of them; the file's first weight | NLSY97's weight sent to the person file; MEPS SAQ items given the person weight |
| A file's shape | `source_columns` with several entries | NLSY97's reshaped file called "the same rows, in the same order" |

The fixes that lasted were the ones that added a declared field: `scope_unit`, `terms.notice_required`, `citation_note`, a release's `note`, `dimensions.wave.caution`, `partial_waves`. That's the pattern to follow.

Two more costs showed up:

- **Facts and prose are tangled.** `site.py` is 4,330 lines in 146 functions; `using` is 461 lines, `variable_page` 368, `release_page` 332. Each computes facts and writes sentences in the same expressions, so a fact (which weight, which key) is computed separately on each page, and the three places that build extract commands drifted apart until v0.2.7 joined them.
- **Regressions are caught by hand.** Each batch, main built all 19 sites twice and read summarized diffs. It worked, but it's slow, and a change that's correct for one dataset can still slip through on another.

## Goals

1. A new kind of dataset needs fields in its `dataset.yaml`, not changes to the generator.
2. Each fact a page states is computed once, in one place, and tested directly.
3. A change to the pages shows up as a reviewed diff in `pytest`, not as a hand comparison.
4. The pages don't change in the refactor itself (phase 1 reproduces v0.2.9 exactly).

Not goals: new page content, a new site design, or a templating dependency.

## Part 1: declare instead of infer

New optional fields in `dataset.yaml` (schema and STANDARD §2.1). Each has a fallback: where a field is absent, the generator infers as it does now, and `pdt check` reports, as a warning, which values were inferred. Sites migrate one at a time, and the warnings show what's left.

| Field | Values | Replaces |
|---|---|---|
| `releases[].kind` | `revision` (supersedes an earlier release of the same data: GSS Release 3a), `wave` (one survey year or cycle: NSFG, CPS ASEC, FARS), `cumulative` (holds many waves: GSS, ANES, ATUS), `compiled` (built from other releases, with `built_from: [ids]`: CES cumulative) | `waves_in_file`, `revised_releases`, the CES workaround |
| `releases[].supersedes` | a release id | statuses read as revisions |
| variable `role` (in records, set by each build) | `answer`, `derived`, `weight`, `design`, `identifier`, `flag`, `administrative`, `observed` (administrative records: FARS, Chicago) | `is_asked`, `survey`, guesses from `measure` and `variable_type` |
| `design.weights[].applies_to` | variable names or group ids | the first weight for every variable (MEPS SAQWT24F, NHANES WTPH2YR) |
| `design.strata`, `design.psu`, each with an optional `table` | per variable, not per design | `design.table` read for all of them (NLSY97) |
| `tables[].shape` | `as_published` (default), `long_from_wide` (with the wave column) | `source_columns` counted |
| `kind` (dataset) | already exists: `survey`, `administrative`, `portal` | used inconsistently; the role field takes over most uses |

`role` is the largest change: it goes in each variable record, so each dataset's build sets it (most builds already know: weights and IDs come from `design` and keys, derived variables from the publisher's naming, flags from `flag_for`). STANDARD gets a short table of what each role means on the pages.

## Part 2: a site model, separate from the prose

A new module, `lib/pdt/sitemodel.py`, computes every fact the pages state, as plain data, once per build:

- `DatasetFacts`: publisher names, scope, terms and notice (required or asked), citation and its note, release kinds and their order, the files and how they connect.
- `ReleaseFacts` per release and file: rows and key, the weights and design (each with where it lives and what it covers), the waves held and any partial or cautioned ones, corrections, the links to the releases before and after.
- `VariableFacts` per variable page: role, kind of value, universe and its plain reading, codes with their kinds and what an extract gives, ranges as stored and extracted, labeled values inside and outside them, the lineage with each pair's comparison, notes and their origins, corrections from every release on the page, groups.
- `ChangesFacts` per pair of releases: the pairs, their comparisons and ranks, design changes and whether they're connected, the only-in lists with their reasons.
- `Example`: one function that builds every extract command and Python snippet from the facts (key, weights for the waves, strata and PSU, flags, design in another file, shell quoting, missing-value texts that suit the column). Using, release pages and variable pages all call it.

The page modules (`site_home.py`, `site_about.py`, `site_using.py`, `site_release.py`, `site_variable.py`, `site_changes.py`) hold the prose: small Python functions that take the facts and return HTML, with no computation beyond formatting. Plain Python, no Jinja: the templates are mostly conditional sentences, which read better as code than as template logic, and it avoids a dependency.

Tests on the model check facts without depending on wording: "NLSY97 person_year: weight local, strata and PSU in person, joined on PUBID"; "FARS: releases are waves, none supersedes another"; "MEPS ADNERV42's weight is SAQWT24F".

## Part 3: snapshot tests

A fixture set in `lib/tests/fixtures/sites/`: small copies of the records of six sites, chosen to cover the kinds (no data files; only metadata, which is already public on the sites):

| Site | Covers |
|---|---|
| pdt-nsfg (3 releases, 2 files) | waves, linked files, corrections, rule and hand links |
| pdt-gss (2 releases, 50 variables) | revisions, ballots, groups, code lists |
| pdt-cps-asec (2 releases, 3 files) | hierarchy, implied decimals, flags, notes on links |
| pdt-nlsy97 (1 release, 2 files) | a panel, a reshaped file, design in another file, XRND |
| pdt-fars (2 releases) | administrative records, several missing kinds per code |
| pdt-ces (cumulative + 1 year) | a compiled release, CC0 terms |

`pytest` builds each fixture site and compares 8 to 10 pages per site (home, About, Using, a release page, a changes page, variable pages) with committed text snapshots (HTML reduced to text, as the hand diffs did). A difference fails the test and prints the diff; `pytest --update-snapshots` accepts it. Every change to the pages then goes through review as a snapshot diff.

## Phases

1. **Snapshots, then the model (main).** Capture the snapshots from v0.2.9 first. Then move the fact-computing code into `sitemodel.py` and the prose into the page modules, until every snapshot matches exactly. Nothing a reader sees changes. Release as v0.3.0.
2. **Declared fields (main, then the workers).** Add the fields to the schema and STANDARD, the fallbacks and the check warnings. Each worker adds the fields to its sites' `dataset.yaml` and builds (`role` in each build), regenerates, and reviews the snapshot and page diffs. Release as v0.3.1 when the warnings are gone on every site.
3. **The deferred items (main).** Built on the model: the CES cumulative file as compiled from the yearly files, per-variable weights, the variables a link note names in examples, publishers' pooling rules in stacking examples, derived and imputed variables marked, "New in X" without IDs left unlinked on purpose, typo-only relabels and continuous values not counted as code changes, positive-weight counts, a link note's evidence (planning/generator_batch_027.md, "For v0.3"). Release as v0.3.2.

## Effort and risks

| Phase | Who | Size |
|---|---|---|
| 1 | main | the largest: about 4,000 lines moved, a few long sessions |
| 2 | main for the schema; workers for 18 sites, in parallel | about one Task 81 round |
| 3 | main | about one batch like v0.2.8 |

- **A restructure breaks working pages.** Phase 1 changes no output, and the snapshots prove it. Only after that do pages change, each change reviewed.
- **Snapshots that are too broad get rubber-stamped.** Keep them to about 50 pages, chosen for coverage, and review each diff as text.
- **Fixtures go stale as the sites change.** They're copies on purpose: the tests check the generator, not the live records. A script refreshes them when a site's records change shape.
- **New datasets during the refactor.** None until phase 1 is out; after it, a new dataset starts with the declared fields.

## Decisions (Allen, 2026-11-30)

1. Start later; the design waits for review.
2. Plain Python templates, no Jinja.
3. The six fixture sites as listed: NSFG, GSS, CPS ASEC, NLSY97, FARS and CES.
4. New datasets wait until v0.3.0 is out.

## Phase 2 specification (main, 2026-12-02)

Phase 1 was released as v0.3.0; v0.3.1 and v0.3.2 went to small fixes (Tasks 88, 89). Phase 2 is v0.4.0.

### The fields

| Field | Where | Values | The fallback when absent (today's inference) |
|---|---|---|---|
| `kind` | `releases[]` | `wave` (one survey year or cycle), `cumulative` (several waves in a column), `compiled` (built from other releases) | `cumulative` when the wave column holds several waves in the release; else `wave` |
| `built_from` | `releases[]`, with `compiled` | release ids | none |
| `supersedes` | `releases[]` | a release id | the release after a `superseded` one |
| `shape` | `tables[]` (or a release without tables) | `as_published`, `long_from_wide` | `long_from_wide` when a record has more than one `source_columns` entry |
| `applies_to` | `design.weights[]` | variable names or group ids | every variable takes the first weight |
| `table` (and `key`) | `design.strata`, `design.psu`, each weight | where that design variable lives, when not in this table | `design.table` for any design variable this table has no record of |
| `role` | each variable record, set by the build | see below | below |

Change from the design: `revision` is not a `kind`. The GSS's Release 3a is a cumulative file that supersedes Release 3, so `kind` (what the release holds) and `supersedes` (which release it replaces) are separate fields.

### Roles

| `role` | Meaning | On the pages | Fallback, in order |
|---|---|---|---|
| `identifier` | identifies a row or a unit | key column | in the table's key, or `measure: identifier` |
| `weight` | a survey or analysis weight | weight | named in the design's weights, or `measure: weight`, or `variable_type: weight` |
| `design` | strata, PSU, replicate weights | design | named in the design's strata, PSU or replicates, or `variable_type: design` |
| `flag` | marks another variable's values (imputation) | "flags …" | `variable_type: imputation_flag` |
| `derived` | defined by this repository (§5.7) | the repository's recipe | `derived` set |
| `recode` | computed by the publisher from other variables | "Text", who is included | `variable_type: recode` or `computed` |
| `answer` | a respondent's answer to a question | "who was asked" | has question text (`has_question`) |
| `observed` | recorded or measured, not asked: administrative records (FARS, Chicago), exam measurements | who is included | `kind` not `survey` |
| `administrative` | paradata, interview details, publisher's bookkeeping | who is included | `variable_type: administrative` |

A record that none of these fit has no inferred role, and the pages treat it as today (not asked).

### The check

C13 (warn): each value that was inferred because its field is absent, counted by field, with up to five examples each. "0 inferred" is the goal for every site.

### Steps

1. Main, toolkit branch v040: the schema fields, STANDARD §2.1 and §4.1 (with the roles table), `SiteModel` methods that read each field and fall back to the inference, the pages switched from the inferences to those methods, and C13. With no fields declared, every snapshot is unchanged. Fact tests for declared values that differ from the inference. Release v0.4.0.
2. Workers, one site each, in parallel (as Task 81): declare the fields in `dataset.yaml`, set `role` in the build, regenerate with v0.4.0, review the page diffs, and bring C13 to 0. Each page that changes is a place the inference was wrong; each is recorded.
3. Phase 2 is done when C13 reports 0 on all 19 sites.

## Phase 3 specification (main, 2026-12-03)

Phase 2 ended as v0.4.2. Phase 3 is the items deferred to "v0.3" in [`generator_batch_027.md`](generator_batch_027.md), plus those held at the end of phase 2. An audit of v0.4.2's code and the 19 built sites (2026-12-03) sorted them.

### Already done

| Item | Done by |
|---|---|
| Per-variable weights (MEPS SAQ items, NHANES WTPH2YR) | `applies_to` (MEPS) and the table's own design (NHANES), v0.4.x |
| A link note's evidence | "Evidence:" with citation, URL and quote, on 358 pages |
| Numbers, dates and times called "the response codes" | v0.4.1: "its values" unless the variable has valid codes |
| NCVS's "file's weight", `role` in provenance, NSFG's first example, STANDARD's weight wording | v0.4.1, v0.4.2 |

### Dropped

- The CES cumulative file's "redirect stub" and "positive-weight counts". Neither note says what was asked, and the audit found nothing that matches. They come back only if someone can say what was meant.

### To do

| # | Item | Where it shows | Change | Site content |
|---|---|---|---|---|
| 1 | A `compiled` release is shown as a release after the last wave ("cumulative is the latest release", a 2024 → cumulative changes page) | CES, about 5 pages | Pages read `kind: compiled` and `built_from`: "built from the 2020, 2022 and 2024 files"; no changes page or "latest" against its inputs | none (declared in phase 2) |
| 2 | Example commands leave out the variables a link note names | FARS ROLLOVER (BODY_TYP), DRINKING (PER_TYP) | A link's optional `see_also: [names]`, added to Get the data | FARS: two links |
| 3 | The combine example doesn't state the publisher's pooling rule | NSDUH (divide by the number of years; strata recoded) and other pooled surveys | Optional `design.pooling`, a short quoted or paraphrased rule, printed in the combine example; today's sentence when absent | NSDUH; others where the publisher states one |
| 4 | Imputed variables aren't marked | NSDUH IRAMDEYR and the IMP REV items, HINTS `_IMP` | A record's optional `imputed: true`; "Kind of value" and the intro say imputed | NSDUH and HINTS builds |
| 5 | "Only in" and "New in" list IDs, strata and weights that are left unlinked on purpose | NSDUH, HINTS, CES, NSFG changes pages | Leave out records whose role is identifier, design or weight; one line says they're omitted | none |
| 6 | Continuous values counted as codes added or dropped | HINTS AvgDrinksPerWeek, 1 NHIS page | No code diff for continuous variables whose values aren't labeled codes | none |
| 7 | "nothing in the documentation" beside a link that has a note | PISA ESCS and any noted link | "no documented difference; see the note" | none |
| 8 | A label going between "." (or empty) and "Missing" counted as a label change | 16 PISA pages | A text-only difference | none |
| 9 | "✓ means asked on that form" on weights, IDs and indices | 49 PISA pages | For roles other than answer: "✓ means in that form's file" | none |
| 10 | Examples lack the country column and the replicate weights | PISA, about 60 pages | Examples include `design.group` columns (CNT) and name the replicate set | PISA: CNT declared as the design's group |
| 11 | "plausible_valuess" | PISA, 2 pages | A plain name for the group kind | none |
| 12 | One replicate set per design; the replicate command lists every name | NCVS (8 sets, 160 names), ATUS (160 names) | `replicates` on a weight object; the command names the set by prefix or range | NCVS: its eight sets |
| 13 | A recode with a reference period headed as a question | NLSY97's five CV_ recodes | A recode's text is headed "Definition" | none |
| 14 | "must carry OECD's notice" applied to the data | PISA index and About | none: `terms.notice_required: false` exists (v0.2.7) | PISA: set it; OECD asks for credit, and a disclaimer only for adapted text |

### Steps

1. Main, toolkit branch v050: items 1–13, with the schema fields (`see_also`, `design.pooling`, `imputed`, `replicates` on a weight) in STANDARD and the instructions. Each change is checked with the snapshots and the 19-site comparison against v0.4.2. With no new field declared, a page changes only where the audit found it wrong.
2. Site content, local commits: FARS `see_also`, NSDUH `pooling` and `imputed`, HINTS `imputed`, PISA's group, replicates and `notice_required`, NCVS's replicate sets. Built and checked with the branch, then with the tag.
3. One tag, v0.5.0, with Allen's OK, then one sweep: regenerate all 19 sites, push the 18 public ones.
