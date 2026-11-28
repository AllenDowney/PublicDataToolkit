# Task 80 — Rewrite the dataset sites to explain purpose, motivation and use

The plan, for review: [`../site_docs_rewrite.md`](../site_docs_rewrite.md).

## Description

The dataset sites list facts without saying what each page is, why it's useful, or how to use it. Go through the NSFG site page by page with Allen: start from the current page, Allen asks questions as a user persona (first, an existing NSFG user with hand-written loading and harmonizing code, like MarriageNSFG), Claude answers them, and we revise the text. Collect general guidelines as we go, then apply them to the other sites.

## Progress

- 2026-11-22: task and plan written (coordinator). The plan goes out for review before page 1.
- 2026-11-22: first review applied to the plan (proceed; boundary between linking and harmonizing; the existing-user test as the organizing principle; the agent user as a per-page check; NSFG terminology).

- 2026-11-22: page 2 (About) built into the generator (`about()`): how it was made (AI-assisted, no personal names), sources of facts, checks, relationship to the publisher, corrections, releases, terms in plain words, versioned citation, errors. "Three forms of the same records" moved to Using. pdt-nsfg citation field made release-neutral.
- 2026-11-22: page 1 (home) agreed after two reviews and built into the generator (`home()`), with new optional dataset.yaml fields `short_title`, `publisher.short_name`, `scope` and a release's `short_label` (STANDARD.md §2.1, schema). About gained "Releases and their names" and the corrections list, which moved off the home page. pdt-nsfg: invented cycle numbers 7–12 removed; wave label now "release". Local only; other sites pick up the new home page when regenerated.

- 2026-11-22: variable pages split by release. Found while drafting Using: FMARNO had five unconnected pages. Cause: pdt-nsfg's link rule counted a field that one release's documentation never gives (universe and question text are absent from NCHS's setup programs, 1982 to 2015-2017) as a difference, so nothing linked 2015-2017 to 2017-2019. Rule nsfg_identical_documentation 0.6 doesn't compare such fields and says so in the link's note: links 183 → 219, 2015-2017 → 2017-2019 from 0 to 36. The remaining same-name pairs without a link (about 60, mostly 1982-2002 and 2017-2019 → 2022-2023) differ in value labels, universe or question text; linking them by name was then allowed by STANDARD §5.2 ("Links from a shared name", approved by Allen): rule nsfg_same_name 0.1 links them with every difference listed and both versions quoted, never same_item. Links 219 → 280; variable pages 244 → 147, with 3 left split (same name in releases that aren't adjacent). The generator now lists, on each variable page, the pages for the same name in other releases, saying they aren't connected.

- 2026-11-27: page 3 (Using) built into the generator (`using()`), following planning/site_drafts/nsfg_using.md: set up, get the data, make an extract, combine releases, switching from your own code, reading a variable page, missing values, following a variable across releases, reference. Only the missing types and link relations the dataset uses are shown, in plain words, with no counts; the full vocabularies are left to the standard. The examples are chosen from the records (latest release and first table, the ID and weight variables, two categorical variables with the longest history, dk and refused), so every example can be run: for pdt-nsfg the extract command and the combine loop were run on the converted data (2017-2019 and 2022-2023, 6,141 + 5,586 women). The examples use MAREND01 and MARDAT01 rather than the draft's RMARITAL and FMARNO. "Switching from your own code" is still the draft's text, to revise after the existing-user test.

