# Harmonizing differences between releases

A design for review (Task 83). No code until Allen has read it.

## The problem

Releases of one dataset differ in ways that range from trivial to real. The NSFG's female respondent ID is `CASEID` in every release up to 2017-2019 and `CaseID` in 2022-2023; 2017-2019 writes computed variables in lowercase (`age_r`, `cmintvw`). The links already treat these as one variable, but the records, the extracts and the pages still carry both spellings, so a user stacking releases has to reconcile them by hand. Reconciling differences like these is part of the point of the project.

At the other end of the range, a question reworded or asked of different people is a real change, and the project must not hide it. Most differences sit between: a renamed variable, a reworded label, a missing code moved, categories merged.

## The principle

Keep what the publisher published, as published, and add consistency beside it, labeled as ours. STANDARD rule 2 ("names are stored exactly as published") and rule 6 (source, correction and derivation kept apart) stay. Harmonizing never edits a source record; it adds a layer the library and the pages use.

## Four tiers

The test that decides the tier: **can the published form be recovered exactly, and does the change need a judgment?**

| Tier | What | Examples | Approach |
|---|---|---|---|
| 1. Representation | Recoverable exactly, no judgment | Name case (`CaseID`/`CASEID`); padded string IDs (2002's `"        2298"`); implied decimals; numbers stored as text; how missing codes are written | A named rule, applied by the library. Records keep the published form. |
| 2. Identity across releases | The same variable under a different name or label, as the publisher's documentation supports | PISA `ST87Q01` → `ST034Q01`; a label reworded; the NSDUH `irmarit`/`IRMARIT` | Links, as now. Each chain of linked variables gets one name. |
| 3. Recodes | Values change, by a judgment that can be defended | Categories merged so they match across releases; a scale reversed; age at interview computed where it's missing | A derived variable: new name, a written recipe, an author and date. Never replaces the publisher's column. |
| 4. Real changes | The meaning moved | Question wording; who was asked; a category split | No harmonizing. Documented on the links and in "Check before combining"; the reader decides. |

Tiers 1 and 2 change names and representation, not values, so they need no new variables. A derived `CASEID` beside every `CaseID` would double the variable list and add nothing. Derived variables are for tier 3, where values change.

## Tier 1: standard names and representation

- **Standard name.** `naming.case` in `dataset.yaml` (already in the schema: `upper`, `lower`, `mixed`) sets the dataset's standard spelling. The library computes each variable's standard name from it (`CaseID` → `CASEID` for the NSFG). With `mixed`, no case folding is done.
- **Records unchanged.** The published name stays in `name`. Nothing new is stored where the standard name follows from the rule; a record whose standard name can't (a dataset with `mixed` that still wants one spelling) declares it in a new optional field, `standard_name`.
- **Extract.** Reads the file's column by the published name, writes the standard name by default; `--published-names` keeps the file's own spelling. The output's header records which was used.
- **Representation rules.** Padding stripped from string IDs and implied decimals applied are already in the extract and the common data format; this design names them as tier 1 rules, so each one's rule and version is listed on the site.
- **Check.** `pdt check` reports, as a warning, two published names in one table that the standard name would merge but no link connects (a collision, not a harmonization).

## Tier 2: one name per chain

- A chain is the variables connected by links within a table across releases. The site already builds these (`lineage` in `site.py`).
- **Chain name.** The standard name of the latest release's member, unless the dataset declares another in a hand-written input (`chain_names` in the build, origin `hand`, author and date). The variable page is titled by it, and its "Across releases" table lists each release's published spelling.
- **Combined extract.** `extract --stack` (or the library's stacking function) writes every release's column under the chain name, with a `release` column, and its report lists which published column each release supplied.
- A chain is only as good as its links: a link marked as a real change (tier 4) still joins the chain, and the stacking report repeats its "Check before combining" items.

## Tier 3: derived variables

- **Where.** `metadata/derived_variables.jsonl`, separate from source records (rule 6). Each is a full variable record (label, values, universe) with `role: derived` (the v0.3 field), plus:
  - `recipe`: the inputs (release, table, name) and the rule that builds it, as code in the dataset's `build/` with a name and version;
  - `origin`: `rule` (with rule and version) or `hand` (author and date);
  - `note`: what it does and why, in plain words.
- **Names.** Not the publisher's names: a suffix declared in `dataset.yaml` (for example `_H`, so `MARSTAT_H`), so a derived variable can't be mistaken for a published one.
- **Pages.** A derived variable's page says, first, that it's the repository's, built from named publisher variables, and links to them; theirs link back.
- **Data.** The extract builds a derived variable from its inputs; it's never stored in a data release by itself.
- **When.** Only where a user asks or a site's review finds a combination users must otherwise build by hand. No speculative derived variables.

## Tier 4: documentation only

Unchanged from now: the links' `relations` and notes, "Check before combining", and the documentation comparisons. This design adds only that a stacking report repeats them.

## Changes, by part

| Part | Change |
|---|---|
| STANDARD | Rule 2 gains a sentence: the library and pages use standard and chain names; derived variables are added openly, beside the publisher's. A new section on the four tiers and the test. |
| Schema | `standard_name` (variable, optional); `derived_variables` record (variable record plus `recipe`, `origin`, `note`); `naming.derived_suffix` |
| Library | standard name function; extract writes standard names, `--published-names`, `--stack`; check warning for collisions |
| Site | pages titled by chain name; each release's spelling in "Across releases"; derived variables marked; the rule list includes tier 1 rules |
| Datasets | pdt-nsfg first (20 case-only variants, the only site with them today); then the others as their builds are next touched |

## Fit with v0.3

Tier 1 and 2 belong to v0.3 phase 2 (declared fields): the standard and chain names are facts in the site model (`VariableFacts`), and the snapshot tests show the page changes as diffs. Tier 3 needs v0.3's `role` field and comes after it, with the phase 3 items. Doing tier 1 for the NSFG before v0.3 would mean a generator change that v0.3 then moves; it's possible as v0.2.10 if the NSFG can't wait.

## Decisions (Allen, 2026-11-30)

1. The NSFG's names now, as v0.2.10: tier 1 (standard names) and the chain name in the current generator; the rest of tiers 1–2 moves into the v0.3 site model.
2. The extract writes standard names by default; `--published-names` keeps the file's spelling.
3. Derived variables take a suffix each dataset declares (`naming.derived_suffix`, e.g. `_H`).
