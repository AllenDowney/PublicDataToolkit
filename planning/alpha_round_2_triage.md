# Alpha round 2: what the three analyses found, and what to fix

Task 94. Written 2026-12-08 by Claude (main), revised after a cold review ([review_4.md](review_4.md)).

The round so far:

| Analysis | Dataset repos | Ingest | Analysis | Draft |
|---|---|---|---|---|
| ObesityBRFSS (red) | pdt-brfss, pdt-nhis | BRFSS 2024–2025 (yellow): building | 2011–2023 done; NHIS figure done | waits for 2024–2025 |
| TeenMentalHealthYRBS (blue) | pdt-yrbss | sadc-2025 (orange): done | done, matches CDC's tables | ready |
| Loneliness (green) | pdt-nhis, pdt-atus | NHIS 2025 (green): done | done | ready |

Inputs:
- 23 GitHub issues on four dataset repos: pdt-brfss #1–#6, pdt-yrbss #1–#8, pdt-nhis #1–#5, pdt-atus #1–#4. pdt-yrbss #2 is already done locally.
- 18 ingest findings: green's 1–8 and orange's 1–10, in [tasks/task-94.md](tasks/task-94.md).
- One problem two analyses saw but didn't file: `load` during a rebuild.
- Yellow's 9 BRFSS ingest findings (task-94.md, "Step 1, yellow"), added below.

Each item gets one of three treatments:
- **Site:** a fix in that dataset repo's build or hand-written input, made by the worker who knows it, with no toolkit change.
- **Toolkit:** a fix in `lib/pdt`, the schema or STANDARD.md, collected on a branch for one release (v0.6.0) at the end of the round.
- **Decision:** needs a design note and Allen's decision.

## 1. Site fixes

These start now, locally, one worker per repo. Items marked *held* wait for the toolkit field they need.

| Repo | Issue | The fix |
|---|---|---|
| pdt-brfss | #1 `_BMI5CAT` codes divided by 100 | The build takes implied decimals from the neighbouring field's note (build_records.py:267-273). Take them only from the variable's own entry. |
| pdt-brfss | #2, in part | Add the `_RACEGR2`→`_RACEGR3` link. The rest of #2 is decision §3.1. |
| pdt-brfss | yellow's 2: link rules break on quote marks, accents and U+FFFD (`INCOME3`, `SMOKE100`) | Normalize those characters before comparing texts. Add judgment links for `SEXVAR` (labels name the landline and cell items) and `LSATISFY` 2024→2025, quoting both. |
| pdt-brfss | #3 sex is six unconnected variables | Links for `SEX`→`SEX1`→`SEXVAR` from CDC's comparability documents, or a concept. |
| pdt-brfss | #6 say BMI is self-reported; add `WTKG3`, `HTM4`, `DIABETE3/4`, `_INCOMG/_INCOMG1` | The description is a hand fact; add the variables to the slice. |
| pdt-nhis | #4 the 2025 social-connection items, and living alone | Add them to the slice. |
| pdt-nhis | #5 the 2019 redesign leaves BMI, sex, age and the weights unlinked | Links quoting NCHS's redesign evaluation, as for `SMKSTAT2`→`SMKCIGST_A`: `BMI`/`BMICAT_A` (or a `bmi_category` concept), `SEX`→`SEX_A`, `AGE_P`→`AGEP_A`, `WTFA_SA`→`WTFA_A`. Also say BMI is from self-reported height and weight. |
| pdt-atus | #3 household size | Add it to the slice. |
| pdt-atus | #4 2025 has no October diaries | *Held for §2.5* (`repo_note`). |
| pdt-nhis | #1 `LONELY_A` before 2024 | *Held for §2.4.* |
| pdt-yrbss | #1 CDC's `qn` recodes for plan, attempt and poor mental health | Add them to the slice. |
| pdt-yrbss | #4 a renumbered question called `labels_changed` | Done (69aa361), but the premise was wrong: the labels carry no question number. CDC shortened its variable labels while the question stayed the same, so `labels_changed` is right, and the link's note now says only the short label changed. The caution's wording is §2.2. |
| pdt-yrbss | #5 demographic labels are code keys | Take the labels from the formats program. |
| pdt-yrbss | #7 no group for the mental-health items | Add a topic group. |
| pdt-yrbss | #8 PSU codes repeat across strata | Say so in the design note, quoting CDC. |
| pdt-yrbss | q43 dropped by CDC | *Held for §2.4.* |

