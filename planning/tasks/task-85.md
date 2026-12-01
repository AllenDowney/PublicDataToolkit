# Task 85 — A client project using a dataset repo: the failed handoff, and recovery

The design: [`../client_access.md`](../client_access.md).

## Description

A design goal: someone who uses a dataset repo like pdt-nsfg should be able to point an agent at it, and the agent should find the right way to get the data. Allen tested this with MarriageNSFG (its Task 22: read the NSFG through pdt-nsfg), and it went badly. He had to carry questions back and forth between a MarriageNSFG agent and a pdt-nsfg agent. The NSFG ID, `CASEID` in every release but `CaseID` in 2022-2023, was one of the first barriers. Is the problem the level of abstraction the dataset repos offer, or whether client agents find it?

## Progress

- 2026-11-30: task and design written (main), from MarriageNSFG's Task 22 notes and pdt-nsfg's agent files and README. The diagnosis is mostly abstraction: pdt-nsfg offers one release and one file at a time, so the client built its own stacking, name maps and recodes. Discovery is second: `agent/SKILL.md` covers only searching the metadata, and the README sends readers to CDC's raw files. The design proposes:
  - `pdt.load`: stacked, one name per variable, missing values typed, with a report;
  - reading the data from a data release;
  - a generated `USING.md` contract, with GitHub issues as the client's channel;
  - sharing the client's recodes back as derived variables;
  - the handoff as a repeatable test.

- 2026-11-30: the MarriageNSFG agent's own account (pasted by Allen) agrees with the diagnosis and adds four points, now in the design:
  - the agent index leads with release × table;
  - survey facts are mixed into client code (the interview date's three names, the 9xxxx month-unknown codes, inapplicable meaning none);
  - the client learned the interface from the toolkit's planning notes and source;
  - the migration test rewarded the lowest level.

  The design gains: survey facts move to the dataset repo (1a); an index led by the survey-level view; the published surface as the whole contract; two isolated tests (a research question, and the migration).

- 2026-11-30: outside review (Allen asked for it), triaged in [`../review_3.md`](../review_3.md): 23 findings, all accepted. The design now has:
  - four failures (access, abstraction, knowledge, discovery);
  - the principle: PDT owns operations, not the researcher's decision to use them;
  - four categories of knowledge in place of the second-client test;
  - chain names as a public API, kept in `metadata/chains.jsonl`, with rename, merge and split rules;
  - a small `load` v1: a structured report with an availability matrix, an error on ambiguity, (release, CASEID) as the key, `design=` and `version=`;
  - three layers of tests;
  - GSS and CPS ASEC worked through on paper before the contract is fixed;
  - the reviewer's order of work.
- Checked for the review: NSFG CASEIDs recur across releases (1,898 of 1988's are in 1982; 5,131 of 2002's are in 1988). Every NSFG source is `redistribution: ship`.

- 2026-11-30: step 1 done, locally (toolkit main f94b9df, version 0.2.10; pdt-nsfg main 863583c; neither pushed nor tagged):
  - **Standard names (Task 83):** `naming.standard_case`, a record's `published_name`, the publisher's file read by that spelling, `extract --published-names`, and C2 checks.
  - **Lineage names:** `pdt.lineages` keeps `metadata/lineages.jsonl`. A first rule names lineages as the site names pages, then the names stay fixed. A merge aliases the smaller lineage's name; a split retires a name with its successors, and a retired name is never reused; a hand rename keeps the old name as an alias. `pdt views` refreshes the file; C1 validates it (schema/lineage.schema.json); C2 fails if it's stale. Site pages are named from it. STANDARD §5.5.
  - **Regression:** all 17 other sites regenerated with the new code: pages identical, lineage files valid (9,509 lines), `pdt check` clean.
  - **pdt-nsfg:** 147 lineages. The CaseID, agebaby1 and other pages are now CASEID, AGEBABY1 and so on, with NCHS's spelling shown on each page. Its data files were rebuilt with standard names; values unchanged, round trip exact.
  - **Noticed:** some rule-made names are awkward as public names (BRFSS `ADDEPEV2@2016`, where two lineages end in the same name). These are the existing page names; hand renames with aliases fix them later.

- 2026-11-30 (Allen): v0.2.10 tagged and pushed with pdt-nsfg; the live CASEID page serves library 0.2.10. The other 17 sites stay on v0.2.9 until their next regeneration.

- 2026-11-30: step 2, the contract, written: [`../load_contract.md`](../load_contract.md). It covers the call, what `load` does in order, the errors it raises, and the structured report. Worked on paper against the NSFG, GSS and CPS ASEC, it holds for all three without dataset-specific options. It found five gaps in what the dataset repos declare:
  - NSFG: no design declared for 1982–2015-2017 (wrong: the weights were declared at the table level; what was missing was strata and clusters for 2002–2015-2017; corrected in step 3);
  - GSS: no key;
  - CPS ASEC: no caution that households recur in consecutive years;
  - CES: its cumulative and yearly files are all `current`, so `releases="current"` overlaps;
  - NSFG: the interview date is four lineages.

- 2026-11-30: step 3 done in pdt-nsfg (525c02a, local), as Task 84's second item:
  - **The rules:** NCHS's two missing-code rules are now version 0.2, adding the labels "Missing" (unspecified), "Don't know/refused" (dk, refused) and "Don't know, don't remember" (dk). The ten codes in Task 84 are now missing, and no other code changed.
  - **The design:** SEST and SECU (SECU_R in the 2002 female file) were added for 2002–2015-2017, with NCHS's labels quoted in each table's design note. For 1982–1995 the notes say the setup programs list no stratum and cluster.
  - **The test:** `tests/test_missing_codes.py` fails on any valid code labeled like a missing value. Its two listed exceptions are QDICMO's "(Month unknown)" dates and STRLOPER's "type unknown" category.
  - **Checks:** `pdt check` reports 0 failures, and every data file's round trip is exact.

- 2026-11-30: step 4 done, locally: `pdt.load` v1 in `lib/pdt/loader.py`, version 0.2.11 (not tagged). It follows the contract except `version=`, which waits for the data release (step 5):
  - the call and the refusals as specified;
  - the structured `LoadReport`;
  - numeric columns stay numeric after stacking;
  - one representation transform the contract didn't list: a release that stores a numeric variable as text (the NSFG's 2002 CASEID) is read as numbers when the other releases store numbers, and the report says so.

  Tests: 10 layer-1 tests in `lib/tests/test_load.py`, 414 in all.
