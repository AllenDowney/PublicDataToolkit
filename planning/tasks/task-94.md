# Task 94 — Alpha testing round 2: new releases and an analysis for each

The plan: [`../alpha_round_2.md`](../alpha_round_2.md).

## Description

The NSFG round (Tasks 84–93) found problems that no review found. It did this by ingesting a new release (2024–2025) and running a real analysis through pdt-nsfg (MarriageNSFG's divorce post). Repeat it with a few datasets that have releases newer than their sites, each with an analysis that could be a blog post.

## Progress

- 2026-12-08 (Allen): asked for candidates. Main checked every site against its publisher. Newer releases: BRFSS 2024 and 2025, NHIS 2025, CPS ASEC 2026, YRBS 2025, PISA 2025. None for the other sites; NCVS's newer years can't be published. Recommended BRFSS, CPS ASEC and YRBS. Waiting on Allen's choice.
- 2026-12-08 (Allen): BRFSS 2024–2025, YRBS 2025, and NHIS 2025 with ATUS; one analysis repo per dataset; in parallel. Step 1, ingest, assigned: yellow BRFSS, orange YRBSS, green NHIS (and ATUS for the analysis later).
- 2026-12-08 (Allen): work autonomously; a local repo per project; downloads by headless browser first; decisions by a planning document with options and recommendations, reviewed by an agent; questions needing his judgment in dialog.
- 2026-12-08 (main): created ~/ObesityBRFSS, ~/TeenMentalHealthYRBS and ~/Loneliness (local repos, .venv with pdt v0.5.0, data/ gitignored, issues logged in planning/issues.md for main to triage). Step 2 assigned: red ObesityBRFSS, blue TeenMentalHealthYRBS (both start on the existing releases), green Loneliness after the NHIS ingest. Until a data release, the analyses load from the local clones.
- 2026-12-08 (Allen): issues go to the dataset repos' GitHub; the analysis repos go on GitHub later.

## Step 1, green: NHIS 2025 (pdt-nhis a7068d1, 2026-12-08)

NHIS 2025 is ingested into pdt-nhis and committed locally (a7068d1), with views from the v0.5.0 tag, which is still the pin.
- **Files:** the 2025 sample adult CSV, codebook and survey description, fetched from ftp.cdc.gov by `make download`. NCHS now names the codebook `Adult-codebook.pdf`; it's saved under the old name, which the build reads.
- **Checks:** `make data` wrote 16 tables, each with an exact round trip; 2025 has 24,215 rows. `pdt check` reports 0 failures and C13 0 inferred.

**What 2025 changes**, from the 2025 Survey Description:
- **A new sample design,** based on the 2020 Census. PSTRAT is 201-246 (2024: 100-151), and PPSU is renumbered.
- **A pause in data collection,** October 1 to November 16, 2025. The sample is 24,215 adults (2024: 32,629).
- **Household size** is added to the raking.
- **Pooling:** NCHS says public-file users pooling 2025 with years since 2019 don't need to modify the stratum. The `pooling` text now cites the 2025 Survey Description.

**Slice variables:**
- **EDUCP_A:** code 00 is merged into 01, "Grade 0-11". Code 00 already had 0 cases in 2024.
- **POVRATTC_A:** the top code moves from 11.00+ to 12.00+.
- **Absent (rotating content):** the K6 items, SLPHOURS_A and DRKSTAT_A.
- **Back:** PHQCAT_A and GADCAT_A, last in 2022.
- **Unchanged:** LONELY_A and SUPPORT_A.

**Links across 2024 → 2025, judged against the codebooks:** 22 in all.
- **EDUCP_A** (codes_changed, labels_changed) and **POVRATTC_A** (codes_changed): right.
- **PSTRAT and PPSU:** the rule gave only labels_changed. The codebook lists no codes for them, so the rule can't see that every value changed. They're now publisher links (labels_changed, codes_changed) quoting the 2025 Survey Description, with the ranges counted in the data. The build now skips its rule link for a pair NCHS states.
- **RATCAT_A, IMPINCFLG_A and POVRATTC_A's label:** the rule called "SA" → "Sample Adult" a label change. The repo's rule (nhis_identical_documentation 0.2) now reads them as the same words.
- **The other 16,** including LONELY_A, SUPPORT_A and WTFA_A, are same_item. Right.
- **PHQCAT_A and GADCAT_A 2022 → 2025,** across the gap: same_item. Right.

**New 2025 items for the loneliness analysis** (not added; codes and question wording are in the 2025 codebook):

| Name | Wording | Codebook page |
|---|---|---|
| SCONNECT1_A | In a typical week, not including people you live with, how many times you get together with people you care about and feel close to | 479 |
| SCONNECT2_A | The same, talking on the telephone or by video | 480 |
| SCONNECT3_A | Religious services attended in the past 12 months | 481 |
| SCONNECT4_A | Club or organization meetings attended in the past 12 months | 482 |
| WPHSOCFC_A | "How would you rate your social and family connections?" | 147 |
| PARENTCON1_A | Social and emotional support with parenting | 483 |

- SCONNECT1_A and SCONNECT2_A are coded 0 = never or less than once a week, 1 = 1-2 times, 2 = 3-4 times, 3 = 5 or more times.
- Related items already in earlier years: LSATIS4_A (life satisfaction, 2022-2025), SOCSCLPAR_A, CEVOLUN1_A and CEVOLUN2_A, and CEMMETNG_A.

### Where the toolkit made this harder than it should be

1. **The changes page ignores the link's relations.** The 2024 → 2025 page lists "label" for RATCAT_A and IMPINCFLG_A, whose links are same_item, because it compares the records itself. A repo can't correct a spurious difference ("SA" vs "Sample Adult") in one place: the link says one thing and the changes page another.
2. **No data-based check on a link.** A design variable whose codebook lists no codes (PSTRAT, PPSU) can change every value and still pass a documentation-only rule. A check comparing a linked variable's value range in the data (C4/C5 have the counts) could flag same_item or labels_changed links whose values don't overlap.
3. **`make views` doesn't regenerate export/daaf/,** so C8 fails after a normal regenerate until `make export-daaf` is run by hand. The template's views target, or C8's message, should cover it.
4. **Finding what changed in a new release is a hand script.** I compared the slice's variables between the 2024 and 2025 codebooks, and found the new variables, with a script around the repo's parser. A command that lists, for a new release, which slice variables are absent, which changed and which are new in the codebook would make step 2 of an ingest mechanical. The parser is per repo, but the comparison of parsed entries could be shared.
5. **No place for a release's caveats.** The October-November pause and the new sample design go only into the design note, which pages show on the release page. Variable pages and Using don't warn about them. A release field (`collection_note` or `caveats`) that the variable pages and the combine example print would carry them.
6. **The release page's "NCHS's files" table** shows the data file and codebook but not the survey description, though the release lists it as a source and the design note quotes it. It's the document a user needs for weights and design.
7. **Terms per release.** cdc.gov's terms pages returned 403 to curl, and the permission check refused both a second headless-browser attempt and the web-fetch tool. The terms in force were read from the Data User Agreement printed in the 2025 Survey Description, recorded in that source's note. dataset.yaml has one `reviewed_on` for the dataset and no way to say the terms were rechecked for a new release.
8. **The README's status line is hand-written** (years and record count) and goes stale with each release; `pdt check` doesn't notice. It could be generated, or checked against the records.