## 2. Toolkit fixes (v0.6.0)

### 2.1 `load` from a clone: a stale file refuses

- Two analyses read a dataset repo while its worker was rebuilding it. Blue got all-null outcomes with no error; red got an error that didn't say the release was incomplete.
- `load` from a clone already compares each file's identity with the records (extract.py:166, data.py:255). On a mismatch it only warns (`MetadataMismatch`), and the warning ends up in `report.extract_notes`.
- Files are written to `.tmp` and renamed, so a half-written file is unlikely. The likely case is new records next to old data.

**Fix:**
- First reproduce both cases to confirm this is the path.
- Then a mismatch raises `LoadError` ("release X's data was built from other records; run `make data`"). It covers records, corrections and code lists, and `allow_stale=True` turns it back into a warning.
- **Test:** a stale parquet and changed records each raise; with the opt-out, they warn.

**Found when reproduced (blue, 2026-12-08), and the fix widened with main's OK.** The stale file is one of four paths. Each was reproduced from pdt-brfss and pdt-yrbss history in scratch:

| Case | State of the clone | v0.5.0 |
|---|---|---|
| Red's error | a release declared in dataset.yaml with no records yet | a design error ("_LLCPWT … isn't in table None") that doesn't say the release isn't built |
| All-null | records written, lineages.jsonl not yet regenerated | the new release's columns all null, `not_connected`, no warning |
| Raw `KeyError` | lineages.jsonl names records that aren't there | `KeyError: '_BMI5CAT'` |
| Stale file | a file built from other records | loads; `MetadataMismatch` only in `extract_notes`, which isn't printed |

One check, run before anything is read and only on the releases being loaded, refuses all four. It names the release and the command (`make data` or `make views`). `allow_stale=True` skips an unbuilt release, reads a stale file, or reconciles the lineages in memory, and says which in `report.warnings`. The lineage check fires on none of the 19 sites at their committed state.

