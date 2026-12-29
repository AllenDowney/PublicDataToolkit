# Embedding search for topic queries

A design for adding embedding search to `pdt search`, the search tool in PublicDataToolkit, with an experiment that compares it with the current tools. It will be built and tested first on the General Social Survey. Stage 0 has had two rounds (findings below); nothing is built into `pdt search` yet. This is Task 98 on the [project board](../PROJECT_BOARD.md).

The first four sections give the background a reader outside the project needs. The design starts at "Where topic lookup falls short". An external review and what we did with each suggestion are at the end.

## The project

[PublicDataToolkit](https://github.com/AllenDowney/PublicDataToolkit) (PDT) is a set of instructions, a standard and a small Python library for turning a hard-to-use public dataset into a well-documented repository. An AI agent follows the instructions to build one repository per dataset. The repository holds the dataset's metadata, collected from codebooks and the publisher's documentation, with corrections and a record of where each fact came from. Where the terms allow, it holds the data too. About sixteen dataset repositories exist so far, mostly surveys (GSS, ANES, NSFG, BRFSS, YRBSS, NHIS and others).

The metadata is published in three forms, generated from the same records: a website for people, JSON Lines files for code, and a directory of plain-text views, `agent/`, for AI agents. This design concerns the third: how an agent finds every variable on a topic.

The standard is [`STANDARD.md`](../STANDARD.md). The earlier design, which much of the current work follows, is [`planning/survey_metadata_packages_plan.md`](survey_metadata_packages_plan.md); it's cited below as "the earlier plan".

## The GSS and pdt-gss

The [General Social Survey](https://gss.norc.org/) is a survey of US adults run by NORC at the University of Chicago, annually or biennially since 1972. Its cumulative file is large: release 7224r3a (1972 to 2024, release 3a) has 6,943 variables. Many were asked in only a few years, on one of several ballots (random subsets of respondents), and the wording of a question can change across five decades.

[pdt-gss](https://github.com/AllenDowney/pdt-gss) is the PDT repository for the GSS. Each variable has a JSON record with its label, question text, value labels, missing-value codes and the years and ballots in which it was asked. A shortened example:

```json
{"name": "biblauth", "label": "Bible is highest authority",
 "questions": [{"text": "The Bible is the highest authority for what I believe."}],
 "values": [{"code": 1, "label": "strongly agree"}, {"code": 2, "label": "agree"}, "..."],
 "availability": [{"wave": 2021, "form": "A"}, {"wave": 2021, "form": "B"}, {"wave": 2021, "form": "C"}]}
```

Records are grouped in two ways that matter here:

- Subjects: the 168 subject tags of NORC's GSS Data Explorer, such as "Religion" or "Mental Health". These are the publisher's own groupings, copied as published.
- Batteries: 485 groups, made by a rule, of variables that share a question stem (for example, the items of one agree-disagree list).

## How an agent searches

An agent working with a dataset repository reads the `agent/` directory (an index, a skill file with instructions, and the variables as compact text shards) and calls `pdt search` with a filter. A filter is a JSON object whose keys must all match: for example `{"subject": "Religion", "available": {"wave": 2024}}`.

Every search result carries a completeness label, assigned from the filter's keys, not chosen by the caller:

- `complete`: built only from publisher facts and hand-checked facts. A subject filter is complete with respect to the publisher's tags.
- `complete_by_rule`: also uses groups or properties made by a stated rule, such as batteries.
- `approximate`: uses text search, model-made annotations or other judgment.

The labels exist so that an agent, and the person reading its answer, can tell "this is every variable that meets the definition" from "these are the ones I found". Section 7.2 of the earlier plan calls these the two kinds of completeness.

## How search is measured

PDT has an evaluation of agent search ([`eval/`](../eval/)). Its protocol ([`eval/PROTOCOL.md`](../eval/PROTOCOL.md)) is written and committed before any run. A fresh agent (Claude Sonnet) gets a question, a sandbox holding the repositories' `agent/` directories, and two commands, `read` and `search`. It has a budget of 40,000 tokens of tool output per question. It writes an answer listing the variables it found, the label it claims, and the filters it used. A script scores the answer against an answer key.

An answer key lists, for one question, the variables that must be found (`hit`) and those that are reasonable either way (`neutral`, ignored in scoring). Recall is the fraction of hits found; precision is the fraction of non-neutral items returned that are hits. The two topic keys used below are:

- Religion: its GSS part has 242 hits and 327 neutral items, decided by hand from 762 candidates that include the publisher's Religion subject (405 variables). The key also has 14 hits in two other surveys, ANES and NSFG, which this design doesn't use.
- Mental health, GSS: 71 hits and 396 neutral items, built by an agent from subject tags, survey modules and a keyword regex over the records' text, with no human check.

## Where topic lookup falls short

An agent looking for questions on a topic has four routes:

1. Publisher subjects, through the `subject` filter, labeled `complete` with respect to the publisher's tags.
2. Batteries, through the `group` filter.
3. The `text` filter ([`lib/pdt/search.py`](../lib/pdt/search.py)): a case-insensitive substring match of one string against the name, label and question text. It doesn't search value labels, doesn't rank, and is always `approximate`.
4. Topic annotations: model-assigned topic tags. Task 57 on the board designs them for religion and mental health; none are built yet.

The Task 53 eval runs measured the gap ([`eval/RESULTS.md`](../eval/RESULTS.md), November 2026):

- An agent that took the publisher's Religion subject as it was got recall 0.85 against the religion key. Its 37 misses were outside that subject, mostly belief questions such as `biblauth`, `chrstsav` and the `postlf*` series.
- Another agent with the same tools pruned the subject list by judgment and got recall 0.18. The variation between runs is large.
- In release 7224r3a, 1,288 of 6,943 variables belong to no publisher subject, and 1,265 to neither a subject nor a battery. For those, the only route is the `text` filter, which finds an item only if the agent guesses a word that appears in it.
- Wording changes over five decades, so a modern query term often misses older items.

## Goals

The work has two goals:

- Improve topic search in PDT, where the eval shows the current tools fall short.
- Learn how embeddings behave, on a corpus that's small enough to inspect item by item and that we know well enough to recognize interesting successes and failures.

The second goal is why the plan starts with exploration, compares more methods than a production decision alone would need, and looks at uses of embeddings beyond search.

## What embeddings would and wouldn't do

A text embedding model maps a piece of text to a vector, so that texts with similar meanings get nearby vectors. Embedding search ranks the variables by the similarity of their vectors to the query's. It matches on meaning rather than shared words, doesn't depend on subject tags, and works for any query, not only for topics chosen in advance, as annotations are.

Similarity here isn't one thing. For survey questions it can mean the same topic, the same construct, the same wording or question format, the same response scale, or the same instrument (a battery), and the model has no reason to weigh these as a survey researcher would. For topic search the last three are mostly noise; for harmonizing surveys some of them matter. So there may be no single best text template: the best one depends on the use.

Similarity in meaning isn't logical equivalence: a question about belief in God and one about disbelief in God may get nearly the same vector. For finding questions on a topic, that's what we want. For deciding that two questions measure the same thing, it could mislead.

A ranked list has no point at which everything has been found, so embeddings can't support a completeness claim when they select the items. They can when they only order a set that an exhaustive filter selected:

| Operation | Label |
|---|---|
| The 100 variables most similar to a query | `approximate` |
| Every variable in the Religion subject, ordered by similarity to a query | `complete`, with respect to the subject |
| A battery found with embeddings, then all its members through the `group` filter | `complete_by_rule` for that battery |
| The members of several batteries found with embeddings, as an answer to a topic question | `approximate`, with respect to the topic |
| Subjects suggested for an untagged variable | `approximate`, and kept apart from the publisher's subjects |

The label of a search result is also different from the label of an agent's final answer. An agent can explore with embeddings, then establish its answer with filters that support a completeness claim, and claim that label; what it used while exploring doesn't change the label of the filters that produced the answer.

## Implementation

The search code is in PublicDataToolkit, so the feature belongs there and would serve every dataset repository. pdt-gss is the first build and the test bed. The production design is provisional: what ships is decided in Stage 4, after the experiments.

- Text per variable: a template with a version number. Stage 0 compares four:

  | Template | Contents |
  |---|---|
  | A | question text only |
  | B | label and question text |
  | C | label, question text and value labels |
  | D | C, plus the names of the variable's subjects and batteries |

  Templates A to C are the ones to use when asking what embeddings find on their own; D partly hands the model the answer for a topic that matches a subject name. Instead of a fixed number of value labels, Stage 0 also tries leaving out generic response scales (agree to disagree, never to always) and keeping substantive categories. Current release only; pdt-gss already has a table that maps names across releases, so an agent can carry results to older releases.
- Model: [`BAAI/bge-small-en-v1.5`](https://huggingface.co/BAAI/bge-small-en-v1.5), an open English retrieval model with 33 million parameters and 384-dimensional vectors, run locally, so the build needs no API key and no text goes to an outside service. Stage 0 compares it with `all-MiniLM-L6-v2` (a common sentence-similarity baseline) and `BAAI/bge-base-en-v1.5` (the same family, larger). Stage 0 round 2 adds a fourth from a different family, [`nomic-ai/nomic-embed-text-v1.5`](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5), a newer open retrieval model whose vectors can be shortened. Note that all-MiniLM-L6-v2 truncates at 256 tokens, half of BGE's limit, so the truncation log is kept per model. Pin the revision of the model chosen.
- Queries and documents: BGE models recommend a prefix for short queries searching for passages ("Represent this sentence for searching relevant passages: "), with documents embedded without it. Stage 0 compares queries with and without it. Variable-to-variable similarity uses document embeddings on both sides.
- Vectors: float32, normalized to unit length once at build time, so cosine similarity is one matrix-vector product. For the GSS that's 6,943 × 384 × 4 bytes, about 11 MB. Stored with the variable names in order and a hash of each variable's rendered text, so a rebuild can redo only the records that changed.
- Truncation: the build logs every record whose text is longer than the model's input limit (512 tokens for BGE) and how much is cut, which matters most for questions with long lists of response options.
- Manifest: model, revision, template version, library versions, device, and SHA-256 of the input records, written with the vectors to pdt-gss's `metadata/embeddings/`. Whether the vectors are committed and published is a separate question about NORC's terms; if they aren't, the build writes them, git ignores them, and the manifest is committed.
- Search: brute-force similarity in numpy, milliseconds at this size. No vector database.
- Interface: two filter keys. `{"similar": "views about the Bible", "top": 100}` selects the top matches and is `approximate`; its header gives the cutoff instead of a total. `{"subject": "Religion", "rank_by_similarity": "belief in an afterlife"}` returns every item the other keys select, in order of similarity, and keeps their label. Other keys filter before ranking: `similar` with `available` returns the top 100 of the variables asked in 2024, not those of the top 100 that were asked in 2024. That gets a test. Each result line gives its score, subjects and batteries, so the agent can widen to a whole group.
- Skill file: use `similar` to find subjects and batteries, take those whole, then add single items by reading. That puts structure first and single items after.
- Dependency: an optional extra of the library, so the base library doesn't need PyTorch.

## Where to run the model

The model runs at two times:

- Build: embed every variable's text, once per release, template or model change.
- Query: each `similar` call embeds the query string, wherever `pdt search` runs: on the machine of whoever uses the repository, and in the eval's sandbox. Searching the stored vectors is trivial; loading the model takes a second or two.

Stages 0 to 3 run on the Linux laptop (Intel i7-1270P, 16 threads, 31 GB RAM, no usable GPU) with standard sentence-transformers. At this size, every model, template and pairwise comparison in Stage 0 fits in memory: the full GSS similarity matrix is 48 million entries, about 190 MB in float32.

Two other machines come in later, in Stage 4:

- The Mac, as a second platform for checking that query-time search works for a user.
- Unity, the UMass/MGHPCC Slurm cluster. Short jobs on its preemptible partitions usually start quickly, and only the metadata records need copying. If PDT ships embeddings for every repository, one batch job in one pinned environment could embed them all, instead of sixteen separate builds. The cost is a step outside the repositories' own builds, so the job has to run on an ordinary machine too.

The same model gives slightly different vectors on different devices and library versions. Stage 4 compares the laptop's and the Mac's results on the Stage 1 queries by top-k overlap, rank correlation, the differences in similarity, and the differences in recall and precision. Differences between near-ties at a cutoff don't matter; a platform gets pinned only if the differences change results that matter.

## Plan

Five stages. Exploration (Stage 0) is kept apart from the confirmatory runs (Stages 1 and 2): before Stage 1, the templates, models, queries, arms and scoring are frozen in a protocol committed before any run, as for the eval's earlier rounds. The two new topics, gender roles and economic insecurity, are held out of Stage 0 entirely. The religion and mental-health keys may be looked at in Stage 0, so their Stage 1 scores are reported as not held out.

### Stage 0: explore the embedding space

A Jupyter notebook in `experiments/embeddings/`, with no CLI integration. The goal is understanding, whatever it means for PDT.

- Nearest neighbors of single variables. About 20 variables of different kinds: attitudes, behaviors, demographics, factual knowledge, hypothetical scenarios, derived variables. For `biblauth`, for example: are its neighbors other questions about the Bible, about religious belief, agree-disagree items on other subjects, questions about authority, or other versions of the same question?
- Distributions of similarity, for random pairs, pairs that share a subject, pairs in the same battery, pairs that measure the same construct, and unrelated pairs with similar wording. This says what a similarity of 0.7 means for this model and corpus. Templates A to C only, so subject and battery names don't put the groups into the text.
- Maps of the space: PCA and UMAP, colored by subject, with an interactive plot that shows the name and question text on hover. Do the subjects form clusters, which overlap, are there clusters no subject covers, and where do the 1,288 untagged variables land? The maps are for exploring, not evidence of quality.
- Sensitivity to wording: sets of related queries, such as "religion", "religious beliefs", "belief in supernatural beings", "whether God exists", "atheism and disbelief in God" and "how often people attend church", compared by their vectors and their results.
- Examples as queries: the normalized mean of a few relevant variables' vectors as a query, and the same minus a weighted mean of irrelevant ones (belief but not attendance). This is a simple form of relevance feedback.
- The model, template and query-prefix comparisons from Implementation, and combining a question-text embedding with a response-options embedding by weighting their similarities, against concatenating the texts.

### Stage 0 findings, first pass (2026-12-29)

From [`experiments/embeddings/stage0_explore.ipynb`](../experiments/embeddings/stage0_explore.ipynb); details in the [task log](tasks/task-98.md). One query per topic, so the recall numbers are a first look, not the benchmark.

- Cost: bge-small on the laptop CPU takes 2 to 4 minutes per template for 6,943 texts. Nine texts exceed 512 tokens.
- Neighbours are mostly sensible (versions of an item, battery siblings, related families), but some share only a format: `cappun` sits near `gunlaw` and `era` ("favor or oppose").
- Similarities run high. Random pairs have a median of about 0.52 to 0.58; same-subject pairs are only about 0.08 higher; same-battery pairs are 0.87 to 0.95.
- Value labels pull together items that share a response scale: under template C, pairs that share only a generic scale are 0.035 above random; under B and Cs they're at random.
- Template A can't separate many battery items, whose question text is the shared stem (similarity 1.0). It's out of the running for production.
- Short topic words match on the word ("religion" returns the religion of R's children); negation is ignored ("atheism and disbelief in God" returns belief items).
- Recall for one religion query: about 0.19 in the top 100 (ceiling 0.41) and 0.79 to 0.93 in the top 500. bge-base isn't better than bge-small. Of the religion hits outside the Religion subject, bge-small with template C has 0.84 in the top 500.
- The holdout leaked slightly: a PCA listing showed a few gender-role items by label. Nothing was queried or scored on them, and the listing now skips held-out subjects.

### Stage 0, round 2

Chosen after the second external review (Allen, 2026-12-29), in [`experiments/embeddings/stage0_round2.ipynb`](../experiments/embeddings/stage0_round2.ipynb):

- Centering and removing top principal components: subtract the corpus mean (and the top 1, 3 or 5 principal components), renormalize, transform queries the same way, and redo the distributions, neighbours and recall. Tests whether a common direction (anisotropy) explains the high similarity of random pairs.
- A fourth model from a different family, `nomic-ai/nomic-embed-text-v1.5`: recall, and whether it finds different hits from bge-small, which would make combining them worth trying.

### Stage 0 findings, round 2 (2026-12-29)

Template C with bge-small unless noted, one query per topic, as in round 1.

- There is a strong common direction: the mean of the unit vectors has length 0.76. Centering moves the median of random pairs from 0.58 to about 0, and in units of the random pairs' spread it separates same-subject pairs better (1.04 to 1.36 standard deviations above random) and same-battery pairs too (4.6 to 6.2). Removing more components keeps helping batteries but undoes the gain for subjects (0.86 at five components).
- Centering doesn't remove the response-scale effect (pairs that share only a scale stay about 0.5 to 0.6 standard deviations above random), and `cappun`'s format neighbours (`gunlaw`, `abmoral`, `defund`) survive every variant. The format signal isn't in the top components.
- Neighbours barely change: 6 to 10 of each probe's top 10 stay after centering.
- Centering doesn't help query retrieval. Recall in the top 500 falls for religion (0.88 to 0.81) and mental health (0.80 to 0.70), and for the hits outside the publisher subject it falls further (religion 0.84 to 0.65). Removing three or five components helps a little at small k (religion in the top 100, 0.19 to 0.25) and hurts at large k. One explanation: queries, embedded with a prefix, don't share the documents' mean direction, so subtracting it from a query distorts it.
- nomic is slower (10 to 20 minutes per template on the laptop, about five times bge-small) and retrieves less: religion 0.74 to 0.81 in the top 500 against bge-small's 0.88 to 0.93, and lower outside the subject too.
- The two models find different things. In the top 500 for religion, bge-small has 212 hits and nomic 179; nomic finds 15 that bge-small misses, so together they have 227. For mental health, nomic adds one. Their neighbours of single variables differ a lot (top-10 overlap from 1 to 10 of 10, median about 6).
- Truncation: all-MiniLM-L6-v2 cuts 144 texts at its 256-token limit (the others cut 9 at 512), which may have cost it in round 1.

So far: bge-small, uncentred, template C or D, is the strongest single configuration on these two topics. Centering is worth knowing about for similarity between variables (related variables, battery checks), not for queries. Combining two models adds a few hits at the price of a second model.

### Stage 1: retrieval benchmark

No agent, so it's cheap and deterministic.

- Topics: religion, mental health, gender roles and economic insecurity. An agent builds the two new keys from subjects, batteries and reading, blind to embeddings, and Allen adjudicates the borderline items.
- Queries: three to five plain-language phrasings per topic.
- Arms:

  | Arm | Method |
  |---|---|
  | A | publisher subjects |
  | B | the current substring filter |
  | C | BM25 |
  | D | embeddings |
  | E | BM25 and embeddings, by reciprocal rank fusion |
  | F | the subject, plus the top k by BM25 among variables outside it |
  | G | the subject, plus the top k by embeddings among variables outside it |
  | H | the subject, plus the top k by the hybrid among variables outside it |

  Arms F to H rank only the variables outside the subject, so the whole reading budget goes to items the subject filter can't reach: the question is whether a method finds relevant variables we wouldn't otherwise find. BM25 is the standard ranked keyword method, so it's the baseline that separates an effect of meaning from an effect of ranking at all. Reciprocal rank fusion scores each variable by 1/(c + rank) summed over the two rankings, with c = 60, so the two kinds of score needn't be on the same scale.
- Measures: the full recall curve over k, with k = 50, 100, 200 and 500 marked, and the k needed for 90% and 95% recall; recall on hits outside the publisher subjects, for the frozen template with and without subject and battery names; precision at small k and nDCG as secondary measures; the hits every method misses. With 242 religion hits, recall at k = 100 can't exceed 0.41, so the curve is read against that ceiling.
- Keys: the mental-health key's candidates came partly from a keyword regex, so an arm can find real hits the key never considered and be scored wrong for them. Every item an arm returns that isn't in a key is adjudicated blind to which arm found it, as the Task 57 design does for annotations. A random sample of the variables that no arm returned is adjudicated too, to estimate what every method misses. All arms are then scored against the same expanded keys.

### Stage 2: agent benchmark

The existing harness: Sonnet, a 40,000-token budget, the same questions.

- Arms: current tools; current tools plus `similar`. When Task 57's annotations are built, add annotations, and annotations plus `similar`; that's the comparison with and without annotations in §7.5 of the earlier plan. Stage 2 doesn't wait for them.
- Runs: 8 to 10 per arm, reported run by run as well as summarized: embeddings might not raise the best recall but make very bad runs rarer, as in Task 53's spread from 0.18 to 0.85.
- Strategies: each run's call log is classified afterwards as embedding search followed by reading single variables, or followed by taking whole subjects and batteries. No arm prescribes a strategy.
- Measures: recall, precision, tokens read, calls, and the label claimed.

The main number is recall on items outside the publisher subjects at the same budget, read beside tokens read. There's no pass mark set in advance: whether to ship is a judgment made from the recall gain, the extra reading and the spread between runs.

### Stage 3: other applications

Uses of embeddings beyond topic search, some of which may turn out to matter more:

- Related variables: the nearest neighbors of each variable, on its site page and through search. It needs no query: someone who has found one relevant variable starts from it.
- Cross-survey matching: for a GSS question, the nearest questions in ANES (both repositories are built), as candidates for harmonization, which still need checking for wording, response scales, populations, years, context and construct. A publisher has little reason to build this across surveys; PDT already holds several in one standard. Related to Tasks 83 (harmonizing releases) and 95 (attitudes in the WVS).
- Possible omissions from publisher subjects: at build time, for each untagged variable, the subjects of its nearest tagged neighbors and their similarities, as a report for an agent or a person to review. Suggested subjects stay apart from the publisher's, with a model origin.
- Quality checks, as reports, not corrections: a label that doesn't match its question text, a battery member far from the others, near-identical questions with different metadata, outliers within a subject, a question that changed a lot between releases. To see how well the checks work, plant errors (swap question texts between variables) and count how many they catch.
- Examples as queries for building Task 57's topic annotations: start from known items, retrieve, review and repeat.

### Stage 4: production decisions

What to ship, how to package the dependency (sentence-transformers or ONNX), where to build (each repository or one batch job), how much results differ across machines, and whether to publish vectors. Ship only what the earlier stages show is worth it.

## Decisions so far

Made by Allen on 2026-12-29:

- The model to start with is `BAAI/bge-small-en-v1.5`; Stage 0 compares three others, including `nomic-ai/nomic-embed-text-v1.5` in round 2.
- The vectors go in pdt-gss's `metadata/embeddings/`, a folder of their own; `metadata/derived/` is written by a different build step.
- Five stages, as the external review proposed. Stage 0 may look at the religion and mental-health keys.
- The new Stage 1 topics are gender roles and economic insecurity, held out of Stage 0. An agent builds their keys; Allen adjudicates the borderline items.
- A small cross-survey matching experiment, GSS and ANES, in Stage 3.
- Stage 2 classifies agents' strategies from their logs instead of prescribing them, and doesn't wait for topic annotations.
- No pass mark is set in advance.
- The Stage 0 notebook and the Stage 1 scripts live in PublicDataToolkit's `experiments/embeddings/`, beside `eval/`.
- The filter keys are `similar` (selects) and `rank_by_similarity` (orders).
- Whether to publish vectors waits for Stage 4.
- Stage 0 round 2 covers centering and top-component removal, and nomic. Not now: inspecting misses and false hits, identical texts per template, a classifier on embeddings, LLM construct descriptions, and hard pairs for matching.

## Open questions

- Whether to commit and publish the vectors. They're derived from NORC's question text, whose terms don't clearly cover redistribution, so this is a terms question. Deferred to Stage 4; until then the vectors are built locally and git ignores them, and only the manifest is committed.

## External review and triage

An external review (2026-12-29) liked the design and, given the two goals, proposed treating embeddings as something to investigate as well as a search feature: an exploratory stage, stronger baselines, more templates, variable-to-variable similarity, and applications beyond search. It reviewed this document, not the code or the eval files.

| Suggestion | Decision |
|---|---|
| Stage 0: nearest neighbors of single variables, similarity distributions, PCA and UMAP maps, sensitivity to wording | Accepted, as Stage 0 |
| Exclude subject and battery names when studying what embeddings find on their own | Accepted: templates A to C for Stage 0's distributions and for out-of-subject recall |
| Compare four templates; replace the limit of twelve value labels with a rule about generic scales | Accepted, in Stage 0 |
| Several embeddings per variable, with similarities combined | Accepted as exploration in Stage 0; not for production yet |
| BM25 and a hybrid by reciprocal rank fusion as baselines; eight Stage 1 arms | Accepted. BM25 is the fairer baseline: without it, a gain over the substring filter could come from ranking alone |
| Compare bge-small with all-MiniLM-L6-v2 and bge-base | Accepted, in Stage 0 |
| Compare queries with and without BGE's query prefix; symmetric embeddings for variable-to-variable similarity | Accepted |
| The full recall curve; the k for 90% and 95% recall; the ceiling on recall at small k; precision at small k and nDCG as secondary | Accepted |
| Choose new topics for the retrieval problem they pose: gender roles and economic insecurity | Accepted (Allen) |
| Adjudicate a random sample of what no method returned; rescore every arm against the expanded key | Accepted |
| Report agent runs one by one | Accepted. The eval's results already list runs one by one; the plan now says so |
| Distinguish two agent strategies | Accepted as a classification of the logs, not as prescribed arms (Allen) |
| Embeddings can order an exhaustively selected set without losing its label; a tool's label differs from an answer's | Accepted: the label table and `rank_by_similarity` |
| float32, normalized once; filter before ranking, with a test; stable names and per-record text hashes; log truncation | Accepted |
| Relax the rule that top-100 rankings across machines differ by at most an item or two | Accepted. That threshold was arbitrary; the comparison now uses several measures and asks whether results that matter change |
| Laptop and standard sentence-transformers first; no Unity or ONNX until Stage 4 | Accepted. The Unity batch job stays as an option for Stage 4 |
| Keep the terms question about vectors separate from the technical one | Accepted; it was already separate |
| Applications beyond search: related variables, cross-survey matching, subject suggestions, quality checks with planted errors | Accepted, as Stage 3, with a small GSS–ANES matching experiment (Allen) |
| Examples as queries (relevance feedback), including for Task 57's annotations | Accepted, in Stage 0 and Stage 3 |
| Five stages; explore freely, then freeze before the confirmatory runs; hold out at least one topic | Accepted. Both new topics are held out; religion and mental health may be looked at in Stage 0, so their Stage 1 scores are reported as not held out |
| Start with a notebook rather than the CLI | Accepted for Stages 0 and 1. Stage 2 needs the `similar` filter in `pdt search`, because the harness runs it |

## Second external review and triage

The same reviewer read the Stage 0 findings (2026-12-29; the summary above, not the notebook). The main point: the model captures several kinds of similarity at once (topic, construct, format, response scale, instrument), and only some of them are the kinds we want. The reviewer's updated outlook: supplementing publisher subjects, related variables and finding missing subject assignments look promising; replacing subjects, and harmonizing variables automatically, don't. Whether embeddings beat BM25, or find different hits from it, is still open.

| Suggestion | Decision |
|---|---|
| Several kinds of similarity; maybe no single best template | Accepted, in "What embeddings would and wouldn't do" |
| Centering and removing the top principal components ("all-but-the-top"), with queries transformed the same way | Accepted, Stage 0 round 2 (Allen) |
| A different model family (nomic-embed-text-v1.5), comparing which hits each model finds | Accepted, Stage 0 round 2 (Allen) |
| Rank only the variables outside the publisher subject, to spend the reading budget on what the subject misses | Accepted: Stage 1 arms F to H now work this way |
| The arithmetic: subject alone 205 of 242 religion hits; adding embeddings' top 500 would reach about 236 (0.975) | Noted; it's exploratory, against the existing key, and costs 500 items of reading |
| Inspect the ~6 out-of-subject misses and the top false hits, and classify why | Not now (Allen) |
| Count identical rendered texts per template, as a quality check | Not now (Allen) |
| An LLM-written construct description as a template | Not now (Allen). It would add a model-made step, and connects to Task 57 |
| Logistic regression on embeddings against a centroid and TF-IDF, split by battery | Not now (Allen). A candidate for Task 57's annotations later |
| Hard pairs (negation, reversed scales, quantifiers, time frame, population) for cross-survey matching | Not now (Allen) |
| Stop spending time on hardware and packaging; the leak of held-out labels is minor | Agreed; no change |
