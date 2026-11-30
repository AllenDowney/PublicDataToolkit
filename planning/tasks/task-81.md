# Task 81 — Roll out the rewritten sites, in parallel, with internal review

The plan: [`../site_rollout.md`](../site_rollout.md).

## Description

Task 80 rewrote three sites (pdt-nsfg, pdt-gss, pdt-cps-asec) with outside reviews. Apply what was learned to the other 16 published sites, with worker threads doing sites in parallel and an internal review in place of the outside one. Main owns `lib/pdt/site.py` and makes generator changes in batches; workers change only their dataset repositories and their brief in `planning/site_drafts/`.

Files: `planning/site_rollout.md`, this file, `planning/site_drafts/<dataset>.md` (workers), the dataset repositories (workers), `lib/` (main).

## Progress

- 2026-11-29: task and plan written (main). Toolkit v0.2.6 tagged; pdt-cps-asec and pdt-gss build with it. The plan waits on Allen's answers to its four questions.
- 2026-11-29: assignments sent (main): orange anes-cdf, ces, pisa, yrbss; yellow nhanes, meps, pulse; green nlsy97, atus; purple fars, chicago-crimes (Task 77 left at its wrap-up); red nsduh, hints (Task 78 paused); blue brfss, nhis (Task 79 paused).

## Open, for Allen

Saved for Allen (2026-11-29); work continues around them.

2. **NSDUH Data Users' Guides** (red): SAMHSA's PDFs sit behind a bot check. Downloading the 2024 and 2025 guides by hand into ~/pdt-nsduh/data/raw/ would let red check pooling across 2024–2025 (strata 4xxxx → 5xxxx) and why 2025 has 50,400 rows against 58,633 in 2024.
3. **BLS copyright page** (optional now): Allen's contractor rule settles pdt-nlsy97's basis. Reading https://www.bls.gov/opub/copyright-information.htm would confirm the quote pdt-atus and pdt-nlsy97 use (read 2026-11-20).
4. **FARS ARF:** settled from NHTSA's April 2026 manual (2024 is the Annual Report File); a look at NHTSA's 2024 folder would confirm it.

## Progress, continued

- 2026-11-29: the first round of sites came back with about 90 generator requests (planning/generator_batch_027.md). Main wrote v0.2.7 in a separate worktree (~/pdt-toolkit-v027, branch v027) after a worker's build picked up half-finished code from the shared checkout; blue fixed C2 and the extract on its own branch. All 19 sites build; the NSFG, GSS and CPS ASEC diffs against v0.2.6 are the intended changes. Merged into the shared checkout as version 0.2.7 (79c8fcc), not tagged. Workers told to regenerate and run their next review passes.

## Sites through review

