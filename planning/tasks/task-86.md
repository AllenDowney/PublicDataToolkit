# Task 86 — Ingest NSFG 2024–2025

The plan: [`../nsfg_2024_2025.md`](../nsfg_2024_2025.md).

## Description

NCHS published the 2024–2025 NSFG public-use files on 2026-12-01: female respondent, female pregnancy and male respondent, in SAS7BDAT and CSV, with codebooks, recode specifications, a user's guide, an FAQ, a summary of questionnaire changes since 2022–2023, and questionnaires. Add 2024–2025 to pdt-nsfg as a current release:
- sources, terms and `dataset.yaml`;
- the build, generalized past 2022–2023;
- records, links, lineages and concepts;
- data, checks and a new data release.

Then let clients know.

## Progress

- 2026-12-01: task and plan written (main), from NCHS's 2024–2025 page, read with a headless browser (cdc.gov serves it by JavaScript). The FTP data files answer to scripts (SAS: 89 MB female, 7 MB pregnancy, 44 MB male). The codebooks and guides on www.cdc.gov return 403 to scripts.
- 2026-12-01 (Allen): the same variable lists as 2022–2023. The ingest is handed to blue, with the female SAS file, codebook, recode specifications and file index from ~/Downloads. Blue fetches the male and pregnancy files from the FTP site and the PDFs with a headless browser. It works on a branch in pdt-nsfg and doesn't push; main reviews and publishes with Allen's OK.