A stale file is judged per variable (main's choice of option (b)). `make data` writes a split hash for each variable into the file's identity: its storage type, implied decimals, derived recipe, and each non-valid code's kind and missing types, taken from the corrected record. `load` refuses only when a variable it reads has changed. A label or note edit passes. A file from before v0.6.0 has no split hashes, so a mismatch of its whole records is a printed warning, not a refusal. Before this change, the whole-records hash would have refused local files on six sites: atus, chicago-crimes, hints, nsduh and pulse (record edits made after `make data`), and yrbss (in progress).

**For the v0.6.0 sweep (main):** rerun `make data` on atus, chicago-crimes, hints, nsduh and pulse, so their files get split hashes. Pulse's 72 weeks go in one capped job per batch.

### 2.2 `load`'s report and values

- **Repeated cautions** (pdt-brfss #4; pdt-nhis #3, which says pdt-atus has the same). **Fix:** print each distinct caution once, with the releases it applies to.
- **A caution that doesn't say what changed** (pdt-nhis #2). **Fix:** print the link's note and the two labels.
  - loader.py:47's `SAME_MEANING` is narrower than chains.py:23's on purpose: a chained `labels_changed` link should still caution. It should just say what changed.
- **Table descriptions printed as cautions** (loader.py:619; orange's finding 1). **Fix:** don't. The release note in §2.5 replaces that use.
- **Codes across releases** (pdt-brfss #5). **Fix:** SKILL.md points to `metadata/releases/`. The all-releases shard lists codes only for `codes_changed` links, within the §6 size cap.
- **Numeric codes stored as text** (pdt-yrbss #3). CDC's SAS program reads these columns as text, and the records say so, correctly. **Fix:** `load` reads a text column whose valid codes are all numbers as numbers, and says so in the report. USING already describes this for mixed storage.

### 2.3 Design and replicate weights

- **pdt-atus #1.** pdt-atus declares each weight for its waves (`waves`; design.py:34), but `_design` (loader.py:271-282) counts weights per release and refuses. **Fix:**
  - choose each row's weight by its wave;
  - refuse only when the waves overlap.
- **pdt-atus #2.** v0.5.0 puts the replicate method on the release page only. **Fix:** the report and USING name the replicate set, the `load` call that gets it, and the variance formula. They also say which weight the replicates belong to; ATUS's cover TUFNWGTP, not 2020's TU20FWGT.

### 2.4 Missing in a release: say why

- Orange's finding 2: CDC dropped `q43` from its 2025 file. `load` calls it `not_in_repo`, and the changes page says it's "only in pdt-yrbss's selection", which is false.
- pdt-nhis #1: NCHS didn't ask `LONELY_A` before 2024, and `load` also says `not_in_repo`.

**Fix:**
- A release in dataset.yaml lists the names the publisher's release lacks, each with a `source`. That needs a schema change.
- `load` reports those as `absent_from_release`, the status it already uses for `scope_unit: files` repos (loader.py:252).
- The changes page and the variable page say which applies.
- A check warns when a name declared absent is in the release's records.
- The status vocabulary (`present`, `not_connected`, `absent_from_release`, `not_in_repo`, `not_declared`) is added to STANDARD §8.

### 2.5 The repository's own note on a release

- Green's finding 5 and orange's finding 1: a release's `note` is the publisher's ("CDC's notes"). The repository's observations have nowhere to go: the collection pause, the guide CDC didn't publish, the data checks.
- `revisions` doesn't fit: it records the publisher's changes to a release after first publication.

**Fix:** an optional `repo_note` on a release, shown as the repository's. It appears on the release page, on the variable pages of that release, in Using's combine example, and in `load`'s report once per release.

### 2.6 Pages and shards

- **The changes page ignores the link** (green's finding 1; yellow's 3 and 4: unlinked same-name pairs listed as "only in", and skip-instruction numbers counted as label changes). **Fix:** use the link's relations.
- **Facts vanish when the newest release lacks them** (orange's finding 4). **Fix:** pages and shards fall back to the latest release that has the field, and say which.
  - Before adding anything, try a carried fact as `origin: publisher` with the other release's `source`. Add `source` to a `hand` origin only if the checks reject that.
- **The release page's file table leaves out the survey description** (green's finding 6). **Fix:** list every source the release names.
- **Wrong text about the same name in other releases**, and a stub for the newest name that calls it "an earlier name" (orange's findings 3, 7 and 10). **Fix:**
  - list each release and its name;
  - a stub for a later name says "later name".
- **Empty superseded groups in agent/index.md** (pdt-yrbss #6). **Fix:** leave out a superseded release's groups.

### 2.7 Ingest tools and checks

- **`make views` doesn't regenerate `export/daaf`** (green's finding 3). **Fix:** the template's `views` target runs it.
- **What changed in a new release** (green's finding 4). **Fix:** `pdt diff-release <old> <new>` over the parsed records. It lists the slice variables that are absent, changed or new in the codebook.
- **A link checked against the data** (green's finding 2; orange's findings 5 and 9). **Fix:** C14, a warning, never a failure.
  - It compares a linked pair's values in the data and flags `same_item` or `labels_changed` links whose value sets don't overlap. Identifiers and design variables are skipped, since publishers renumber them legitimately.
  - For a cumulative release that supersedes another, it compares the shared waves, per linked variable.
- **Labels blanked in a new release** (orange's finding 8). **Fix:** a warning in C14 for the same name and codes but blank labels.
- **Implied decimals on coded values** (pdt-brfss #1). **Fix:** a warning when `implied_decimals` is set on a variable whose valid values are labeled codes.
- **Terms rechecked for a release** (green's finding 7). **Fix:** an optional `terms_reviewed_on` on a release.
- **A codebook that parsed incompletely** (yellow's 7). **Fix:** `pdt diff-release` also compares counts of entries and empty fields with the previous release.
- **U+FFFD in record text** (yellow's 5). **Fix:** a warning.
- **The downloader prints size and SHA-256 without recording them** (yellow's 6). **Fix:** `pdt download` writes them to sources.yaml.
- **States a release lacks** (yellow's 8): covered by `codes_extended`'s caution, which names the removed codes.
- **If time allows:**
  - a shared "next release" link helper (orange's finding 6);
  - a generated README status line (green's finding 8).

## 3. Decisions

### 3.1 Should a code change break a lineage?

- pdt-brfss #2: `_STATE` is 8 lineages and `IYEAR` 13.
- A state missing one year, or a year added to IYEAR, is a code change. STANDARD §5.2 says it must be recorded as `codes_changed`, never `same_item`. chains.py:102 joins only same-meaning links, so the lineage breaks.
- For variables like these, the break is wrong: the item is the same, and its set of values varies with the data.

Options:
- (a) A new relation, `codes_extended`, for codes added or removed whose meanings are unchanged. It chains, and `load` cautions.
- (b) `codes_changed` chains when the link's note says every shared code kept its meaning.
- (c) Leave the lineage broken, and let a concept gather it.

**Decided (Allen, 2026-12-08): (a), `codes_extended`.** It goes in v0.6.0: STANDARD §5.2, the schema, chains.py's SAME_MEANING, and a `load` caution that names the added and removed codes. Site rules then emit it: pdt-brfss's `_STATE`, `IYEAR` and `ALCDAY4`.

Yellow's finding 1 is the same problem seen from the client: when a lineage breaks, the plain name stays on the old part, so `INCOME3` returns 2023 alone and 2024–2025 is `INCOME3@2025`. `codes_extended` and the site's text normalization join these lineages again.

### 3.2 Names when the publisher renumbers

Orange's findings 3 and 10, and pdt-yrbss #4, come from one cause. CDC numbers its questions by position, so every release renumbers them, and a lineage is named by one of its names. As a result:
- `q41.html` is titled q40;
- `load(["q16"])` in 2025 returns CDC's q15;
- lineage `q65` is transgender, though sadc-2021's q65 is sexual identity.

Options:
- (a) Lineage ids that aren't any release's name, such as a slug from the question. Each release's name resolves as `release:name`. That's a change to name resolution: aliases are one flat namespace today (lineages.py:93-111), so the same name can't stand for two lineages.
- (b) `load` refuses a name that means different variables in different releases, and asks for the lineage id or `release:name`. That's a behavior change for every repo: first count C2's same-name, different-item pairs across the 19 sites, then warn for one release before refusing. The count also shows whether any name MarriageNSFG uses would be refused.
- (c) Concepts only.

**Recommended:** a design note before §2.4's page wording is final, with Allen's decision. The likely direction is (b), warning first, everywhere, and (a) for repos whose publisher numbers questions by position. Not in v0.6.0's code.

## Order

1. **Now:**
   - the §1 site fixes not marked *held*, locally;
   - §3.1 to Allen;
   - §3.2 as a design note, then to Allen.
2. **Toolkit branch v060:**
   - first §2.1 and §2.2;
   - then §2.3–§2.5;
   - then §2.6 and §2.7;
   - each with snapshot or unit tests, and §2.1 with the test above.
3. **Then the held site fixes,** on v060.
4. **At the end of the round, with Allen's OK:**
   - tag v0.6.0;
   - sweep the 19 sites;
   - push pdt-nhis, pdt-yrbss, pdt-brfss and pdt-atus, and make their data releases;
   - point the analyses at the data releases instead of the clones.
