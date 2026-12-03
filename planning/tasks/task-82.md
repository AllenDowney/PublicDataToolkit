# Task 82 — v0.3: declare instead of infer, a site model, snapshot tests

The design, with Allen's decisions: [`../v03_refactor.md`](../v03_refactor.md).

## Progress

- 2026-12-01 (Allen): start, after Task 85 (`load`) and the derived variables.
- 2026-12-01: phase 1, step 1 done, locally:
  - **Fixtures:** `lib/tests/fixtures/sites/` holds copies of six sites' records (NSFG, GSS, CPS ASEC, NLSY97, FARS, CES), 5.5 MB, made by `lib/tests/fixtures/make_site_fixtures.py`. Five are copied whole. GSS is trimmed to 37 variables covering its kinds: key and design, ballots, a correction, two batteries, a rename, data_revised, a cumulative variable built from yearly items, and a shared code list.
  - **Snapshots:** `lib/tests/test_site_snapshots.py` builds each and compares 63 pages, reduced to text with version numbers and hashes blanked, with `lib/tests/snapshots/` (620 KB). `pytest --update-snapshots` accepts a reviewed change. The snapshots are taken from v0.2.19, the current generator, not v0.2.9 as the design first said, since the sites have moved on.
  - **Tests:** 491 in all.
- Noticed in the snapshots, to fix after the refactor as reviewed diffs: a derived variable's page says pdt-nsfg "lists what changed in NCHS's documentation" across releases, which doesn't fit a variable the repository defines.

- 2026-12-01: phase 1, step 2a done, locally (branch v03-split, 2ff28fe):
  - `site.py` (4,349 lines) is split into `sitecommon.py` (helpers), six page modules (`site_home`, `site_about`, `site_using`, `site_release`, `site_variable`, `site_changes`) mixed into `Site`, and the `Site` core (1,614 lines).
  - The source moved as is; all 63 snapshots match, and all 491 tests pass.
  - `GENERATOR_MODULES` now lists every module the views depend on. It had missed using.py, lineages.py, derive.py, universe.py, design.py and names.py.
- Also on the branch: `remote.parse_spec` no longer mistakes a cache folder under the working directory for a local repo (4b25070).

- 2026-12-01: phase 1, step 2b, first stage done, locally (v03-split, c87a057):
  - **The model:** `lib/pdt/sitemodel.py` holds `SiteModel`, the state built from the records (lineages, page paths, code lists, histories) and 35 fact methods (designs, examples, changes, links, same-name reasons, paths, the kinds of release). `Site` inherits it.
  - **Standalone:** `SiteModel(root)` builds no page.
  - **Fact tests:** `lib/tests/test_sitemodel.py` checks facts without wording. NLSY97 person_year's weight is local and its strata and PSU are in person, on PUBID; FARS's releases are waves with no revisions; CPS ASEC's person key is (PH_SEQ, P_SEQ).
  - **Sizes:** site.py is 1,160 lines, sitemodel.py 606.
  - **Checks:** snapshots unchanged; 497 tests.

- 2026-12-01: phase 1, step 2b done, locally (v03-split, 384bf2f, bc0213a, 7f33149):
  - **Per-page facts:** `SiteModel.variable_facts`, `release_facts` and `using_facts` return dataclasses (`VariableFacts`, `ReleaseFacts`, `UsingFacts`) holding what each page states. `variable_page`, `release_page` and `using` read them and only write the words.
  - **The model stands alone:** `SiteModel(root)` no longer reaches into `Site`. `compare_records` returns its code rows as data, and the variable page formats them. `LONG_LIST`, `CHANGE_RANK`, `PLAIN_RELATIONS`, `PLAIN_MISSING`, `how_linked` and `examples` moved into the model. Before this, `SiteModel(root).changed_pairs()` failed for lack of `means_text`.
  - **Fact tests:** 8 more in `test_sitemodel.py`. Variable: a derived variable's inputs, a lineage that ends early, corrections here and in other releases, groups, a shared code list, a labeled code outside the range. Release: first and last releases and their changes, other files and references, keys, a reshaped file, corrections. Using: the examples, manual downloads, implied decimals.
  - **Sizes:** site.py 1,067 lines, sitemodel.py 1,035, site_using 448, site_release 489, site_variable 619.
  - **Checks:** snapshots unchanged; 505 tests. Every page of all 19 dataset sites (13,180 pages), built with the code from before the split (2ff28fe^) and with 7f33149, is byte-identical (manifests aside).
- Noticed: NSFG's Using page takes its first example variable, `MAREND01_H`, from the derived variables. A NCHS variable would make a better first example. This is for the generator fixes after phase 1, not now, since phase 1 leaves pages unchanged.

## Next

Release v0.3.0 (phase 1 complete): merge v0220's 4eacc36 (the USING.md note on new data releases) into v03-split, then merge to main, tag and push with Allen's OK. Then phase 2 (declared fields).

- 2026-12-02 (Allen): start phase 2. The specification is in [`../v03_refactor.md`](../v03_refactor.md) ("Phase 2 specification"): the fields, the roles, C13, and the steps. Released as v0.4.0. One change from the design: `revision` isn't a release `kind`, since `supersedes` says it.
- 2026-12-02: phase 2, step 1 done, locally (toolkit branch v040, 2f3118e, version 0.4.0):
  - **Fields:** releases' `kind`, `built_from` and `supersedes`; tables' `shape`; `design.table_holds`; weights' `applies_to`; records' `role` (nine roles, STANDARD §4.1). Strata and PSU stay plain names, which every reader expects; `table_holds` says which design variables `design.table` holds.
  - **Code:** `lib/pdt/declared.py` reads each field and falls back to the old inference. The site model, the page modules and `load` use it; a declared role overrides, and an absent one gives each page's old expression.
  - **C13** (warn) reports what was inferred, by field. `applies_to` isn't reported: the GSS's five weights are alternatives, not per-variable weights.
  - **Checks:** 526 tests (6 new in test_declared.py). All 19 sites built with v0.3.2 and with v040 are identical (13,304 files) apart from versions. USING.md snapshots now blank the toolkit pin.
  - **C13 today:** every site lacks release kinds and roles; NHANES (9 tables) and NLSY97 (1) lack `table_holds`; NLSY97 lacks `shape`; the GSS and YRBSS each have a superseded release that nothing names.
- 2026-12-02 (Allen): v0.4.0 released (merged as f9aa638, tagged and pushed; 526 tests pass). Step 2 with more worker threads. The split, by kind of dataset:
  - red, after Task 90: NSFG, NLSY97, CPS ASEC (the waves, a reshaped file, flags);
  - orange: GSS, ANES CDF, CES, YRBSS (cumulative files, a revision, a compiled release). Assigned 2026-12-02; ANES CDF first;
  - yellow: BRFSS, NHIS, NHANES, MEPS (design in other tables, per-variable weights). Assigned 2026-12-02; MEPS first;
  - green: ATUS, Pulse, HINTS, NSDUH (many releases or variables). Assigned 2026-12-02; NSDUH first;
  - blue: FARS, Chicago Crimes, PISA, NCVS (administrative records, replicate weights; NCVS stays local). Assigned 2026-12-02; blue reports FARS first, to test the brief. Task 79 stays paused.

## Step 2, green (ATUS, Pulse, HINTS, NSDUH)

