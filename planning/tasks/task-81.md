# Task 81 — Roll out the rewritten sites, in parallel, with internal review

The plan: [`../site_rollout.md`](../site_rollout.md).

## Description

Task 80 rewrote three sites (pdt-nsfg, pdt-gss, pdt-cps-asec) with outside reviews. Apply what was learned to the other 16 published sites, with worker threads doing sites in parallel and an internal review in place of the outside one. Main owns `lib/pdt/site.py` and makes generator changes in batches; workers change only their dataset repositories and their brief in `planning/site_drafts/`.

Files: `planning/site_rollout.md`, this file, `planning/site_drafts/<dataset>.md` (workers), the dataset repositories (workers), `lib/` (main).

## Progress

- 2026-11-29: task and plan written (main). Toolkit v0.2.6 tagged; pdt-cps-asec and pdt-gss build with it. The plan waits on Allen's answers to its four questions.
- 2026-11-29: assignments sent (main): orange anes-cdf, ces, pisa, yrbss; yellow nhanes, meps, pulse; green nlsy97, atus; purple fars, chicago-crimes (Task 77 left at its wrap-up); red nsduh, hints (Task 78 paused); blue brfss, nhis (Task 79 paused).

## Open, for Allen

- pdt-nlsy97 terms (green): NLS's pages don't address redistribution; CHRR, a contractor, produces the files. Allen will read BLS's copyright page (bls.gov refuses automated access).
- pdt-nhanes terms (yellow): basis drafted from NHANES's citation page ("data and materials produced by Federal agencies are in the public domain") and CDC's policy on its materials; the notice kept only if it rests on CDC's conditions, as for the NSFG.
- pdt-fars terms (purple): basis drafted as federal publication (17 U.S.C. 105), with the caveat that states code the records under cooperative agreements; nhtsa.gov refuses automated access, so NHTSA's website terms weren't read. Also: is the 2024 file NHTSA's Annual Report File or the final file? Needs a look at NHTSA's 2024 download folder in a browser.

## Decisions

- 2026-11-29 (Allen), terms:
  - pdt-anes-cdf: ANES's FAQ is enough; the records are a dataset created from public-release data, so the link-back condition covers them, with no "not settled" caveat.
  - Files a federal agency publishes under its name but a contractor or states produce (NLSY97/CHRR, NSDUH/RTI, HINTS/Westat, BRFSS/states, FARS/states): the agency's publication, with the contractor's or states' role stated in the basis as a caveat, dated.
  - Notices: only where the publisher requires one, in its words, with "must"; where it only asks for credit, the page says so and shows the credit line; otherwise no notice (as for the CPS ASEC).
  - pdt-chicago-crimes: purple's basis, naming CPD only as the publisher, with the reading of the "unauthorized use" clause noted.
  - Drafted bases approved as dated judgments: NHANES, MEPS, Pulse, CES (CC0), ATUS (BLS's copyright page, quoted 2026-11-20), NHIS (the NSFG reading of CDC's policy).

- 2026-11-29 (Allen): internal review only, outside review on request; calibrate on pdt-cps-asec first; red and blue pause Tasks 78 and 79 and join; each site pushed on its own with Allen's OK. The assignment is in the plan.

## Findings

- 2026-11-29: **calibration passed.** A Sonnet reviewer with only the prompt in [`../site_review_prompt.md`](../site_review_prompt.md) read pdt-cps-asec's pages from 7de14ad (what the second outside review saw). It found the second review's high-priority items: PERLIS 2019 (and asked for the same data check), stored vs. extracted ranges, top codes inside A_AGE's range, the missing P_SEQ in examples, "who was asked" on derived variables, H_HHTYPE unexplained, the flag missing from the command, "nothing changed", internal rule names. It read Census's PDFs itself. It also raised items no outside review did, to verify on pdt-cps-asec (main, later): households interviewed for the basic CPS but not the ASEC (about 8,700 in 2025, per the source and accuracy statement) and whether the file holds them; the 2023 disclosure-avoidance changes and Vintage 2024 controls, which the documentation comparison can't show; joining the replicate weights (PPPOS vs. P_SEQ); top coding and swapping of income totals; Census's FTYPE = 3 caution for person-family merges; PEPAR1/2 -1 ("no parent present") classification; military members in civilian households; the citation string is the repository's, not Census's; pooled weights and overlapping samples in the combine example. Some of its claims were wrong or outdated (it called the household GVF claim unverified, and Table 14 settles it), which is why every finding is verified before it's applied.
