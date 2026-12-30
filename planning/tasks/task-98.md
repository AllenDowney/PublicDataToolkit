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

- 2026-12-29 (pdt-gss thread): Stage 0, first pass, in [`../../experiments/embeddings/stage0_explore.ipynb`](../../experiments/embeddings/stage0_explore.ipynb) (environment `pdt-embed`; vectors cached locally, not committed). Findings:
  - bge-small on the laptop CPU takes 2 to 4 minutes per template for 6,943 texts. Nine texts exceed 512 tokens (longest 2,068).
  - Nearest neighbours are mostly sensible: versions of the same item, battery siblings, related families (`attend` with spouse's and parents' attendance). Some neighbours share only a format: `cappun` near `gunlaw`, `abmoral`, `era` ("favor or oppose").
  - Similarities run high: random pairs have a median of about 0.52 to 0.58, same-subject pairs only about 0.08 more, same-battery pairs 0.87 to 0.95. A similarity of 0.7 isn't close.
  - Value labels pull together items that share a response scale: with template C, pairs that share only a generic scale are 0.035 above random; without value labels (B) or without generic scales (Cs) they're at random.
  - Template A (question only) can't tell many battery items apart: their question text is the shared stem, so they get similarity 1.0.
  - Queries "religion" and "religious beliefs" match on the word (the religion of R's children); "belief in supernatural beings" does better. "Atheism and disbelief in God" returns belief items, as the review predicted. The attendance query's top 50 shares nothing with the belief queries' top 50.
  - First look at recall, one query per topic: religion R@100 about 0.19 (ceiling 0.41), R@500 0.79 to 0.93; bge-base isn't better than bge-small. Of the hits outside the publisher subjects, bge-small with template C finds 0.84 (religion) and 0.69 (mental health) in the top 500.
  - The held-out topic leaked a little: the PCA cell lists the variables at the ends of each component, and PC4's high end shows gender-role items (`Husb shld work wife shld look after home`). No query or analysis touched them.

  Next: Allen's reading of Stage 0; the remaining Stage 0 items (combined question and answer embeddings, per-model truncation, more probes); then freeze the Stage 1 protocol.
- 2026-12-29 (Allen): a second review, of the Stage 0 findings, to take into consideration without doing everything. Round 2 covers centering with top-component removal, and nomic-embed-text-v1.5; the rest is not now.
- 2026-12-29 (pdt-gss thread): second review triaged at the end of the design; Stage 1 arms F to H now rank only variables outside the subject. Round 2 in [`../../experiments/embeddings/stage0_round2.ipynb`](../../experiments/embeddings/stage0_round2.ipynb). nomic's remote code needed a method transformers 5 removed (`get_extended_attention_mask`); `gssembed.py` puts it back. Findings, in the design's "Stage 0 findings, round 2":
  - a strong common direction (mean vector length 0.76); centering separates subjects and batteries better in the distributions;
  - but it doesn't help query retrieval, and it hurts recall outside the subject (religion 0.84 to 0.65 in the top 500);
  - the response-scale effect and format neighbours survive centering;
  - nomic is about five times slower and retrieves less, but finds 15 religion hits bge-small misses;
  - all-MiniLM-L6-v2 truncates 144 texts at 256 tokens.

  Next: Allen's reading of round 2; then freeze the Stage 1 protocol (BM25, the hybrid, the complement arms).
- 2026-12-29 (pdt-gss thread): started a Stage 1 protocol (eight methods, held-out topics, new keys built by reading every record, blind sorting of new finds, a frozen protocol).
- 2026-12-29 (Allen): stop. This had turned an exploration into a preregistered trial, an anti-pattern seen before. Exploratory work should start with the simplest informative computation, look at examples early, let results choose the next step, and add holdouts, blinding or frozen protocols only for a named problem worth the cost.
- 2026-12-29 (pdt-gss thread): plan rewritten. Kept the background, the label table and both rounds of findings. Dropped the five stages, the Stage 1 protocol draft (never committed), the held-out topics, the new keys and the sorting procedure, the detailed implementation spec and the triage tables. Added "What we'd look at next": search outside the subject, BM25 on the same queries, misses and false hits, related variables. "Later" keeps the production questions in a few lines.

  What we kept from the two reviews: treat embeddings as something to investigate, not only a search feature; compare with BM25; look at relations between variables; centering and a second model family (done, round 2); ranking only outside the publisher subject (next, step 1); reading misses and false hits (next, step 3); the observation that the model mixes several kinds of similarity. Dropped or left for later: the eight-method matrix, held-out topics, blind adjudication and expanded keys, a classifier on embeddings, LLM-written construct descriptions, hard pairs for cross-survey matching.

  Next: the four steps in the design's "What we'd look at next".
- 2026-12-29 (pdt-gss thread): round 3, [`../../experiments/embeddings/round3_outside_subject.ipynb`](../../experiments/embeddings/round3_outside_subject.ipynb): ranked only the variables outside the Religion subject. Embeddings put 22 to 27 of the 37 out-of-subject hits in the top 100 and 27 to 33 in the top 200, and the rest of their top 100 is mostly the key's religion neutrals. BM25 has 5 to 7, but our BM25 has no stemming ("religious" doesn't match "religion"), so that comparison isn't fair yet. Misses depend on context ("Strength of affiliation"). Findings in the design's "Findings, round 3".

  Next: BM25 with stemming and stopwords; then misses and false hits; related variables.
