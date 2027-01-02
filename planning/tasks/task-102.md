# Task 102 — Toolkit batch after v0.6.1

**Status:** `DOING (pdt-gss)`. v0.7.0 tagged on 2026-12-31 with the Task 94 fixes and what was on `main`; the terms field waits for GESIS (Task 96), and pdt-brfss's key is that repo's change. Main's sites swept on 2026-12-31; the other threads' sites are theirs to move. Collected on 2026-12-30 from notes in other tasks.

## Fixes noted in Task 94

- C6's implied-decimals warning: skip variables whose labels state the scaled value (NSFG ADDEXP 1982-1995, a false positive).
- C6's U+FFFD warning: skip provenance notes that quote the source as printed (pdt-brfss 2024, 21 records).
- C14's blank-labels warning: skip identifiers, weights and plausible values (PISA).
- C14: skip free-text "other, specify" variables (HINTS CaOther_OS, ReasonTest_Other_OS).
- C14: compare '09' (text) and 9 as the same value (Pulse week55 EST_ST).
- `pdt package`: include superseded releases by default, since `load(releases=...)` accepts them.
- `load(table=...)`: print a caution when a cross-table concept's releases are in another table and are skipped, and list a cross-table concept's tables in `agent/index.md`.
- pdt-brfss declares no key, so `load` warns; it could declare SEQNO with the year.

## From other tasks

