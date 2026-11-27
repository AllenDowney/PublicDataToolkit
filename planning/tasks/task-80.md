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

## Guidelines

Collected in the plan's "Guidelines collected so far" section.

## Findings

- pdt-nsfg numbers the releases after 2002 as cycles 7–12 (`dataset.yaml` labels and wave note, README, the data-dict export). NCHS uses cycle numbers only for Cycles 1–6 (1973–2002), confirmed on https://www.cdc.gov/nchs/nsfg/documentation/data-collection.html. To fix in pdt-nsfg as part of this task; whether to rename the wave key `cycle` is open.

## Decisions

None yet.
