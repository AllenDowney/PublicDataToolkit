# PublicDataToolkit Project Board

One short block per task, numbered for good. The board is short on purpose: each task's description, progress, findings and decisions are in its own file, `planning/tasks/task-NN.md`, linked from its block. Add new tasks at the end.

**Status:** `TODO` | `DOING (thread)` | `DONE (thread)` | `WITHDRAWN`

## Tasks

### Task 1 — Write the plan

`DOING`. The plan, in [`planning/plan.md`](planning/plan.md). Remaining decisions are in §10. Details: [`planning/tasks/task-01.md`](planning/tasks/task-01.md).

### Task 2 — Recover the earlier planning session

`DONE`. Found the earlier design (CultureWar Task 186) and copied it to `planning/`. Details: [`planning/tasks/task-02.md`](planning/tasks/task-02.md).

### Task 3 — Inventory the GSS and ANES work in CultureWar

`DONE`. Inventory of the GSS, ANES and NSFG work: [`planning/inventory.md`](planning/inventory.md). Details: [`planning/tasks/task-03.md`](planning/tasks/task-03.md).

### Task 4 — Publish the repo on GitHub

`DONE`. Published https://github.com/AllenDowney/PublicDataToolkit. Details: [`planning/tasks/task-04.md`](planning/tasks/task-04.md).

### Task 5 — snake_case spike

`DOING`. The snake_case spike: GSS, ANES, NSFG and FARS slices built. MTF waits for ICPSR's answer about LLM use. Details: [`planning/tasks/task-05.md`](planning/tasks/task-05.md).

### Task 6 — Talk to Hadley Wickham about data-dict