- Already on `main`, unreleased: the experimental `similar` filter, `pdt embed` and the `embed` extra (Task 98), and the change to STANDARD.md §8 and the schema on terms that are silent or ambiguous.
- A terms field for AI processing of data files, separate from `llm_processing`, which covers documentation (Task 96, after GESIS's answer).

## Terms field for AI processing of data files

Design, 2027-01-01 (main), revised after a cold review the same day. Allen: "go ahead with the terms field".

The problem. `terms.llm_processing` says whether the documentation's text may be sent to a hosted LLM. It says nothing about the data. GESIS's Data Usage Terms are a case it can't record: they prohibit using AI systems to process the data, with exceptions on request for an AI system under the user's sole control used for science. A user who asks an assistant for help with a dataset needs that rule where the assistant will read it.

The fields. `terms.ai_data_processing`, beside `llm_processing`, and an optional `terms.ai_data_note`:

| Value | Meaning |
|---|---|
| `allowed` | The data files may be sent to a hosted AI service. |
| `local_only` | An AI system may process the data only on systems under the user's control (the user's machine, the institution's servers). A hosted assistant gets the data's structure and results of the kind the terms allow publishing, not records or files. |
| `not_allowed` | No AI system may process the data. An assistant may still write code from the documentation, which the user runs; it gets structure and publishable results, as for `local_only`. |
| `restricted` | Allowed only under conditions the note states (prior permission, approved services, no retention). |
| `unknown` | Not yet reviewed. |

In every value but `allowed`, a hosted assistant never sees individual records. Code written by an assistant and run by the user isn't AI processing of the data.

`ai_data_note` says what the terms require in plain words: who grants exceptions, which systems count as under the user's control, the conditions. Required for `restricted`; `pdt check` reports its absence for `local_only` and `not_allowed`.

Reading the terms. Where the terms are silent, the §8 rule applies: proceed, and record the reading, dated, in `basis`. A clause forbidding giving the data to third parties counts: it reads `local_only` unless the terms say otherwise, since uploading to a hosted service gives the data to one. The field is dataset-level; where `sources.yaml` has stricter per-file terms, the strictest governs. When a person sets the field on a block reviewed earlier, they update `reviewed_on`.

Optional, with a report. The field is optional in the schema. `pdt check` C9 reports (doesn't fail) when it's missing or `unknown`, as it does for `data`, `documentation` and `metadata` that aren't `ship`. Nothing in a dataset repo sends data to a model, so there is nothing for a check to fail on. Missing or `unknown` never reads as permission: wherever the field is shown, those print "AI processing of the data files: not reviewed; check the publisher's terms before sending data to a hosted service."

Where it shows. Assistants read these first:

- STANDARD.md §8: the table row, the values, the reading rules above, and that an assistant follows the recorded decision rather than reinterpreting the terms.
- The repo's SKILL.md (views.py), including "Using the data", and `agent/index.md`: the value and note, and for anything but `allowed`, one sentence for the assistant: write code that runs on the user's machine, and print structure and aggregates, never individual records.
- USING.md's "Terms and citation" (using.py), which a dataset's CLAUDE.md points outside users' assistants to.
- The DAAF skill (daaf.py): the terms table, `data_access` and the analytical context.

Then the rest:

- The site: "Get the data" (site_using.py) and "Terms of use" (site_about.py).
- `catalog.jsonl` (catalog.py) and `pdt download`'s terms text.
- instructions/01-survey.md ("four questions") and 02-sources-and-download.md.
- templates/template: dataset.yaml.jinja (`ai_data_processing: unknown`), README.md.jinja and CLAUDE.md.jinja (an agent building a repo reads the data itself); templates/test_template.py; schema/examples/gss/dataset.yaml.

Not changed: `llm_processing` keeps its name and meaning (documentation text), and C9's rule on `origin: model` still depends on it alone.

Existing repos add the field when they next move to a new toolkit version. pdt-evs goes first, with the tag: `not_allowed`, with a note citing the public clause (AI processing prohibited; exceptions from GESIS on request for AI systems under the user's sole control, for science), and the Terms quoted in `summary`. The public clause supports that value for every user; what GESIS said to us in particular stays out of the repo.

Review triage (cold review, sonnet, 2027-01-01): all eleven findings accepted. Changes from the first draft: `local_only` means systems under the user's control, not only the user's machine (1); aggregates are limited to what the terms allow publishing (2); pdt-evs is `not_allowed` on the public clause, not `local_only` on our correspondence (3); `restricted` and `ai_data_note` added (4); third-party clauses read `local_only` (5); USING.md, SKILL.md, the site, DAAF's other sections, instructions and templates added (6, 7); wording for missing and `unknown` (8); pdt-evs updated with the tag (9); `reviewed_on` updated (10); the assistant follows the recorded decision, and the strictest file governs (11).

## Examples section on the dataset sites

Asked for by Allen, 2026-12-31. Add an optional "Examples" section to the site template: a short list of analyses that use the dataset, each with a link to its post and its repository. The analyses stay in their own repositories, pinned to a data release. v0.7.0 is already tagged, so this goes in the next release.

- pdt-yrbss, first: [TeenMentalHealthYRBS](https://github.com/AllenDowney/TeenMentalHealthYRBS), public since 2026-12-31. The post isn't published yet; add its link when it is.
- pdt-brfss and pdt-nhis, when their posts are ready: ObesityBRFSS and Loneliness, both local only for now.

## Then

Tag, and move the sites still on v0.6.0 (Allen, 2026-12-09: at the next sweep).

## Log

- 2026-12-31 (Allen): do the Task 94 fixes, then tag v0.7.0, without the terms field.
- 2026-12-31 (pdt-gss thread): v0.7.0. Each fix has a test, and each was run on the repo that reported it:
  - C6, implied decimals: skipped when the labels that state a number state each code divided by 10^d, in digits or words ("One and one half"). pdt-nsfg: no warning (ADDEXP gone); a variable whose labels state the unscaled code still warns.
  - C6, U+FFFD: `provenance` isn't scanned. pdt-brfss 2024: 2 records, down from 23; both real (INCOME3's and DIABETE4's question text quote as printed).
  - C14, labels blanked: skips identifiers, weights, continuous variables and members of `plausible_values` groups. pdt-pisa: no warning.
  - C14, links in the data: free text (string, no labeled valid codes, not categorical or ordinal) is skipped as identifiers are; a whole number stored as text compares as the number. pdt-hints: 244 links compared, no warning; pdt-pulse: 1,025, no warning.
  - `pdt package`: by default the current and superseded releases; `--all` adds withdrawn ones; the refusal for a missing file says to name releases with `--release`. STANDARD.md §8 changed to match. Only pdt-yrbss ships data and has superseded releases, and it already ships them; pdt-gss's data are build-only.
  - `load(table=...)`: a caution when a concept's releases are skipped because its member is in another table (pdt-nhis `obese` with `table="adult"`: 2016-2018 in samadult). `agent/index.md` lists such a concept's tables with their releases.
  - STANDARD.md's C14 row says what's skipped.
- Not done here: pdt-brfss declaring SEQNO with the year as its key, a change in that repo for its owner; the terms field for AI processing of data files (Task 96, after GESIS).
- 2026-12-31 (Allen): sweep the main thread's sites.
- 2026-12-31 (pdt-gss thread): swept the 13 sites main swept for v0.6.0 (Task 94), plus pdt-gss: `pages.yml` pinned to v0.7.0, `make views`, `make check`. 0 failures in each, and every Pages build succeeded: anes-cdf, ces, chicago-crimes, cps-asec, fars, hints, meps, nhanes, nlsy97, nsduh, pisa, pulse, gss. pdt-ncvs is committed (b84e1ee) but has no GitHub remote. Not swept, since other threads own them: brfss (yellow), yrbss (orange), nsfg (red), nhis and atus (green), and evs and wvs (Task 95, on v0.6.1).
- 2027-01-01 (main): the terms field for AI processing of data files, as designed above. `terms.ai_data_processing` (allowed, local_only, not_allowed, restricted, unknown) and `terms.ai_data_note` in the schema, with the note required for `restricted`. lib/pdt/terms.py holds the wording every generated file uses: the agent index, SKILL.md's "Using the data", USING.md, the DAAF skill, the site's About and Get the data, `pdt download` and the catalog. C9 reports a missing or `unknown` value, and a missing note for `local_only` and `not_allowed`. STANDARD.md §8, instructions 01 and 02, and the template are updated. Tests: lib/tests/test_terms_ai_data.py; site snapshots updated for the new line.
- 2027-01-01 (main, for Task 103): derive matches text inputs by exact text and can recode a valid code to missing; read_sas_input drops a DOS end-of-file byte (72ff632). copier added to environment.yml, so the template tests run in the pdt env.
- 2027-01-01 (main): the Examples section. `examples` in dataset.yaml (title, repository; optionally post, description, data_release), in the schema and STANDARD.md §2.1; listed on the home page (before "Source and terms") and in USING.md. Tests: lib/tests/test_examples_section.py. pdt-yrbss adds TeenMentalHealthYRBS once the tag exists; its post link goes in when the post is published.
- 2027-01-01 (Allen): push and tag v0.8.0. Tagged with the terms field, the Examples section, and the Task 103 changes (SAS formatted input, derive on text, the end-of-file byte, load's lineage names for the wave and key columns and its overlap rule).
- 2027-01-01 (main, after v0.8.0, from yellow's pdt-yrbss report): USING.md and the home page fixed for datasets with one-year releases beside a cumulative file. USING.md now says whether the current releases stack by load's own overlap rule (moved to lib/pdt/overlap.py, which doesn't need pandas), picks as its example the release with the latest wave and the most variables (pdt-yrbss: yrbs-2025, not sadc-2025) and real items rather than the wave column and key, and names the wave column and key as load returns them (year, record). pdt-fars's USING.md had the same error (it said its releases overlap; 2017 and 2024 don't). The home page's year span covers every release's waves (pdt-yrbss: "from 1991 to 2025", not "for 2025").
- 2027-01-01 (Allen): push and tag v0.8.1, with the USING.md and home-page fixes.
- 2027-01-01 (Allen): push and tag v0.8.2, with `supplements` and load's overlap rule for it (Task 103).
- 2027-01-02 (main, Allen approved): `ai_data_processing` narrowed to direct AI processing of the original data files, after an outside second opinion on GESIS's AI clause. The value words no longer say what an assistant may do beyond that. STANDARD §8 replaces "Code an assistant writes and the user runs isn't AI processing of the data" with a neutral sentence: PDT distinguishes AI processing of original data from AI-assisted development of conventional analysis code, and whether particular workflows are permitted depends on the terms. `ai_data_note` now also says what the terms or the publisher say about other AI-assisted work (writing code from the documentation, starting it, seeing aggregates), and which questions are unresolved. The assistant sentence in generated files says an assistant doesn't read the data files or see individual records, within any further limits the terms set. pdt-evs keeps the planned `not_allowed`; its note goes in at the next tag.
- 2027-01-02 (Allen): push and tag v0.8.3, with the narrowed `ai_data_processing`.
- 2027-01-02 (Allen): push and tag v0.8.4, with the label-only caution change (Task 103, pdt-yrbss #4).
- 2027-01-02 (main, Allen approved): pdt-evs on v0.8.4 with `ai_data_processing: not_allowed` and its note, GESIS's Terms of Use quoted, and `metadata: ship` on a dated basis; pdt-wvs on v0.8.4 with `local_only`. Both published on GitHub with Pages: https://allendowney.github.io/pdt-evs/ and https://allendowney.github.io/pdt-wvs/.
