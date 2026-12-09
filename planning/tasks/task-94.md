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

## Step 1, orange: YRBS 2025 (pdt-yrbss, 2026-12-08)

- **Commits** (pdt-yrbss, local, not pushed): a34fe68 (sources, release, build, records), feb8b7f (views, v0.5.0; the pin stays v0.5.0).
- **Files added** to `sources.yaml`: `sadc-2025-national` (209,919,535 bytes), `sadc-2025-sas-input`, `sadc-2025-sas-formats`, `yrbs-2025-users-guide` (the 2025 Data User's Guide, September 2026), and `cdc-agency-materials` (the terms page, now saved). All were fetched with `make download`.
  - CDC hasn't published the two documents the build was made around. The data page lists a 2025 "Combined Datasets User's Guide" with no link, and the questionnaire page still links the 1991-2023 Questionnaire Content document (both checked 2026-12-08).
  - Nothing CDC published summarizes the changes from 2023. The item rationale gives the reasons for each item, not changes, so I didn't add it.
- **Terms:** unchanged. The FAQ is byte-identical to the copy of 2026-11-29, and the agency-materials page (last reviewed 2026-10-28) has the four conditions `terms.summary` quotes. A dated sentence is in `terms.basis`.
- **The release:** `sadc-2025`, `kind: cumulative`, `supersedes: sadc-2023`; sadc-2023 is now superseded.
  - The design (weight, stratum, PSU) is unchanged; the weights for 2025 sum to its 10,710 records.
  - No pooling rule: CDC's guidance is about combining years within one file.
- **Data** (`make data`, v0.5.0): 265,385 rows, and every table round-trips exactly.
  - The 1991-2023 rows match sadc-2023's year by year, in count and in weight sums.
  - 2025 adds 10,710 rows, as the guide says.
  - The records are renumbered: 30,608 record values recur, none on the same row.
- **Variables:** the slice is the same, under 2025 names, except binge drinking.
  - Renamed:
    - q16 → q15 (physical fighting)
    - q41 → q40 (age at first drink)
    - q42 → q41 (current alcohol use)
    - q46 → q44 (ever used marijuana)
    - q48 → q46 (current marijuana use)
    - q56 → q54 (ever had sex)
    - q59 → q57 (currently sexually active)
    - q80 → q77 (social media)
    - q84 → q81 (current mental health)
    - q85 → q83 (sleep)
    - qn42 → qn41
    - qn85 → qn83
  - Same names: q26–q29, qn26, qn27, and the sample and demographic variables.
  - Dropped by CDC: q43 (current binge drinking) and qn43. They aren't in the 2025 questionnaire, and CDC removed them from the 2025 file for every year.
  - The mapping is by hand in `slice.yaml` (`also`, `mapped_2025`). The build checks each pair: Appendix A gives the same question and options as the 2023 content-document row, and both files give the same codes with the same counts, year by year, for 1991-2023. All 27 pass.
- **Build** (pdt-yrbss only):
  - The formats parser now reads single quotes, because 2025 writes `' '='Missing'`; without the fix, the blank code was lost.
  - Links now go from each release to the next, instead of from every release to sadc-2023.
  - Three rules are new:
    - `yrbs_content_extended`: the 2023 row continues into 2025 when the wording is the same.
    - `yrbs_links_same_wording`: question links across the new boundary.
    - `sadc_same_name_label`: sample and demographic links across it.
  - The weight, stratum and PSU descriptions and the race4/race7 note come from the 2023 combined guide, as hand facts that say so.
  - Every 2021 and 2023 record, link, group and history is unchanged; the files compare as byte-identical or set-identical.
- **Check** (v0.5.0): 0 failures and C13 0 inferred.
  - C2 warns of two new same-name, different-item pairs at the new boundary (q41 and q46), as expected.
  - `load` of qn26 gives 42.3% (2021), 39.7% (2023) and 33.3% (2025), matching CDC's figures for 2023 and 2025.

### Links judged by hand (2023 → 2025: 27 by rule, checked against the documents and the data)

- q16→q15, q41→q40, q42→q41, q46→q44, q48→q46, q56→q54, q59→q57, q80→q77, q84→q81, q85→q83: same_item, renamed. Right.
  - The question and options are word for word the 2023 row's, and the SAS labels and value formats are identical.
  - Each answers check passes. q15 has fewer answers in 2025 (7,695 of 10,710), which is a 2025 matter, not a change.
- q26, q27, q28, q29, age, sex, grade: same_item. Right, by the same evidence.
- qn26, qn27, and qn42→qn41, qn85→qn83: same_item. Right.
  - The numerator and denominator are the same but for the question number (2023 guide Appendix C against 2025 Appendix A).
  - The values are the same year by year.
- year, weight, stratum, PSU, race4, race7: same_item. Right: the same name and label, and the same values year by year.
- record: same_item with a dated note, as for 2021 → 2023. The IDs are renumbered and don't identify a student across releases.
- Not linked:
  - q43, qn43: no successor; CDC dropped them.
  - q41 and q46 share a name across 2023 and 2025 but are different items. C2 warns; that's right.

### Where the toolkit made this harder

1. **No field for the repository's own note on a release.**
   - STANDARD §2.1: a release's `note` "quotes the publisher's notes", and the page heads it "CDC's notes on this release". My notes (the missing guide, the data checks, the dropped item) aren't CDC's words.
   - The only other place the page shows was the table's `description`. `load`'s report then prints that text as "caution, rows".
   - A repository note on a release, shown as the repository's, would fit.
2. **No way to say the publisher dropped a variable.** q43 is gone from CDC's 2025 file, and three places say otherwise or nothing:
   - The changes page says "Only in sadc-2023: q43", under the generic sentence that "only in one release" means "only in pdt-yrbss's selection, not that the variable is missing from CDC's files". Here that's false.
   - `load` reports q43 in sadc-2025 as `not_in_repo`.
   - q43's page says "In 2 releases" and nothing more.

   A field for a variable the publisher dropped, with its source, could fix all three: an availability `not_in_release`, and a sentence on the page and the changes page.
3. **Page paths are lineage ids; titles are the newest name.** YRBSS renumbers every release, so in 2025 the paths and titles cross over:
   - `q41.html` is titled q40 (age at first drink), while 2025's q41 (current alcohol use) is at `q42.html`.
   - The new `q15.html` is a stub saying "q15 is an earlier name of this variable", but q15 is the newest name.
   - USING.md's example asks for `q16` in 2025 and gets CDC's q15. CDC's own 2025 q16 is a different question (fighting at school), outside the slice. The report discloses it ("q16: sadc-2025 q15"), but a reader of CDC's documents would be misled.

   Possible fixes: stubs that say "later name" when it is, and a per-release name index.
4. **Pages show only the newest record, so facts the newest documentation lacks disappear.** With 2025 current, the weight, stratum and PSU pages lost their descriptions, and race4/race7 lost CDC's note on bridging race codes.
   - I carried them forward in the build as hand facts naming the 2023 guide.
   - A page could instead fall back to the latest release that has the field, labeled with that release.
   - A related gap: a hand origin can't carry a `source`, so the page shows "A judgment" with the guide's id only inside the note. These are publisher facts from another release's document; no origin says that.
5. **Comparing a new cumulative release with the one it supersedes is by hand.** Same rows, same weights and same answers for the shared years: I wrote it into the build (`same_answers`), as the GSS and CES cumulative files would also need. A `pdt` command, or a check, comparing two cumulative releases' shared waves per linked variable would make it routine. It's the strongest evidence for a link when the documentation stops (here, after 2023).
6. **Each build links releases its own way.** pdt-yrbss linked every release to one base release, so a third release needed the link code rewritten to go release to release. A shared helper for "the next release, by year" would save every multi-release build that.
7. **Pre-existing generator bug:** q43's "The same name in other releases" lists "a different variable, q41 in sadc-2021" (now spanning sadc-2021–sadc-2025). No release in the slice has another q43.

### Issue #2: bullying, sexual and transgender identity (pdt-yrbss 4780552)

Added at main's request (from Allen, pdt-yrbss #2). Each item was checked two ways: the 2025 guide's Appendix A gives the same question and options as 2023, and the two files have the same answers year by year for 1991–2023.

| Item | 2021 | 2023 | 2025 | Years | Result |
|---|---|---|---|---|---|
| Bullied at school, with qn | q23 | q24 | q23 | 2009– | linked |
| Electronic bullying, with qn | q24 | q25 | q24 | 2011– | linked; the 2011–2015 wording is folded in |
| Sexual identity | q65 | q64 | q62 | 2021– | linked |
| sexid, sexid2 (CDC's computed versions) | same names | same | same | 2021– | linked |
| Transgender | – | q65 | q63 | 2023, 2025 | linked as `data_revised` |
| Injurious suicide attempt, with qn (4edba86) | q29 | q30 | q30 | 1991– | linked; no `measure` on q30, since its codes mix "did not attempt" with yes and no |

Notes on the items:
- **Sexual identity before 2021:** the combined file has none. CDC's 2023 combined guide (Appendix B) says the same.
- **Sexual identity in the content document:** the 2021 row leaves out option F ("I do not know what this question is asking"). The build compares 2025's wording with the 2023 combined guide's Appendix C instead.
- **Transgender:** the 2025 file is blank for every 2023 row, though sadc-2023 has 18,301 answers for 2023. In 2025, 3,370 of 10,710 students answered, and the guide doesn't say why. The link carries a dated note, and `load`'s caution prints it.

Checks:
- `pdt check` on v0.5.0: 0 failures, C13 0 inferred.
- All three files convert back exactly.
- Earlier records changed only in their provenance notes (rule versions).
- Weighted, via `load`:

| | 2023 | 2025 |
|---|---|---|
| Bullied at school | 19.2% | 19.7% |
| Electronic bullying | 16.3% | 14.6% |
| sexid2 "Sexual Minority" | 15.8% | 13.1% |

New toolkit findings:

8. **A publisher can blank labels in a new release.** CDC's 2025 SAS programs leave blank the variable and value labels of q61–q63, and the variable labels of sexid and sexid2. sexid's and sexid2's value labels remain.
   - Labels from the 2025 guide got a publisher origin.
   - The rest were carried from sadc-2023's programs as hand facts, like finding 4. No origin says "the publisher's, from another release's file".
   - Nothing in the toolkit flags a release whose labels are blank where the previous release had them. A check could: the same name and codes, but blank labels.
9. **`data_revised` fit well.** Its STANDARD definition ("values in the data were revised between releases: recoded missing codes, restored or corrected data") covers a cumulative file that blanks an earlier year. `load` then cautions with the link's note. What found it was the build's own year-by-year comparison (finding 5). No toolkit check compares the shared waves, so a build without one would have linked transgender as an ordinary rename.
10. **Lineage ids clash with other releases' names.**
    - Lineage `q65` is transgender (2023 q65 → 2025 q63). But sadc-2021's q65 is sexual identity (lineage `q62`).
    - So `q65.html` and `load(["q65"])` mean transgender, though sadc-2021's `q65` means sexual identity. Someone holding the 2021 file who looks up q65 lands on the wrong item.
    - The transgender page's "The same name in other releases" says "sadc-2021–sadc-2025: a different variable, q64 in sadc-2023". The range and the name are hard to follow; this is finding 7's generator text again.
- 2026-12-08: step 1 done for NHIS (green, pdt-nhis a7068d1) and YRBSS (orange, pdt-yrbss a34fe68, feb8b7f), committed locally; BRFSS (yellow) waits on Allen's permission for `make build` in yellow's session. Analyses: blue's YRBS reproduces CDC's 2015–2025 tables exactly (prevalence, CI, N); green's Loneliness done (ATUS time alone 287 -> 336 min/day, 2003-2025; NHIS loneliness levels only); red's BRFSS 2011-2023 done (no GLP-1 signature through 2023; 2024-2025 decide it). Issues filed: pdt-brfss #1-#6, pdt-yrbss #1-#8, pdt-nhis #1-#4, pdt-atus #1-#4.
- 2026-12-08 (Allen): YRBS adds sexual identity (and bullying) only if 2025 asks it comparably (orange checks); ObesityBRFSS adds NHIS as one figure; Loneliness is "alone vs. lonely", no GSS. Main checked the 2024 and 2025 BRFSS codebooks: no weight-loss or GLP-1 medication item.
- Toolkit issue seen by two clients: `load` reading a release during a rebuild gives all-null outcomes (blue) or an unclear error (red), with no message that the release is incomplete.
- 2026-12-08 (red): NHIS figure done (ObesityBRFSS aa0f017). NHIS obesity rose to 33.1% in 2020 and is flat since (33.6% in 2025; 2024-25 minus 2022-23: -0.0, CI -0.8 to +0.8); BRFSS's 2021 bump and 2023 dip aren't in NHIS. Filed pdt-nhis #5 (the 2019 redesign leaves BMI, sex, age and weight unlinked). Red waits for BRFSS 2024-2025.
- 2026-12-08 (blue): YRBS analysis done on sadc-2025 (TeenMentalHealthYRBS 729d894). 2023->2025: sadness 39.7 -> 33.3 (-6.4, CI -9.4 to -3.5), considered suicide -6.0, attempts -3.1 to 6.4; girls drive it (52.6 -> 43.4). CDC's Table 56 reproduced (27 rows). Caveat: 2025 adds a self-harm item (Q25) just before the sadness item; poor mental health, elsewhere in the questionnaire, fell similarly. 2025 still asks sexual identity (Q62) and transgender identity (Q63); the breakdown waits for orange to add them.
- 2026-12-08 (green): Loneliness blog draft ready for Allen (~/Loneliness blog/alone_vs_lonely.md, fe44fe2, about 1,400 words, five figures), reviewed cold by an agent. Two links left as placeholders until the repo is public.
- 2026-12-08: orange added bullying, sexual identity (with sexid, sexid2), transgender and q30/qn30 to pdt-yrbss (4780552, 4edba86; issue #2 covered). Transgender: the 2025 file is blank for 2023 and 3,370 of 10,710 answered in 2025, by cluster (41 of 55 PSUs none); left out of estimates. Blue's identity breakdown (522346e): CDC's published values match; LGBQ+ sadness 65.7 -> 56.9; the LGBQ+ share fell 24.8% -> 19.9%, about 1.4 of the 6.4-point sadness drop. Blue drafting the blog post.
- 2026-12-08 (blue): YRBS blog draft ready for Allen (~/TeenMentalHealthYRBS blog/teen_mental_health_2025.md, d156e55, about 1,530 words, three figures), reviewed cold; the review corrected the lead (sadness is between its 2015 and 2019 levels, not back to 2019).

## Step 1, yellow: BRFSS 2024 and 2025 (pdt-brfss dc01d37, 907f92d, 2026-12-08)

BRFSS 2024 and 2025 are ingested into pdt-brfss and committed locally: dc01d37 (sources, releases, parser, records, links) and 907f92d (views with the v0.5.0 tag, which is still the pin).
- **Files:** 22 sources, the same 11 for each year as 2023 has (overview, codebook, calculated variables, comparability, modules, data, layout, formats, SAS programs, data page), fetched by the repo's download script on 2026-12-08. None returned a 403.
- **Terms:** unchanged. CDC's FAQ and its agency-materials policy have the same SHA-256 as on 2026-11-29, and the 2024 and 2025 data pages add no terms. A dated sentence is in `terms.basis`.
- **Checks:** `make data` wrote 15 tables, each with an exact round trip (2024: 457,670 rows; 2025: 356,158). `pdt check` with a fresh archive of the tag: 0 failures, C13 0 inferred. The build peaked at 1.5 GB and `make data` at 1.6 GB, under the 6 GB cap. The 2011-2023 records are byte-identical to before.

**What the new releases change,** from CDC's overviews and data pages (quoted in the release notes):
- **States:** Tennessee isn't in 2024. California and the US Virgin Islands didn't collect in 2025, and Mississippi and Nevada didn't collect enough. _LLCPWT sums to 263.8 million in 2024 and 237.7 million in 2025 (238-265 million in 2011-2023). Both are in the design note.
- **The executive orders:** CDC's 2024 data page says the 2024 file was modified to comply, as the 2023 page did. 34 states started 2025 on the 2024 questionnaire, and the 2025 one had OMB approval only at the end of April.
- **Pooling:** CDC states no rule for combining years, so none was added. _PSU values begin with the year, so no PSU is in two years. 1,943 of 2024's 2,393 strata are also in 2023, and 1,929 of 2025's 2,090 are in 2024.
- **Slice variables:** all 23 keep their 2023 names, and CDC's documents name no change to them.

**Links across 2023 → 2024 → 2025, judged against the codebooks:**
- **Linked by rule, right (17 each way, plus LSATISFY 2023 → 2024):** ADDEPEV3, DRNK3GE5, EDUCA, GENHLTH, MENTHLTH, PHYSHLTH, SMOKE100, SMOKDAY2, _AGEG5YR, _BMI5, _BMI5CAT, _LLCPWT, _PSU, _RACEGR3, _RFBING6, _SMOKER3 and _STSTR.
  - _RACEGR3 2024 has no "." row because the 2024 file has no such cases; 2023 has 86, 2025 has 3.
  - SMOKE100 and SMOKDAY2 differ only in skip instructions and an acute accent ("Don´t").
- **Not linked by the rule (12 pairs).** Each is the same item; I didn't add judgment links, following the repo's practice for the same cases in earlier years:
  - **INCOME3,** both steps: "question wording". The only difference is quote marks: 2023 prints `code Refused.`, 2024 `code �Refused.�`, 2025 `code ´Refused. ´`. The codes and labels are identical.
  - **LSATISFY 2024 → 2025:** 2025 adds "Are you.." to the question. Same codes.
  - **SEXVAR,** both steps: the labels name the source variables, LANDSEX3/CELLSEX3 in 2024 and LANDSEX4/CELLSEX4 in 2025. Same codes.
  - **ALCDAY4,** both steps: CDC's 2024 codebook lists a code 100 with one case and no label. 2025 narrows the valid ranges to 101-107 and 201-230 (2023-2024: 101-199, 201-299), the values that can occur. Same question.
  - **_STATE,** both steps: the same FIPS codes and labels; only which states are present changes.
  - **IYEAR,** both steps: the interview years, unlinked every year since 2011.
- **Parser repair:** split_fields, new for 2025's one-cell header, at first also split "Core Section Number:" at "Section Number:", which added " Core" to the 2019, 2022 and 2023 section names. A rebuild showed it in records that should not have changed, and it was fixed before the commit.

### Where the toolkit made this harder than it should be

1. **The plain name stays on an old lineage.** After 2024 and 2025, `ALCDAY4`, `INCOME3`, `SEXVAR`, `_STATE` and `IYEAR` each name a 2023-only lineage, and the new years are `ALCDAY4@2024`, `ALCDAY4@2025`, and so on (lineages.py: a stored lineage keeps its name).
   - An analyst who asks for `INCOME3`, the column name in every file since 2021, gets 2023 alone, and `docs/variables/INCOME3.html` is the 2023 page.
   - Name stability protects existing code, but here it gives the current name to a variable that ended two releases ago. `load` could at least say that a same-name lineage exists in later releases.
2. **A link rule that compares exact text can't absorb a publisher's character noise.** Quote marks around one word (INCOME3), an accent for an apostrophe and U+FFFD for both break the identical-documentation rule.
   - The changes page and the variable page then report "question wording" changed, and a reader takes that as a real change.
   - The toolkit has no shared normalization for punctuation, so each repo's rule handles it differently.
3. **Unlinked same-name pairs read as "only in one release."** The changes page lists ALCDAY4 under "Only in 2023:" and again under "Only in 2024:", each "(the same name in 2024, not connected …)". It is in both releases.
   - "Check first" counts code changes only among linked variables, so ALCDAY4's added code 100 and _STATE's dropped states aren't counted there.
4. **The changes page counts skip instructions as label changes.** SMOKE100 2023 → 2024 shows "new labels for 3 codes", but only the section number in "Go to Section 12.03" and the dash changed. The repo's link rule strips skip instructions and links the pair; the page compares the records itself. This is green's finding 1 again.
5. **No check flags U+FFFD in record text.** CDC's 2024 codebook has the replacement character in place of apostrophes, dashes and quotes. The repo repairs apostrophes and dashes and says so in provenance; one quote pair (INCOME3's question) stays as printed. C6's "labels that look like a parser's leftovers" doesn't count U+FFFD, so nothing in `pdt check` would have shown any of it.
6. **The downloader prints the checksum but doesn't record it.** For a new source, `scripts/download.py` prints "record sha256: … and bytes: … in sources.yaml", and I copied 22 pairs by hand. An option to write `sha256`, `bytes` and `fetched_on` into sources.yaml would make adding a release's sources one command.
7. **Each new codebook layout is a parser change in the repo.** 2025's codebook is a PDF converted to HTML, with one cell per field and ligatures (ﬁ, ﬂ) and zero-width non-joiners in the text. 2024's has U+FFFD. Nothing in the toolkit helps a repo see that a new year's parse is incomplete. A count of entries and of empty fields per release, compared with the previous release, would have caught both in one step.
8. **No record of how much a release covers.** The missing states in 2024 and 2025 change what a national estimate means, but they go only into free-text notes (release note, description, geography note). The availability counts by state are in the records, yet no page says which states a release lacks compared with the previous one. The changes page could list them.
9. **The README's status line is hand-written** and was still "2011 to 2023" after the build; `pdt check` doesn't notice. This is green's finding 8.
- 2026-12-08: BRFSS 2024-2025 ingested (yellow, pdt-brfss dc01d37, 907f92d). Triage written and reviewed ([alpha_round_2_triage.md](../alpha_round_2_triage.md), [review_4.md](../review_4.md)); Allen chose `codes_extended` (§3.1). Assigned: red the BRFSS rerun and blog draft; site fixes to yellow (pdt-brfss), orange (pdt-yrbss), green (pdt-nhis, pdt-atus); blue the toolkit branch v060 (worktree ~/pdt-toolkit-v060).

## Site fixes, orange: pdt-yrbss 69aa361 (triage §1, 2026-12-08)

| Issue | What was done |
|---|---|
| #1 qn recodes | Added CDC's recodes for made a plan, attempted and poor mental health in all three releases: 2023 `qn28`, `qn29`, `qn84`; 2021 `qn27`, `qn28`, `qn85`; 2025 `qn28`, `qn29`, `qn81`. Every link passed both checks (the same numerator and denominator in each guide; the same values year by year, 1991-2023, in sadc-2023 and sadc-2025). Each recode has a `derived_from` link to its question, quoting CDC's definition. |
| #4 `labels_changed` on a renumbered question | The triage's premise was wrong: the labels have no question number. CDC changed its short SAS label ("Made a suicide plan past 12 months" → "Made a suicide plan"; "Actually attempted suicide" → "Attempted suicide"), while the question and options stayed the same. STANDARD §5.2 defines `labels_changed` as a change of variable label, so the relation stays. The link's note now says what changed: "Only CDC's short variable label changed, from … to …; the question and its options are the same". Six links get it: q16, q23→q24, q27→q28, q28→q29 and q86→q85, plus the new qn28→qn29. |
| #5 demographic labels | CDC's SAS label statement gives a code key for `age`, `sex` and `grade` ("1=female, 2=male"); the value labels already came from the formats program. These three now have hand labels, "Age", "Sex" and "Grade". Each label's origin note quotes CDC's code key. |
| #7 mental-health items | STANDARD §6 says a topic assigned by hand is an annotation, not a group. New `metadata/annotations/topics.jsonl` has 36 rows: topic "mental health" for sadness, the four suicide items, current mental health and their qn recodes, in each release. The rows are built from `topics` in slice.yaml. The note says CDC files these under "Unintentional Injuries and Violence" and "Other Topics", and CDC's groups are unchanged. The views list it as "Topic: mental health" (approximate). |
| #8 PSU codes repeat across strata | The design note now quotes CDC's "Software for Analysis of YRBS Data" (September 2024): `nest stratum psu` in SUDAAN (p. 5) and `svydesign(..., nest=TRUE)` in R (p. 20). That document is a new source, `yrbs-analysis-software`. I counted the repeats in both files and they match the issue: 1991 has 4 PSU codes in more than one stratum and 2023 has 7, with no single-PSU strata. The note says a cluster is (year, stratum, PSU). |

Findings:
1. **The triage diagnosed #4 from the issue's wording, not the records.** The issue said "only the question number changed", and the planned fix (strip a leading number) would have done nothing here. Reading the link report first found the real difference.
2. **`labels_changed` lumps together a change an analyst must act on and a retitling.** CDC rewrites its short variable labels freely between releases while the question stays the same. The relation is correct by STANDARD §5.2, but `load` cautions on it the same as on changed value labels. The note now makes the caution readable. Telling the two apart (variable label only, or value labels) would be a toolkit change; the v0.6.0 §2.2 fix, printing the note, is what makes this site fix reach the analyst.

## Site fixes, green: pdt-nhis 8605a82, pdt-atus e9c9ca1 (triage §1, 2026-12-08)

Views and check with v0.5.0 (0 failures, C13 0 inferred); pins unchanged. GitHub issues commented, not closed.

- **pdt-nhis #4:** SCONNECT1_A-SCONNECT4_A, WPHSOCFC_A and PARENTCON1_A added (2025 only).
  - NCHS has no living-alone variable. The household counts PCNT18UPTC and PCNTLT18TC were added (2019-2025); living alone is PCNT18UPTC = 1 and PCNTLT18TC = 0.
  - PCNTADLT_A counts the family, not the household, so it wasn't used.
- **pdt-nhis #5, in part:**
  - **Added:** OBESE_H, a derived variable: BMI ≥ 3000 (two implied decimals) in 2016-2018, BMICAT_A = 4 from 2019. The cutpoint is NCHS's ("obese is BMI >= 30"). Its note says BMI is self-reported, quoting the 2019 Survey Description, p. 48. Weighted: 29.9-31.4% (2016-2018), 32.1% (2019), 33.6% (2025).
  - **Not added:** no links for BMI/BMICAT_A, SEX→SEX_A, AGE_P→AGEP_A or WTFA_SA→WTFA_A.
    - NCHS's redesign evaluation has no section on BMI, sex or age. It describes the weighting change without naming either weight.
    - NCHS publishes no 2018-2019 variable crosswalk (searched).
    - STANDARD rule 2 allows only stated links.
  - New `naming.derived_suffix: _H` in dataset.yaml, and `build_derived` in build_records.py (pdt-nsfg's pattern).
- **pdt-atus #3:** TRNUMHOU, "Number of people living in respondent's household" (1-30), respondent table, every respondent 2003-2025.

### Where the toolkit made this harder

1. **A concept has one table** (dataset.schema `concepts[].table`; STANDARD §5.6), and a derived name joins only within a table (§5.7). NHIS changes tables at 2019 (samadult → adult).
   - So nothing but a publisher link can give one column across 2016-2025. Sex, age, the weight and OBESE_H each stay two lineages.
   - **Possible fix:** a concept member may name its table. This is the case for pdt-nhis #5.
2. **No `domain` in pdt-atus,** so `make export-daaf` fails there. pdt-atus never had an export, so this is only noise.
3. **A cross-era redesign with no crosswalk:** the rule that links need a statement leaves sex and age unlinked, though label and codes match. Whether a judgment link (origin `hand`, never `same_item`) is allowed for that case is a decision for Allen.

### Effect on the Loneliness draft (not revised; Allen hasn't reviewed it)

- **NHIS:** loneliness by living alone, 2024-2025, now possible from PCNT18UPTC and PCNTLT18TC. It could join or replace the marital-status line.
- **NHIS 2025:** how often adults get together with close people (SCONNECT1_A) and rate their social connections (WPHSOCFC_A). A cross-section only.
- **ATUS:** time alone by household size (TRNUMHOU = 1), the plan's A5 item that was waiting. It would sharpen "about half is composition".

## Site fixes, yellow: pdt-brfss e7e466e, d73cdce (triage §1, 2026-12-08)

Views with the v0.5.0 tag, which is still the pin. `pdt check`: 0 failures, C13 0 inferred. `make data`: 15 tables, every round trip exact. The 2011-2025 records changed only in _BMI5, _BMI5CAT and each record's rule version. Issues #1, #2, #3 and #6 have comments; none is closed.

| Issue | What was done |
|---|---|
| #1 _BMI5CAT divided by 100 | The build read "(_BMI5 has 2 implied decimal places)" in _BMI5CAT's rows. It now takes a note only when it names no other variable. _BMI5CAT has no `implied_decimals`; _BMI5 keeps 2. |
| #2 _RACEGR2 → _RACEGR3 | A link by judgment (`renamed`) in the new hand input, build/links_hand.yaml. The note quotes both years' calculated-variables documents: the same categories, but derived from RACE2 and then from _RACE. CDC lists _RACEGR3 as new in 2013 and states no rename. |
| Yellow's finding 2 | Link rule 0.3 doesn't compare quote marks, apostrophes, accents or U+FFFD, and collapses spaces. INCOME2 2015 → 2016, INCOME3 2023 → 2024 → 2025 and SMOKE100 2014 → 2015 → 2016 now link by rule. Judgment links: SEXVAR 2021 → … → 2025 (the labels name renamed source items), LSATISFY 2024 → 2025 ("Are you.."), and INCOME3 2022 → 2023 (stray "?" in 2022's labels). Each quotes both texts. |
| #3 sex | No CDC document names SEX, SEX1 and SEXVAR as one variable, and they aren't one item: recorded by the interviewer, asked, then computed. So a concept, `respondent_sex` (2011-2025, codes 1 and 2), with the differences in its note. `sex` failed C2 because it matches SEX ignoring case. |
| #6 BMI self-reported; new variables | _BMI5's and _BMI5CAT's descriptions are hand facts quoting CDC's derivation, the WEIGHT2 and HEIGHT3 questions and the edit rules. Added WTKG3, HTM4, DIABETE3/DIABETE4 (judgment link `renamed, wording_changed` at 2019, plus three punctuation-only `same_item` links) and _INCOMG/_INCOMG1 (CDC's stated rename). |

Lineages, for red:
- **Joined:** `INCOME3` (2011-2025, with INCOME2), `SEXVAR` (2019-2025), `SMOKE100` (2011-2025), `_RACEGR3` (2011-2025, with _RACEGR2), `LSATISFY` (2013-2025).
- **New:** `DIABETE4`, `HTM4` and `_INCOMG1` (2011-2025); `WTKG3` (2016-2025), `WTKG3@2015` (2012-2015) and `WTKG3@2011`.
- **Gone, now aliases:** INCOME2, INCOME3@2022, @2024, @2025; SEXVAR@2021, @2022, @2024, @2025; SMOKE100@2014, @2015; _RACEGR2; LSATISFY@2025.
- **Renamed by hand:** the merges kept `INCOME3@2022` and `SEXVAR@2021`. I renamed them to `INCOME3` and `SEXVAR`, the files' own column names, and kept the old names as aliases. The lineage origin is hand, with the reason (Allen's principle: the cleaner name).
- **Still split:** _STATE, IYEAR and ALCDAY4, held for `codes_extended`.

Findings:
1. **The build applied a note to the wrong variable.** The codebook prints one variable's facts in another's notes ("_BMI5 has 2 implied decimal places" under _BMI5CAT). No check caught `implied_decimals` on a variable whose valid values are all labeled codes; issue #1's suggested check would.
2. **A merged lineage keeps the larger lineage's name, even when that name has an @.** Joining INCOME3's four lineages kept `INCOME3@2022`, and SEXVAR's kept `SEXVAR@2021`; the plain names became aliases. The rule should prefer a plain name (the latest record's) when the merge frees one. Renaming by hand works, but every repo would have to notice it.
3. **A concept id is checked against variable names ignoring case** (C2). `sex` clashes with SEX. Fine as a rule, but the message ("a variable in table None has that name") names neither the variable nor the case rule.
4. **No way to state that the codebook leaves out a fact.** 2011's HTM4 table is one unlabeled row, "91", with no decimals note. The fix is a hand fact on `valid_range` and `implied_decimals`. A correction needs `original` to still be in the record, which doesn't fit a field the publisher left out.
5. **A hand description has no home.** `description` and `notes` are for the publisher's verbatim text, and summary annotations don't appear on pages. So _BMI5's "self-reported" note replaces the codebook's description, with the replaced text kept in provenance. A field for the repository's own note on a variable, shown on its page, would keep both (compare §2.5's `repo_note` for releases).
6. **The variable-type rule missed CDC's intermediate variables.** WTKG3 and HTM4 have no underscore, so the page called them direct answers and showed "Reported height in meters" as a question. The repo's rule now also uses the codebook's "Calculated Variables" section. And "Don't know/Refused/Not asked or Missing" came out as a valid code because "Not asked" wasn't a known part. Both were caught only by reading the page; C6 doesn't flag a "." code whose label says missing but whose kind is valid.
7. **Publisher ranges that exclude real values.** WTKG3's documented range starts at 2300, but CDC's SAS code makes 2268 (50 lb) in every year, so 5-29 values a year are unresolved codes. A check could compare a range with the data's values and suggest the bound.
8. **Bumping a build rule's version rewrites every record's provenance.** A one-word rule change touched 401 records. That's correct, but it makes a review diff hard to read. A record could carry the rule versions once, at the release level.

### codes_extended, yellow: pdt-brfss branch v060-codes-extended, b945350 (2026-12-08)

The branch is local, for main to merge at the v0.6.0 sweep. It has no views commit, because v060 is untagged. Checked with an archive of v060 (53e39cc): 0 failures, C13 0 inferred.
- **Rule brfss_codes_extended** (build_links 0.4) links two releases when they have the same label, text and range, and codes were only added or removed, with every shared code keeping its label and kind. It made 26 links: _STATE 9, IYEAR 14, SEX 2015 → 2016 (adds 9, Refused), ALCDAY4 2023 → 2024 (code 100) and WTKG3 2015 → 2016 (drops the 99999 code).
- **By judgment:** ALCDAY5 2015 → 2016 and ALCDAY4 2024 → 2025, where CDC narrowed the ranges to 101-107 and 201-230. Counting the 2014-2016 and 2023-2025 data found no value in the part dropped.
- **Lineages:** 63 → 35. 21 plain names cover 2011-2025, among them `_STATE`, `IYEAR`, `INCOME3`, `SMOKE100`, `_RACEGR3`, `DIABETE4` and `_INCOMG1`. `SEX` covers 2011-2017 and `ALCDAY4@2022` 2011-2022.
- **Still split:** ALCDAY4 2022 → 2023, ADDEPEV2 2016 → 2017 and _STSTR 2015 → 2016, where the wording changed; WTKG3 2011 → 2012, where the range moved; and LSATISFY 2012 → 2013 (2012 has no codes).

Findings:
1. **Merges keep @ names again.** IYEAR's 15 lineages became `IYEAR@2011`, _STATE's `_STATE@2015` and SEX's `SEX@2015`. I renamed them by hand, as for INCOME3 and SEXVAR. That's five hand renames in one repo, so the rule should prefer the plain name (site fixes finding 2).
2. **A label that repeats the variable's label.** The 2012-2015 codebooks print "2012 Interview Year" and then "2013" with no label, so the same code has a label in one year and none in the next. The repo's rule counts a code label equal to the variable label as none. Other sites will meet the same thing.
3. **The pages list codes_extended changes by code number** ("codes dropped (21, 42)"). For _STATE, the labels (Kentucky, Pennsylvania) are what a reader needs. The page has them in the records.
4. **No link for a reworded same-name pair.** Under v060, a `wording_changed` or `codes_changed` link keeps the lineage and starts a new run (§5.5). But this repo's rule, written before that, makes no link when the documentation differs. So ALCDAY4 is two lineages at 2023, where CDC added a parenthesis on drink sizes. Emitting the change relations on same-name pairs, instead of leaving them unlinked, would give one name per item with the change shown. That's a rule choice for each site; it isn't done here.

**Links on the shared name** (branch commit 0ba4638; main's go-ahead, 2026-12-08). The rule now links a same-name pair whose documentation differs (brfss_shared_name, rule 0.5), as STANDARD §5.2 allows. Each link lists every difference the comparison finds, and its note quotes both versions as the records give them. 5 links, each checked against both codebooks; none is a different item:
- ADDEPEV2 2016 → 2017 and ALCDAY4 2022 → 2023: `wording_changed` (reworded; ALCDAY4 adds the drink-size parenthesis).
- LSATISFY 2012 → 2013: `codes_changed`. No one answered it in 2011 or 2012, so those codebooks print only the blank row; the note says so.
- WTKG3 2011 → 2012: `codes_changed`. The range moves from 1-99998 to 2300-29500 and 99999 is added. The data didn't change (2011's values run 2268-28123, like later years).
- _STSTR 2015 → 2016: `wording_changed`. The description became "Prior to 2011: ...", but the codes kept their form and 1,292 carry over, so the strata weren't redefined there.
- **_STSTR 2012 → 2013 was wrong on main.** The rule called it `same_item` because the codebooks describe both years alike. The data shows the codes were redefined: _STATE×1000 + 3 digits through 2012, _STATE×10000 + 4 digits from 2013, and only 24 codes in common. It's now a hand link, `codes_changed`, quoting the data. C14 didn't catch it because 24 shared values count as overlap.
- ADDEPEV2 2018 → ADDEPEV3 2019: by judgment (`renamed`, `wording_changed`, `labels_changed`), the same "you have" → "(you had)" change as DIABETE3 → DIABETE4.
- **Lineages: 35 → 29; 26 cover 2011-2025.** Only sex stays split (SEX, SEX1, SEXVAR), which the `respondent_sex` concept covers. The merges kept `ADDEPEV2@2016` and `ALCDAY4@2022`, renamed by hand to `ADDEPEV2` and `ALCDAY4`. The depression lineage is named ADDEPEV2, after its larger part, with ADDEPEV3 as an alias.

## Held site fixes, green: pdt-nhis v060 1f6a3cd, pdt-atus v060 2b9dc79 (2026-12-08)

Local branches named `v060` in both repos. Checked with an archive of v060 at 1194ed7: 0 failures, C13 0 inferred. Each branch's last commit holds views from the untagged v060, to regenerate with the tag at the sweep.

- **pdt-nhis #1:** LONELY_A is `absent` in 2016-2023. Each entry cites that year's layout or codebook; checked in the document and the data file.
  - `load` reports `absent_from_release` with the note and source.
  - The variable and changes pages say "NCHS's 2023 file doesn't have it" and link the codebook.
- **pdt-atus #4:** a `repo_note` on 2003-2025.
  - It quotes BLS's User's Guide (p. 16): "In 2013 and 2025, a government shutdown resulted in a higher percentage of days on which the data were not collected".
  - Counted in the data: no October 2025 diaries. November and December carry 11.6% and 13.7% of 2025's weight (8.1% each in 2024).

### Findings on v060

1. **repo_note doesn't reach a single-release repo's variable pages or USING.** site_variable.py:405 adds it only inside the across-releases text, which a cumulative-only repo never shows, and USING's combine section isn't generated for one release. STANDARD §2.1 says both should show it. In pdt-atus it reaches only the four release pages and `load`'s report.
2. **Each absent release repeats its whole note on the variable page.** LONELY_A lists 2019-2023 one by one, so a long note was unreadable; I shortened it to one line. Grouping releases with the same note, like §2.2's repeated cautions, would fix it.
3. **An `absent` entry for a table outside the lineage isn't shown.** The 2016-2018 entries name `samadult`, but the LONELY_A page is the `adult` lineage. They're used only by `load(table="samadult")`.
4. **The report still says "toolkit 0.5.0"** under v060, because the version isn't bumped on the branch.
5. **The changes page calls OBESE_H 2023 and 2024 "the same name, not connected"** (already so with v0.5.0). STANDARD §5.7 says one derived name in a table is one variable across releases, so the changes page should treat it as connected.
6. **YAML:** a `#` in a plain-scalar note started a comment and broke dataset.yaml. Hand notes with issue numbers need `>-`.

## Toolkit v060, blue (branch v060, worktree ~/pdt-toolkit-v060)

### §2.1: `load` refuses a release that isn't fully built

- Reproduced in scratch from pdt-brfss and pdt-yrbss history. The stale file is one of four paths: a release with no records (red's error), lineages.jsonl behind the records (all-null, no warning), lineage members missing from the records (raw `KeyError`), and a stale file (its warning only in `extract_notes`). Design widened with main's OK: see the triage §2.1.
- `loader._check_built` runs before anything is read, only on the releases being loaded. It covers no records, no data file, a file of another release, and stale lineages. `loader._split_check` runs per release on the columns being read. `release.split_sha256` is the per-variable split hash, written into each file's identity by `make data`. A pre-0.6.0 file with a whole-records mismatch gets a printed warning. `allow_stale=True` skips, reads, or reconciles the lineages in memory, and says which. `extract` compares code lists too.
- Tests: `test_a_stale_file_refuses` (label and note edits pass; implied decimals, a code's kind and a correction refuse, for that variable only), `test_a_file_from_before_v060_warns`, `test_a_release_not_built_refuses`, `test_stale_lineages_refuse`. STANDARD §8 lists the split-hash fields. USING's local-clone paragraph says when `load` refuses; six USING snapshots gain that sentence.
- Sweep of the 19 sites at their committed state: the lineage check fires nowhere. Only gss 7224r3 (superseded, no file) would refuse. Five sites' pre-0.6.0 files get the printed warning: atus, chicago-crimes, hints, nsduh and pulse, plus yrbss, which is mid-fix. pdt-nsfg's data releases data-2026-12-02.1 and data-2026-11-30 load cleanly from GitHub.
- 2026-12-08 (red): BRFSS 2011-2025 rerun (ObesityBRFSS 48716b3). Obesity flat since 2022 (33.3, 32.8, 33.1, 33.5%), a plateau below the 2011-2019 trend: mean departure 2023-25 -0.6 (CI -1.3 to +0.1), over the 43 states in every year -0.8 (-1.6 to -0.1). BMI >= 40 on trend. Largest departures in groups with least access to GLP-1 drugs (65+, high school, under $25k). An effect over about 2 pp by 2024-25 is ruled out. Red drafting the blog post.
- Follow-up ed681c4 (main's correction): the split hash covers only what's baked into the file. That's name, storage type, a derived variable's recipe, and which codes aren't valid. Missing types, missing vs unresolved, and implied decimals are applied as `load` reads, so they're left out.

### §2.2: the report and values (v060 7cc78df)

- Repeated lines print once, with a span of releases ("2011–2023"): cautions (a design note is one caution with `releases`), transforms, corrections, sources, designs and the header. pdt-brfss's report for 2011–2023 with design went from about 11,000 characters to 1,841.
- A link caution gives both labels and its note, with `from`, `to`, `relations`, `labels` and `note` as fields.
- Table descriptions go in `report.descriptions` ({text: releases}), not printed as cautions.
- A text variable whose valid codes are all whole numbers, written plainly, loads as Int64 with a `text_to_number` transform. Leading zeros (FIPS "01") stay text. pdt-yrbss q26 and q29 now load as Int64.
- The table shard across releases gives up to 30 codes on each side of a `codes_changed` change. SKILL.md step 4 points to `metadata/releases/` for codes.
- USING: the report sentence, and the text-to-number rule. Six snapshots change by those two sentences.

### §3.1: `codes_extended` (v060 f910938)

- The relation means codes were added or removed and every code kept its meaning. It's in `chains.SAME_MEANING`, so it joins lineages. It's not in loader's SAME_MEANING, so `load` cautions, naming the codes added and removed ("codes added 2 (Alaska), 66 (Guam)", with `codes_added` and `codes_removed` as fields).
- STANDARD §5.2 has the row, and §5.5 says which relations keep a run going. The link schema refuses it beside `codes_changed` or `same_item`. Also vocab, the site's plain names, and the release-diff skill (the diff shows `codes_changed` either way, so check the shared codes' labels).
- Test: `test_codes_extended_chains_and_cautions`. 544 tests pass.

### §2.3 to §2.5 (v060 18a5c9a, 9d81693, 1194ed7)

- §2.3: `design=True` with no `weight=` gives each row its wave's weight when every weight is declared for its own waves and none overlap (`design.weights_by_wave`). pdt-atus now gets TU20FWGT in 2020 and TUFNWGTP otherwise, with no nulls. The report (`design[rel]["replicates"]`, and a `replicates` line) and USING name each replicate set: its columns, table and key, the weight it belongs to ("the replicates of TUFNWGTP only, not TU20FWGT"), the method, and the variance formula (brr, fay, jk1, sdr; pdt-atus: 4/160 Σ(θr−θ)²), with a `load` call that gets it.
- §2.4: a release's `absent` in dataset.yaml lists {name, table, source, note}. `load` gives `absent_from_release` with the note and prints it. The changes page says "not in CDC's sadc-2025 file: …", with the source. The variable page says "CDC's sadc-2025 file doesn't have it: …". `pdt check` warns (C2) when the release also has a record of the name. STANDARD §2.1 covers `absent`, and §8 the status vocabulary. Checked on a scratch copy of pdt-yrbss with q43 declared.
- §2.5: a release's `repo_note` appears on the release page, the variable pages of that release, Using's combine section (both the cumulative and the stacking forms), and once per release in `load`'s report. STANDARD §2.1 says how it differs from `note` and `revisions`.
- 547 tests pass. The held site fixes (pdt-atus #4, pdt-nhis #1, q43) can now use `repo_note` and `absent`.
- 2026-12-08: red's obesity blog draft ready for Allen (~/ObesityBRFSS blog/obesity_glp1.md, 4b94b5f, about 1,830 words), reviewed cold. Framing: Gallup's reported fall (39.9% to 37.0%) against two CDC surveys showing a plateau since about 2021. Blue's v060 group 3 done (18a5c9a, 9d81693, 1194ed7); held site fixes started on v060 branches (green: pdt-atus #4, pdt-nhis #1; orange: q43). Pre-0.6.0 files keep a printed warning (main's decision).

### §2.6 and §2.7, with the round's follow-ups (v060 d1ba338 to 5754341)

- §2.6, the changes page follows the link (d1ba338). Under a `same_item` link, documentation differences show as "the same item, as linked; the documentation differs in …", not as changes, and "Check first" doesn't count them. Facts about the values stay changes: implied decimals, kind of value, a rename. Publisher and rule links that aren't `same_item` keep every difference. A blanket filter by relations hid real differences (GSS dwellpre and strvbias, CPS FPOVCUT), so it was dropped. An unconnected pair with the same name is listed once, as "In both, under the same name, but not connected".
- §2.6, a fact the newest record lacks (1b56979) falls back to the newest record in the same run that has it, naming that release. This covers the variable page's description and notes, and the table shard's label and question.
- §2.6, the rest (5bca91c). The release page lists the release's other documents below the file table. "The same name in other releases" names the other variable in each release. A stub for a later name says "a later name". agent/index.md leaves out groups with no member in the current releases.
- Follow-ups (3380368):
  - `repo_note` reaches every variable page and USING, with one release or several, in its own section.
  - `load` prints a note's first sentence and says where the rest is.
  - Absent releases are listed once per note.
  - A derived variable is paired on the changes page (NSFG EVRMARRY_H, MAREND01_H; pdt-nhis OBESE_H).
- §2.7:
  - `pdt views` regenerates an existing `export/daaf/`, or skips it with one line when there's no domain (b229de4).
  - C6 warns on U+FFFD, on implied decimals on labeled codes, and on a code labeled missing but typed valid. A release has `terms_reviewed_on` and `terms_note` (d4364a5, 5754341).
  - `pdt download` records sha256, bytes and fetched_on in sources.yaml, keeping comments (8dcaac5).
  - `pdt diff-release REPO OLD NEW` reports slice variables absent, changed or new, and entry and empty-field counts (53e39cc).
  - C14 warns about links whose coded variables share no value, compares a superseding cumulative release's linked variables wave by wave, and flags labels blanked under the same codes (a674e48). It skips identifiers, weights, continuous variables and per-release constants. On 9 sites, the findings are NSFG's SEST (`same_item` while renumbered each cycle) and its 2011–2013 "." codes, which lost "INAPPLICABLE". `pdt check` judges data files by split hash.
  - A record's `repo_note` (5754341). C2's concept clash now names the variable.
- Not done (the spec's "if time allows"): the shared next-release link helper, and a generated README status line.
- 562 tests pass.
- 2026-12-08: v060 group 4 done (blue, d1ba338..5754341, 562 tests). Spec change accepted: the changes page keeps every difference except, under a same_item link, documentation-only differences, which read as linked. C14's findings on 9 sites: only pdt-nsfg's SEST and 2011-2013 '.' codes; red takes both on a pdt-nsfg branch. Yellow's pdt-brfss site fixes done (e7e466e, d73cdce); red's analysis unchanged on them (2a4fa03).

### Group 5: names when the publisher renumbers (v060 b401983), and labeled codes (2e98750)

- `load` takes `release:name` (that release's record, under the lineage's name). It refuses a plain name whose lineages share a release, i.e. different items: "q24 means different items in different releases … in sadc-2023, q24 is 'Bullying at school' (variable q23) … ask … as sadc-2025:q24". A name split by a missing link loads the part with that name, with a printed caution: "INCOME3 covers 2023; no link joins it to the same name's other parts: 2016–2022 are INCOME3@2022; …".
- `metadata/lineage_names.jsonl` declares lineage names, keyed by a member, with an origin. They replace the rule's names, with no alias kept. Schema `lineage_name.schema.json`; C2 fails a missing member and a name that another variable's record has in a shared release. Orange has the format for YRBS's slugs.
- Rule `lineage_names` 0.2: a new lineage avoids another variable's record name in a release both cover. A sequential split keeps the plain name on its latest part. A name freed by a merge returns to its plain form (yellow's INCOME3). On the 19 sites at their committed state, no existing name moves.
- Pages are titled by the lineage name, with "q15 in sadc-2025" under it when the two differ.
- C2's same-name check works by lineage. "Mean different items": yrbss 15 record names (load refuses those and 4 more lineage-name cases, 19 in all). "One variable split": brfss 12, pisa 9, hints 6, nsduh 3, ces 1.
- STANDARD §5.5, USING (`release:name`) and `load`'s docstring. 568 tests pass.
- Codes added or dropped now show with their labels on pages ("codes dropped (21 Kentucky; 42 Pennsylvania)", at most 30), separated by semicolons because labels contain commas.
- For TeenMentalHealthYRBS after the sweep: `qn26`, `qn27`, `q28` and `q29` are refused under v0.6.0 until the slug names are in, so the project moves to orange's ids then.
- 2026-12-08: v060 group 5 (names) done (blue, b401983, 2e98750; 568 tests). pdt-yrbss slug ids wired on branch slug-ids (orange, 01b8dec). pdt-brfss codes_extended on branch v060-codes-extended (yellow, b945350): 63 -> 35 lineages; main told yellow to emit change relations on same-name pairs too. pdt-nsfg C14 fixes on branch c14-sest-blank-labels (red, 4b6c046): SEST and VEST codes_extended with NCHS's notes; '.' INAPPLICABLE from NCHS's 2011-2017 codebooks; no data value changed, so no new data release for MarriageNSFG. All branches merge at the v0.6.0 sweep.

### Group 6 and the end of the branch (v060 73b0afa, 739ef85, 832c6c3)

- Group 6, concepts across tables (73b0afa): a concept member may name its own `table`. Asked only for concepts, with no `table=`, `load` reads each release from its members' table. Concepts must agree on a release's table, or `load` says to split the call. The report gives each release's table ("tables samadult (2016–2018), adult (2019–2025)"). With `table=`, a member elsewhere is `other_table`. C2 checks members in their own tables. An `absent` entry in another table now shows on the lineage's page (green's item 3). STANDARD §5.6, the schema, USING and `load`'s docs. On a scratch copy of pdt-nhis with a `sex` concept, one call gives 2016–2025, with SEX from samadult and SEX_A from adult, and the design weights.
- Version 0.6.0 in pyproject.toml and `lib/pdt/__init__.py` (739ef85).
- Orange's slug-id findings (832c6c3): a name that is a record of several variables gets a page listing them, and `load` cautions on a name matched only in a release it isn't reading.
- Smoke test (scratch copies; views, then check): pdt-nsfg, pdt-brfss, pdt-atus, pdt-cps-asec and pdt-yrbss, 0 failures each. 573 tests pass. Not tagged, merged or pushed.
- 2026-12-08: cold review of v060 (Sonnet agent): 7 confirmed problems (concept load in one table refused; split names ignore releases read; reused numbers read as splits; report spans; C14's superseding comparison unfiltered and string-keyed; diff PAIRING lacks codes_extended) and 4 suspicions (aliases after a merge or declared name; absent matching; refusal scope; name pattern). All sent to blue with C14's low-overlap case (yellow's _STSTR 2012->2013). Green's two concept bugs fixed in 96da88d.
- 2026-12-08: v0.6.0 tagged and pushed (9eebfb7). Sweep: site owners merge their branches and sweep (yellow brfss, orange yrbss, red nsfg, green nhis and atus); main sweeps the other 14. pdt-nsfg swept (a2d7834). Next toolkit batch: C6's implied-decimals warning should skip variables whose labels state the scaled value (NSFG ADDEXP 1982-1995, a false positive).
- 2026-12-08: sweep, main's nine page-only sites committed locally (anes-cdf 6b57d75, ces cee4bcb, fars 2a6fa4b, gss c110a027, meps 7862b46, ncvs 25b5486, nhanes 9aa2607, nlsy97 22bb3c7, pisa de8bbb0), each 0 failures, C13 0. pdt-yrbss swept (orange, 099b9cb); pdt-nsfg swept with the 1988 C5 fix (red, 2b06241). TeenMentalHealthYRBS on v0.6.0 and the new names (blue, 9f88794), estimates unchanged.
- Next toolkit batch: C14's blank-labels warning fires on PISA's identifiers, weight and plausible values (no labels expected); skip them as the link check does.
- Upgrade note for v0.6.0: `load` now reads text columns whose valid codes are all whole numbers as numbers (text_to_number). Code that compared those columns with "1", "2" gets all-false or NA without an error (blue hit this in TeenMentalHealthYRBS).
- Next toolkit batch: C6's U+FFFD warning scans provenance notes, which quote the source as printed (pdt-brfss 2024, 21 records); skip quoted notes. pdt-brfss swept (yellow, bfeef19): C14 quiet, 265 links.
- 2026-12-08: data releases data-2026-12-08 published for pdt-nsfg (64 assets), pdt-yrbss (4), pdt-nhis (28), pdt-atus (10), pdt-brfss (32); views regenerated to point at them and pushed; each loads from GitHub with an empty cache. 13 swept sites pushed. Main's data rebuilds: chicago-crimes 2c54686, hints 63e6dc4, nsduh c8f4321, cps-asec 0f85006 (0 failures each); pulse running.
- Next toolkit batch: C14 fires on HINTS's "other, specify" text answers (CaOther_OS, ReasonTest_Other_OS), which share few values by nature; skip free-text variables. BRFSS declares no key (load warns); pdt-brfss could declare SEQNO with the year.
- 2026-12-08: pdt-yrbss data-2026-12-08.1 adds the superseded releases (sadc-2023, sadc-2021) so they stay loadable; blue's G2 check needs sadc-2023 (views 5e35ea5). Next toolkit batch: `pdt package` should include superseded releases by default, since `load(releases=...)` accepts them.
- 2026-12-08: all three analyses on v0.6.0 and the data releases, every estimate unchanged: ObesityBRFSS 5b9dff4 (red), Loneliness d7c6b99 + CLAUDE.md 3b7976f, TeenMentalHealthYRBS (blue, data-2026-12-08.1) + CLAUDE.md 05a3b4c. Next toolkit batch: `load(table=...)` silently skips the releases of a cross-table concept in another table (red asked for obese with table="adult" and lost 2016-2018); print a caution, and list a cross-table concept's tables in agent/index.md (samadult/adult).
- 2026-12-09: pdt-gss's Pages build failed on v0.6.0 (USING's replicate text imported pdt.loader, which needs pandas; the workflow installs the toolkit without it). Allen: tag v0.6.1, GSS only. v0.6.1 (9320d54) moves replicate_info to design.py, with a regression test (585 pass); pdt-gss pinned to v0.6.1 and pushed (9f9b6321). The other 17 stay on v0.6.0. CPS ASEC data release data-2026-12-08 published (views fd51759). Next toolkit batch: C14 compares '09' (text) and 9 as different values (Pulse week55 EST_ST).
- 2026-12-09 (Allen: fix code smells when found): pdt-gss's Makefile now honours VIEWS_ARGS and has export-daaf, like the template (c8b806a3). The pandas test now builds all six fixture sites' views with pandas blocked; it fails on v0.6.0 for every site, so the bug was general and only the Pages builds' `--only site` hid it on 17 sites.
- 2026-12-09 (Allen): the other 17 sites move from v0.6.0 to v0.6.1 or later at the next sweep.