- Run on pdt-nsfg's real data: FMARITAL, AGEBABY1, CMBIRTH, CMINTVW, AGE_R and PARITY across ten releases with `design=True` give 75,769 rows, all numeric, key (release, CASEID). Strata and clusters are filled from 2002 on and null before.
- Gaps the availability matrix shows:
  - 1982 CMBIRTH isn't linked to the later CMBIRTH (`not_connected`);
  - AGEBABY1 is stored without its decimal point (2408 is 24.08 years), with no `implied_decimals` declared.

  Both are step 8 items.

- 2026-11-30 (Allen): v0.2.11 tagged and pushed with pdt-nsfg (live; the new design pages serve).
- 2026-11-30: step 5 done (Allen approved publishing):
  - **Fetching:** `pdt.remote` takes `"owner/name"` and fetches three things: the repo at a `data-YYYY-MM-DD` tag (its metadata, without views or data), the release's `manifest.json`, and only the common-format files a request needs. Each file is checked against the manifest's SHA-256 and cached under `~/.cache/pdt`. A damaged cache entry is fetched again; a download that doesn't match is an error.
  - **`load`:** `version=` pins a release. With no version, `load` takes the latest data release and warns that it did.
  - **Packaging:** `pdt package` writes `manifest.json`.
  - **The standard:** STANDARD §8 describes the tag scheme and the manifest.
  - **Tests:** a fake-GitHub test covers download, cache, latest, and tampered files.
  - **Releases:** toolkit v0.2.12 is tagged and pushed. pdt-nsfg's first data release, `data-2026-11-30`, is on 525c02a: 19 common-format files, 22 of NCHS's data files, SHA256SUMS and manifest.json, 679 MB. The release notes carry NCHS's notice.
- Checked from GitHub with an empty cache: `load("AllenDowney/pdt-nsfg", ["CASEID", "FMARITAL", "AGEBABY1"], table="female", version="data-2026-11-30")` gives 75,769 rows from ten releases, with no warnings. It downloaded 4.3 MB (the ten female files and the metadata), not the 679 MB release.
- A process note: one commit went in with two failing tests, because a `| tail` hid pytest's exit code; it was fixed in the next commit. Test commands now gate on pytest's own status.