- 2026-12-29 (pdt-gss thread): BM25 with Snowball stemming and stopwords, in the same notebook: 8 to 9 of the 37 in the top 100 (embeddings 22 to 27). The stemmer leaves "religious" and "religion" apart, and many hits share no word with the query, so BM25 scores them zero. In each top 100, the items only embeddings found include 13 to 19 hits; the items only BM25 found include none.

  Next: misses and false hits; related variables.
- 2026-12-29 (pdt-gss thread): round 4, [`../../experiments/embeddings/round4_misses.ipynb`](../../experiments/embeddings/round4_misses.ipynb): read the 25 lowest-ranked hits and the 40 top items the key doesn't list, for religion and mental health, one general query each. Findings in the design's "Findings, round 4":
  - the low-ranked hits are mostly specific (reincarnation, bar mitzvah, afterlife images; felt sad, lonely, restless): a general query reaches them late;
  - the worst are follow-ups whose text depends on the question before (`agerborn` 5,999, `cesd2` 3,430);
  - format still pulls the afterlife-image items toward the world-image items;
  - religion's first unlisted item ranks 113; mental health's ranks 7, and the word "health" brings in physical health;
  - possible key gaps for Allen to decide: religion `trustsci`, `partvol`, `solchurh`, `dofirst`, `doneelse`, `freemind`, `grtwrks`, `decevidc`; mental health `notworry`, `noemote`, `termemot`, `trauma1`, `trauma5`, `hope3`, the workplace stress items.

  Next: related variables; several specific queries per topic.
- 2026-12-29 (pdt-gss thread): round 5, [`../../experiments/embeddings/round5_related.ipynb`](../../experiments/embeddings/round5_related.ipynb): nearest neighbours as related variables. Findings in the design's "Findings, round 5":
  - the nearest are mostly other versions of the same question, often without the original's subject (`abanyg` isn't in Abortion);
  - past those, topical items get good neighbours (`letdie1` and the suicide items; `bangather` and the other pandemic-powers items, none with a subject); demographic and generic-format items get format neighbours (`age` and the respondent ID);
  - for variables in a battery, 55% of the ten nearest are battery siblings; centering changes little;
  - for untagged variables, neighbours' subjects often suggest one (`rincom16` among Income items), and some untagged items form groups the battery rule missed (`ethregion*`, `hlp*`).

  Next: several specific queries per topic; versions of each question; subjects suggested for untagged variables.
- 2026-12-29 (pdt-gss thread): round 6, [`../../experiments/embeddings/round6_specific_queries.ipynb`](../../experiments/embeddings/round6_specific_queries.ipynb): eight specific queries per topic, scored by the highest similarity to any of them. A fresh Sonnet agent wrote the queries without seeing results, because ours would have been tuned to round 4's misses. Findings in the design's "Findings, round 6":
  - mental health improves a lot (R@200 0.63 to 0.87, median rank of hits 164 to 84): naming the symptoms is what the general query lacked;
  - religion's totals barely move: items a query names move up (`numrborn` 4,915 to 119), items none names move down (`ancestrs` 490 to 2,789, `mditate1` 861 to 2,277), and adding the general query doesn't rescue them;
  - possible mental-health key gaps for Allen: `hlthconf`, `doubts4`, `fatigue`, the anger items.

  Next: versions of each question; subjects suggested for untagged variables.
