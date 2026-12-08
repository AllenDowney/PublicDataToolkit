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
