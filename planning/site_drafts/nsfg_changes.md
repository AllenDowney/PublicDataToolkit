<!-- Draft of a pdt-nsfg changes page (Task 80, page 7): the brief, the current page's problems, then the draft for
2017-2019 → 2022-2023. Every fact below is from pdt-nsfg's records, links and dataset.yaml as of 2026-11-28, through
the generator's own comparison (Site.compare_records, page 5).
Built into lib/pdt/site.py changes_page() on 2026-11-28. Differences from this draft: "Check first" gives its renumbering
example from an answer code, not a missing-value code; each check names up to three variables, with their files; spelling
examples are the first three; the "In 2017-2019" column shows every earlier name; when more than 100 variables have
nothing changed, only the changed ones are listed (GSS: 18 of 6,942); the home page's sentence on these pages follows. -->

# Brief: the changes between two releases

1. **The reader.** An NSFG user with working code for one release who is adding the next one, usually the newest, to their analysis, or whose code broke on it. They arrive from the home page's "Compare releases", a release page's "What changed" link, or a search.
2. **Their problem.** "Which of my variables changed, and how? Which have a new name or spelling? Which are new, and which are gone? Where do I have to recode?"
3. **After reading, they can** find each variable they use in both releases, under both names; list the ones whose codes, wording or universe changed, worst first; see how each connection was made; find the new weight and design variables; and go to each variable's page for the details side by side.
4. **Order.** What the page compares, with the scope → what to check first (codes renumbered, codes added or dropped, who was asked, wording; names and spelling; the weight and design) → one table per file: each variable in both releases, what changed, how the connection was made → only in the earlier release, only in the later → the publisher's own notes on the changes.
5. **Facts the draft may use** (all generated):
   - the links between the two releases (relations, origin), and the generator's comparison of each linked pair (`compare_records`: renumbered, added, dropped, relabeled codes; label, question, universe; judged relations);
   - each release's `design` (weights, strata, PSU), to pair the weight and design variables, which are named by release and not linked;
   - the records in each release that no link joins to the other, and same-name pages that aren't connected;
   - the release's `release_notes` sources (NCHS's summary of questionnaire changes);
   - the dataset's `scope`.