- 2026-12-29 (pdt-gss thread): round 7, [`../../experiments/embeddings/round7_versions_orphans.ipynb`](../../experiments/embeddings/round7_versions_orphans.ipynb). Findings in the design's "Findings, round 7":
  - near-duplicates outside a battery are mostly loop and roster slots (person #1 to #5, each country of ancestry), not versions; similarity can't tell the two apart;
  - 578 groups of such items (1,940 variables) lie outside any battery, e.g. the 101 ancestry items: possible gaps in pdt-gss's battery rule;
  - subjects from neighbours: right 95% of the time with more than 80% of the votes, 65% at 40% to 60%; 25 of 26 untagged religion hits get Religion, but only 2 of 20 untagged mental-health hits get Mental Health (the rest get Feelings or Health, where NORC files symptoms).

  The steps planned after the rewrite are done. Next: Allen chooses among agents with a `similar` filter, a battery-rule report for pdt-gss, and versions by rule.
- 2026-12-29 (Allen): round 8 is agents with embedding search: a command in the eval harness (not yet a `pdt search` filter), the mental-health question, two runs with and two without, the command named in one prompt line with no usage advice.
- 2026-12-29 (pdt-gss thread): round 8. `eval/harness/setup_run.py --similar` adds a `similar gss QUERY` command ([`../../experiments/embeddings/similar_cmd.py`](../../experiments/embeddings/similar_cmd.py)); protocol note in `eval/PROTOCOL.md`, scores in `eval/RESULTS.md`, findings in the design's "Findings, round 8":
  - recall 0.958 and 0.944 with the command, 0.775 and 0.930 without; precision about 0.99 and 1.0;
  - agents used it first, with about 13 specific queries each; its output showed them 61 to 64 of the 71 hits for 8,000 to 9,000 tokens;
  - four hits only in the runs with it (`fearful`, `restless`, `hlthnot`, `usedproz`), none only without; what the runs with it missed, they had mostly seen and judged out;
  - all four runs piped output through shell tools and wrote the answer with Python, not the Write tool.

  Next: Allen chooses: more of round 8 (religion, more runs), the `similar` filter in `pdt search`, a battery-rule report for pdt-gss, versions by rule.
- 2026-12-29 (Allen): a third review, of rounds 1 to 8. Update the plan with it, then build the `similar` filter.
- 2026-12-29 (pdt-gss thread): plan updated: "What we'd look at next" is now the filter, a report of question families outside batteries, follow-up questions (a standard question for Allen), cross-survey matching; two cheap checks; a "Not now" list. The review's points are summarized under "Reviews", with our qualification of round 8's comparison (`-1` lost recall to an agent mistake). Corrected an unverified "seen first" in round 8's findings.
- 2026-12-29 (Allen): the filter's design. `similar` selects the top N, `approximate`, plus an option that orders without changing the label; vectors built by `pdt embed` into the user's cache; not in SKILL.md yet; on main.
- 2026-12-29 (pdt-gss thread): built. `lib/pdt/embed.py` (template C text, bge-small, a content-addressed cache under $PDT_CACHE/embeddings/), the `similar` filter key and `order_by_similarity` in `lib/pdt/search.py`, `pdt embed` and `pdt search --order-similar` in the CLI, the `embed` extra in `pyproject.toml`, a paragraph in STANDARD.md §7, and `lib/tests/test_search_similar.py` (a fake encoder, so the tests don't need the model). On pdt-gss: `pdt embed` takes about three minutes; results match round 8's command (`lonely` 0.769, `intlnly` 0.735); the Religion subject ordered by "life after death" stays `complete` (405). Without the extra, a `similar` search prints a one-line error.

  Next: the report of question families outside batteries; follow-up questions (a standard question for Allen); cross-survey matching. Running agents on the real filter would need the harness's `search` to use the pdt-embed interpreter.
- 2026-12-29 (pdt-gss thread): question families report, [`../../experiments/embeddings/families_report.md`](../../experiments/embeddings/families_report.md): round 7's 578 groups classified by name and waves (rules fixed before reading): slot 121 groups (614 variables), version 72 (188), same text 62 (150), other 323 (988). Slots are the clearest candidates for a pdt-gss rule (numbered names asked in the same waves), and version suffixes could be recorded; `other` is mostly related pairs, not families. The name rule misses numbers inside names (`kd1relig`). Whether pdt-gss changes its battery rule is a build question there.

  Next: follow-up questions (a standard question for Allen); cross-survey matching.
- 2026-12-29 (Allen): follow-up questions. pdt-gss builds module groups from `extensions.gss.modules`; no antecedent link yet (noted in STANDARD.md §10); the embedding text gets the module name, after a notebook check; pdt-gss builds `variants` groups by a name rule (version suffixes).
- 2026-12-29 (pdt-gss thread): pdt-gss builds module groups (97, from gssrdoc, origin `upstream_package`) and variants groups (96 by rule `variants_from_name_suffix` 0.1; `lawyerg` and `promotng` excluded by hand). Round 9 ([`round9_module_text.ipynb`](../../experiments/embeddings/round9_module_text.ipynb)): adding "Module: ..." to the text moves `agerborn` from 287 to 13 and `numrborn` from 119 to 4 (specific + general queries), `relmhsp1` a little and `cesd2` not at all (its module is "ESS Health"); recall about the same, mental health specific-only R@100 0.61 → 0.56. `lib/pdt/embed.py` now adds the labels of module groups (`TEXT_VERSION` CM-1).

  Next: cross-survey matching; the two cheap checks.
- 2026-12-29 (pdt-gss thread): round 10, GSS against ANES ([`round10_cross_survey.ipynb`](../../experiments/embeddings/round10_cross_survey.ipynb)): the whole CDF (1,028 variables with question text, parsed with pdt-anes-cdf's codebook parser, since its records are a 39-variable slice) against the GSS, document to document. Counterparts were written down before computing: 12 of 18 slice items have theirs first, all but `age` (39th) in the top 11; nearly all 46 pairs at 0.90 or more are the same question. But the best similarity doesn't separate items with a counterpart (median 0.86) from those without (0.82): those match by format (thermometers to thermometers). A candidate list, not a decision.

  Next: the two cheap checks; then whether the work goes on, which is Allen's call.
- 2026-12-29 (pdt-gss thread): round 11, the two checks ([`round11_cheap_checks.ipynb`](../../experiments/embeddings/round11_cheap_checks.ipynb)). Combining queries by best rank instead of highest similarity brings back round 6's lost religion items partway (`ancestrs` 2,789 to 753) but costs mental health (R@100 0.61 to 0.44, R@200 0.87 to 0.65), because weak queries get as many places as strong ones; neither score is better in general. Leaving near-duplicate families out of the subject check lowers accuracy by about 0.04 per band (top band 0.95 to 0.94); the vote share still measures confidence.

  Next: all planned steps are done; what comes next is Allen's call.
- 2026-12-30 (Allen): a fourth review, of rounds 9 to 11: close the dedicated exploration, add the filter to SKILL.md, learn from use. Allen's decisions: SKILL.md now; board tasks for cross-survey discovery, named instruments and related-variable links; not for embedding-based inspection reports.
- 2026-12-30 (pdt-gss thread): wrap-up, in the design's "Wrap-up" section:
  - SKILL.md (`lib/pdt/views.py`): `similar` in the filter keys, and one paragraph on using it (several specific queries, check candidates, `approximate`); dataset repos get it when their views are next built with a new PDT version;
  - the reviewer's checks: the cache key lacked the model's revision, so `embed.py` now pins it (`REVISION`) and keys on it, and caches rebuild once; filters before the top N, ordering and paging were already right; latency left alone;
  - STANDARD.md §5: a `variants` group records versions, not interchangeability;
  - the fourth review summarized under "Reviews"; Tasks 99 (cross-survey discovery), 100 (named instruments) and 101 (related-variable links) on the board.

  Task 98 is done, provisionally.