- 2026-11-30: step 6 done, locally. Toolkit 0.2.13 (`lib/pdt/using.py`); `pdt views` now writes:
  - **`USING.md`** at the repo's root:
    - install;
    - a `load` example from the dataset's own key, variables and weights, using the latest data release when there is one, or a local build when the terms don't allow one;
    - a three-way table: `load`, search, `extract`;
    - names;
    - what the repo does for a client and what it leaves to them;
    - terms;
    - how to report a problem.
  - **`.github/ISSUE_TEMPLATE/`**: forms for a data problem, a link problem and a request. The proposed fix is optional.
  - **`agent/SKILL.md`** opens with "Using the data" (the table, the `load` example, and "don't write your own loop or name map"). Its search examples now use the dataset's own waves and forms, not the GSS's 1988 form A or ANES's thermometers.
  - **`agent/index.md`** opens with "Getting the data" and "Variables across releases": one row per lineage, with its releases and the names it had. Above 300 lineages it points to `variables.txt`.
  - **The template:** its README and CLAUDE.md point clients to `USING.md`.

  pdt-nsfg's README and CLAUDE.md do too. Its generated example runs as written from GitHub: 75,769 rows, no warnings. `USING.md` was also generated for the GSS, CPS ASEC, CES and Pulse without errors, and their examples follow the contract (GSS: one release, `waves=`, `weight=`; CES: `releases="cumulative"`).

- 2026-11-30 (Allen): v0.2.13 tagged and pushed with pdt-nsfg. The live site serves library 0.2.13, and `USING.md` is on GitHub. Step 7 will be run by Allen in a fresh session, away from the local checkouts, from the brief in [`../discovery_test.md`](../discovery_test.md). The brief has a prompt with no hint of the interface, a scoring sheet, and the problems the agent is expected to meet.

- 2026-11-30: step 7 done. Green ran a fresh headless agent from the brief, and main scored it ([`../discovery_test.md`](../discovery_test.md), Results).
  - **Discovery passed:** USING.md was read on its second call; `load` with `version=` from GitHub; nothing read outside the published repo; no loops over releases, no name maps.
  - **The remaining gap:** concepts whose variable has a different name in each release (birth date, interview date, first-marriage date, ever married, age), plus a few representation and semantic facts.
- 2026-11-30 (Allen): such concepts are declared by the repo (`concepts` in dataset.yaml), not hand links, so STANDARD rule 2 stands.
- 2026-11-30: step 8 done, locally, as toolkit 0.2.14 and pdt-nsfg ab20e02 (branch `step8`):
  - **Toolkit:** declared concepts (schema, C2, `load` takes a concept's id and quotes each variable's label in the report, index.md and USING.md list them, STANDARD §5.6), and a key for a release without tables.
  - **pdt-nsfg, concepts:** `interview_date`, `birth_date`, `first_marriage_date` and `age_at_interview`, with each release's variable and its quirks noted, and what's left out and why. `ever_married` isn't a concept, because its coding differs by release; it's a derived variable for later.
  - **pdt-nsfg, decimals:** implied decimals for AGEBABY1 (2 places through 2013-2015; NCHS switched to whole years in 2015-2017), ADDEXP (1) and MAR2P (2), with NCHS's words where it states the scale and dated judgments elsewhere.
  - **pdt-nsfg, gap links:** same-named variables linked across gaps (1982 CMBIRTH to 2002, STRLOPER, MARSTAT), the old lineage names kept as aliases.
  - **pdt-nsfg, design:** 1982's strata and clusters (PSEUDOST, PSUCODE), which the step 3 note wrongly said it lacked. The 1982 and 1988 weights sum to about 10× and 100× later releases, which their notes now say. The 1995 note names COL_STR.
  - **pdt-nsfg, correction:** 1982 FMAR1MO's code 0, "Never been married", is now inapplicable.
  - **pdt-gss:** key (year, id), unique over 75,699 rows (branch `key`).
  - **pdt-cps-asec:** a caution quoting Census, "only fifty percent of the sample is included in two consecutive years" (branch `caution`). The site doesn't show a wave caution where the waves are releases; that's for the generator list.