`DOING`, waiting for Hadley. The discussion moved to [data-dict#9](https://github.com/tidyverse/data-dict/issues/9), where he offered to review a PR; the PR is Task 66. The note, with the export's evidence: [`planning/data_dict.md`](planning/data_dict.md). Details: [`planning/tasks/task-06.md`](planning/tasks/task-06.md).

### Task 7 — Withdrawn

`WITHDRAWN`. Out of scope for this repo. Details: [`planning/tasks/task-07.md`](planning/tasks/task-07.md).

### Task 8 — Versions, layout and names for dataset repos

`DONE`. Versions, layout and names: [`planning/versions_layout_names.md`](planning/versions_layout_names.md). Details: [`planning/tasks/task-08.md`](planning/tasks/task-08.md).

### Task 9 — Remove private information so the repo can be public

`DONE`. Removed private information before publishing. Details: [`planning/tasks/task-09.md`](planning/tasks/task-09.md).

### Task 10 — Respond to review 1 of the proposal

`DONE`. First review of the proposal: [`planning/review_1.md`](planning/review_1.md). Details: [`planning/tasks/task-10.md`](planning/tasks/task-10.md).

### Task 11 — Data releases, download script and extract builder

`DONE`. Data releases and extracts: the common data format ([`planning/missing_codes_design.md`](planning/missing_codes_design.md)), `pdt download` and `pdt package` (Task 18), and `pdt.extract` (Task 19). Details: [`planning/tasks/task-11.md`](planning/tasks/task-11.md).

### Task 12 — Tables: several files in one release

`DONE`. Tables: several files in one release. Used by the NSFG and FARS. Details: [`planning/tasks/task-12.md`](planning/tasks/task-12.md).

### Task 13 — FARS slice

`DONE (fars)`. FARS: four tables, code histories, releases 2017 and 2024 compared on real data. Details: [`planning/tasks/task-13.md`](planning/tasks/task-13.md).

### Task 14 — Agent views: `agent/` index and shards

`DONE (views + site)`. Agent views (`agent/`), with `pdt search` and the `available` filter. Details: [`planning/tasks/task-14.md`](planning/tasks/task-14.md).

### Task 15 — Human-readable site: `docs/`

`DONE (views + site)`. Human-readable site (`docs/`), built by `make views`. Details: [`planning/tasks/task-15.md`](planning/tasks/task-15.md).

### Task 16 — Export data-dict YAML

`DONE (views + site)`. data-dict export (`export/data-dict/`), validated; what it loses is in the task file. Details: [`planning/tasks/task-16.md`](planning/tasks/task-16.md).

### Task 17 — Data checks C3–C5 in `pdt check`

`DONE (fars)`. Data checks in `pdt check`: C3–C5 and C12 (keys and references) against the data. Details: [`planning/tasks/task-17.md`](planning/tasks/task-17.md).

### Task 18 — `download.py` and the data release

`DONE (views + site)`. `pdt download`, the shared readers and `pdt package`; all four repos' data round-trip exactly and pass data-dict `validate-data`. Details: [`planning/tasks/task-18.md`](planning/tasks/task-18.md).

### Task 19 — `extract.py`, the extract builder

`DONE (nsfg)`. `pdt.extract` and `scripts/extract.py` in all four repos; reports inferred classifications; GSS columns identical to CultureWar's extract. Details: [`planning/tasks/task-19.md`](planning/tasks/task-19.md).

### Task 20 — ANES codebook errors

`DONE (anes-errata)`. ANES codebook errors: 11 corrections, report sent, all `filed`. Details: [`planning/tasks/task-20.md`](planning/tasks/task-20.md).

### Task 21 — GSS follow-ups

`DONE (gss)`. GSS: gssrdoc 0.9 pinned, release 7224r3 added, links from NORC's release notes. Details: [`planning/tasks/task-21.md`](planning/tasks/task-21.md).

### Task 22 — NSFG question text and earlier cycles

`DONE (nsfg)`. NSFG: question text for 2022-2023, release 2017-2019 added, 21 links (19 shared names unlinked, listed for a later pass). BABYSEX error reported to NCHS; corrections `filed`. Details: [`planning/tasks/task-22.md`](planning/tasks/task-22.md).

### Task 23 — Answer keys for the topic and structural queries

`DONE (eval)`. Answer keys and scoring. The topic-test rerun waits for the full GSS release (Task 26). Details: [`planning/tasks/task-23.md`](planning/tasks/task-23.md).

### Task 24 — Agent instructions and skills

`DONE (instructions)`. Agent instructions (`instructions/`) and build skills (`skills/`). Details: [`planning/tasks/task-24.md`](planning/tasks/task-24.md).

### Task 25 — Standard changes from the findings

`DONE`. Standard changes from the findings (main thread). Details: [`planning/tasks/task-25.md`](planning/tasks/task-25.md).

### Task 26 — The full GSS release

`DONE (blue)`. All of 7224r3 and 7224r3a in pdt-gss (6,942 + 6,943 records, 6,974 links), plus agent/ and export/. Details: [`planning/tasks/task-26.md`](planning/tasks/task-26.md).

### Task 27 — Shared derived rules in the library

`DONE (orange)`. Shared derived rules in `lib/pdt/derived.py`; fars, ANES and NSFG use it, and blue switches the GSS build when Task 26 ends. Details: [`planning/tasks/task-27.md`](planning/tasks/task-27.md).

### Task 28 — The Copier template for dataset repos

`DONE (instructions)`. The Copier template: `copier.yml` at the toolkit's root, `templates/template/`, tagged `v0.1.0` locally (not pushed); `copier copy` and `copier update` tested. Details: [`planning/tasks/task-28.md`](planning/tasks/task-28.md).

### Task 29 — A YRBSS slice

`DONE (purple)`. YRBSS combined datasets in `~/pdt-yrbss`: 29 variables in releases sadc-2021 and sadc-2023, which renumber every question; 28 links from CDC's Questionnaire Content document, 3 code histories, data round-trip exact, `pdt check` 0 failures; 7 proposals for the standard. Details: [`planning/tasks/task-29.md`](planning/tasks/task-29.md).

### Task 30 — A BRFSS slice

`DONE (green)`. CDC's BRFSS, 2011–2023, in `~/pdt-brfss`: 23 concepts, 295 records, 300 links (4 renames CDC states), 24 code histories by rule, data round-trip exact, `pdt check` 0 failures (2 unresolved codes, `_RACEGR2` "." in 2011–12); 7 proposals. Details: [`planning/tasks/task-30.md`](planning/tasks/task-30.md).

### Task 31 — Check C8

`DONE (red)`. `pdt check` C8 compares each generated view's manifest with the current records; every check in §9 is now implemented. Details: [`planning/tasks/task-31.md`](planning/tasks/task-31.md).

### Task 32 — A CPS-ASEC slice

`DONE (yellow)`. CPS ASEC 2019–2025 in `~/pdt-cps-asec`: 32 variables in household, family and person tables, 192 links by rule, data round-trip exact, `pdt check` 0 failures; terms decided by Allen (everything ships); 6 proposals, 4 adopted. Details: [`planning/tasks/task-32.md`](planning/tasks/task-32.md).

### Task 34 — release-diff

`DONE (red)`. `pdt diff` compares two releases' records and proposes links and histories for review; tested on FARS, NSFG and GSS pairs, with the `release-diff` skill. Details: [`planning/tasks/task-34.md`](planning/tasks/task-34.md).


### Task 33 — An open-portal dataset

`DONE (orange)`. Chicago's "Crimes - 2001 to Present" (Socrata) in `~/pdt-chicago-crimes`, a dated portal snapshot, 27 records, `pdt check` 0 failures; the `from-open-data-portal` skill; 8 proposals for the standard. Details: [`planning/tasks/task-33.md`](planning/tasks/task-33.md).
### Task 35 — Shared text comparison; NSFG links and code counts

`DONE (red)`. `pdt.compare` shared by `pdt diff` and NSFG's link rule 0.4 (17 links; the opposite-sex marital labels relinked by hand); NSFG `values[].n`, which `pdt diff` uses to tell codes with no cases from recodings. Details: [`planning/tasks/task-35.md`](planning/tasks/task-35.md).

### Task 36 — Non-survey data in the library

`DONE (orange)`. `data_waves`, dataset `kind`, `terms.notice` and live sources in `pdt check` and `pdt download`, applied to the five dataset repos; four need their views regenerated. Details: [`planning/tasks/task-36.md`](planning/tasks/task-36.md).
### Task 37 — Count test in the NSFG rule; occurring-codes field; Cases column

`DONE (red)`. NSFG rule 0.5 with the count test (18 links, every rule link agreeing with `pdt diff`); `lists_only_occurring_codes` on NSFG's codebooks, read by `pdt diff` and the rule; a Cases column on the site. Details: [`planning/tasks/task-37.md`](planning/tasks/task-37.md).

### Task 38 — Code lists as tables, and retired codes

`DONE (orange)`. A design, accepted: [`planning/code_lists_design.md`](planning/code_lists_design.md); implemented in Task 41. Details: [`planning/tasks/task-38.md`](planning/tasks/task-38.md).

### Task 39 — Library changes from the YRBSS findings

`DONE (purple)`. `valid_labels` without labels, `pdt.readers.read_sas_input`, a C2 warning on names reused across releases, C12 with `target_columns` (CPS: 35 references pass), `not_asked_from_availability` in recode and extract, and `design` in pdt-yrbss. Details: [`planning/tasks/task-39.md`](planning/tasks/task-39.md).
### Task 40 — `pdt diff` pairs by links first

`DONE (red)`. `pdt diff` pairs by links first (YRBSS's renumbering: 28 of 28 by link, 7 name conflicts flagged), compares valid ranges (CPS FPOVCUT) and question numbers. Details: [`planning/tasks/task-40.md`](planning/tasks/task-40.md).

### Task 41 — Shared code lists

`DONE (orange)`. Shared code lists (`metadata/code_lists.jsonl`, §4.5) and retired codes in the standard, the library and pdt-chicago-crimes (IUCR, 434 codes, 10 retired); the GSS lists follow when blue frees pdt-gss. Details: [`planning/tasks/task-41.md`](planning/tasks/task-41.md).
### Task 42 — A cross-dataset catalog

`DONE (red)`. `pdt catalog` (in `~/pdt-catalog`: 6 datasets, 7,485 variables; CPS and Chicago left out for `terms.metadata: unknown`) and `pdt search --catalog`; tested on sadness, marital status and age at first marriage. Details: [`planning/tasks/task-42.md`](planning/tasks/task-42.md).

### Task 43 — The older repos and the new fields

`DONE (yellow)`. `questions[].number`, `flag_for` and `design` in pdt-nsfg, pdt-cps-asec and pdt-anes-cdf; pdt-fars needed nothing; notes to blue and purple. Details: [`planning/tasks/task-43.md`](planning/tasks/task-43.md).
### Task 44 — One line per variable across releases

`DONE (red)`. `pdt.chains`: one line per variable across releases in the catalog (8 datasets, 7,804 lines → 7,301; BRFSS 295 → 76, CPS 287 → 44) and in each repo's `agent/variables.txt`; a change of meaning keeps lines apart, marked ↳. Details: [`planning/tasks/task-44.md`](planning/tasks/task-44.md).

### Task 45 — A PISA slice

`DONE (purple)`. PISA 2012–2022 student files in `~/pdt-pisa`: 415 records, replicate weights in `design`, `plausible_values` groups, four countries kept by `data_rows`, 2012–2018 question text from NCES's US versions, ESCS linked as `rescaled`; `pdt check` 0 failures. Library: `read_sav`, LENGTH in `read_sas_input`, `data_rows` in C3/C5. Details: [`planning/tasks/task-45.md`](planning/tasks/task-45.md).

### Task 46 — Who made the hand facts

`DONE (orange)`. 599 hand facts named Allen but were agents'; every repo now names the real author (Allen keeps only GSS `partyid` and the 4 carried-over GSS corrections), and the template starts with `author:` empty. [`planning/attribution_audit.md`](planning/attribution_audit.md). Details: [`planning/tasks/task-46.md`](planning/tasks/task-46.md).
### Task 47 — Large sites: docs/ built for Pages

`DONE (red)`. C8 checks `docs/` only where it exists (and says when it's gitignored); a Pages workflow in the template builds `docs/` at the repo's toolkit tag without data (checked locally); a proposal to cut the GSS site from 14,546 files to about 7,000 with one page per variable across releases. Details: [`planning/tasks/task-47.md`](planning/tasks/task-47.md).

### Task 48 — What the codebooks trip over

`DONE (yellow)`. The failure modes met parsing publishers' documentation in eight datasets, by format, with examples, detection and fixes, for data-dict item 8: [`planning/codebook_failure_modes.md`](planning/codebook_failure_modes.md). Details: [`planning/tasks/task-48.md`](planning/tasks/task-48.md).
### Task 49 — One site page per variable; a `data` extra

`DONE (red)`. One site page per variable across releases (GSS 14,546 files → 7,605, 87 → 51 MB; BRFSS 295 variable pages → 65); `publicdatatoolkit[data]` for pandas, numpy and pyarrow, so `pdt views` and `pdt check` run on the base install. Details: [`planning/tasks/task-49.md`](planning/tasks/task-49.md).

### Task 50 — An NHIS slice

`DONE (yellow)`. The National Health Interview Survey (NCHS, adults) in `~/pdt-nhis`, 2016–2024: 231 records and 170 links, four of them stated by NCHS (three across the 2019 redesign); `pdt check` 0 failures. Terms: everything ships, as for the NSFG (Allen, 2026-11-20). Findings and proposals: [`planning/tasks/task-50.md`](planning/tasks/task-50.md).

### Task 52 — Pre-publish review

`DONE (red)`. Read only. Toolkit: clean except §5's history (a verified rewrite plan); 7 dataset repos ready, nsfg after a terms confirmation, brfss and nhis not yet; commands in order. [`planning/publish_checklist.md`](planning/publish_checklist.md). Details: [`planning/tasks/task-52.md`](planning/tasks/task-52.md).

### Task 53 — Search fixes from the full-GSS eval

`DONE (blue)`. `pdt search` defaults to the current release, with `--names` and paging; catalog search returns and filters waves; SKILL.md points agents to exact searches first. Reruns: ballot A 1988 and catalog sadness recall 1.0; religion 0.86 and 0.18. Details: [`planning/tasks/task-53.md`](planning/tasks/task-53.md).
### Task 54 — Comparing releases: ignored markers, across tables, over gaps

`DONE (red)`. `pdt diff --ignore` (NHIS's "* ": the three variables now agree with their links), across tables (samadult → adult, merges by `--table-map`) and `--gaps` (14 NHIS gap pairs, all agreeing with the links). Details: [`planning/tasks/task-54.md`](planning/tasks/task-54.md).

### Task 55 — A Household Pulse Survey slice

`DOING (purple)`. Census's Household Pulse Survey (weekly and biweekly, 2020–2024, questionnaire changing by phase) in `~/pdt-pulse`: demographics, anxiety and depression, food sufficiency, weights and replicate weights, in every wave they appear. Details: [`planning/tasks/task-55.md`](planning/tasks/task-55.md).











## Working in parallel

Several Claude threads work at once. The coordinator is the thread named **"main: standard + FARS"**. It assigns tasks, decides questions about the standard (or takes them to Allen), and owns `STANDARD.md`, `schema/`, `PROPOSAL.md`, `planning/plan.md` and this board's structure.

- **Claim a task** by changing its status to `DOING (thread name)`. Work on one task at a time.
- **Write details in the task's file,** `planning/tasks/task-NN.md`: progress, findings, proposals. On the board, change only your task's block, and keep it to a sentence or two.
- **Stay in your task's files.** Each task file lists the files it may change. Read anything.
- **The shared checkout:** threads share this repo's working tree. Stage only the files you changed (`git add <path>`, never `git add -A` or `git commit -a`), commit with `git commit -- <paths>` so entries other threads staged stay out of your commit, and check `git diff --cached` first. **But** `git commit -- <path>` commits the whole working copy of that path: for a file others edit too (this board), stage only your own change through the index (`git add -p`, or apply it to the HEAD version) and run a plain `git commit`. and never write a shared file you haven't read in full. If a shared file looks wrong, restore it from git; don't rewrite it.
- **`lib/`:** add new modules freely. Only one thread at a time changes an existing module.
- **Commit locally** with the task number in the message, run `pytest` here first, and **don't push**. Allen checks before anything goes public.
- **Report** to the coordinator with SendMessage (find it with ListAgents): questions, proposals for the standard, record changes that need the views regenerated, and a short report when a task is done.
- **Drafts of emails** go outside every repo (`~/pdt-private/`). **The web:** on a 403, try a headless browser, and stop at a bot check.
- **Environment:** the `CultureWar` conda env; R, DuckDB and Polars are in `pdt-xlang`.
- **Memory cap:** the machine has 31 GB, shared by every thread, and two uncapped jobs crashed all sessions on 2026-11-20 (the full-GSS `make data`, 13–15 GB each). Run anything that reads data or runs for long (`make data`, `make build`, `make check` on data, `pdt package`, readers, eval runs) under a cap: `systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 --quiet <command>`. A job over the cap is killed by itself, exit 137; then make it use less memory (read columns or rows in batches), don't raise the cap. Don't run `make data` on the full pdt-gss until the reader works in batches (Task 58).

### Task 56 — An ATUS slice

`DONE (yellow)`. The American Time Use Survey (BLS) in `~/pdt-atus`, 2003–2025: 641 records in four tables, the activity lexicon as three code lists, `pdt check` 0 failures; terms: everything ships (Allen, 2026-11-20). Proposals P1–P4 accepted and built (library: `pdt.design`, C2 checks for `code_of` and replicate tables, view links; pdt-atus uses them, with seven single-year lexicons harmonized); P5 declined. All four tables' data written under the 6 GB cap with exact round trips (after Task 58). Details: [`planning/tasks/task-56.md`](planning/tasks/task-56.md).

### Task 57 — Design: topic annotation vs. belief-module groups

`DOING (blue)`. A design for the §7.5 comparison: a religion topic annotation versus belief-module groups, and how to measure each with the eval. Design only, until the coordinator has read it. Task 98 bears on it: pdt-gss now has module and variants groups, and `pdt search` has an experimental `similar` filter that reaches most of the items this design says need an annotation; see the task file. Details: [`planning/tasks/task-57.md`](planning/tasks/task-57.md).

### Task 58 — Data builds that fit in memory

`DONE (orange)`. Batched data builds and checks: full GSS make data under 5 GB, pdt check under 1 GB; pdt-gss rebuilt (7656baf). Was: the full-GSS `make data` loads 6,943 columns × 75,000 rows as one pandas object frame (`pdt.readers.read_stata`, then `pdt.data.split` and `write_release`), and needs 13–15 GB; it crashed every session twice on 2026-11-20. Read, split, write and round-trip check in column batches (a few hundred columns), building the parquet file with pyarrow, so peak memory stays under about 3 GB for the full GSS; the same for the other readers where it's easy. Measure the peak (`/usr/bin/time -v`) under the memory cap, and add a test that the build is batched. Then rerun the GSS rebuild. Details: [`planning/tasks/task-58.md`](planning/tasks/task-58.md).

### Task 59 — A Cooperative Election Study slice

`DONE (red)`. The CES (Harvard Dataverse) in `~/pdt-ces`: the cumulative common-content file and two or three yearly files, linked by `derived_from` where the guide documents it, a second cumulative↔yearly case after the ANES. Record the Dataverse license and leave the terms for Allen. Memory cap applies. Take the next task file, `planning/tasks/task-59.md`, when you claim it.

### Task 60 — An NSDUH slice

`DONE (blue)`. NSDUH 2023–2025 public use files in `~/pdt-nsduh`: 43–47 variables per year (design, substance use, mental health), 86 links from SAMHSA's comparability chart; codebook counts match the data exactly; `pdt check` 0 failures. Details: [`planning/tasks/task-60.md`](planning/tasks/task-60.md).

### Task 61 — An NHANES slice

`DONE (blue)`. NHANES 2015-2016, 2017-March 2020 and 2021-2023 in `~/pdt-nhanes`: demographics, PHQ-9, body measures and glycohemoglobin as tables on SEQN (213 records); codebooks match the data exactly; keys and references hold; `pdt check` 0 failures. Details: [`planning/tasks/task-61.md`](planning/tasks/task-61.md).

### Task 62 — An NCVS slice, metadata only

`DONE (blue)`. The National Crime Victimization Survey (BJS, through ICPSR/NACJD) in `~/pdt-ncvs`, metadata only and unpublished. 2022 built from ICPSR's codebooks: four linked tables, 2146 records; checked against the Stata files (C3–C5 clean, keys unique, one inferred correction); `pdt check` passes. Details: [`planning/tasks/task-62.md`](planning/tasks/task-62.md).

### Task 63 — A HINTS slice

`DONE (blue)`, published. The Health Information National Trends Survey (NCI) in `~/pdt-hints`: HINTS 5 Cycle 4, 6 and 7, every variable (1,380 records), checked against the Stata files, with the JK1 replicate design; `pdt check` passes. No login is needed to download. Terms: everything ships (2026-11-29). Details: [`planning/tasks/task-63.md`](planning/tasks/task-63.md).

### Task 64 — A MEPS slice

`DONE (blue)`. MEPS-HC 2022–2024 in `~/pdt-meps`: consolidated (37 variables) and office-based visit files as tables on DUPERSID (247 records), reserved codes from AHRQ's tables, 164 links by AHRQ's naming convention; codebooks match the data; `pdt check` 0 failures. Details: [`planning/tasks/task-64.md`](planning/tasks/task-64.md).

### Task 65 — An NLSY slice

`DONE (yellow)`. NLSY97 1997–2023 (21 rounds) in `~/pdt-nlsy97`: 25 questions, one record per question across rounds (`source_columns`), long `person_year` table (188,664 rows) checked both ways against the wide file; `pdt check` 0 failures. Findings and proposals: [`planning/tasks/task-65.md`](planning/tasks/task-65.md).

### Task 66 — Two data-dict PRs: integer enums and typed missing codes

`DOING`, waiting for Hadley. The first PR, [data-dict#268](https://github.com/tidyverse/data-dict/pull/268) (a `number(nominal)` measure and `labels` on number columns, spec text only), has been open as a draft since 2026-11-20, with no comments or reviews as of 2026-12-30. Planned for the week of 2027-01-04: mark it ready for review, with a short comment. The second PR, typed missing codes, waits for his choice of form on the first. Meanwhile the export puts labels in `details` and missing types in the `__code` column's labels, and `LOSSES.md` counts both. Details: [`planning/tasks/task-66.md`](planning/tasks/task-66.md).


### Task 67 — Library and pdt-brfss use the Task 30 standard changes

`DONE (green)`. `pdt.ranges` (one valid range or a list) in check, diff, site, export and derived; `geography` in the `available` filter and the views; `values[].note` on site pages; a label lint under C6 (2 real hits, ATUS, fixed); `pdt.xport.read_sas_xport`; a `pdt search` bug fixed (`name` with `available` matched nothing). pdt-brfss uses all of them (ee3c818). Every repo's views need regenerating. Details: [`planning/tasks/task-67.md`](planning/tasks/task-67.md).

### Task 68 — `pdt export daaf`

`DOING (purple)`. A dataset repo as a DAAF data-source skill (`export/daaf/<domain>-data-source-<id>/`), refused unless the metadata and documentation ship and LLM processing is allowed. Design approved; prototype built and tested on pdt-nhis and pdt-gss; DAAF's lint passes. A load test inside DAAF waits for Allen. Details: [`planning/tasks/task-68.md`](planning/tasks/task-68.md).

### Task 69 — Panel responses spread across rounds (NLSY)

`DONE (yellow)`; the layer is designed, not built, waiting for the coordinator and Allen. In a panel like the NLSY, a given respondent isn't interviewed in every round, and many questions ask about the time "since the date of last interview", so the answer for a person at a given age, or about a given year, may be in any of several rounds. Investigate how NLS documents this and what practice it recommends, describe it in the metadata, and design (not yet build) a layer on top that answers "this question, for this person, at age A or in year Y". Details: [`planning/tasks/task-69.md`](planning/tasks/task-69.md).

### Task 70 — `pdt check` says which checks didn't run, and why

`DONE (purple)`. Each check, or part of one, that doesn't run is listed as "not run, because ..." (`Result.not_run`, printed by `pdt check`), not left silently absent: C5, C7, C8, C9, C10 and C12 when they don't apply, plus the data checks' existing skips. From DAAF's data-ingest agent ([`planning/daaf.md`](planning/daaf.md), step 3); the documented-frequency check is left for later. Details: [`planning/tasks/task-70.md`](planning/tasks/task-70.md).

### Task 71 — `pdt check` compares codebook counts with the data

`DONE (blue)`. C5 now also compares each code's `n` in `values`, and each wave's `n` in `availability`, with the data, at warn level. It honors `data_rows` and `data_waves`; counts it can't compare are listed as not run (Task 70). Run across 11 repos with data, with Task 58's round-trip gate bypassed in scratch: all match except one NLSY97 count off by 2. Details: [`planning/tasks/task-71.md`](planning/tasks/task-71.md).

### Task 72 — Make `pdt check` fast on the full GSS

`DONE (blue)`. Profiled on the full GSS: C1 resolved every schema `$ref` at each use, and C2's `Repo.resolve` scanned every record for each of 26,000 references. Schemas are now inlined once, and names indexed. Output is identical on four repos, and GSS takes 18–27 s, down from 76 s. The reported 40 minutes didn't reproduce. Details: [`planning/tasks/task-72.md`](planning/tasks/task-72.md).
### Task 73 — A Pages site for the toolkit, and a contribution guide

`DONE (red)`, not pushed. A GitHub Pages site for this repo, generated from README, PROPOSAL.md and STANDARD.md: the goals, how a dataset repo works (the three forms), the standard, the catalog of dataset repos, and how to take part; with a Pages workflow. Also `CONTRIBUTING.md` and issue templates (new dataset, documentation error, standard proposal, bug). Public-facing: nothing from `planning/`. Nothing is published until Allen pushes. Details: [`planning/tasks/task-73.md`](planning/tasks/task-73.md).


### Task 74 — "About" and "Using this site" pages on every dataset site

`DONE (purple)`. Every dataset site has `about.html` and `using.html`, generated by site.py from the standard's vocabularies (`pdt.vocab`, checked against STANDARD.md and the schemas). Both are in every page's nav, and the terms notice is in every footer. About shows the repo's `AGENT_NOTES.md` as Notes. Details: [`planning/tasks/task-74.md`](planning/tasks/task-74.md).

### Task 75 — pdt-nsfg: every cycle and variable MarriageNSFG uses

`DONE (yellow)`. Extended `~/pdt-nsfg` back to the female respondent files of 1982, 1988, 1995, 2002, 2006–2010, 2011–2013, 2013–2015 and 2015–2017, and the male files from 2002, with every variable MarriageNSFG reads, so MarriageNSFG could later read pdt-nsfg's data instead of its own readers. Write the "adding a release" runbook as you go. Result: 10 releases, 427 records, 174 links, 19 tables of data with exact round trips, `pdt check` 0 failures; runbook in `instructions/09-add-a-release.md`. Details: [`planning/tasks/task-75.md`](planning/tasks/task-75.md).

### Task 76 — pdt-nsfg: the release expected on 2026-12-01

`DONE (2026-12-01)`, as Task 86. NCHS published NSFG 2024–2025 on 2026-12-01, and it was added to `~/pdt-nsfg` by the Task 75 runbook. Details: [`planning/tasks/task-76.md`](planning/tasks/task-76.md).

### Task 77 — QA of the published sites

`DOING`, paused since 2026-11-20. Fixed in site.py, with tests: links to `NAME@release` pages broke on 8 sites (the file names held a literal `%40`), and About and Using overflowed at phone width. Crawled so far: toolkit, anes-cdf and atus, with no broken internal links; the toolkit's home page links to the CultureWar repo, which returns 404. The rest of the crawl is listed under Stopped here. Details: [`planning/tasks/task-77.md`](planning/tasks/task-77.md).
### Task 78 — A fast common-format build: vectorized split and round trip

`DOING`, paused since 2026-11-29 for Task 81; benchmarked and planned, no code changed. `pdt.data.split`, `rebuild` and `same_cells` handle every cell in Python (the full GSS: about 50 minutes per release). Vectorize them with numpy and pyarrow, with byte-identical output files on ANES, FARS, NSFG, BRFSS and a GSS column batch, the same errors on bad input, and memory no worse. Benchmark before and after. Changes in `data.py`; `release.py` is orange's. Details: [`planning/tasks/task-78.md`](planning/tasks/task-78.md).

### Task 79 — Prepare the data releases (nothing uploaded)

`DOING`. Data releases are published for six repos: nsfg, yrbss, nhis, atus, brfss and cps-asec. The other published repos have none. The steps, and the `gh release create` command for each repo, are in the task file. Details: [`planning/tasks/task-79.md`](planning/tasks/task-79.md).

### Task 80 — Rewrite the dataset sites to explain purpose, motivation and use

`TODO (main, with Allen)`. Every page should say what it is, why it's useful and how to use it; now they're facts only. Go through the NSFG site page by page, with Allen asking questions as a user persona (an existing NSFG user with their own loading and harmonizing scripts), revise the text, and collect guidelines to apply to the other sites. Plan, out for review: [`planning/site_docs_rewrite.md`](planning/site_docs_rewrite.md). Details: [`planning/tasks/task-80.md`](planning/tasks/task-80.md).

### Task 81 — Roll out the rewritten sites, in parallel, with internal review

`DONE (2026-11-30)`: all 18 sites live on v0.2.9. Apply what Task 80 learned to the other 16 published sites: worker threads do one site each from a brief, main owns the generator, and an internal review (a fresh reviewer subagent, then verification of each finding) replaces the outside review. Plan, with Allen's decisions: [`planning/site_rollout.md`](planning/site_rollout.md). Details: [`planning/tasks/task-81.md`](planning/tasks/task-81.md).

### Task 82 — v0.3: declare instead of infer, a site model, snapshot tests

`DONE (2026-12-03)`. Phase 1 released as v0.3.0 (snapshot tests, page modules, a site model); phase 2 as v0.4.2 (release kinds, table shapes, design locations and every record's role declared on all 19 sites, C13 0 inferred); phase 3 as v0.5.0 (the deferred generator items, and four optional fields: the publisher's `pooling` rule, `imputed`, a link's `see_also`, a weight's own `replicates`, plus `design.domains`). All 19 sites on v0.5.0, 0 check failures; the 18 public ones live. Design: [`planning/v03_refactor.md`](planning/v03_refactor.md). Details: [`planning/tasks/task-82.md`](planning/tasks/task-82.md).

### Task 83 — Harmonize differences between releases

`DOING (main)`. Keep the publisher's records as published and add consistency beside them, in four tiers: standard names and representation by rule; one name per chain of linked variables; derived variables, with a recipe and author, for recodes; real changes documented only. Starts with pdt-nsfg's 20 names that differ only by case. Tier 1 for the NSFG and lineage names done in v0.2.10 (tagged; pdt-nsfg live on it). Design, with his decisions: [`planning/harmonization.md`](planning/harmonization.md). Details: [`planning/tasks/task-83.md`](planning/tasks/task-83.md).

### Task 84 — pdt-nsfg: what MarriageNSFG needs from it

`DONE (2026-12-01)`: data releases from data-2026-11-30 on; the missing codes typed (rules 0.2, a 1988 declared code); later requests are pdt-nsfg issues. MarriageNSFG now reads the NSFG through pdt-nsfg (its Task 22). It needs a pdt-nsfg data release to download, so a clone of it doesn't also need pdt-nsfg built from NCHS's files; and ten codes whose labels say missing but that pdt-nsfg types valid, one of which (1982 AGEBABY1 9999) MarriageNSFG has to null by hand. The harmonized case ID it also asked for is Task 83. Details: [`planning/tasks/task-84.md`](planning/tasks/task-84.md).

### Task 85 — A client project using a dataset repo: the failed handoff, and recovery

`DOING (main)`. MarriageNSFG's switch to pdt-nsfg needed Allen to carry questions between two agents, and `CaseID` was one of the first barriers. Diagnosis: mostly the wrong level of abstraction (one release and one file at a time), then discovery (the agent skill covers only metadata). Proposed: `pdt.load` across releases with one name per variable, data from a release, a `USING.md` contract with issues as the channel, the handoff as a repeatable test. Allen agreed (2026-11-30): `load` first, before v0.3. Steps 1–10 done (v0.2.15; NSFG and CPS ASEC data releases); open: an isolated rerun of the migration test, and tier 3 derived variables. Design, with his decisions: [`planning/client_access.md`](planning/client_access.md). Details: [`planning/tasks/task-85.md`](planning/tasks/task-85.md).

### Task 86 — Ingest NSFG 2024–2025

`DONE (2026-12-01)`: published in pdt-nsfg, data release data-2026-12-01. NCHS published the 2024–2025 NSFG public-use files on 2026-12-01: female, pregnancy and male, SAS and CSV, with codebooks, guides and a summary of changes since 2022–2023. Add them to pdt-nsfg as a current release, from sources through a new data release, and let clients know. Plan: [`planning/nsfg_2024_2025.md`](planning/nsfg_2024_2025.md). Details: [`planning/tasks/task-86.md`](planning/tasks/task-86.md).

### Task 87 — NSFG pregnancy files for the earlier cycles

`DONE (2026-12-01)`: every release has a pregnancy table, published in data release data-2026-12-01.3. pdt-nsfg had pregnancy files for its three latest releases only; the earlier cycles were added for MarriageNSFG, which doesn't need them. NCHS publishes one for every cycle from 1982 to 2015–2017. Add a `pregnancy` table to each, with the recent releases' variables, through a new data release. Plan: [`planning/nsfg_pregnancy_files.md`](planning/nsfg_pregnancy_files.md). Details: [`planning/tasks/task-87.md`](planning/tasks/task-87.md).

### Task 88 — Generator fixes after v0.3 phase 1

`DONE (2026-12-01)`: released as v0.3.1, without the redirects (Allen). Seven small fixes collected while the sites and `load` were built, held until phase 1 of Task 82 was out so each shows up as a reviewed snapshot diff: CPS ASEC's wave caution on the site, redirects for merged names, the noninterview caution in `load`'s report, concepts in the site index, NLSY97's example, a derived variable's "what changed" wording, and NSFG's first Using example. Details: [`planning/tasks/task-88.md`](planning/tasks/task-88.md).

### Task 89 — Two follow-ups from moving the sites to v0.3.1

`DONE (2026-12-02)`: released as v0.3.2; all 19 sites on it. GSS's full `pdt check` takes about 40 minutes again (Task 72 had it under 2); and USING.md's `missing_by` example names NSFG's EVRCHILN on every site. Details: [`planning/tasks/task-89.md`](planning/tasks/task-89.md).

### Task 90 — pdt-nsfg issues #9 and #10: men's MAR1DISS and MARDIS01

`DONE (2026-12-02)`: published in data release data-2026-12-02; both issues closed. #9: men's MAR1DISS is months through 2013-2015 and five categories from 2015-2017, but is one lineage, `measure: continuous` throughout, and `load` stacks months and codes in one column. #10: men's MARDIS01 (year the first marriage ended) is missing from the male table, though NCHS's 2022-2023 male codebook has it. Both from MarriageNSFG's divorce analysis. Details: [`planning/tasks/task-90.md`](planning/tasks/task-90.md).

### Task 91 — Declare NCVS's survey design

`DONE (2026-12-02)`: declared locally (pdt-ncvs; weights match the user guide's Table 1 and BJS's published rates); a replicate set per weight waits for a later toolkit batch. pdt-ncvs declares no design, so its pages name no analysis weight, and v0.4.1 names the first weight record "the file's weight" (fixed on the held v0.4.2). Declare its weights, strata, PSU and replicate sets from BJS's documentation: the collection-year weights BJS's publications use, the replicate method, and the strata and PSU held in the household file. Local only (ICPSR's terms). Details: [`planning/tasks/task-91.md`](planning/tasks/task-91.md).

### Task 92 — load: missing_by on a concept leaks onto its members (pdt-nsfg #8)

`DONE (2026-12-02)`: released in v0.4.2; #8 closed. `missing_by` keyed by a concept also changes that concept's member variables when the same request asks for them by name (TIMESMAR with number_of_marriages). A toolkit fix, on the held branch v042 for the end-of-phase tag. Details: [`planning/tasks/task-92.md`](planning/tasks/task-92.md).

### Task 93 — pdt-nsfg #11 and #12: when the first marriage ended

`DONE (2026-12-02)`: published in data release data-2026-12-02.1; #11 and #12 closed. #11: a female concept for the date the first marriage ended (DISFIRST 1982 and 1988, MARDIS01 from 1995), the lineages that start late (MARDIS01 and MAR1DISS have 1995), women's MAR1DISS from 2015-2017, and first_separation_date's changing universe. #12: men's 2002 MAREND01_H from NCHS's MAREND1 instead of MARREND4, and men's 2002 MAR1DISS. From MarriageNSFG's divorce analysis. Details: [`planning/tasks/task-93.md`](planning/tasks/task-93.md).

### Task 94 — Alpha testing round 2: new releases and an analysis for each

`DOING`, waiting for Allen to read the drafts. New releases ingested for BRFSS (2024, 2025), YRBS (2025) and NHIS (2025), with data releases; the problems they turned up were fixed in v0.6.0 and v0.6.1. Three analyses have blog drafts, reviewed cold and unpublished: `~/ObesityBRFSS`, `~/TeenMentalHealthYRBS` and `~/Loneliness` (NHIS with ATUS). Toolkit problems found since are Task 102. Plan: [`planning/alpha_round_2.md`](planning/alpha_round_2.md). Details: [`planning/tasks/task-94.md`](planning/tasks/task-94.md).

### Task 95 — Attitudes toward homosexuality in the World Values Survey

`DOING`, in `~/HomophobiaWVS`, which has its own board. How attitudes toward homosexuality (WVS and EVS F118) changed across countries, survey years and birth cohorts. pdt-wvs and pdt-evs are built, local only; the models are fitted on Unity; at the headline assumption, cohort replacement accounts for about half of the decline in disapproval. One summary post is drafted and waits for Allen's revision. The WVS is checking the Sweden 1996 coding we reported. Plan: [`planning/wvs_homosexuality.md`](planning/wvs_homosexuality.md). Details: [`planning/tasks/task-95.md`](planning/tasks/task-95.md).

### Task 96 — Measuring change in acceptance of homosexuality: what we can contribute

`DOING`, in `~/HomophobiaWVS`. Measurement and analysis that existing reports (the Global Acceptance Index, OWID, ILGA) could take in. Output 1, the estimates dataset: 0.3.0 is published with a [country site](https://allendowney.github.io/HomophobiaWVS/), and 0.4.0 (more countries) and a redesigned site are built locally. Output 2, the record of how each survey asked the question, is shelved, since the WVS site stopped serving documentation downloads. Output 3, laws and opinion, hasn't started. Plan: [`planning/acceptance_report.md`](planning/acceptance_report.md). Details: [`planning/tasks/task-96.md`](planning/tasks/task-96.md).

### Task 97 — Agent-built event datasets: territorial conquest and others

`DOING`. A new kind of PDT dataset: facts that no one publishes as a file, found, checked and sourced by agents. The pilot reconstructs when married women could take a job without a husband's permission, and compares it with the World Bank's panel. On 18 held-out countries, 1970–2024, after blind adjudication and Allen's rule decisions, the two agents found 9 and 10 of 10 changes within a year. Phase 4 (1900–1969) is frozen, but its held-out run (`ext-ho1`, 15 countries) stopped within a minute of starting on 2026-12-29, with no histories recorded. The sampled human review is deferred. Design: [`planning/pilot/phase4_design.md`](planning/pilot/phase4_design.md); criteria for topics: [`planning/progress_datasets.md`](planning/progress_datasets.md). Details: [`planning/tasks/task-97.md`](planning/tasks/task-97.md).

### Task 98 — Embedding search for topic queries

`DONE (pdt-gss, provisionally, 2026-12-30)`. Added an experimental `similar` filter to `pdt search` that ranks variables by embedding similarity to a query (bge-small, the `embed` extra, `pdt embed`), and explored how embeddings behave on survey metadata, in eleven notebook rounds on pdt-gss. In round 8, agents in the eval harness with a `similar` command found 0.94 to 0.96 of the mental-health hits (0.78 and 0.93 without it, two runs each); the stronger evidence is how they used it. The filter's text includes the variable's module names (round 9); it's in the agents' SKILL.md since the wrap-up. pdt-gss gained module groups and variants groups. GSS against ANES (round 10): a good candidate list, no threshold for a match. Closed after the fourth review; what comes next is learning from use. Follow-ups: Tasks 99 to 101. Plan: [`planning/embeddings_design.md`](planning/embeddings_design.md). Details: [`planning/tasks/task-98.md`](planning/tasks/task-98.md).

### Task 99 — Cross-survey variable discovery

`TODO`. Given a variable in one survey, find its counterparts in others (GSS, ANES, then more), and say what kind of match each is: replication, harmonizable by recoding, same construct, related construct, or only similar in wording or format. Task 98's round 10 found that embeddings rank a counterpart near the top but can't tell whether one exists, so an agent would confirm candidates from the records. Background: [`planning/embeddings_design.md`](planning/embeddings_design.md) (round 10 and the fourth review).

### Task 100 — Named measurement instruments

`TODO`. Record which items belong to established scales (the CES-D, the PHQ, personality inventories) as groups, with their sources. The instrument is often the most informative context for an item and is often missing from the metadata: in Task 98's round 9, `cesd2` ("your sleep was restless") stayed hard to find because its module is "ESS Health". Useful with or without embeddings. Background: [`planning/embeddings_design.md`](planning/embeddings_design.md) (round 9 and the fourth review).

### Task 101 — Related-variable links on site pages

`TODO`. A "related variables" list on each variable's site page, from its embedding neighbours with versions and battery siblings shown apart. Task 98's round 5 found that the nearest neighbours are mostly versions and siblings, and past them good related variables. Background: [`planning/embeddings_design.md`](planning/embeddings_design.md) (round 5).

### Task 102 — Toolkit batch after v0.6.1

`DOING`. v0.7.0 tagged on 2026-12-31 (Task 94 fixes, the `similar` filter). v0.8.0, v0.8.1 and v0.8.2 tagged on 2027-01-01: `terms.ai_data_processing` for AI processing of data files (Task 96), an Examples section on dataset sites, and the reader, derive and load changes for pdt-yrbss (Task 103). v0.8.3 and v0.8.4 on 2027-01-02: `ai_data_processing` narrowed to direct AI processing of the original data; `load` doesn't print a caution when only a `same_item` link's variable label changed. Left: moving the sites still on v0.6.x at the next sweep, pdt-evs's `not_allowed` value and note, and pdt-brfss's key (that repo). Details: [`planning/tasks/task-102.md`](planning/tasks/task-102.md).

### Task 103 — pdt-yrbss on CDC's single-year national files

`DOING (yellow)`: rebuilt and published. pdt-yrbss has one release per survey year, 1991–2025, linked across years, plus sadc-2025 for transgender identity in 2025; data release `data-2027-01-01.1` (sadc-2025 holds the whole 2025 slice and supplements yrbs-2025), on toolkit v0.8.2, `pdt check` with no failures. Sexual identity for 2015–2019 is in ([pdt-yrbss #9](https://github.com/AllenDowney/pdt-yrbss/issues/9), note posted, left open). Left: TeenMentalHealthYRBS moving to the new release, then its Examples entry. Plan: [`planning/yrbss_single_year.md`](planning/yrbss_single_year.md). Details: [`planning/tasks/task-103.md`](planning/tasks/task-103.md).