- **2026-12-02, pdt-nsduh, done locally (0fbc678).** C13 reports 0 inferred, and `pdt check` 0 failures.
  - **Declared:** each release (2023, 2024, 2025) is a `wave`, one survey year. There's no `supersedes`: 2023's v2 file replaced SAMHSA's v1, but v1 isn't a release here. No tables, so no `shape` or `table_holds`. No `applies_to`: there's one weight.
  - **Roles,** by rule `nsduh_role` in the build: identifier 1, weight 1, design 2, answer 18, recode 29 per release (31 in 2025). An answer has question text in the codebook. A recode is one whose codebook entry lists its source variables, or whose SAMHSA label marks it a recode ("RC-") or imputation-revised ("IMPUTATION REVISED", "IMP REV"). slice.yaml's `roles` is the hand fallback, and no record needed it.
  - **Schema gap (sent to main):** v0.4.0's schema doesn't list `role` among `provenance.fields`, so a role can't say where it came from. The build sets `role` and leaves its provenance out until the schema allows it.
  - **Pages:** 33 of 94 changed.
    - 29 recode pages now say "its definition and codes" and explain why the question text can't be compared. Right: SAMHSA computes these. Before, with no `variable_type`, they were treated as ordinary not-asked variables.
    - KSSLR6MON, a 0–24 score, said "its values" and now says "its definition and codes". "Recode" is right, but "codes" is slightly worse for a score (generator wording, sent to main).
    - About and Using differ only because the old pages were built from a `git archive` with no remote. That's an artifact of the comparison, not a change.
- **2026-12-02, pdt-hints, done locally (08d6b60).** C13 reports 0 inferred, and `pdt check` 0 failures.
  - **Declared:** each cycle is a `wave`. NCI's updated files (February 2025 for HINTS 5 Cycle 4, August 2025 for HINTS 6 and 7) are revisions within a release, not releases here, so there's no `supersedes`. No tables; one weight, so no `applies_to`.
  - **Roles,** by rule `hints_role`. identifier: HHID. weight: PERSON_FINWT0. design: VAR_STRATUM, VAR_CLUSTER and the 50 replicate weights. answer: question text, or a label that starts with an item number ("J6A."). recode: NCI's label says derived, recode, imputed, a scale or a score. The rest are hand roles in slice.yaml, with `role_notes`:
    - the geography codes and fielding details are administrative;
    - STRATUM, the sampling stratum, is design;
    - BMI and the reconciled household counts are recodes;
    - CommitmentStmt is an answer.
  - **Counts:** HINTS 5 Cycle 4: answer 332, recode 34, administrative 12, design 53, weight 1, identifier 1. HINTS 6: answer 365, recode 43, administrative 14. HINTS 7: answer 357, recode 43, administrative 15. (HINTS 6 and 7 also have design 53, weight 1, identifier 1.)
  - **Pages:** 68 variable pages changed (and About and Using, from the no-remote comparison).
    - 63 recode pages: "its definition and codes" and the inputs caveat. Right.
    - 5 answers whose codebook entry gives no separate question text (Beer_CancerRisk, Beer_HeartRisk, HeardGenTest_NotSure, SleepWeekendHr2, CommitmentStmt) now say "Who was asked" and "Kind of answer". Right.
    - SleepWeekendHr2 (hours) says "the response codes", where "its values" was better (generator, sent to main).
- **2026-12-02, pdt-pulse, done locally (6c1d83b5, docs b6b1b102).** C13 reports 0 inferred, and `pdt check` 0 failures.
  - **Declared:** all 72 releases are `wave`, one week or cycle each. No `supersedes`. No `design.table`: the replicates name their own table. No `applies_to`: HWEIGHT is the household weight, an alternative rather than a per-variable weight, and is limited by `waves`.
  - **Roles:** by kind, in slice.yaml beside `variable_type`. SCRAM is identifier. WEEK, CYCLE and EST_ST are administrative: WEEK and CYCLE are constant within a release, and EST_ST is attached from the address. The weights are weight, and the items and demographics are answers. Where Census's dictionary gives the question number as "Recode of", the role is recode (RRACE, RHISPANIC).
  - **Counts over 1,595 records:** answer 959, recode 144, administrative 216, weight 132, identifier 144.
  - **Pages:** 2 of 191 changed. RRACE and RHISPANIC were "who was asked, the response codes" and are now recodes ("who is included, its definition and codes"). Right: Census calls them recodes of the race and Hispanic-origin questions.
- **2026-12-02, pdt-atus, done locally (c024da0).** C13 reports 0 inferred, and `pdt check` 0 failures.
  - **Declared:** 2003-2025 is `cumulative`: BLS's multi-year files, with TUYEAR as the wave column. It isn't `compiled`, because the annual files it's built from aren't releases here. Weights are by wave already. No `design.table`; the replicates name their table.
  - **Roles,** by rule `atus_role` from BLS's naming conventions (the interview dictionary's "ATUS Naming Conventions and Definitions" and the ATUS-CPS dictionary's):
    - identifier: the keys;
    - weight and design: the weights and the 160 replicates;
    - recode: a second letter R, and the activity columns;
    - answer: question text, a second letter E, or a CPS person variable (P);
    - administrative: CPS geography (G).
    - Hand roles in slice.yaml for the U variables the rule leaves open: the diary day's year, month, date and weekday are administrative; the activity start and stop times are answers; TUACTDUR24 and TEHRUSLT ("sum of TEHRUSL1 and TEHRUSL2") are recodes.
  - **Counts over 641 records:** recode 449, design 160, answer 15, administrative 7, identifier 6, weight 4.
  - **Pages:** 14 of 668 changed.
    - The replicates file's TUCASEID page called TUFNWGTP001 "the file's weight", and its extract commands added replicates as weights. Both are gone. Right.
    - TELFS, TESEX, TEAGE, TESPEMPNOT, PTDTRACE and TUELDER are answers ("who was asked", "Kind of answer"). Right by BLS's naming: edited variables are collected values.
    - TEHRUSLT and TUACTDUR24 are recodes. Right.
    - TEAGE, TUSTARTTIM and TUSTOPTIME say "the response codes" though they're numbers or times (generator, sent to main).

### yellow (BRFSS, NHIS, NHANES, MEPS)

- 2026-12-02, pdt-meps (6ba3bab, 4f03031; views with v0.4.0, pinned). C13 reports 0 inferred; pdt check reports 0 failures.
  - **Declared:**
    - each release's `kind: wave` (one data year each);
    - SAQWTyyF as `{name, applies_to: [ADNERV42, ADHOPE42, ADDPRS42, ADPCFL42, K6SUM42, PHQ242]}`, from AHRQ's "the weight specific to these questions should be used".
    - Nothing needed `supersedes`, `shape` or `table_holds`.
  - **Roles:** set by the build (rule meps_role, from the ID list, the variable type, the label and AHRQ's appendix Source column). TOTEXP, TOTSLF and OBVEXP have hand roles in slice.yaml (AHRQ: "derived from both HC and MPC responses"). Counts over 250 records: recode 96, answer 88, identifier 24, administrative 15, design 12, weight 9, observed 3 (REGION, "assigned in sampling"), flag 3 (IMPFLAG).
  - **Build fixes on the way:**
    - the appendix parse missed POVCAT ("... Categorical Constructed", one space) and read a row of a table of estimates for OBXP22X;
    - Task 81's edited-variable test ("ends in X") wrongly caught SEX, HIBPDX and ASTHDX. It now reads the label, as AHRQ says ("described as such in the variable label").
  - **Pages:** 53 of 151 changed, all variable pages. Each change is right:
    - the six SAQ items say "Who was asked" and use SAQWT24F in the command and as the weight;
    - edited, imputed or constructed variables are recodes, with the comparison caveat (AGE24X, RACETHX, POVCAT24, the expenditure totals, the visit payments, OBDATEYR);
    - SEX, HIBPDX, ASTHDX and the visit-file questions are answers.
  - **To main:** v0.4.0's schema has no `role` in provenance.fields, so a record can't say whether its role came from a rule or by hand (C1 fails). The build doesn't record it for now.

### Step 2, blue: FARS, Chicago Crimes, PISA, NCVS (2026-12-02)

Each was regenerated with the tagged v0.4.0 (`git archive v0.4.0` into `mktemp -d`) and pinned to it. The build computes each role's origin: a repo rule for the mechanical roles, hand entries in slice.yaml with reasons for the judgments. It doesn't write the origin yet, because v0.4.0's schema has no `role` in provenance.fields; v0.4.1 adds it.

- **FARS** (b0edd30, accepted):
  - Both data years are `kind: wave`.
  - Roles: identifier for the keys; recode for the elements NHTSA's manual calls derived (Appendix B and the elements' own text: FATALS, HARM_EV, WEATHER, PERSONS, DR_DRINK, PDEATHS, PHARM_EV, and ROLLOVER from 2022); observed for the rest.
  - 8 pages changed, the recodes' pages. Each now says the comparison covers its own documentation, not its inputs, which is right. The intro "its definition and codes" is wrong for FATALS, PERSONS and PDEATHS, which have only a range; fixed in v0.4.1.