6. **Leave out or move.** Comparison by name alone (it calls `CASEID` → `CaseID` a removal and an addition, and misses the links); the full lists of relabeled codes (AGER's 34 codes from "15 YEARS" to "15" → "code labels (34)"; the details are on the variable page); field names (`values`, `questions`); every label shown in full on this page.
7. **Words to avoid.** Added/removed → "only in 2022-2023" (pdt-nsfg covers selected variables, so absence isn't NCHS's); `same_item` → "nothing in the documentation"; field names → plain change names (the Using page's table); "changed" without saying what.
8. **Guidelines.** 1, 2, 3, 7, 8, 9, 10.

## What's wrong with the current page

| Question the reader has | The current page |
|---|---|
| Is my variable in both? | Compared by name and table only, so `female.CASEID` is "Removed" and `female.CaseID` "Added"; 19 variables whose spelling changed (`age_r` → `AGE_R`, `AGEBABY1` → `agebaby1`) appear twice, as removed and added, and not as changed. |
| What do I have to recode? | Not ordered by importance: rows are alphabetical, by field ("label", "values", "universe"), so HIEDUC's new codes ("Bachelor's degree" moved from 12 to 8) sit among case-only label changes, and AGER lists 34 codes whose labels went from "15 YEARS" to "15". Nothing says which codes were renumbered. |
| Where are the weights? | `WGT2017_2019`, `SEST`, `SECU` under "Removed"; `WGT2022_2023`, `VEST`, `VECL` under "Added". Nothing says they play the same part. |
| How sure is the connection? | Not shown. "Links between releases are on each variable's page." |
| Is "Removed" NCHS's? | Not said; pdt-nsfg covers selected variables, so "Removed" can mean "not in pdt-nsfg". |
| What does NCHS say changed? | Its summary of questionnaire changes isn't linked. |

---

# What changed from 2017-2019 to 2022-2023

The variables pdt-nsfg has in both releases, what changed in NCHS's documentation of each, and the variables in only one of them. It compares documentation: labels, codes, question wording and who was asked. Identical documentation isn't proof that two releases measure the same thing, and recoding them to one set of codes is yours to do (see [Combine releases](../using.html#combine)). pdt-nsfg covers selected variables (mostly about marriage, divorce and childbearing), so "only in one release" means only in pdt-nsfg.

NCHS's own account: [Summary of NSFG Questionnaire Changes for 2022-2023 (relative to 2017-2019 NSFG)](https://www.cdc.gov/nchs/data/nsfg/quexnotes/2022-2023-NSFG-QuexChangeSummary-Since2017-2019.pdf).

## Check first

- **Codes renumbered:** [HIEDUC](../variables/female/HIEDUC.html) (female and male): the same labels have different codes, for example "Bachelor's degree" is 12 in 2017-2019 and 8 in 2022-2023, and codes 1–4 are new. [MARSTAT](../variables/male/MARSTAT.html) (male): the missing-value codes moved.
- **Codes added or dropped** in 23 variables, such as [MARDAT01](../variables/female/MARDAT01.html) (9997 added), [SAMLIFENUM](../variables/female/SAMLIFENUM.html) (997 dropped), [POT12](../variables/female/POT12.html) (7 dropped).
- **Who was asked changed** in 17 variables. In 5 of them ([EVRMARRY](../variables/female/EVRMARRY.html), [FMARITAL](../variables/female/FMARITAL.html), [FMARIT](../variables/female/FMARIT.html), female and male) NCHS's universe text is the same, and the change is a judgment (2026-11-19): the 2022-2023 labels count only opposite-sex spouses.
- **Question wording changed** in 11 variables, such as [MARSTAT](../variables/female/MARSTAT.html), [ATTNDNOW](../variables/female/ATTNDNOW.html) and [RWANT](../variables/female/RWANT.html).
- **Spelling changed** in 19 names, only in upper or lower case: `CASEID` → `CaseID`, `age_r` → `AGE_R`, `AGEBABY1` → `agebaby1`, and others (in the tables below). An extract matches names regardless of case, but its columns keep each release's spelling.
- **Weight and design:** the weight is `WGT2017_2019` in 2017-2019 and `WGT2022_2023` in 2022-2023; the strata `SEST` and `VEST`; the clusters `SECU` and `VECL`. NCHS names them by release; pdt-nsfg doesn't connect them, so they appear below as in one release only.

## Female respondents

| Variable | In 2017-2019 | What changed | How connected |
|---|---|---|---|
| [HIEDUC](../variables/female/HIEDUC.html) | HIEDUC | **codes renumbered** (8, 9, 10, 12, 13, 15); codes added (1, 2, 3, 4); code dropped (14); code labels (4); label | a rule |
| [FMARNO](../variables/female/FMARNO.html) | FMARNO | who was asked; code added (5); code labels (5); label | a rule |
| [MARDAT01](../variables/female/MARDAT01.html) | MARDAT01 | who was asked; code added (9997); valid range; label | a rule |
| [EVRMARRY](../variables/female/EVRMARRY.html) | evrmarry | who was asked (a judgment, 2026-11-19); label | a judgment, 2026-11-19 |
| [MARSTAT](../variables/female/MARSTAT.html) | MARSTAT | question wording; codes dropped (4, 5, 6); code labels (3); label | NCHS says so |
| [AGE_R](../variables/female/AGE_R.html) | age_r | code labels (34) | a rule |
| [CaseID](../variables/female/CaseID.html) | CASEID | nothing in the documentation | a rule |
| … | | | |

(34 rows, worst change first: renumbered codes, then added or dropped codes, who was asked, wording, labels, nothing. A name in "In 2017-2019" that differs from the first column is the earlier spelling.) "Nothing in the documentation" means NCHS's labels, codes, and (where given) universe and question are the same apart from case, spacing and markers like "(RECODE)".

**Only in 2017-2019:** `SECU`, `SEST`, `WGT2017_2019` (see Weight and design above).
**Only in 2022-2023:** [FTFMODE](../variables/female/FTFMODE.html), [LMARSTAT](../variables/female/LMARSTAT.html), [RMARIT](../variables/female/RMARIT.html), [SSMARCOH](../variables/female/SSMARCOH.html), and `VECL`, `VEST`, `WGT2022_2023`.

## Male respondents

(The same table, 26 rows: HIEDUC and MARSTAT first.)

**Only in 2017-2019:** [biokids](../variables/male/biokids.html), and `SECU`, `SEST`, `WGT2017_2019`.
**Only in 2022-2023:** [EVBIOKID](../variables/male/EVBIOKID.html), [FTFMODE](../variables/male/FTFMODE.html), [LMARSTAT](../variables/male/LMARSTAT.html), [NUMBIOKID](../variables/male/NUMBIOKID.html), and `VECL`, `VEST`, `WGT2022_2023`.

## Pregnancies reported by female respondents

(The same table, 8 rows.)

---

## Notes for the generator

- **Generic (lib/pdt/site.py `changes_page`):** built from the links between the two releases, not from names. Each linked pair goes through `compare_records` (page 5), so this page and the variable pages say the same thing. Pairs with no link are "only in" one release; a same-name record in the other release that isn't connected says so ("the same name in 2017-2019, not connected").
- **"Check first"** is generated: renumbered codes (naming each variable, with one example label), added or dropped codes (count and the first three), who was asked (count, and the judged ones with the link's reason), wording (count and the first three), spelling (case-only renames), real renames (listed in full), and the weight and design pairs from each release's `design`.
- **Code labels** are counted on this page ("code labels (34)"), not listed; renumbered, added and dropped codes are listed when there are at most six, else counted.
- **The publisher's notes:** the later release's `release_notes` sources, linked.
- **Which pairs get a page:** every pair of adjacent releases, as now; the home page's list is unchanged.
- **Datasets without tables (GSS):** one table. With many variables (GSS: 6,943), the table lists only variables with a change; the count of the rest ("6,800 with nothing in the documentation") is a sentence.