- 2026-11-27: existing-user test run ([site_drafts/existing_user_test.py](../site_drafts/existing_user_test.py)). From outside MarriageNSFG (its code and raw files read, nothing written there), each of its ten female readers (1982 to 2022-2023) was run as written and again with only the file-reading call (fixed-width column positions, Stata dictionaries, the SAS file) replaced by `pdt.extract.extract`; every recode ran unchanged. A perturbation check confirmed the replacement took effect. Results in Findings. "Switching from your own code" rewritten from the test: replace only the reading, check the conversion with the codes kept, then let the extract handle missing values; check names and types.
- 2026-11-27: page 4 (a variable, one release) drafted from a brief in [site_drafts/nsfg_variable.md](../site_drafts/nsfg_variable.md), on EVBIOKID (2022-2023 male): an opening line, a facts table (release, answers, kind of answer, other releases with the scope, links to NCHS's codebook and questionnaire), the question, who was asked (NCHS's universe, quoted), codes with what an extract does with each, a command to get the data (run; counts match the codebook), and where each fact came from in plain words. Built into the generator the same day (`variable_page`, with helpers for each plain-words fact), for every dataset: all 19 sites build; tested on GSS (many waves in one release, no table) and Chicago crimes (nothing asked). The Using page's "Reading a variable page" table and the nav link ("Using pdt-nsfg") follow.
- 2026-11-28: page 5 (a variable across releases) drafted from a brief in [site_drafts/nsfg_variable_linked.md](../site_drafts/nsfg_variable_linked.md), on FMARITAL (female, 10 releases): a generated summary, "Check before combining" (codes renumbered in 2002, code labels changed, who was asked changed by judgment in 2022-2023, fields the documentation lacks), one row per release compared with the release before (not a span's last release), how each connection was made in plain words, and the changes side by side. Found while drafting: the current section never says FMARITAL's codes were renumbered in 2002 (Widowed 3 → 2, Divorced 4 → 3, Separated 5 → 4, Never married 6 → 5); 48 link notes say "(None case(s))"; the 5 hand links' notes don't say why who was asked changed and name a tool and a thread. Built the same day: `across_section` replaces the spans (`lineage_section`, `releases_section`, `change_between`), comparing each release with the one before; renumbered codes are found from the labels; relations a link states that the documentation doesn't show (the Task 35 hand links) are listed as the link's judgment; link evidence kept. All 19 sites build. In pdt-nsfg: link notes no longer say "(None case(s))", and the 5 hand links' notes give the reason and drop the tool and thread names (relations and authors unchanged).

## Note for MarriageNSFG (for a thread working there; not changed from here)

**2022-2023 MARDIS01 code 9997 read as a year.** `read_fem_resp_2023` in `nsfg/marriage.py` replaces 9997 in
`mardat01` but not in `mardis01`. NCHS's codebook labels MARDIS01 9997 "Not ascertained". Four women have it; for the
three whose first marriage ended in divorce, `cmdivorcx = (mardis01 - 1900) * 12 + 6` gives 97170 (a year around
8000). The 2015-2017 and 2017-2019 readers do the same computation but their files have no 9997 in MARDIS01, so they
are unaffected. Fix: add `df["mardis01"] = df["mardis01"].replace(9997, np.nan)` next to the `mardat01` line, or read
the file through pdt-nsfg, whose extract leaves 9997 empty. Found by planning/site_drafts/existing_user_test.py (mode B,
2023). A grep finds `cmdivorcx` only in the readers and `notebooks/validate_sex_ratio.md` (which reads files with its
own code), so no published result is known to depend on it; the interim extracts written from the readers would carry
the bad dates. The male 2023 reader wasn't tested.

## Guidelines

Collected in the plan's "Guidelines collected so far" section.

## Findings

- **Existing-user test (2026-11-27).** With NCHS's codes put back (`codes=True`), all ten releases reproduced MarriageNSFG's results exactly, every column and row. With missing values left empty, so MarriageNSFG's own lists of missing codes (about 50 `.replace` lines) had nothing to do, results were identical except:
  - 2022-2023 MARDIS01 code 9997 ("Not ascertained", `no_answer`): MarriageNSFG's 2023 reader doesn't treat it as missing, so 3 divorced women get a divorce date `cmdivorcx` of 97170 (a year around 8000) and 4 rows keep `mardis01` 9997. pdt-nsfg's extract leaves them empty. A latent bug in MarriageNSFG, for Allen; not changed from here.
  - DEGREES code 9 ("Don't know") in 2002 (2 rows) and 2006-2010 (1 row): kept as a value by MarriageNSFG, empty in the extract. MarriageNSFG's readers don't use DEGREES in any derived column, so no result changes.
- **Gap found and fixed:** pdt-nsfg had no AGEBABY1 for 2022-2023. Task 75's inventory took the list from the reader's `usecols`, but the reader adds `agebaby1` (the file's only lowercase name) separately. Added to build/slice.yaml; 428 records, 281 links (linked to 2017-2019).
- **Friction an existing user meets:** 2002's CASEID is declared `str12` by NCHS, so the extract gives `'        2298'` where MarriageNSFG's reader gave the integer 2298. For 1982-1995, MarriageNSFG names columns itself and reads them by position; pdt-nsfg uses NCHS's names (FINALWT, R7_CM, F18_1, ...) and its records don't carry column positions, so the mapping has to be made by hand (here, by order, confirmed by the exact match). Both decided with Allen (see Decisions) and done.
- **1995 BDAYCENM:** MarriageNSFG reads columns 14-16; NCHS's setup program gives 13-16. The values are identical in the test (column 13 never holds a digit), so nothing changes; pdt-nsfg follows NCHS.
- pdt-nsfg numbers the releases after 2002 as cycles 7–12 (`dataset.yaml` labels and wave note, README, the data-dict export). NCHS uses cycle numbers only for Cycles 1–6 (1973–2002), confirmed on https://www.cdc.gov/nchs/nsfg/documentation/data-collection.html. To fix in pdt-nsfg as part of this task; whether to rename the wave key `cycle` is open.

## Decisions

- 2026-11-27 (Allen): **column positions.** Records for fixed-width files carry `data_location` (STANDARD §4.1, schema): the first and last column, counting from 1, from the layout the data build reads, with the layout's source. pdt-nsfg fills it for 1982 to 2017-2019 (setup programs, layout_fixes as a hand origin; Stata dictionary); release pages show a Columns column and variable pages the columns. Checked against MarriageNSFG's 57 hand-written column positions for 1982-1995: all match but 1995 BDAYCENM (above).
- 2026-11-27 (Allen): **text padding.** Extracts strip leading and trailing spaces from text answers and say so in the report; `exact_text=True` / `--exact-text` keeps them. The converted files keep NCHS's text exactly, so the round-trip check stays exact. Missing-type replacements and codes are never changed.
- 2026-11-27 (Allen): the test's result is not mentioned on the site (guideline 9); it stays here.
- 2026-11-27 (Allen): judgments (hand origins) appear on the sites as "A judgment" with the date; the author stays in the record and the agent files (guideline 10).