- **Chicago Crimes** (db96a05):
  - The snapshot is `kind: cumulative`: the portal table holds 2001 to the present, with a year column.
  - Roles: identifier for `id` and `case_number`, and for the code list's `iucr`. By hand, recode: `primary_type` and `description` (the IUCR code's descriptions, equal to the code list's in every 2024 row), `year` (the year of `date`) and `location` (the point of latitude and longitude). By hand, administrative: `updated_on`, and the code list's descriptions, index code and active flag. Observed for the rest.
  - 3 pages changed (primary_type, description, year): the intro now says "its definition and codes". These have no codes, so the v0.4.1 wording applies.
- **PISA** (3a17204):
  - Each cycle is `kind: wave`.
  - Roles by kind of variable, in slice.yaml beside measure: identifier, weight, answer (the belonging items), recode (sex and grade, ESCS, BELONG, the plausible values), administrative (2012's questionnaire form).
  - 2012's ST04Q01 is the gender item itself, so it gets `answer` and `variable_type: response`. Its label is "Gender", and NCES's Form A Q3 asks "Are you female or male?". The standardized recode ST004D01T begins in 2015. Before, the page called it "a recode of another variable".
  - 4 pages changed:
    - ST001D01T and ST004D01T: "Kind of answer" became "Kind of value", which is right, since both are labeled Derived/Standardized.
    - ST04Q01: now an answer.
    - The home page now says "question text where available", which is true, since ST04Q01 has none in the records.
- **NCVS** (e57235b, committed after main's decision; see the v0.4.1 update below):
  - The release is `kind: wave`.
  - Roles: by rule, the keys, replicate weights, "(ALLOCATED)" values and question text. By hand, the 112 others: frame and sample bookkeeping, weights, PSEUDOSTRATUM/SECUCODE, recodes and frame facts. C13 0, check 0 failures.
  - The problem: with no `design` declared, the pages now name the first `weight` record as "the file's weight", on 2,127 pages, and add it to every extract command. Those are V2116, V3080 and V4527. BJS's publications use the collection-year weights (WGTHHCY, WGTPERCY, WGTVICCY), and V4527 is "NOT adjusted for series crimes".
  - Choices: declare NCVS's design (several weights per file; two replicate sets per file, with no method in the codebook; strata and PSU only in household), or have the generator not pick a weight from roles when no design is declared.
  - Also found: the codebook parser put "Q1)", the end of a wrapped label, into the question text of the INCREPWGT and VICREPWGT records. (The first count, 320, was wrong; see below.)
  - Main's decision: the generator change, batched with the other step 2 fixes (branch v042). A record whose role is declared isn't taken as "the file's weight" when no design is declared. Declaring NCVS's design becomes its own task, with BJS's user guide for the replicate method.
- **v0.4.1 update (2026-12-02):** all four builds now write the role's origin in `provenance.fields.role`. Each was regenerated with the tagged v0.4.1 and pinned to it. C13 reports 0 inferred and `pdt check` 0 failures on each. Commits: FARS 1fc19fc, Chicago 1446562, PISA 3f89736, NCVS e57235b.
  - Records changed only by `provenance.fields.role` in FARS (80), Chicago (27) and PISA (95). PISA's role origin is the kind-of-variable judgment, or the override's note for 2012's ST04Q01.
  - Pages: each variable page's provenance table names the role's origin. The intros of recodes without codes now say "its definition and values". PISA's ST001D01T and ST004D01T say "the question, its codes", since they have no definition.
  - NCVS parser fix: 183 labels wrapped onto an unindented second line, and their tails ("2020 Q1)", "2008, Q3)") were read as question text. 169 are replicate weights, 7 are TYPEINTV_TIS1-7, and 7 are items whose question text followed the tail (V4246D, V4140B2 and others). The parser now joins the wrapped line onto the label while the label's parentheses are unbalanced. It also skips page numbers printed as "-2-", which had become the question text of 7 records (IDHH, V3008, V4008, and V3012's "-9- Q.20.ref", whose item number is now parsed). build/report.md lists any label with unbalanced parentheses or question text that starts with a fragment. On the old records, that check finds 190; on the new ones, none.
  - V3008 and V4008 (panel and rotation group) were answers only because of the page number. They're now administrative by hand, like V2008.
  - NCVS's pages are still wrong about "the file's weight" until the end-of-phase-2 sweep, which main runs. The sites stay on v0.4.1 until then.
- 2026-12-02, pdt-nhanes (8340ca1; v0.4.0, pinned). C13 reports 0 inferred; 0 failures.
  - **Declared:**
    - each release's `kind: wave`; 2017-March 2020 is one NCHS file, not a compilation of this repository's releases;
    - `table_holds` on the nine dpq, bmx and ghb tables: the MEC weight, SDMVSTRA and SDMVPSU, except GHB 2021-2023, whose WTPH2YR is in its own file (strata and PSU only).
    - No `applies_to`: the demo file's design lists the interview weight first, and NCHS doesn't tie WTMEC2YR to named demographics.
  - **Roles:** rule nhanes_role (identifier, design and weight; the variable type; measurements in bmx and ghb are observed). Hand roles in slice.yaml, with NCHS's words, for the demographics NCHS derives and for BMI, BMI category and average SAD. Counts over 213 records: administrative 59, recode 51, answer 45, observed 33, identifier 12, weight 7, design 6.
  - **Build fix:** the variable-type rule's "status" ending made marital and citizenship status administrative. It now catches only status codes, RIDSTATR, comments, SDDSRVYR, and the interview's language, proxy and interpreter items (SIA..., FIA..., MIA..., AIA...).
  - **Pages:** 42 of 115 changed, all demo or bmx variable pages. Each is right:
    - the interview language, proxy and interpreter items are administrative, with "who is included" instead of "who was asked";
    - DMDCITZN and DMDMARTL are answers;
    - the derived demographics and computed measures are recodes, with the inputs caveat.
    - BMXBMI says "its definition and codes" though it has no codes; main's v0.4.1 makes that "values".
- 2026-12-02, pdt-brfss (a351950; v0.4.0, pinned). C13 reports 0 inferred; 0 failures.
  - **Declared:** each year's `kind: wave`.
  - **Roles:** rule brfss_role from the variable type. Counts over 295 records: answer 152, recode 78, administrative 26, design 26, weight 13.
  - **Fix:** _STATE was typed design by the build. CDC's design variables are _STSTR, _PSU and _LLCPWT; _STATE is in the codebook's record identification section, so it's now administrative.
  - **Pages:** 11 of 237 changed: eight _STATE pages (now "administrative") and three SEXVAR pages ("Kind of answer", "the response codes"; SEXVAR is the respondent's sex, asked). Right.
- 2026-12-02, pdt-nhis (see the commit in the report; v0.4.0, pinned; daaf export rebuilt). C13 reports 0 inferred; 0 failures.
  - **Declared:** each year's `kind: wave`. No design.table, so no `table_holds`; one weight per file, so no `applies_to`.
  - **Roles:** rule nhis_role. Identifiers by measure; flag_for gives flag; SRVY_YR is administrative; otherwise the variable type gives the role. SEX_A and AGEP_A in 2019-2022 are recode by hand, as NCHS's 2023-2024 codebooks mark them. Counts over 231 records: recode 81, answer 78, identifier 30, design 18, administrative 9, weight 9, flag 6.
  - **Pages:** 7 of 90 changed. Each is right:
    - IMPINCFLG_A is a flag, not a recode; POVRATTC_A and RATCAT_A say it marks their imputed values, and their commands extract it; Using explains imputation flags;
    - HISPAN_I and RACERPI2 (2016-2018) are recodes, with "who is included", not "who was asked";
    - SRVY_YR is administrative.

## orange: GSS, ANES CDF, CES, YRBSS (step 2, 2026-12-02)

Built with `git archive v0.4.0` in a fresh `mktemp -d`; every build under the 6 GB cap. C13: 0 inferred and 0
failures on all four. Roles set in each build: by rule from the key, the design and question text; the rest from
reviewed lists in `build/slice.yaml` (`roles`, with reasons and author/date in `roles_by`, since v0.4.0's schema has
no `provenance.fields.role`; fixed in v0.4.1).

- **pdt-anes-cdf** (d6e7741, 1b11da9): release `kind: cumulative`, `key: [VCF0004, VCF0006]`. Roles: 24 answer,
  9 recode (VCF0101, 0128, 0130, 0301, 0704a, 0713, 0876a, 0877a, 9237, each with the codebook's evidence),
  3 weight, 2 identifier, 1 observed (VCF0104, "Coded by interviewer"). Page diff: the examples lost VCF0006 (v0.4.0
  takes one identifier when no key is declared; fixed by the release key and v0.4.1); the recodes' "Kind of value"
  and "Text N" are right.
- **pdt-ces** (d609f94): cumulative `kind: compiled`, `built_from: [2020, 2022, 2024]`; yearly `kind: wave`. Roles: by
  rule (keys, weights, answer), recode for cumulative variables whose build code changes their codes (gender,
  faminc, intent_turnout_self, voted_pres_20), and by hand pid7 recode ("Based on branching") and yearly birthyr
  answer. Page diff: 6 recode pages, all right (pid7 gains the recode caution). `compiled` changes no page yet.
- **pdt-yrbss** (bf34bbd): both releases `kind: cumulative`, sadc-2023 `supersedes: sadc-2021`. Roles: weight,
  design (stratum, PSU), identifier (record), answer, recode (race4, race7, qn*); `year` administrative by hand (not
  a stratum or PSU, and `record` alone is the key). No page changed.
- **pdt-gss** (8e62827): both releases `kind: cumulative`, 7224r3a `supersedes: 7224r3`; the five weights are
  alternatives, so no `applies_to`. Roles (7224r3a): 6,717 answer, 132 recode, 69 administrative, 12 weight,
  9 observed, 2 identifier, 2 design; only roles changed in the records. Page diff against HEAD's inputs built with
  the same library: every example lost `id` (the release key isn't read by v0.4.0; fixed in v0.4.1); 346 pages
  changed otherwise, each matching its role. 164 answers whose gssrdoc question repeats the label (goldfish,
  ethregion*, class) are now answers, not "not asked", which is right. Recodes gain the recode caution;
  administrative and observed pages say "Kind of value". Open, for main: a weight that isn't the design's
  (formwt) no longer gets wtssps in its example.

## red: NSFG, NLSY97, CPS ASEC (step 2, 2026-12-02)

Built with `git archive v0.4.1` in a fresh `mktemp -d`; every build under the 6 GB cap.

- **pdt-nsfg** (085e7d9, local). C13 reports 0 inferred, and `pdt check` 0 failures, with the data rebuilt (`make data`) so C3–C5 and C12 ran. Only roles changed in the records; links are unchanged.
  - **Declared:** each of the 11 releases is `kind: wave`, one NSFG cycle. No release is superseded. No `design.table`, no reshaped table, one weight per release, so no `supersedes`, `shape`, `table_holds` or `applies_to`.
  - **Roles,** each with its origin in `provenance.fields.role`:
    - rule `nsfg_role` 0.1 (456 records): the table's key, the design's weight, stratum and PSU, `flag_for`, NCHS's variable type (2017-2019 on: recode and computed give recode, response gives answer), a label marked "(RECODE)", question text, or a label that starts with an item number ("GA-1", "BD3");
    - rule `nsfg_role_by_name` 0.1 (119): where NCHS gives no type (1982 to 2015-2017), its type for the same name and table in the nearest later release, such as OUTCOME, AGEPREG, EVRMARRY and TUBS;
    - by hand in slice.yaml `roles` (56): the variables neither rule covers, judged from where NCHS's SAS setup program puts them. Each file lists the interview's items first, then NCHS's recodes (1982 female from AGE in column 1001, 1988 female from RMARITAL in column 2160, 1995 female from AGER in column 10880; the pregnancy files from the birth order or outcome), then the weights and bookkeeping. 38 are answers (the 1982 and 1988 F- and A- items, the 1995 interview items, CMBIRTH, CMMARRHX, CMDIVORCX, CMDIVW), 15 recodes (1982 AGE, MAR2P, FMAR1MO; WANTKID2; FMAROUT; 2002 MAR1DISS), and 3 administrative (the interview dates R7_CM, QDICMO, A_DOI);
    - derived (47): the repository's `_H` variables, by rule `nsfg_role`.
  - **Counts over 678 records:** recode 369, answer 127, design 50, derived 47, identifier 41, weight 29, flag 12, administrative 3.
  - **Pages:** 192 of 238 changed. 146 only gain a "Role" row in "Where each fact came from". The other 46:
    - 33 are now answers ("who was asked", "Kind of answer"): the 1982 to 1995 interview items, the century-month dates of birth, marriage and divorce, and the item-numbered variables (DEGREES, HAVEDEG, EVRCHIL, EVRCHILN, MARREND4, TIMESMAR, BABYSEX1, KIDSSEX1), plus RSCRAGE and female AGE_R, which NCHS types response. Right. The dates and numbers say "the response codes", where "its values" was better (the generator wording green reported).
    - 11 are now recodes ("its definition and codes" and the recode caution): 1982 AGE, EDUCAT, FMAR1MO, MAR2P, MARITAL, WANTKID2, ORDER1, FMAROUT; 1988 LOW1; 1995 HIDEGREE, FMAROUT2; female MAR1DISS (2013-2015, "(RECODE)"). Right.
    - PREGORDR was a recode (NCHS types it computed) and is now an identifier, part of the pregnancy key. Right.
    - OUTCOMEI (1995) is now a flag and says it marks the values of OUTCOME that NCHS imputed. Right.
  - **For main:** NCHS types AGE_R "response" in the female files and "computed" in the male files of 2022-2023 and 2024-2025 (both "FC A-2b"). The roles follow NCHS, so women's AGE_R says "who was asked" and men's says "who is included". CMINTVW is a recode by NCHS's type ("computed"), while the earlier interview dates are administrative.
- 2026-12-02 (Allen): v0.4.2 held (branch v042, 53b8cd7: five generator fixes from step 2, 529 tests). Allen asked whether the refactor failed, since a toolkit change still means updating every site. Diagnosis: v0.3 made changes safe and reviewable, not rarer; the per-site cost comes from committed views pinned to an exact version (C8), from prose branches that new declarations reach for the first time, and from releasing the toolkit after each finding. Decision: be strategic about what to update and when. Toolkit fixes are batched and tagged at natural points; each tag's 19-site diff lists the sites it affects, as corrections or wording; a site is updated for its own content, a correction, or a planned sweep. For step 2: the sites finish on v0.4.1; at the end of phase 2, one tag with v0.4.2's fixes and anything found by then, then one sweep (regenerate, push, data releases).
- Held for the end-of-phase-2 tag (with v042's five fixes): a replicate set per weight in the schema. NCVS has eight sets, one for each of its weights (Task 91, blue); `design.replicates` takes one. Probably a `replicates` entry on a weight object.
- **pdt-nlsy97** (a994223, local). C13 reports 0 inferred, and `pdt check` 0 failures, with the data rebuilt. Only roles changed in the records.
  - **Declared:** 1997-2023 is `kind: cumulative`: NLS's one cohort file holds every round, and SURVEY_YEAR is the wave column. person is `shape: as_published`, and person_year is `long_from_wide`. person_year's design has `table_holds: [VSTRAT, VPSU]`, which are in person.
  - **Roles,** by rule `nlsy_role` 0.1:
    - identifier: the tables' keys (PUBID; SURVEY_YEAR in person_year);
    - weight and design: SAMPLING_WEIGHT_CC, VSTRAT, VPSU;
    - recode: NLS's created variables (CV_ names, the MAR_STATUS event-history array). NLS's Types of Variables page: "Created variables based on responses to more than one data item";
    - administrative: the KEY! round-1 symbols and RNI. The page: symbols "are used by the NLSY97 CAPI software to determine the flow of the interview", and "survey staff create a symbol indicating the respondent's sex";
    - answer: the questions with text.
    - By hand, CV_SAMPLE_TYPE is administrative: cross-sectional sample or oversample, fixed at selection, not computed from answers.
  - **Counts over 397 records:** recode 375, answer 10, administrative 6, identifier 3, design 2, weight 1.
  - **Pages,** compared with HEAD's records built with the same v0.4.1, since HEAD's pages were made with v0.3.2: 8 of 405 changed beyond the new "Role" row.
    - The five CV_ variables with a reference period (CV_AGE_INT_DATE, CV_HGC_EVER_EDT, CV_INCOME_FAMILY, CV_MARSTAT_COLLAPSED, CV_WKSWK_DLI_ALL) were answers ("Kind of answer", "the response codes") and are now recodes ("Kind of value", "its values" or "its codes"). Right. They still say "the question", because the build keeps their text as a question to carry its reference period. That's slightly odd for a recode, but it's generator wording.
    - CV_SAMPLE_TYPE drops "its definition". Right.
    - About and Using differ only because the comparison copy has no git remote.
- **pdt-cps-asec** (4d67791, local). C13 reports 0 inferred, and `pdt check` 0 failures, with the data rebuilt. Only roles changed in the records.
  - **Declared:** each year 2019-2025 is `kind: wave`. No design.table, and no replicate weights in the repo. One weight per table, so no `applies_to`.
  - **Roles:**
    - by rule `cps_asec_role` 0.1: the keys and other identifiers by measure (the sequence numbers, A_LINENO, PEPAR1 and PEPAR2, which point to a parent's line); the weights; the allocation flags (`flag_for`); and an answer where there's question text or the dictionary's label is the question (A_HGA, PEHSPNON, HRSWK);
    - by hand in slice.yaml `roles`, the same in every year: answers A_AGE, A_SEX, A_MARITL and A_EXPRRP, the roster items, which Census allocates when missing; recodes PRDTRACE (CPS's PR names), PEMLR ("Major labor force recode"), the person, family and household counts, the income totals, FKIND, FTYPE, FPOVCUT and PERLIS; administrative H_YEAR, GESTFIPS (from the sample address) and FL_665 (supplement interview status).
  - **Counts over 308 records:** recode 84, identifier 70, flag 63, answer 49, weight 21, administrative 21.
  - **Pages,** compared with HEAD's records built with v0.4.1: 18 variable pages changed beyond the "Role" row, plus About and Using from the comparison copy.
    - A_AGE, A_SEX, A_MARITL, PEHSPNON and HRSWK now say "who was asked" and "Kind of answer". They keep the line that names their allocation flag. Right. HRSWK and A_AGE are numbers that say "the response codes", the wording fixed in v0.4.2.
    - H_NUMPER, HTOTVAL, FKIND, FTOTVAL, FTYPE, FPERSONS, FPOVCUT, PEARNVAL, PEMLR, PERLIS, PTOTVAL and PRDTRACE now say "its definition and" and carry the recode caution. Right.
    - A_EXPRRP is now an answer. Right: it's the roster's relationship question.
- Also held for the end-of-phase tag (Task 91, blue): STANDARD §2.1 says a variable no `applies_to` names "takes the first weight", but `load(design=True)` refuses to choose among several weights (deliberate since Task 85); reword §2.1 so the pages' examples use the first weight and `load` asks for one. And Using's replicate command lists all 160 names in `--vars` when the replicates have records (NCVS): correct but long.
- Held with them: Task 92's `missing_by` fix (v042 47495cf). Issue comments for the sweep: ~/pdt-private/sweep_issue_comments.md (#8, #11, #12).
- 2026-12-02 (Allen): phase 2 done; the sweep ran. v0.4.2 merged (da86193), tagged and pushed; 530 tests. Deferred to a later batch: a replicate set per weight (NCVS), and the long replicate command. All 19 sites regenerated on v0.4.2 and pinned, `pdt check` 0 failures each (GSS 108 s), C13 0 inferred on all; 18 pushed and deployed, each live site serving 0.4.2; pdt-ncvs committed locally (bac6b1a). pdt-nsfg data release [data-2026-12-02.1](https://github.com/AllenDowney/pdt-nsfg/releases/tag/data-2026-12-02.1) (64 assets, packaged with v0.4.2), examples pointed to it (765097e); checked from GitHub with an empty cache. pdt-nsfg #8, #11 and #12 commented on and closed.
- 2026-12-03 (Allen): start phase 3. Audit of v0.4.2 (code and the 19 built sites): per-variable weights, link evidence and "response codes" for numbers already done; the CES "redirect stub" and "positive-weight counts" dropped, since neither note says what was asked. Fourteen items to do, four with new optional fields (`see_also` on a link, `design.pooling`, `imputed`, `replicates` on a weight). Specification: [`../v03_refactor.md`](../v03_refactor.md), "Phase 3 specification". Toolkit branch v050, then site content, then one tag (v0.5.0) and one sweep.
- 2026-12-03: phase 3, step 1 done, locally (toolkit branch v050: 99a6477, ae002e7, b0405d8, 5b9ccc2; 535 tests).
  - **Without new fields:** a compiled release stands apart from the sequence, with a "Built from" line (CES); a declared `rescaled` relation shows as a change (PISA ESCS); a recode's text is its definition; the ✓ legend by role; identifiers, weights and design variables only in one release listed apart; listed fractional values aren't codes added or dropped; a missing code labeled in one release only is a text-only difference; plain names for every group kind; no doubled "the 2024 the 2024".
  - **New optional fields:** a weight's own `replicates` (NCVS); `see_also` on a link (FARS); the dataset's `pooling` (Using's combine example); a record's `imputed`; `design.domains` (PISA CNT). `--vars` takes name patterns, so the replicate command is one line (NCVS's was 5.9 KB). C2 checks `see_also` names and the pooling source. STANDARD §2.1, §4.1, §5.2, §8; instructions 03, 06, 09.
  - **Tried and dropped:** rewording "nothing in the documentation" beside any link with a note. NSDUH's notes are SAMHSA's evidence, not cautions; the fix is the `rescaled` relation above, and PISA's rule notes moving to `origin.note`.
  - **19-site comparison against v0.4.2:** with no new field declared, pages change only where the audit found them wrong, plus a pointer to the replicate weights on each variable page of the five sites with replicates (NCVS 2,137 pages, HINTS 869, ATUS 472).
- 2026-12-03: phase 3, step 2 assigned, the same split as phase 2: each worker adds `pooling` where the publisher states a rule; green also `imputed` (NSDUH, HINTS); blue also FARS `see_also`, PISA's rule notes, `domains` and `notice_required`, and NCVS's replicate sets. Content commits only, checked with v050; the views wait for the tag.

## Phase 3, orange: GSS, ANES CDF, CES, YRBSS (step 2, 2026-12-03)

- **CES** (dbac7cc): `pooling` from the cumulative guide (`cumulative-guide`, "weight_cumulative, p. 12"). `weight_cumulative` is "weight divided by the year-specific factors" (2.09 for 2020; 2.05 for 2022 and 2024), so it "simply re-weights all years to have the same sample size". "For analyses that are done year by year, using weight and weight_cumulative are equivalent." The check passes with v050: 0 failures in a worktree with the v050 views. The repo itself shows only C8's three stale-views failures, because docs/, agent/ and export/ wait for the sweep.
  - **The rule prints nowhere (generator).** `pooling_text` appears only inside the stacking example. That example needs an earlier release with the latest release's table. CES's latest release in `release_order` is the compiled `cumulative`, and no other release has that table, so there's no example and no rule. Pages built with v050, with and without `pooling`, differ only in manifest hashes. Possible fixes: print the rule in "Combine releases" even without an example, or take the example from the last wave when the last release is compiled.
  - **Item 1 (compiled release),** v0.4.2 against v050:
    - Right:
      - the 2024 → cumulative changes page and its index link are gone;
      - 2024's page says "2024 is the latest release in pdt-ces", without "what changed in cumulative";
      - no doubled "the cumulative the cumulative";
      - the identifiers are listed apart on 2022 → 2024.
    - Wrong (generator): the cumulative release's "Built from" line says "pdt-ces builds it from the 2020, 2022 and 2024 releases". CES builds the file, from each year's common content for 2006–2025; `built_from` lists only the three years pdt-ces has. Suggested: "CES builds it from each year's files; of those, pdt-ces has 2020, 2022 and 2024."
    - Pre-existing (generator): a cumulative variable page, such as pid7, says under "Other releases" that "pdt-ces has pid7 only in cumulative", while its "Other links" lists the 2020, 2022 and 2024 pid7 it's built from. Those links read "built from (the build code says so (cces_cumulative build code))", with nested parentheses.
- **GSS, ANES CDF, YRBSS:** none stated, and no change.
  - Each publisher's guidance is about pooling years inside one release, not about combining releases:
    - NORC's 2024 codebook calls WTSSPS "the recommended weight" of the cumulative file;
    - ANES's cumulative file pools the cross-sections itself;
    - CDC's SADC guide refers readers to "Combining YRBS Data Across Years and Sites", a separate document not read here.
  - For GSS and YRBSS, Using already says "you don't combine releases" (later releases replace earlier ones). ANES CDF has one release.
  - If `pooling` should also cover years within a cumulative release, the field and Using's "Years" section would need to say so. That's a question for main.
- 2026-12-03 (orange's report): only CES states a pooling rule (pdt-ces dbac7cc); none for GSS, ANES CDF or YRBSS, whose guidance is about years within one cumulative release. Main's decision: `pooling` stays about combining releases; weight guidance within a cumulative release stays in its design note. Fixed on v050 (7effc69): the rule prints in Combine releases when there's no stacking example (CES's last release is compiled); "Built from" says the publisher compiles it and the repo has some of its inputs; no nested parentheses in Other links. Left for later: a cumulative variable's "Other releases" says it's only in cumulative while Other links lists the yearly variables it's built from.

## Phase 3, red: NSFG, CPS ASEC, NLSY97 (step 2, 2026-12-03)

Item: `pooling`, only where the publisher states a rule. Checked with an archive of branch v050 (5b9ccc2): `make check` 0 failures on each site, and views built into scratch copies before and after to compare pages. docs/ and the pin are unchanged in the repos.

- **pdt-nsfg, a76866b.** `pooling` from the 2024-2025 FAQ, question 13 (source `nsfg-2024-2025-faq`, already in sources.yaml):
  - don't combine 2022-2023 or 2024-2025 with earlier releases;
  - 2022-2023, 2024-2025 and later releases can be combined, with the weights divided by 2 for 2022-2025;
  - the text also names example 3 of NCHS's variance estimation examples, which appends the two files, halves each file's weight and uses VEST and VECL (40 strata).
  - Correction to the 2024-2025 design note: it said pooling "needs the release in the design". In fact VEST is 1-20 in 2022-2023 and 21-40 in 2024-2025, in all three tables (counted with pdt.load), so the strata don't collide, as NCHS's example assumes.
  - Pages: Using's combine example (it stacks 2022-2023 and 2024-2025, so the rule fits it) and the three 2024-2025 file pages (the design note). Right. The other 236 changed files differ only in hashes and provenance.
- **pdt-cps-asec, 2aff143.** `pooling` from the 2025 technical documentation, Appendix H (source `cps-asec-2025-techdoc`, PDF pages 385 and 388-389):
  - Census combines years by averaging each year's estimates;
  - the average's standard error uses each year's standard error and the correlation between consecutive years (Tables 15 and 16);
  - it recommends 3-year averages across states and for small subgroups, and 2-year averages for changes in state income and poverty over time;
  - no multiyear averages of health insurance across the 2014 and 2019 breaks.
  - Census gives no rule for stacking records with rescaled weights, and none was written.
  - Pages: Using only. Right. 70 other files differ only in hashes and provenance.
- **pdt-nlsy97: none, no commit.** The repository has one release (cumulative, 1997-2023), so there are no releases to combine, and Using has no combine example. NLS's guidance on weights is about combining rounds within that release: round weights, and a custom weighting program for multi-round analyses. The person_year design note already states it. Check: 0 failures.

## Phase 3, yellow: BRFSS, NHIS, NHANES, MEPS (step 2, 2026-12-03)

`pooling` only. Checked with an archive of v050 (5b9ccc2) in scratch copies, built with and without `pooling` to isolate the change; docs/ not committed, pins unchanged.

- **pdt-nhanes 5f8422d.** Source: NHANES Tutorials, Weighting Module (new in sources.yaml, fetched 2026-12-03 with curl), "When and How to Construct Weights When Combining Survey Cycles" and Example 5. Rule, quoted: divide the two-year weights by the number of two-year cycles. For 2015-2016 with the 2017-March 2020 pre-pandemic file (3.2 years), the weights are WTMEC2YR × 2/5.2 and WTMECPRP × 3.2/5.2. Also NCHS's caution on combining August 2021-August 2023 with earlier cycles: a 1.5-year gap, and the pandemic. Check: 0 failures. Pages: Using only. Right.
- **pdt-meps c9b35e9.** Source: HC-036 documentation, 1996-2024 (new in sources.yaml), sections C.1.0, C.3.0 and C.4.0.
  - Pooling is valid because each year is nationally representative.
  - Years from 2019 on, which covers all of pdt-meps's, pool with the annual VARSTR and VARPSU. Pooled with an earlier year, they take STRA9624 and PSU9624 from HC-036, merged by DUPERSID and PANEL.
  - AHRQ "generally recommended" dividing the weight by the number of years for average annual totals, but not for a total over the whole period.
  - The FYC documentation (section 3.11) gives the variance rule but not the weight rule. The release design note's sentence from it stays.
  - Check: 0 failures. Pages: Using only. Right.
- **pdt-nhis 7bdfcb5.** Source: the 2024 Survey Description (already a source), Table 6 and Scenario 1, pages 47-48. Rule: concatenate the years and divide each weight by the number of years pooled ("MUST account for number of years"), with PSTRAT and PPSU as they are.
  - Two points come from other years' descriptions, named in the text: 2020 pooled with 2019 takes the partial weight WTSA_P (2021 Survey Description, Table 6), which isn't in pdt-nhis; and the 2018 Appendix IV covers 2016-2018.
  - NCHS gives no rule found for pooling across the 2018/2019 redesign, and the text claims none.
  - Check: 0 failures. Pages: Using only. Right.
- **pdt-brfss: none stated, no commit.**
  - CDC's "Complex Sampling Weights and Preparing Module Data" (2023, fetched with Playwright after a 403) reweights questionnaire versions within a year, not across years.
  - Only the 2011 comparability document has a section on combining years ("Aggregating Data Over Time"). It gives a test of whether prevalence stayed stable and no rule for weights or design; the 2012-2023 documents drop it.
  - Check: 0 failures.
- Generator: the combine example prints the publisher's name before the source and location. A text that began "NCHS:" read twice, so the texts start with the rule itself, and the locations don't repeat the source's title.

## Phase 3, blue: FARS, Chicago Crimes, PISA, NCVS (step 2, 2026-12-03)

Checked with an archive of branch v050 (5b9ccc2): `make check` 0 failures on each site. The data checks (C3-C5, C12) ran on rebuilt data for FARS, PISA and NCVS. Pages were built into scratch copies before and after the change, to compare them. docs/ and the pin are unchanged in the repos.

- **Pooling: none stated on any of the four.**
  - FARS has no weights.
  - Chicago Crimes is a portal table with no design.
  - The PISA technical reports give no rule for combining cycles; trends use link errors.
  - The NCVS user guide gives cautions about comparing years (the 2006 and 2016 redesigns; weights are cross-sectional), not a rule for combining them, and pdt-ncvs has one release.
- **pdt-fars, 4da9b9d.** `see_also` on two links, from build/slice.yaml in the build: ROLLOVER: [BODY_TYP], DRINKING: [PER_TYP].
  - Pages: those two variable pages, whose commands now include BODY_TYP or PER_TYP. Right.
  - Not added:
    - REST_USE's note names HELM_USE, which the slice doesn't include.
    - DR_DRINK's and WEATHER's notes name elements ("Alcohol Test", the Weather data file), not variables in the slice.
- **pdt-chicago-crimes: no change, no commit.** v050 changes no page's text.
- **pdt-pisa, 6bdcf1b.**
  - Rule notes: the same-name rule's description, and its "Changed: ..." comparison, move to the link's `origin.note` in the build. All 46 links match the old ones otherwise. The ESCS `rescaled` link keeps its note, since it's OECD's statement.
    - Pages (34): the changes pages and variable pages no longer say "a note on the variable's page" or "read it below before combining". "How the connection was made" now carries the rule's text. Right.
  - `design.domains: [CNT]`, in the dataset's design and each release's, since a release's design replaces the dataset's.
    - Pages: CNT is in every example command (25 variable pages lacked it), and in Using's extract and Python examples. Right.
  - `terms.notice_condition`, not `notice_required: false`. Decided by the terms rule; the basis is the saved OECD Terms (`oecd-terms`):
    - For the data, "You must give appropriate credit to the OECD by using the citation associated with the relevant Data". That's a requirement, so "OECD asks users to credit it" would understate it.
    - The disclaimer in the notice is required only "If you adapt the content", OECD's written content. pdt-pisa's records adapt it.
    - So the notice stays required, and the condition says it applies to anyone who adapts OECD written content. The index and About now say "OECD's notice is required: OECD's terms require it of anyone who adapts OECD written content (...)" instead of "Anything built from the data must carry OECD's notice".
    - The credit for the data is the citation, which the pages already give.
- **pdt-ncvs, baf78db.** The five weights with their own replicate sets name them: V2116 HHREPWGT, V3080 PERREPWGT, WGTVICCY VICREPWGT, SERIES_IWEIGHT SERIESINCREPWGT, V4527 INCREPWGT (160 each). The weight notes and the `design.replicates` notes no longer list them.
  - Pages:
    - Using's replicate paragraph names each incident weight's set, and its command lists them by pattern (`SERIESVICREPWGT[0-9]*` ...) instead of 160 names. Right.
    - The three release pages lose "replicate set HHREPWGT1-160" (and PERREPWGT) from the weight notes. They don't print the new field, so that information is no longer on any page.
  - Findings (generator):
    1. Release pages don't show replicate sets: neither `design.replicates` with its note (the Fay evidence) nor a weight's own `replicates`. Using says "Each release's design note gives the formula", but for NCVS no page shows that note (pre-existing).
    2. Using's replicate paragraph and command cover one table (incident). The household and person sets (HHREPWGTCY and HHREPWGT; PERREPWGTCY and PERREPWGT) appear on no page. Yet the household and person variable pages say "Replicate weights in Using has the command", and that command extracts the incident file's sets.
- 2026-12-03 (blue's report, fixes on v050 b9dbe46): release pages now show each replicate set with its method, factor and note (NCVS's Fay evidence had been on no page), and Using lists the replicate weights of every file in the example release, each with its own command and output file (NCVS's household and person sets had been on no page). Main accepts blue's PISA reading: the notice stays required, limited by `notice_condition` to adapted written content, since OECD's terms require credit by citation. Also on v050 (9d65091): instructions 09 say how pooling's text reads on Using (yellow).

## Phase 3, green: ATUS, Pulse, HINTS, NSDUH (step 2, 2026-12-03)

Items: `pooling` where the publisher states a rule, and `imputed`, set by each build. Checked with archives of branch v050 (5b9ccc2, then b9dbe46): `pdt check` 0 failures and C13 0 inferred on each site, in scratch copies with v050's views. In the repos, only C8's stale-views failures remain until the sweep. Pages were built into scratch copies before and after the change. docs/ and the pins (v0.4.2) are unchanged in the repos.

- **pdt-nsduh, 6ea2ed9.**
  - **Pooling:** from the 2023 codebook, Appendix F.6 ("Pooled Weights When Using Multiple Years of Data") and the notes to Exhibits F.1 and F.2. For one year, use ANALWT2_C. To combine years, divide the weight by the number of years (ANALWT2_C/2, ANALWT2_C/3), and the degrees of freedom may change. The 2024 and 2025 codebooks don't repeat it.
  - **Strata (not in `pooling`):** VESTR_C is coded 40001-40050 in 2023 and 2024 and 50001-50050 in 2025. That's our count of the data, not a SAMHSA statement, so it stays in the design note. The PUF Data Users' Guides might say more. SAMHSA's pages refuse scripts and the headless browser (403), and guessing file URLs was refused, so they weren't read.
  - **Imputed:** rule `nsduh_imputed` gives `imputed: true` where SAMHSA's label says IMPUTATION REVISED or IMP REV. The 2023 codebook, Section 14, says these labels identify the imputed variables. That's 30 records: 10 a year, including IRAMDEYR, the IRDST*30 items, IRMARIT and IREDUHIGHST2.
  - **IRSEX isn't marked.** The 2024 and 2025 codebooks' note says "no imputation was required" and that the IR prefix is kept for consistency. The 2023 codebook's footnote 39 says the same of sex assigned at birth.
  - **Pages:** 11 of 94 changed. Using's combine example states SAMHSA's rule. The 10 imputed variables' pages gain an "Imputed" line and its origin. Right.
- **pdt-hints, 87f666c and a3c347a.**
  - **Pooling:** from the HINTS 7 Survey Overview & Data Analysis Recommendations, in the zip: Denominator Degrees of Freedom, and Merging HINTS Survey Iterations, pp. 53-59. The HINTS 6 overview gives the same for HINTS 5, Cycle 4 and HINTS 6.
    - The method is Rizzo et al. (2008). The merged final weight is each respondent's PERSON_FINWT0, copied unchanged.
    - There are 100 replicates. Each iteration's own 50 go in its half, and its PERSON_FINWT0 fills the other half.
    - Use the jackknife with 98 degrees of freedom (jkcoefs 0.98). For k iterations, use 50k replicates and 49k degrees of freedom.
    - This isn't a divide-by-k rule. NCI's code doesn't rescale the weight.
  - **Imputed:** rule `hints_imputed` reads NCI's label ("Imputed IncomeRanges variable via PROC HOTDECK"). IncomeRanges_IMP is the only imputed variable that the codebooks, overviews and history documents name. One page in each of 3 cycles.
  - **Pages:** 2 of 874 changed, Using and IncomeRanges_IMP. Right.
- **pdt-atus, e0dab6b.**
  - **Pooling: none, not applicable.** pdt-atus has one release (cumulative, 2003-2025), so Using has no combine example. BLS's guidance on years is about years within that file: TUFNWGTP, TU20FWGT for 2020, and a denominator of all days in the period. It's already in the design notes, which follows main's decision for cumulative releases.
  - **Imputed:** rule `atus_allocated` marks a variable that a dictionary lists an allocation flag for ("TXLFS TELFS: allocation flag", Appendices C-F, flags on the single-year files; TRWERNAL for TRERNWA on these files). The dictionary says an edited value differs from the collected one "when a value is allocated or imputed".
    - Marked: TEWHERE, TELFS, TEHRUSLT, TEMJOT, TESCHENR, TESCHLVL, TRERNWA, and, by CPS allocation rules, PEEDUCA and PTDTRACE.
    - TESPEMPNOT has no listed flag. The User's Guide (§6.4 and Table 6.3) says it's allocated, so it's marked from build/slice.yaml's `imputed`, with origin publisher.
    - TEAGE and TESEX aren't marked: the guide's household and demographic edits are for consistency, and no flag is listed.
  - **Pages:** 13 of 668 changed, the 13 imputed records' pages. Right.
- **pdt-pulse, dc952de7.**
  - **Pooling:** from the Phase 4.2 cycle 9 Source and Accuracy Statement, "Creating Replicate Estimates", pp. 14-15. To pool weeks, divide each week's final and 80 replicate weights by the number of weeks combined. Then form the pooled and replicate estimates, with variance 4/80 times the sum of squared differences. The week 1 statement doesn't have it.
  - **Imputed:** rule `hps_allocation_flag`. Every release's dictionary (72) has allocation flags with values "Imputed" and "Not imputed": ABIRTH_YEAR, AEDUC, AGENDER (weeks 1-33) or AGENID_BIRTH (later), AHISPANIC, ARACE, AHHLD_NUMPER and AHHLD_NUMKID. A flag is named A plus the variable's name without its first letter.
    - Marked: TBIRTH_YEAR, EEDUC, EGENDER or EGENID_BIRTH, RHISPANIC, RRACE and THHLD_NUMPER in every release, 432 records. THHLD_NUMKID isn't in the slice. The flags aren't in the slice either, so `flag_for` isn't used.
  - **Pages:** 8 of 191 changed, Using and the 7 variables. Right.
- **Generator:** nothing new. The "Imputed" line doesn't say which releases it covers. That's fine for these sites, where a variable is marked in every release it's in. It would matter for a variable marked in only some releases (NSDUH's IRSEX would have been one).
- 2026-12-03 (green's report): pooling for NSDUH (divide ANALWT2_C by the number of years), HINTS (NCI's merged weights: each iteration's own weight, 50k replicates) and Pulse (divide the final and replicate weights by the number of weeks); none for ATUS (one cumulative release). `imputed` by rule: NSDUH 30 records, HINTS IncomeRanges_IMP, ATUS 13 variables, Pulse 432 records. Later batch: say which releases "Imputed" covers.
- 2026-12-03: step 2 done on all 19 sites (content commits, local). v050 at 3e595d3 is version 0.5.0, 535 tests. 19-site comparison, v0.4.2 on the old content against v050 on the new, pages whose text changes (versions and hashes masked): NCVS 824, HINTS 808, ATUS 468, GSS 225, Pulse 169, PISA 64, CES 54, NSFG 14, BRFSS 13, NSDUH 13, ANES CDF 8, YRBSS 8, NLSY97 5, NHIS 4, NHANES 3, FARS 2, CPS ASEC 1, MEPS 1, Chicago 0. Most are the replicate pointer (NCVS, HINTS, ATUS, Pulse), recodes' Definition (GSS, NCVS, ANES, CES), the ✓ legend (GSS, PISA) and Other links' punctuation; the rest are the reviewed corrections and each site's pooling rule. Waits for Allen's OK to merge, tag and sweep.
- 2026-12-03 (Allen): tag and sweep. v050 merged (5a644a8), tagged v0.5.0 and pushed; 535 tests. All 19 sites regenerated with the archived tag and pinned to v0.5.0: `pdt check` 0 failures and C13 0 inferred on each (NHIS after regenerating export/daaf, stale from the pooling change, 8c44bd3). The 18 public sites pushed, every deploy succeeded, and each live site serves 0.5.0; pdt-ncvs committed locally (bb2b354). pdt-nsfg's records didn't change, so no data release: `load` of data-2026-12-02.1 with v0.5.0 and an empty cache works (EVRMARRY, 2024-2025 female: 5,782 rows). Task 82 is done.
- Left for a later batch: "Imputed" doesn't say which releases it covers (green); a cumulative variable's "Other releases" says it's only in cumulative while Other links lists the yearly variables it's built from (orange); REST_USE's note names HELM_USE, not in pdt-fars's slice (blue).
