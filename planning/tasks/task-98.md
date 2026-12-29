# Task 98 — Embedding search for topic queries

The design: [`../embeddings_design.md`](../embeddings_design.md).

## Description

Add a `similar` filter to `pdt search` that ranks variables by embedding similarity to a query, so an agent can find topic items outside the publisher's subjects, such as the GSS belief items that the Religion subject misses (Task 53). Embedding search suggests candidates and its results are labeled `approximate`; it can't support a completeness claim. Build and test it first on pdt-gss, then compare it with the current tools in two stages: retrieval only, then agents. Related: Task 57 (topic annotations versus belief-module groups).

## Progress

- 2026-12-29 (pdt-gss thread): design written, first as Task 1 on a pdt-gss board.
- 2026-12-29 (Allen): decisions. The task moves to this board, with a pointer from pdt-gss's. Vectors go in pdt-gss's `metadata/embeddings/`, not `metadata/derived/`. Model `BAAI/bge-small-en-v1.5`. An agent builds the keys for new Stage 1 topics and Allen adjudicates the borderline items. Stage 2 doesn't wait for Task 57. No pass mark set in advance: whether to ship is a judgment from the results. Whether to ship the vectors, a terms question, is deferred.

- 2026-12-29 (pdt-gss thread): background added to the design for external review, and a section on where to run the model (laptop, Mac, or a Unity batch job for every repository).
- 2026-12-29 (Allen): an external review, to take under advisement.
- 2026-12-29 (pdt-gss thread): triaged at the end of [`../embeddings_design.md`](../embeddings_design.md); all of it accepted, two points in a modified form. The plan is now five stages: 0 explore in a notebook, 1 retrieval benchmark (eight arms, with BM25 and a hybrid), 2 agent benchmark, 3 other applications (related variables, GSS–ANES matching, subject suggestions, quality checks), 4 production decisions. Allen's decisions: five stages as proposed, with Stage 0 allowed to look at the existing keys; new topics gender roles and economic insecurity, held out of Stage 0; a cross-survey experiment in Stage 3; agents' strategies classified from logs, not prescribed.

- 2026-12-29 (Allen): the experiments go in `experiments/embeddings/`; the keys are `similar` and `rank_by_similarity`; publishing vectors waits for Stage 4.

  Next: Stage 0.