| Site | Status |
|---|---|
| pdt-nsfg | live on v0.2.9 (2026-11-30) |
| pdt-gss | live on v0.2.9 (2026-11-30) |
| pdt-cps-asec | live on v0.2.9 (2026-11-30) |
| pdt-nhis | live on v0.2.9 (2026-11-30) |
| pdt-yrbss | live on v0.2.9 (2026-11-30) |
| pdt-brfss | live on v0.2.9 (2026-11-30) |
| pdt-fars | live on v0.2.9 (2026-11-30) |
| pdt-chicago-crimes | live on v0.2.9 (2026-11-30) |
| pdt-nhanes | live on v0.2.9 (2026-11-30) |
| pdt-meps | live on v0.2.9 (2026-11-30) |
| pdt-pulse | live on v0.2.9 (2026-11-30) |
| pdt-nlsy97 | live on v0.2.9 (2026-11-30) |
| pdt-atus | live on v0.2.9 (2026-11-30) |
| pdt-nsduh | live on v0.2.9 (2026-11-30) |
| pdt-hints | live on v0.2.9 (2026-11-30) |
| pdt-anes-cdf | live on v0.2.9 (2026-11-30) |
| pdt-ces | live on v0.2.9 (2026-11-30) |
| pdt-pisa | live on v0.2.9 (2026-11-30) |
| pdt-ncvs | not published (ICPSR's terms) |

Pushing a ready site: move its `_commit` (or its workflow's tag) to the current tag, push, and check the deploy serves that version.

## Decisions

- 2026-11-30: the rollout is done. pdt-anes-cdf, pdt-ces and pdt-pisa (orange) are live on v0.2.9, so all 18 sites are; pdt-ncvs stays unpublished. Left for a later task: hand links between PISA 2012 and 2015 names (ST87→ST034, ST04Q01→ST004D01T), which no source maps.

- 2026-11-30: batch 2 published on v0.2.9: 13 READY sites plus pdt-nsfg and pdt-gss; every deploy checked.

- 2026-11-30 (Allen): tag and push v0.2.9 (done), then push each site as its worker reports READY on v0.2.9, checking each deploy.

- 2026-11-30: batch 1 published (10 sites READY under the rule, main's read with a scan of every page, pins moved to v0.2.8, all deploys checked); pdt-gss moved to v0.2.8. pdt-fars's Pages serves main/docs (legacy), which is current, so no settings change is needed; its new workflow stays unused unless Pages is switched to Actions.

- 2026-11-30 (Allen): a site is ready when its own inputs and records have no open high-priority finding, regenerated on the current tag with 0 check failures; generator findings go to the next version without holding it. Publish ready sites in batches (the plan, "When a site is ready").

- 2026-11-30 (Allen), standing rule for terms: comply with what publishers' pages require; where they're ambiguous or silent, proceed unless there's a clear prohibition. Workers decide and record a dated basis; terms questions no longer go to Allen. This replaces "silence is not a basis".

- 2026-11-30 (Allen): orange's session unblocked for the ANES and CES terms edits. PISA: the OECD's credit requirement, and that it passes on to reusers, is stated on the site and in the README, with no LICENSE clause; the records are treated as an adaptation, so the OECD's adaptation disclaimer goes in the notice and the README.

- 2026-11-30 (Allen): tag v0.2.8 and push it, pdt-nsfg, pdt-nhis and pdt-yrbss (done, live sites checked). No check of each site's files against the publisher before pushing.

- 2026-11-29 (Allen), terms:
  - pdt-anes-cdf: ANES's FAQ is enough; the records are a dataset created from public-release data, so the link-back condition covers them, with no "not settled" caveat.
  - Files a federal agency publishes under its name but a contractor or states produce (NLSY97/CHRR, NSDUH/RTI, HINTS/Westat, BRFSS/states, FARS/states): the agency's publication, with the contractor's or states' role stated in the basis as a caveat, dated.
  - Notices: only where the publisher requires one, in its words, with "must"; where it only asks for credit, the page says so and shows the credit line; otherwise no notice (as for the CPS ASEC).
  - pdt-chicago-crimes: purple's basis, naming CPD only as the publisher, with the reading of the "unauthorized use" clause noted.
  - Drafted bases approved as dated judgments: NHANES, MEPS, Pulse, CES (CC0), ATUS (BLS's copyright page, quoted 2026-11-20), NHIS (the NSFG reading of CDC's policy).

- 2026-11-29 (Allen): internal review only, outside review on request; calibrate on pdt-cps-asec first; red and blue pause Tasks 78 and 79 and join; each site pushed on its own with Allen's OK. The assignment is in the plan.

## After the rollout: v0.3 (proposed, 2026-11-30)

Allen asked whether site revisions needing generator changes is a code smell. Partly: one generator for every site is the point, but most fixes were the generator inferring what dataset.yaml doesn't declare (revision vs. year vs. cumulative releases; which weight goes with which variables; answer vs. derived vs. ID; where design variables live). Proposal for after the rollout:
1. Declare instead of infer: dataset.yaml fields for what a release is, per-variable weights, and a variable's role.
2. A site model (each page's facts, computed once and tested) separate from short prose templates, replacing the one large site.py.
3. Snapshot tests of key pages on several sites, run by pytest, replacing the hand diffs of 19 builds.

## Findings

- 2026-11-29: **calibration passed.** A Sonnet reviewer with only the prompt in [`../site_review_prompt.md`](../site_review_prompt.md) read pdt-cps-asec's pages from 7de14ad (what the second outside review saw). It found the second review's high-priority items: PERLIS 2019 (and asked for the same data check), stored vs. extracted ranges, top codes inside A_AGE's range, the missing P_SEQ in examples, "who was asked" on derived variables, H_HHTYPE unexplained, the flag missing from the command, "nothing changed", internal rule names. It read Census's PDFs itself. It also raised items no outside review did, to verify on pdt-cps-asec (main, later): households interviewed for the basic CPS but not the ASEC (about 8,700 in 2025, per the source and accuracy statement) and whether the file holds them; the 2023 disclosure-avoidance changes and Vintage 2024 controls, which the documentation comparison can't show; joining the replicate weights (PPPOS vs. P_SEQ); top coding and swapping of income totals; Census's FTYPE = 3 caution for person-family merges; PEPAR1/2 -1 ("no parent present") classification; military members in civilian households; the citation string is the repository's, not Census's; pooled weights and overlapping samples in the combine example. Some of its claims were wrong or outdated (it called the household GVF claim unverified, and Table 14 settles it), which is why every finding is verified before it's applied.
