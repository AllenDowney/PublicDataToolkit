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

0. **Publish v0.2.8 and pdt-nsfg.** The toolkit's v0.2.8 (v0.2.7 and the second batch) is merged locally (0b5da55), not tagged or pushed. The live pdt-nsfg site names the tool and a task ("Claude (PublicDataToolkit Task 35/75)") on 17 pages. pdt-nsfg is regenerated with v0.2.8 and committed locally (05238a4 records, 129cc25 views), with none. Pushing needs Allen's OK: tag v0.2.8 and push the toolkit, then push pdt-nsfg; the other sites follow as each passes review.
0b. **Pages for pdt-fars and pdt-anes-cdf** (purple): each now has a local .github/workflows/pages.yml pinned to v0.2.7 (pdt-fars f58156d, pdt-anes-cdf 054fc69). To go live: tag and push v0.2.7, push the repo, and set its Settings > Pages > Source to "GitHub Actions" (https://github.com/AllenDowney/pdt-fars/settings/pages, https://github.com/AllenDowney/pdt-anes-cdf/settings/pages).
0c. **Publishers' updates since our downloads** (yellow): AHRQ revised MEPS files on 2026-11-23, after pdt-meps's 2026-11-20 download; yellow refetched and rebuilt. Other repos downloaded before late November may be stale. Proposal: before each site is pushed, its worker runs `make download` (which checks sizes and checksums against sources.yaml) and reports any file the publisher changed. Yes or no?
1. **Orange's blocked edits.** Orange's session refused its edits recording terms decisions in pdt-anes-cdf (Allen's ANES decision) and earlier in pdt-chicago-crimes. Main didn't make them from its own session (that would get around the check). Approve them in orange's session, or tell main to make them.
2. **NSDUH Data Users' Guides** (red): SAMHSA's PDFs sit behind a bot check. Downloading the 2024 and 2025 guides by hand into ~/pdt-nsduh/data/raw/ would let red check pooling across 2024–2025 (strata 4xxxx → 5xxxx) and why 2025 has 50,400 rows against 58,633 in 2024.
3. **BLS copyright page** (optional now): Allen's contractor rule settles pdt-nlsy97's basis. Reading https://www.bls.gov/opub/copyright-information.htm would confirm the quote pdt-atus and pdt-nlsy97 use (read 2026-11-20).
5. **PISA, the OECD's sub-licence clause** (orange): "When sharing or licensing work created using the Data, you agree to include the same acknowledgment requirement in any sub-licenses that you grant." Does pdt-pisa need anything beyond the site and README saying so (a LICENSE clause)?
6. **PISA, adaptation** (orange): the OECD's terms (section 1.2) require a disclaimer on adaptations of its written content ("This is an adaptation of an original work by the OECD..."). The records quote and reformat codebook labels. Does that count as an adaptation needing the disclaimer?
4. **FARS ARF:** settled from NHTSA's April 2026 manual (2024 is the Annual Report File); a look at NHTSA's 2024 folder would confirm it.

## Progress, continued

- 2026-11-29: the first round of sites came back with about 90 generator requests (planning/generator_batch_027.md). Main wrote v0.2.7 in a separate worktree (~/pdt-toolkit-v027, branch v027) after a worker's build picked up half-finished code from the shared checkout; blue fixed C2 and the extract on its own branch. All 19 sites build; the NSFG, GSS and CPS ASEC diffs against v0.2.6 are the intended changes. Merged into the shared checkout as version 0.2.7 (79c8fcc), not tagged. Workers told to regenerate and run their next review passes.

## Sites through review

| Site | Worker | Status | Commit (local) |
|---|---|---|---|
| pdt-nhis | blue | internal review and main's read passed (v0.2.8) | 744021a |
| pdt-yrbss | blue | internal review and main's read passed (v0.2.8) | 69fcf76 |
| pdt-brfss | blue | main's read: ALCDAY4's kind of value and its link to ALCDAY5, to fix | b31b521 |

A site here goes to Allen to push; publishing needs v0.2.8 tagged first, since each site's Pages build pins a toolkit tag.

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