- Open from the test:
  - 1982 CMBIRTH's 21 values from 9486 up, and R7_CM's 9995, look like dates with the month unknown, but the setup program doesn't say. Their notes flag them.
  - Partial dates in general (1988's 9xxxx) and an `ever_married` derived variable wait for tier 3.

- 2026-11-30 (Allen): published. Toolkit v0.2.14 is tagged. pdt-nsfg, pdt-gss and pdt-cps-asec are merged and pushed, GSS's workflow and CPS's `_commit` pinned to v0.2.14; all three sites serve library 0.2.14. NSFG data release `data-2026-11-30.1` is on ab20e02 (43 assets), and pdt-nsfg's examples now read it. Unpinned, `load` from GitHub reads it as the latest, and AGEBABY1 is in years in every release.

- 2026-11-30 (Allen): step 9 handed to green, from the brief [`../research_test.md`](../research_test.md). Run A: the open task again. Run B: the specified replication against MarriageNSFG's numbers. Run C: migrating MarriageNSFG's pre-switch commit.

- 2026-11-30: step 10, `load` on CPS ASEC and GSS with real data, done locally (toolkit branch `v0215`, c506554, not pushed while step 9 runs). The contract held:
  - CPS ASEC persons: 1,086,858 rows over seven years in 6 s, key (release, PH_SEQ, P_SEQ), MARSUPWT divided by 100, Census's caution about consecutive years in the report;
  - GSS: one release; it refuses to stack the two revisions, names the overlap, asks for one of five weights, and keys by (year, id).

  Fixed:
  - the report's `availability_by_wave` (years and ballots, from the records), which the contract promised;
  - `not_asked_from_availability` passed through to the extract;
  - implied decimals reported for key and design columns too;
  - a warning when `design_weight` is null (GSS wtssall ends in 2018);
  - all-null design columns are numeric;
  - the report lists the table's references, so a client knows how to join household or family to person;
  - `USING.md` examples prefer variables in many waves with a question (GSS: `age`, `sex`, not `dk`).

  Noticed:
  - GSS types a ballot's unasked items as inapplicable, not not-asked, so `not_asked_from_availability` doesn't split them (the records' typing, not `load`);
  - CPS ASEC's household file includes noninterview households (HTOTVAL 0, weight 0), which its table description warns about but the report doesn't relay.
- GSS's terms are `build-only`, so `load` reads a local build. CPS ASEC's are `ship`, so it can have a data release.

- 2026-11-30: step 9 done; green ran it and main scored it ([`../research_test.md`](../research_test.md), Results).
  - **Run A (open):** used the concepts by name. Its per-release code is down to tier 3 items: 1988's first-marriage date, 1982's ever-married, and birth months where NCHS gives only years.
  - **Run B (replication):** matches MarriageNSFG within 0.3 points in every birth decade, inside every percentile band.
  - **Run C (migration):** succeeded, with every difference explained and one regression it fixed. But it wasn't isolated: it used the machine's `MarriageNSFG` conda environment (an editable install of ~/MarriageNSFG), so its baseline `make data` rewrote `~/MarriageNSFG/data/interim` (ignored files). It also read the local ~/pdt-nsfg data through library internals. That's for Allen; the toolkit doesn't modify MarriageNSFG.
- 2026-11-30 (Allen): after step 9, publish step 10. Done:
  - toolkit v0.2.15 tagged and pushed;
  - pdt-cps-asec's first data release, `data-2026-11-30` (30 assets, 1.1 GB). `load` from GitHub with an empty cache downloaded 28 MB for the person files of all seven years;
  - pdt-cps-asec's README and CLAUDE.md point to USING.md;
  - pdt-nsfg, pdt-gss and pdt-cps-asec regenerated with 0.2.15 and live on it.
- Task 85's ten steps are done, except a clean rerun of the migration test (Run C) in an isolated environment.

- 2026-11-30: the other 15 sites are on the client contract and live:
  - each regenerated, with a lineage file, `USING.md`, issue forms, and a pointer to `USING.md` in its README and CLAUDE.md;
  - 0 check failures, and pages unchanged apart from the generator's comment;
  - 14 pinned to v0.2.15, and NLSY97 to v0.2.16. NLSY97's mixed waves crashed `USING.md`'s example picker, so v0.2.16 fixes that with a test (Allen OK'd the tag);
  - NHIS's DAAF export regenerated;
  - every deploy checked.
- 2026-11-30: marriagensfg-56 finished MarriageNSFG's Task 22 cleanup, locally:
  - `read_pdt` goes over `pdt.load` with `data-2026-11-30.1`;
  - the double scaling of ADDEXP and AGEBABY1 is removed;
  - the cohort tables are identical to f30073b.

  It filed three issues on pdt-nsfg, the issue channel working as designed:
  - #1, 1988's date code 0 typed valid: fixed in pdt-nsfg (`declared_codes` in build/slice.yaml, a hand origin with the evidence), locally;
  - #2, a concept and its variable asked together nulled the variable: a `load` bug, fixed in 0.2.17 with a test;
  - #3, client docs: `help(load)` pointed to this planning file; `missing=`, the column order and the cache were undocumented; no retry on an expired download URL. Fixed in 0.2.17: `help(load)` and `USING.md` document them, `$XDG_CACHE_HOME` is honored, and downloads are retried.

  Published (Allen): toolkit v0.2.17; pdt-nsfg data release `data-2026-11-30.2`, whose examples now pin it. Checked from GitHub: F19M1MO has no zeros, and R7_CM and `interview_date` both fill. Issues #1–#3 closed with notes. marriagensfg-56 told to move to v0.2.17 and `data-2026-11-30.2` and drop its 1988 hand fix.

- 2026-11-30: review of MarriageNSFG's use of `load` (Allen asked).
  - **Calls:** correct. It pins the version, uses the concepts and the design weight, makes one request per table, and filed precise issues.
  - **Structure:** the fixed-width era's. The stacked frame is split per release, renamed through a ~200-entry per-release map, recoded by 21 per-cycle readers, and stacked again. It emulates the old dtypes and carries an old `anycoll` null bug.
  - **Cause:** every brief, including Task 75's plan and main's cleanup prompt, asked for a hash-identical migration.
  - **Next:** a refactor brief judged on the cohort results, sent to marriagensfg-56 (Allen).
- 2026-11-30 (Allen): `missing_by={variable: {type: value}}` for one variable's replacements; `missing=` values checked (known types, scalars). In 0.2.18, local; MarriageNSFG reported that v0.2.15 silently took a nested value.

- 2026-12-01 (Allen): v0.2.18 tagged and pushed; pdt-nsfg's USING.md documents `missing_by`; marriagensfg-56 told.
- 2026-12-01: marriagensfg-56 finished phase 2 locally (79dbf62, 2a671b7, d22f88d; not pushed):
  - **Structure:** read_female() and read_male() each make one `load` request and write every recode once, naming a release only where NCHS's codes differ. `_cycle`, the per-release map and the 17 per-cycle readers are gone; marriage.py went from 1,428 to about 570 lines.
  - **What remains:** a table-wide name map, plus small per-release maps for the 1982–1995 marriage-end, divorce and separation variables and some male variables. Those are asked of pdt-nsfg as #4–#5; the partial dates are #6, and documenting why `first_marriage_date` uses MARDAT01 is #7.
  - **Results:** fixing the null handling found 5 respondents miscounted as never married. With them and `first_marriage_date` (81 more dates), married by 25 moves by at most 0.07 points for women.
- Open on pdt-nsfg: issues #4–#7, all tier 3 or concept work.

- 2026-12-01: marriagensfg-3a switched MarriageNSFG to pdt-nsfg's derived variables (d60c522, not pushed). Only 4 women in 1988 changed, each married more than once, whose old fallback took a later marriage's date. The cohort tables moved at most 0.04 points. It also added 2024–2025 as cycle 13, on purpose (609193b).
- It noted that `releases="current"` picks up a new release silently when a client moves to a newer data release. `USING.md` now says so, and says to name releases or check the report (toolkit 4eacc36, local; goes out with the next tag).

## Decisions

- 2026-11-30 (Allen), the contract's three choices: `design_weight`/`design_strata`/`design_psu`; every current release by default, stopping on overlap; `design=True` stops where a release declares no design.
- 2026-11-30 (Allen): `load` first, then discovery; before v0.3; GitHub issues as the channel; pdt-nsfg's data release once `load` reads it.

## Findings

- 2026-11-30: MarriageNSFG's `read_pdt` calls `pdt.extract(original=True)` once per release and table. It keeps a `{our name: NCHS name}` map for 1982–1995, lowercases every column, and applies ADDEXP/10, AGEBABY1/100, the +9000/+90000 adjustments and the FMARITAL remap itself. It found codes labeled missing that pdt-nsfg types as valid (1982 AGEBABY1 9999, 1988 QDICMO 0, 99898 in date variables, FMARIT 0).
- pdt-nsfg has no GitHub data release. Its `agent/SKILL.md` doesn't mention data access, and its examples come from other datasets.
- Task 83's v0.2.10 work (standard names) is committed on branches: toolkit worktree branch `v0210` (f3980d5) and pdt-nsfg branch `standard-names` (a90d152). It hasn't been merged or released, and pdt-nsfg's views haven't been regenerated with it. With it, the other 18 sites' pages come out unchanged. pdt-nsfg's data files were rebuilt from main afterwards, so the MarriageNSFG thread still reads what it expects.
