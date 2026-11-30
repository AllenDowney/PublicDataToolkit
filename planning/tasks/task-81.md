# Task 81 — Roll out the rewritten sites, in parallel, with internal review

The plan: [`../site_rollout.md`](../site_rollout.md).

## Description

Task 80 rewrote three sites (pdt-nsfg, pdt-gss, pdt-cps-asec) with outside reviews. Apply what was learned to the other 16 published sites, with worker threads doing sites in parallel and an internal review in place of the outside one. Main owns `lib/pdt/site.py` and makes generator changes in batches; workers change only their dataset repositories and their brief in `planning/site_drafts/`.

Files: `planning/site_rollout.md`, this file, `planning/site_drafts/<dataset>.md` (workers), the dataset repositories (workers), `lib/` (main).

## Progress

- 2026-11-29: task and plan written (main). Toolkit v0.2.6 tagged; pdt-cps-asec and pdt-gss build with it. The plan waits on Allen's answers to its four questions.

## Decisions

- 2026-11-29 (Allen): internal review only, outside review on request; calibrate on pdt-cps-asec first; red and blue pause Tasks 78 and 79 and join; each site pushed on its own with Allen's OK. The assignment is in the plan.

## Findings
