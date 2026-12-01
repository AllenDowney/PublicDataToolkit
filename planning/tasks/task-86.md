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
- 2026-12-01 (blue): ingest done on pdt-nsfg branch `nsfg-2024-2025` (7e0dd44 sources, 8740065 release and build, 9a327a5 views), not pushed. `make check` 0 failures; `pytest tests` 2 passed; `make data` exact round trip for every file (2024-2025: 5,782 female, 4,624 male, 7,973 pregnancy rows, as NCHS's codebooks and User's Guide give them).
  - **Fetching.** The male SAS file came from ftp.cdc.gov; the female and pregnancy SAS files, codebooks, recode specifications and file indexes were already in ~/Downloads (copied; sizes match the FTP files). The other PDFs came from www.cdc.gov through headless Chromium: `fetch()` run inside the loaded 2024-2025 documentation page works; Playwright's API request context gets Akamai's 403 "Access Denied". No bot challenge. 21 sources added to `sources.yaml` (codebooks, SAS files, recode specs, file indexes, CAPI-lite female and male, the summary of changes, User's Guide, FAQ, topic-specific notes, variance examples, and two restricted-use lists, read for the dropped variables).
  - **Terms.** The 2024-2025 User's Guide (pp. 4-5) prints the same NCHS Data User's Agreement with the same four conditions; neither it nor the FAQ adds a term or restricts redistribution. Recorded as a dated sentence in `terms.basis`; `reviewed_on` left as it was.
  - **Comparability** (the release's `note`): FAQ question 13 says not to combine 2022-2023 or 2024-2025 with earlier releases, but 2022-2023, 2024-2025 and later "can be combined", with the weights divided by 2 for population sizes of 2022-2025. The User's Guide (p. 14): from 2022-2023 users "can validly compare and combine data" (a similar survey and sample design). The rule links 2022-2023 → 2024-2025 carry that in their origin; a link across a gap into 2024-2025 would carry the FAQ's warning instead (none occurs).
  - **Design.** WGT2024_2025, VEST, VECL in all three files (codebook labels and User's Guide p. 15); weights calibrated to the ACS 2024 1-year PUMS. VEST and VECL have the same names as in 2022-2023, so pooling needs `release` in the design.
  - **What changed in the slice.** Same lists as 2022-2023 less two variables NCHS no longer publishes: female NCHILDHH and pregnancy BABYSEX, both on NCHS's 2024-2025 restricted-use lists (BABYSEX also in the topic-specific notes as RDC-only). No renames. NCHS's summary of changes names no slice variable, so there are no publisher or hand links for this pair; its nearest item is the DK/RF routing fix for the date a marriage ended (ENDMARRX/ENDMARR), behind MARDIS01 and mar1diss. Labels: CMINTVW, AGER and AGE_R add "or survey"/"or time of survey" (the web mode). The file indexes' disclosure flags on slice variables (SAMLIFENUM, HIEDUC, MARDAT01, MARDIS01) are the same kind as 2022-2023's.
  - **Links, 2022-2023 → 2024-2025: 79.** 73 by `nsfg_identical_documentation` (same_item, or codes_changed/labels_changed where only that differs: CMINTVW, FMARIT, MARDIS01, PARITY, male AGER and AGE_R, FTFMODE, MAR1DISS); 2 by `nsfg_count_labels_reworded` (female AGER, AGE_R: the codebook now prints ages in groups); 2 by `nsfg_same_name` (female and male RMARITAL: code 6 "opposite-sex" became "opposite sex").
  - **Declarations checked.** ADDEXP's "100-995: 10 or more additional births" is in both 2024-2025 codebooks, so its publisher evidence now lists 2024-2025; agebaby1 is whole years (0-19 … 40-49), so no implied decimals; no code 0 means "no such event" in the slice. Every missing code was typed by the existing rule (dk 19, refused 21, inap 23, no_answer 5; 0 unresolved).
  - **Build.** `RELEASE_ORDER` ends at 2024-2025. `publisher_links` and `hand_links` moved under `changes:` in `slice.yaml`, keyed by the later release with its `source` and `rule_caveat` (and `rule_caveat_across` for gaps); `build_pair_links` applies them only to that release and the one before it. The 2022-2023 codebook parser reads 2024-2025 unchanged (same layout). `capilite.py` drops the 2024-2025 page footer ("2024-2025-NSFG-Capilite-…"), which otherwise ended up in two questions. Every record and link of the earlier releases is byte-identical to before.
  - **Lineages.** Every existing name stays; no merge, split or retirement. The 2024-2025 records join their lineages; three new lineages for WGT2024_2025 (each period's weight is its own, as before). NCHILDHH and BABYSEX end at 2022-2023. Concepts: CMINTVW (interview_date) and AGER (age_at_interview) added for 2024-2025, units unchanged.
  - **Left for main:** review, push, the data release, pinning USING.md and the README, and the MarriageNSFG note (plan steps 7-8).
- 2026-12-01 (main): blue's branch reviewed:
  - every earlier record and link is unchanged;
  - lineages: 79 gained a 2024–2025 member, three new per-period weight lineages, nothing dropped, renamed or retired;
  - the concepts gained 2024–2025 members (CMINTVW, AGER);
  - `load` stacks 2022–2023 and 2024–2025: 5,586 and 5,782 women, weights summing to 75 and 77 million, and the design note in the report.

  The views were regenerated with v0.2.18 (a7665f8), because the local 0.2.19 isn't tagged and USING.md would have named a version clients can't install. Waiting for Allen's OK to push and publish.
- 2026-12-01 (Allen): published:
  - blue's branch merged into pdt-nsfg main and pushed;
  - data release `data-2026-12-01` (49 assets, three new 2024–2025 common-format files plus NCHS's SAS files);
  - USING.md and the README pinned to it, and the site live (d4d7f95).

  Checked from GitHub with an empty cache: `load` gives all eleven female releases, 81,551 rows, with no warnings. marriagensfg-56 told the cycle is available; adding it is MarriageNSFG's decision.
