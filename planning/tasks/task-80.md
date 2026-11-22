# Task 80 — Rewrite the dataset sites to explain purpose, motivation and use

The plan, for review: [`../site_docs_rewrite.md`](../site_docs_rewrite.md).

## Description

The dataset sites list facts without saying what each page is, why it's useful, or how to use it. Go through the NSFG site page by page with Allen: start from the current page, Allen asks questions as a user persona (first, an existing NSFG user with hand-written loading and harmonizing code, like MarriageNSFG), Claude answers them, and we revise the text. Collect general guidelines as we go, then apply them to the other sites.

## Progress

- 2026-11-22: task and plan written (coordinator). The plan goes out for review before page 1.
- 2026-11-22: first review applied to the plan (proceed; boundary between linking and harmonizing; the existing-user test as the organizing principle; the agent user as a per-page check; NSFG terminology).

## Guidelines

Collected in the plan's "Guidelines collected so far" section.

## Findings

- pdt-nsfg numbers the releases after 2002 as cycles 7–12 (`dataset.yaml` labels and wave note, README, the data-dict export). NCHS uses cycle numbers only for Cycles 1–6 (1973–2002), confirmed on https://www.cdc.gov/nchs/nsfg/documentation/data-collection.html. To fix in pdt-nsfg as part of this task; whether to rename the wave key `cycle` is open.

## Decisions

None yet.
