# Embedding search for topic queries

An exploration of text embeddings for finding survey variables, using the General Social Survey, with an eye to adding embedding search to `pdt search`, the search tool in PublicDataToolkit. Eleven rounds of exploration (findings below); an experimental `similar` filter is in `pdt search` and the agents' SKILL.md. The dedicated exploration closed provisionally on 2026-12-30 ("Wrap-up", below). This is Task 98 on the [project board](../PROJECT_BOARD.md).

The first four sections give the background a reader outside the project needs. The exploration starts at "Where topic lookup falls short".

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

The second goal is why the work looks at uses of embeddings beyond search, and at what the model does as well as how well it scores.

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

## How the exploration works

Notebooks in [`experiments/embeddings/`](../experiments/embeddings/), on the laptop's CPU with sentence-transformers. Each round is a few simple computations, chosen for what they might show; we look at actual examples as much as at summary numbers, and the results of one round choose the next. Answer keys from the eval (religion and mental health) give a rough measure of recall, but most of what we learn comes from reading what the model puts near what.

The main setup so far:

- Model: [`BAAI/bge-small-en-v1.5`](https://huggingface.co/BAAI/bge-small-en-v1.5), an open English retrieval model (33 million parameters, 384-dimensional vectors), run locally. We've also tried `all-MiniLM-L6-v2`, `BAAI/bge-base-en-v1.5` and [`nomic-ai/nomic-embed-text-v1.5`](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5).
- Text per variable, in a few versions (`gssembed.py`): A, question text only; B, label and question; C, label, question and valid value labels; Cs, C without generic response scales (value-label sets shared by 20 or more variables); D, C plus the variable's subject names and battery stems.
- Vectors are normalized and cached locally. They're derived from NORC's text, so they aren't committed; whether they could be published is a terms question for later.

## Findings, round 1 (2026-12-29)

From [`stage0_explore.ipynb`](../experiments/embeddings/stage0_explore.ipynb). One query per topic, so the recall numbers are a first look.

- Cost: bge-small on the laptop CPU takes 2 to 4 minutes per template for 6,943 texts. Nine texts exceed its 512-token limit.
- Neighbours are mostly sensible (versions of an item, battery siblings, related families), but some share only a format: `cappun` sits near `gunlaw` and `era` ("favor or oppose").
- Similarities run high. Random pairs have a median of about 0.52 to 0.58; same-subject pairs are only about 0.08 higher; same-battery pairs are 0.87 to 0.95.
- Value labels pull together items that share a response scale: under template C, pairs that share only a generic scale are 0.035 above random; under B and Cs they're at random.
- Question text alone (A) can't separate many battery items, whose question text is the shared stem: they get similarity 1.0. The labels and value labels carry information the model needs.
- Short topic words match on the word ("religion" returns the religion of R's children); negation is ignored ("atheism and disbelief in God" returns belief items).
- Recall for one religion query: about 0.19 in the top 100 (the most possible is 0.41, with 242 hits) and 0.79 to 0.93 in the top 500. bge-base isn't better than bge-small. Of the 37 religion hits outside the Religion subject, bge-small with template C has 0.84 in the top 500.

## Findings, round 2 (2026-12-29)

From [`stage0_round2.ipynb`](../experiments/embeddings/stage0_round2.ipynb): centering the vectors, and a model from a different family. Template C with bge-small unless noted.

- There is a strong common direction: the mean of the unit vectors has length 0.76. Centering moves the median of random pairs from 0.58 to about 0, and, measured in units of the random pairs' spread, it separates same-subject pairs better (1.04 to 1.36 standard deviations above random) and same-battery pairs too (4.6 to 6.2). Removing more principal components keeps helping batteries but undoes the gain for subjects.
- Centering doesn't remove the response-scale effect, and `cappun`'s format neighbours survive it. The format signal isn't in the top components.
- Centering doesn't help retrieval with queries: religion recall in the top 500 falls from 0.88 to 0.81, and for the hits outside the subject from 0.84 to 0.65. One guess: queries, embedded with a prefix, don't share the documents' common direction, so subtracting it distorts them.
- nomic is about five times slower on the CPU and retrieves less (religion 0.74 to 0.81 in the top 500), but it finds 15 religion hits that bge-small misses. The two models' neighbours of single variables differ a lot.
- all-MiniLM-L6-v2 cuts 144 texts at its 256-token limit, which may have cost it in round 1.

So far, bge-small with template C or D does best on these two topics. Centering may be useful for similarity between variables, not for queries.

## Findings, round 3 (2026-12-29)

From [`round3_outside_subject.ipynb`](../experiments/embeddings/round3_outside_subject.ipynb): rank only the 6,538 variables outside the Religion subject, with embeddings (bge-small, template C) and with BM25 on the same text, for two queries, and read the top 100 side by side.

- Embeddings find most of the 37 hits outside the subject early. For "religious beliefs and practices", 27 are in the top 100 and 33 in the top 200; for "belief in God, the Bible and the afterlife", 22 and 27. BM25 has 5 to 7 in its top 100.
- The rest of the embeddings' top 100 is nearly all about religion: most are items the key calls neutral (attitudes toward religious groups, religion in public life, the religion of a spouse or partner). The unmarked ones are near misses: the "world image" items beside the hit `world7`, abortion items, trust in science, `solchurh` ("Church group tries to solve problems", which could be a gap in the key).
- Embeddings handle items whose labels say little: the `*_next` follow-on items (`relig_next`, `fund_next`, `jew_next`) rank in the top 80.
- The misses are items whose religious meaning comes from context: `relitena`, `relitenv` and `relitennv` ("Strength of affiliation") rank 273 to 580, because nothing in their text says religion except "Jew" in one of them; `mditate1` (meditation) ranks 509.
- BM25 is weak here partly because of how we tokenized: no stemming, so "religious" in the query doesn't match "religion" in `religimp` and `relidimp`, which rank about 6,150th. It also matches common words: "practices" pulls in safe-sex and doctor items; "the" and "and" in the second query pull in unrelated batteries. Where it does well, it's on exact words: the Bible items, and the `acq*` items about church attendees.
- BM25 with stemming (Snowball) and a stopword list (scikit-learn's) does a little better: 8 and 9 of the 37 in the top 100, 12 and 13 in the top 500. It's still far behind, for two reasons that show up in the lists. The stemmer doesn't merge "religious" with "religion" ("religi" and "religion"), or "believe" with "belief", so `religimp` still ranks about 5,900th. And many hits share no word with the query at all: "Is R atheist or agnostic", "Is R Evangelical Christian", "What sort of Jew R is", the `*_next` items. BM25 gives those a score of zero, so past the 30 or so items that contain a query word, its ranking is just file order (for the second query, `year`, `id`, `wrkstat`...).
- The two methods' top 100s overlap by 43 and 26 items. In the items only embeddings found there are 19 and 13 hits; in the items only stemmed BM25 found there are none. For these queries, embeddings find what BM25 finds and more. BM25 would do better with a longer query that names the words the variables use (atheist, evangelical, Jewish, denomination), but writing that query takes knowing the vocabulary in advance, which is the thing a searcher lacks.
- Two unmarked items in the lists look religious by name but aren't: `fekids5` ("How important it is god's will") is a gender-roles item about why women care for children, and `godparts` is contact with god-parents.

## Findings, round 4 (2026-12-29)

From [`round4_misses.ipynb`](../experiments/embeddings/round4_misses.ipynb): one query per topic ranks all 6,943 variables (bge-small, template C). For religion ("religious beliefs and practices") and mental health ("mental health, emotional wellbeing, depression and anxiety") we read the 25 hits ranked lowest and the 40 highest-ranked items the key doesn't list at all, as a hit or as a neutral.

Religion, the hits ranked lowest:

- Apart from two items, the 25 lowest-ranked hits all rank between 444 and 941; most are in the Religion subject. They are specific beliefs and practices whose text doesn't use the query's general words: reincarnation, nirvana, the supernatural powers of ancestors, a bar or bat mitzvah, the pope's infallibility, Bible reading, years in a church school, images of the afterlife. A general query reaches the general items first; the specific ones would need specific queries.
- Format still matters. The afterlife-image items (`restact`, `likediff`, `palefull`, ranks 452 to 941) share a long preamble ("a card with sets of contrasting images... on a scale of 1-7") with the world-image items (`world1` to `world6`), which aren't hits but rank higher, 192 to 365.
- The two worst, `numrborn` (4,915) and `agerborn` (5,999), are follow-ups whose text is short and gets its meaning from the question before ("How old were you when this occurred?"). No ranking of their own text will find them. The "Strength of affiliation" items (613 to 936) and `mditate1` (861) are the same kind of miss, seen in round 3.

Religion, the top items the key doesn't list:

- The first one ranks 113: everything above it is a hit or a neutral. The religion key is thorough near the top.
- Some could be gaps in the key: `trustsci` ("We trust too much in science and not enough in religious faith"), `partvol` (charitable or religious organizations), `solchurh` (church-affiliated groups), `dofirst` (one answer is "talk to a minister, priest, rabbi"), `doneelse` (one answer is "pray"), and `freemind`, `grtwrks` and `decevidc`, agree-disagree items on sources of truth like the hit `chrstsav`. Allen decides whether any belong in the key.
- Others are values that religion predicts but aren't about religion: abortion, pornography and morals, homosexuality, marijuana, liberal or conservative, the world-image items.
- The rest match a word: "practices" in the safe-sex items (`aidssxed`, `aidsads`), "beliefs" in `oppol` (political beliefs), "views" in `natviews` (views of nature), "god's will" in `fekids5`.

Mental health, the hits ranked lowest:

- They are symptoms, not conditions: felt sad, nervous, lonely, fearful, restless, worthless, "everything was an effort", the CES-D and PHQ items, the loneliness items. They rank 221 to 1,311. The query names depression and anxiety; the items describe how the respondent felt last week, and the model connects the two only weakly.
- The nervous-breakdown items (`brkdwhy1`, `brkdwhy2`, `brkdtime`) are in the Mental Health subject but rank 253 to 576: an older phrase for the same thing.
- As with religion, the worst are follow-ups that need their context: `relmhsp1` ("Patient was self", 2,698) and `cesd2` ("your sleep was restless", 3,430).

Mental health, the top items the key doesn't list:

- The first one ranks 7. Unlike religion, the top of the list is full of items nobody judged.
- Most share the word "health": ratings of the respondent's own health (`health`, `health1`, `hlthphys`), causes of health problems (`hlthenv`, `hlthpoor`, `hlthgene`, `hlthbeh`), health and safety at work. Workplace stress items (`strmgtsup`, `allorglevel`, `strredpg`) and `psysamephys` ("Senior management considers psychological health...") are nearer the topic.
- Some could be gaps in the key: `notworry` ("When anxious, try not to worry anyone else"), `noemote` ("I keep my emotions to myself"), `termemot` (worry about the emotional burden on family), the trauma counts `trauma1` and `trauma5`, `hope3`. Allen decides.

What this says about the method:

- One general query is a weak way to cover a topic. The hits it misses are mostly the specific ones (particular beliefs, particular symptoms), which a few specific queries might find.
- Follow-up items whose text depends on the question before can't be found by their own text; they need context added to the text or a link from the item they follow.
- The embeddings' top unlisted items are a cheap list of candidates for checking a key. For mental health, where the key misses items in the top 10, that list would be the place to start.

## Findings, round 5 (2026-12-29)

From [`round5_related.ipynb`](../experiments/embeddings/round5_related.ipynb): the ten nearest neighbours of 14 variables of different kinds (bge-small, template C), with raw and centred vectors side by side; the share of every variable's ten nearest that are in the same battery, share a subject, or neither; and the five nearest neighbours of 12 variables with no subject and no battery, with the neighbours' subjects.

- The top of most lists is other versions of the same question: `abanyg` and `abnomoreg` (the web grid versions), `trustnv`, `trustv` and `trust1`, `polviewy` and `polviewx`, `natspacy` and `natspacz`, `satjobhv`, `letdie1y`. That's useful in itself, as a list of versions, but it crowds out everything else. Many versions share no subject with the original: `abanyg` isn't in the Abortion subject, and `trustnv` isn't in People.
- Past the versions, neighbours of items with a clear topic are good related variables: `god` gets the other God items and `norelgsp` (atheist or agnostic); `letdie1` gets the suicide items; `cappun` gets `deathpen`, `capfirm` and, centred, `capimp`; `bangather` gets the other pandemic-powers items (masks, staying home, tracking the sick, shutting businesses) and the civil-liberties items on public meetings. None of `bangather`'s neighbours has a subject, so this group can't be reached by any filter now.
- Format neighbours show up where the topic is weak in the text. `age` gets the interviewer's age, the respondent ID and occupation codes. `xmovie` ("Seen x-rated movie in last year") gets other "in the last year" items: robbed, threatened with a gun, laid off. `decevidc` gets other agree-disagree statements about oneself. `cappun` gets other "favor or oppose" items (`gunlaw`, `era`), as in round 1.
- Centering changes the order a little and rarely for the worse: `cappun` gains `capimp` for `marblk`, and `xmovie` gains the movie-going items. But `polviews` gains the fundamentalism items (`spfund`, `fund_next`), and `age` puts the respondent ID first. Across all variables it makes no difference to the shares below.
- Across all variables, for those in a battery, 55% of the ten nearest are battery siblings, 23% share only a subject, and 21% share neither. For those with a subject but no battery, 64% share a subject. A related-variables list would need to drop battery siblings and versions, which the page already shows or could show separately, to add much.
- For variables with no subject and no battery, the neighbours' subjects often suggest one: `rincom16` (respondent's income, untagged) sits among Income items; `hompoph` (people in the household) among Household items; `immcrime1` among Immigration and United States items; `prfmnce` (went to a performance) among Leisure items. Others form groups of their own that the battery rule missed: the 95 `ethregion*` ancestry items, none in a subject or battery, and ten `hlp*` items ("Who R would first turn to if...") whose siblings are in a battery.

## Findings, round 6 (2026-12-29)

From [`round6_specific_queries.ipynb`](../experiments/embeddings/round6_specific_queries.ipynb): eight specific queries per topic, ranking all 6,943 variables (bge-small, template C); a variable's score is its highest similarity to any of the queries. We had read round 4's misses, so queries we wrote would be tuned to them; instead a fresh agent (Claude Sonnet) wrote the queries from a description of the topic and the GSS, without seeing any results. They're in [`round6_queries.yaml`](../experiments/embeddings/round6_queries.yaml). That's also how an agent would use the tool.

| Topic | Queries | R@100 | R@200 | R@500 | Median rank of hits |
|---|---|---|---|---|---|
| religion | general (round 4) | 0.19 | 0.42 | 0.93 | 233 |
| religion | 8 specific | 0.19 | 0.45 | 0.90 | 222 |
| mental health | general (round 4) | 0.37 | 0.63 | 0.80 | 164 |
| mental health | 8 specific | 0.61 | 0.87 | 0.96 | 84 |

Adding the general query to the specific ones changes these numbers by 0.04 or less. Religion R@100 can be at most 0.41, with 242 hits.

- For mental health the specific queries do much better. The symptom items that the general query ranked 221 to 1,311 move up: `nervous` from 339 to 9, `wrthless` from 995 to 15, `nocheer` from 433 to 23, `restless` from 933 to 60, the loneliness items from about 900 to about 100. Naming the symptoms is what the general query lacked.
- For religion the totals barely move, but the items do. Items a query names move up a lot: the afterlife images (`palefull` 941 to 94), the born-again follow-ups (`numrborn` 4,915 to 119, `agerborn` 5,999 to 280), switching (`switage2` 444 to 54), strength of affiliation (about 930 to about 240). Items no query names move down: `ancestrs` (supernatural powers of ancestors) 490 to 2,789, `mditate1` 861 to 2,277, `nirvana` 658 to 1,935, `readword` (Bible reading) 457 to 1,699, `churhsch` (church school) 516 to 1,011. With the highest similarity as the score, an item close to no query is outranked by the items close to one.
- So specific queries cover what they name and lose what they don't. The general query is a weak backstop: added to the set, it doesn't rescue those items.
- The queries differ a lot in yield. For religion, belief in God (68 hits in its top 100), life after death (81) and religious experience (75) are rich; attendance finds 29 hits that no other query has in its top 100. Confidence in churches and attitudes toward other faiths find mostly items the key calls neutral. For mental health, the depression and anxiety queries find about 40 hits each; loneliness (5) and willingness to be near a mentally ill person (3) find items the key treats as neutral or doesn't list.
- The false hits change. The physical-health items from round 4 are gone from the top of the list. For mental health the first unlisted item now ranks 18; the list has anger, worry about jobs, `hlthconf` ("Lost confidence in self in last 4 weeks"), `doubts4` (meaninglessness), `fatigue`, `satlife`; some of these could be gaps in the key, and again Allen decides. For religion the first ranks 129; the preference query pulls in items with "preference" or "opinion" in their text (`abfirm`, `erafirm`, `pornfirm`: "How firm is R's opinion..."), and ethnic-identity items.

## Findings, round 7 (2026-12-29)

From [`round7_versions_orphans.ipynb`](../experiments/embeddings/round7_versions_orphans.ipynb) (bge-small, template C, raw vectors).

Versions:

- There are about 18,000 pairs with similarity 0.90 or more; 20% to 40% of them are in the same battery. pdt-gss has no record of versions within a release, so we read samples of the rest.
- Most near-duplicates outside a battery aren't versions; they're slots in a loop or roster: the same question asked about person #1 to #5, the 1st to 9th sibling, each country of ancestry, each group the respondent and a friend both belong to, each relative's death. The text differs only in the slot, so the vectors are nearly the same (often 1.0). Real versions are mixed in at every level: `grassv` and `grassnv` (with and without a volunteered answer), `conpharvac` and `conpharvacy` (ballot versions), `income77` and `income82` (income brackets of different years), `abdefect` and `abdefectg` (the web grid version), `wrksched` and `wrkshift`.
- So similarity finds families of near-identical items, but can't tell a version from a slot. Telling them apart needs something else: the naming conventions (`v`, `nv`, `g`, `x`, `y`, `z` suffixes; year suffixes), or the years and ballots each was asked.
- Connecting pairs at 0.94 or more that don't share a battery gives 578 groups covering 1,940 variables. The biggest are rosters and loops the battery rule doesn't catch: the 101 ancestry items (`ethworld*` and `ethregion*`), 55 "Person #n is R's ..." items, 35 `bthgrp*` items, 30 `relhhd*` items (relation to the household head), 14 `agehef*` items. These may be gaps in pdt-gss's battery rule, which groups by a shared question stem.

Orphans:

- The check on tagged variables: hide a variable's subjects, take the subjects of its ten nearest neighbours (excluding its battery siblings), weighted by similarity. The top suggestion is one of its real subjects 95% of the time when it has more than 80% of the votes, 82% at 60% to 80%, 65% at 40% to 60%, and 40% at 20% to 40%. The vote share is a usable measure of confidence.
- Of the 1,311 variables with no subject (counting those tagged only "Split Ballots"), 162 get a suggestion with 60% or more of the votes; many get none, because their neighbours are untagged too (the ancestry and roster items). The confident suggestions read well: `abnomoreg` to Abortion, `corel` (partner's religion) to Religion, `uswarynv` to United States, `rspgndr` to Women. A weak one is nonsense: `kish` (a sampling variable) to Jews, with 40%.
- Of the 26 religion hits with no subject, 25 get Religion as the top suggestion. Of the 20 mental-health hits with no subject, only 2 get Mental Health: the rest get Feelings or Health, because NORC files the symptom items (the CES-D, the PHQ, loneliness) under those subjects. Suggestions reproduce the publisher's taxonomy, including where it splits a topic. For religion that's what we'd want; for mental health, a suggested subject would put the items where an agent searching "Mental Health" still wouldn't look.

## Findings, round 8 (2026-12-29)

Agents with embedding search, in the eval's harness: a `similar gss QUERY` command ([`similar_cmd.py`](../experiments/embeddings/similar_cmd.py), bge-small, template C) beside `read` and `search`, named in one line of the prompt with no advice on how to use it. Question `gss_mental_health_full`, two fresh Sonnet runs with the command and two without. Scores and details are in [`eval/RESULTS.md`](../eval/RESULTS.md); the setup is in the protocol's Task 98 section.

| Runs | Recall | Precision | Tokens read |
|---|---|---|---|
| without `similar` | 0.775, 0.930 | 1.0, 1.0 | 39,495, 27,327 |
| with `similar` | 0.958, 0.944 | 0.986, 0.985 | 26,599, 26,251 |

- Both agents with the command used it first, with about 13 specific queries each, much like the queries the fresh agent wrote in round 6. Its output put 61 and 64 of the 71 hits in front of them, among about 240 variables, for 8,000 to 9,000 tokens. They then checked candidates with `name` and `text` searches.
- Four hits turned up only in the runs with the command (`fearful`, `restless`, `hlthnot`, `usedproz`), each of them in that run's `similar` output (whether a search had already shown it isn't recorded); none turned up only in the runs without it.
- Once the candidates were in view, what limited the agents was judgment: `-sim2` saw `fearful`, `restless` and `relmhsp1` and left them out. The follow-up `relmhsp1` was missed by all four.
- Two runs each, and the two runs without the command differ by 0.155 in recall, so this isn't a measure of the effect. It shows agents can use the command well without being told how, and that it changes how they spend the budget: less reading of shards, more checking of candidates.

## Findings: question families outside batteries (2026-12-29)

[`families_report.md`](../experiments/embeddings/families_report.md), generated by [`make_families_report.py`](../experiments/embeddings/make_families_report.py): round 7's 578 groups (pairs with similarity 0.94 or more that share no battery, joined into connected groups; 1,940 variables), each pair classified from the metadata by rules fixed before reading: `slot` (same name stem, different number, same waves), `version` (a version suffix such as `v`, `nv`, `g`, `y`; or the same numbered stem in different waves), `same text` (identical question text), `other`.

| Class | Groups | Variables | With no subject |
|---|---|---|---|
| slot | 121 | 614 | 197 |
| version | 72 | 188 | 62 |
| same text | 62 | 150 | 46 |
| other | 323 | 988 | 304 |

- pdt-gss's battery rule groups only questions that end in a lettered item ("A. ...") after an identical stem, so loops, rosters and versions fall outside it by construction.
- The slot groups are the clearest candidates for a rule: the sibling and child rosters (`sbrel*`, `sbsex*`, `kdalive*`, 9 each), household rosters (`agehef*`, `relsp*`), `neieth*`, `madat*` (angry at...), the 92 `ethregion*` ancestry items. Some groups chain two loops (`ethregion*` with `ethworld*`; `frndrel*` with `relig*`), so they'd need splitting by name.
- The version groups are what round 5 kept finding at the top of neighbour lists: `postlife`, `postlifev`, `postlifenv`, `afterlif`; `courts`, `courtsv`, `courtsnv`, `courtsy`; `income77` to `income98`. A loop whose slots were asked in different years (`frndcon*`) lands here too.
- The name rule misses loops whose number is inside the name (`kd1relig` to `kd8relig`, `mhp1r1`), which land in `same text` or `other`.
- `other`, the largest class, is mixed: roster matrices ("Person #n is R's advisor, child, coworker...", 55 variables; relation to the household head, 30), parallel items about different people (`maeduc` and `paeduc`; `cowksup` and `spwksup`), the 1982-84 "How firm is R's opinion on..." follow-ups, and pairs of different but related questions (`affrmact` and `jobaff`, `drink` and `drunk`, `grnprice` and `grntaxes`). Most two-variable groups here aren't families at all.
- So the report is a reading list. A rule that pdt-gss could adopt from it would group numbered names asked in the same waves (slots), and perhaps record version suffixes; both are name rules that don't need embeddings, which served here to find the candidates.

## Findings, round 9: the module name in the text (2026-12-29)

From [`round9_module_text.ipynb`](../experiments/embeddings/round9_module_text.ipynb): template C plus a line "Module: " with the variable's GSS modules (6,244 of 6,943 variables have one), against template C, on round 6's queries. We fixed beforehand what to read: the four follow-ups' ranks, recall and median rank of the key's hits, the hits that move down most, and the top items the key doesn't list.

| Variable | Module | General query, C → C + module | Specific + general, C → C + module |
|---|---|---|---|
| `agerborn` | Spirituality and Religion | 5,999 → 156 | 287 → 13 |
| `numrborn` | Spirituality and Religion | 4,915 → 181 | 119 → 4 |
| `relmhsp1` | Mental Health | 2,698 → 607 | 713 → 558 |
| `cesd2` | ESS Health | 3,430 → 2,351 | 1,657 → 1,660 |

- The follow-ups in a module whose name names the topic move up, a lot for religion. `cesd2`'s module doesn't name mental health, so it barely moves.
- Recall barely changes overall. With specific + general queries, recall at 100/200/500 goes from 0.19/0.44/0.90 to 0.17/0.46/0.91 for religion and from 0.65/0.87/0.96 to 0.66/0.86/0.97 for mental health. With the specific queries alone, mental health drops from 0.61/0.87 to 0.56/0.82 at 100/200 (three or four of 71 hits).
- The hits that move down most are in modules whose names are off topic (`bmitzvah` in Jewish Identity, 527 → 807; `fund_next` in GSS Next; Core items), by at most 280 places. Those that move up most are in topic modules (`ancestrs` 2,795 → 1,080 and `nirvana` 1,937 → 673, ISSP Religion; `usedproz` 728 → 311, Mental Health).
- The module line doesn't pull a whole module into the top: the unlisted items in the mental health top 100 go from 16 to 14, with one new one from the Mental Health module (`termvig`, a vignette); religion has none either way.
- So we added it to the library: `lib/pdt/embed.py` appends the labels of the module groups a variable is in (`TEXT_VERSION` "CM-1"), reading them from the repo's groups of kind `module`, which pdt-gss now builds. After that change, "born again religious experience" puts `numrborn`, `reborn` and `agerborn` first. Round 8's harness command (`similar_cmd.py`) still uses template C.

## Findings, round 10: GSS against ANES (2026-12-29)

From [`round10_cross_survey.ipynb`](../experiments/embeddings/round10_cross_survey.ipynb): every variable of the ANES cumulative data file (1,028 with question text) against the 6,943 GSS variables. pdt-anes-cdf has records for a slice of 39, so the notebook parses the whole CDF codebook with that repo's own parser and builds template C text (title, question wordings, valid code labels); the GSS side is template C without the module line. Both are embedded as documents (bge-small). Before computing any similarity we wrote down, for the 33 slice variables with question text, the GSS counterparts we expected (18) or that there's none (15).

The slice:

- Of the 18 with a counterpart, 12 have it first among all 6,943 GSS variables: party ID, liberal-conservative, the liberal and conservative thermometers, sex, death penalty, church attendance, importance of religion, the Bible, government health insurance, vote for president, interest. The rest: `vote76` 2nd (behind `vote_ts`, also a turnout item), `helpblk` 3rd (behind `hlpminr` and `hlpminfg`, the GSS's later wordings of the same item), `relig` 4th (behind `relig1` to `relig3`), `capfirm` 4th (behind `cappun`: the strength follow-up matches the question it follows), `abany` 7th and 11th (behind `ablegal`, `abmelegl`, `abfelegl`, "should abortion be legal", which are arguably better counterparts to ANES's "when should abortion be allowed" than the GSS's list of circumstances), and `age` 39th (behind `agehef*`, the ages of household members).
- Using the ANES text as a query (with the query prefix) gives nearly the same ranks; `age` moves to 15th.
- The best similarity doesn't say whether a counterpart exists. Items with none have a best similarity of 0.77 to 0.87 (median 0.82); items with one, 0.74 to 0.99 (median 0.86). `helpsick` matches at 0.74, below every item with no counterpart.
- Items with no counterpart match by format: every ANES thermometer (Democrats, Republicans, Blacks, gays and lesbians) finds the GSS thermometers (`libtemp`, `contemp`, `prottemp`); the law against job discrimination for homosexuals finds the affirmative-action items ("favor or oppose... laws"); "should gays and lesbians be able to adopt" finds `adoptkid` ("Have you ever legally adopted a child"); religious guidance finds `religimp`, a near neighbour in meaning.

The whole CDF:

- Each CDF variable's best GSS similarity has a median of 0.78; 46 are 0.90 or more, 110 between 0.85 and 0.90.
- At 0.90 or more nearly all 46 are the same question or close to it: trust, fairness and helpfulness (`cantrust`, `fair`, `helpful`), satisfaction with life and with democracy, the hard-working/lazy scales by group (`workblks`, `workwhts`, `workhsps`, `workasns`), affirmative action in hiring (`jobaff`), immigration levels (`letin`), presidential approval (`prespop`), home ownership, defense spending including the government's position (`defspdfg`), knowing someone gay (`knwsexor`), interviewer sex. A few are near rather than same (unemployment against the national economy).
- From 0.85 to 0.90, real matches mix with near misses: family income and `income`, the strength of presidential approval with `prespop`; but the president's position on the liberal-conservative scale matches `polviewy` (the respondent's own), torture matches `cappun`, concern about nuclear war matches `privacy`. The model doesn't separate whose position is asked, or the object of a favor-or-oppose question from its format.
- Below 0.80 are mostly the ANES's own constructs, which the GSS doesn't ask: likes and dislikes about candidates, contact with House candidates, candidate thermometers. Their best matches are whatever is nearest in format (`vote16`, `partyid`, `libtemp`).
- 196 CDF variables have a mutual best match (each the other's nearest across the surveys). The top of that list is reliable down to about 0.85; below it, pairs such as civil disobedience with `abmoral` appear.

So for harmonizing two surveys, embeddings give a good candidate list: the same question is usually first or near the top, including across very different wordings (`fair`, `helpful`, `polefy11`). They don't decide a match: no similarity threshold separates "same question" from "nearest thing in format", and versions of a question in the target survey compete with each other for first place. A person, or an agent with the records, would confirm each pair, and variants groups (now in pdt-gss) would let the versions count as one.

## Findings, round 11: two checks (2026-12-29)

From [`round11_cheap_checks.ipynb`](../experiments/embeddings/round11_cheap_checks.ipynb), bge-small and template C as in rounds 6 and 7. Both definitions were fixed before computing either.

Combining queries by best rank. A variable's score is its best rank under any one query (each query's first item, then each one's second, and so on), against round 6's highest similarity to any query:

| Topic | Score | R@100 | R@200 | R@500 | Median rank of hits |
|---|---|---|---|---|---|
| religion | highest similarity | 0.19 | 0.45 | 0.90 | 222 |
| religion | best rank | 0.22 | 0.43 | 0.90 | 229 |
| mental health | highest similarity | 0.61 | 0.87 | 0.96 | 84 |
| mental health | best rank | 0.44 | 0.65 | 0.94 | 146 |

(Specific queries; adding the general query changes these by 0.04 or less.)

- Best rank brings back the religion items that round 6 lost, though not to the top: `ancestrs` 2,789 to 753, `nirvana` 1,935 to 864, `mditate1` 2,277 to 1,038; `readword` barely moves. It also lifts the mental-health follow-ups `relmhsp1` (706 to 246) and `crelesse` and `didlesse` (into the top 30).
- But it costs mental health a lot, because every query gets an equal share of the top whatever its yield: the loneliness query and the query about being near a mentally ill person, which found few hits in round 6, now fill as many places as the depression and anxiety queries. The nervous-breakdown and loneliness hits fall from about 90 to about 300.
- So neither score is better in general. Highest similarity rewards queries that are close to many items; best rank treats the queries as equals. An agent reading each query's results separately, as in round 8, gets the second without the cost, since it reads past the weak queries' few items and moves on.

Subject suggestions without near-duplicates. Leaving out each variable's family (its round 7 group, its pdt-gss variants group and names with the same stem) as well as its battery:

| Top subject's share of the votes | Round 7: right | Family left out too: right |
|---|---|---|
| over 80% | 0.95 (2,038) | 0.94 (1,806) |
| 60% to 80% | 0.82 (1,030) | 0.78 (1,126) |
| 40% to 60% | 0.66 (1,294) | 0.62 (1,297) |
| 20% to 40% | 0.40 (1,058) | 0.36 (1,175) |

- 2,535 of the 5,632 tagged variables have a family member among their ten nearest, so families are common, but leaving them out lowers accuracy only by about 0.04 in each band (0.73 to 0.69 overall). Fewer variables reach the top band. The vote share still works as a measure of confidence; round 7's numbers were a little high, not wrong.

## What we'd look at next

After the third review (below), in this order:

1. An experimental `similar` filter in `pdt search`. Round 8 is enough evidence to build it: it's optional, cheap, and its results are labeled `approximate`. bge-small, template C, raw normalized vectors, brute-force search. Built (2026-12-29): a `similar` filter key selects the top N (default 50), labeled `approximate`; `--order-similar PHRASE` sorts any result without changing its label; `pdt embed REPO` builds the vectors into the user's cache ($PDT_CACHE/embeddings/), keyed by a hash of each text. It's the `embed` extra (`lib/pdt/embed.py`), described in STANDARD.md §7, and in the agents' SKILL.md since the wrap-up. On the laptop, building the GSS vectors takes about three minutes; a search takes about five seconds, mostly loading the model.
2. A report of question families outside any battery, for pdt-gss. Done: [`families_report.md`](../experiments/embeddings/families_report.md), findings below.
3. Follow-up questions. `agerborn` ("How old were you when this occurred?") can't be found from its own text by any method; a person reading the record alone couldn't place it either. Allen's decisions (2026-12-29): pdt-gss builds module groups from NORC's modules, which its records carry only in an extension (`agerborn` is in "Spirituality and Religion"), so follow-ups get a route by topic; no antecedent link yet, and the gap is noted in STANDARD.md §10; the embedding text gets the module name, after a notebook check that it moves the follow-ups without hurting the rest. Also: pdt-gss builds `variants` groups (a kind STANDARD already defines) by a name rule from the families report's version suffixes. Done: pdt-gss has 97 module groups and 96 variants groups (rule `variants_from_name_suffix`; `lawyerg` and `promotng` excluded by hand, as different questions), and the module name is in the embedded text (round 9, above).
4. Cross-survey matching, GSS against ANES: different publishers, conventions and wording, so probably a new set of observations. Done (round 10, above): a good candidate list, no threshold for a match.

Two cheap checks for a short notebook round: combining specific queries by taking each query's top results rather than the highest similarity overall (round 6); and round 7's subject check with each variable's near-duplicate family left out, not only its battery, since versions share subjects and probably inflate the 95%. Done (round 11, above).

All four steps and both checks are done. A summary of rounds 9 to 11 for the external reviewer, with questions: [`embeddings_update_rounds_9_11.md`](embeddings_update_rounds_9_11.md). The review that answered it, and what we did, are in "Wrap-up" below.

Not now: choosing a better model, tuning the geometry, a larger benchmark, hybrid search, central vector builds. None of them is what limits the work at this point.

## Wrap-up (2026-12-30)

After the fourth review (below), Allen closed the dedicated exploration provisionally. What we did:

- SKILL.md: the `similar` key is in the list of filter keys, with one paragraph: use it to find what a subject or a `text` search might miss, try several specific queries for a broad topic, check candidates by reading them and through `group` and `subject`, and label the result `approximate`. No advice on combining queries: round 11 found no score better in general, and the round 8 agents did well reading each query's results themselves.
- The reviewer's checks before wider use:
  - Cache identity: keys already included the model name and the text version, but not the model's revision, so a change to the weights on Hugging Face would have reused old vectors. `embed.py` now pins the revision (`REVISION`) and includes it in the key, so existing caches are rebuilt once.
  - Search semantics: the other filter keys select first and `similar` takes the top N of that set; `--order-similar` drops nothing and keeps the label; `--limit` shortens only the printed page and the header always gives the total. No change needed.
  - Latency: about five seconds a search, mostly loading the model. Left alone until it matters in use.
- STANDARD.md §5's `variants` kind now says a variants group records versions of one question, not that they're interchangeable in an analysis.
- New board tasks: cross-survey variable discovery (Task 99), named measurement instruments as groups (Task 100), related-variable links on site pages (Task 101). Embedding-based inspection reports for building a repo stay an idea, not a task.

What comes next is using the filter in real work and noting where it helps and fails, not more retrieval rounds.

## Later, if embeddings prove useful

Kept short until there's something to build:

- Embedding as an optional extra of the library, so the base library doesn't need PyTorch.
- Where to build the vectors (each repository's build, or one batch job for every repository, perhaps on Unity), and whether results differ across machines.
- Other uses: related variables on site pages, and reports of variables that may be missing from a publisher subject (round 7's suggestions; the 162 confident ones are worth reading).
- Whether vectors can be published, under NORC's terms.

## Reviews

An outside reviewer read the design and then the round 1 findings (2026-12-29). Their main points, and what we took from them, are in the [task log](tasks/task-98.md). The ones that shaped the work: treat embeddings as something to investigate, not only as a search feature; compare against BM25, not only the substring filter; look at relations between variables, not only query matches; and the observation that the model mixes several kinds of similarity (topic, construct, format, response scale, instrument), so the best text for one use may not be the best for another.

A third review, of rounds 1 to 8 (2026-12-29), found the work had met both goals and that round 8 is enough evidence to build an experimental `similar` filter without a larger benchmark. Its points that we took up:

- For unit vectors, the mean pairwise similarity equals the squared length of the mean vector: 0.76² = 0.578, matching the median of about 0.58 in round 2. Centering makes the space more isotropic but retrieval worse; the geometry the model learned serves its purpose. A cheap test of the query-asymmetry guess: project queries onto the documents' mean direction, with and without the prefix.
- Embeddings bring the model's knowledge of how words relate (evangelical, agnostic, denomination) into search, which BM25 leaves to whoever writes the query. A fairer keyword comparison would let an LLM write the keywords; the round 8 runs without `similar` did roughly that with the `text` filter (about 30 searches in `-2`, recall 0.93).
- The misses fall into four kinds: vocabulary (nervous breakdown for mental health), level of abstraction (restless sleep for depression), missing context (`agerborn`), and shared wording that isn't shared meaning (preambles). The third is a gap in how the metadata is represented, not in the model (next step 3).
- A broad topic may occupy several regions of the space, so several queries help; but scoring by the highest similarity makes the regions compete. Taking each query's top results separately avoids that, and is roughly what the agents did in round 8.
- Embeddings find versions, mode variants, roster slots, battery siblings and related constructs alike; other metadata can tell them apart. Typed relations between variables, with their provenance, might eventually grow from this, starting with a few fields, not a new structure.
- Subject suggestions learn NORC's classification, which isn't always the one a researcher wants: completing the publisher's tags and finding a topic are different problems (25 of 26 for religion, 2 of 20 for mental health).
- Round 8's strongest evidence is how the agents used the command, not the difference in recall. We'd add that run `-1`'s low recall came from an agent mistake (15,500 tokens on a read it never saw), so `-2` against the two `similar` runs (0.930 against 0.958 and 0.944) is the fairer comparison, and that difference is small.

What it advised against now (model choice, geometry, a benchmark, hybrid search, central builds) is in "Not now" above.

A fourth review, of rounds 9 to 11 (2026-12-30), recommended closing the dedicated exploration, adding the filter to SKILL.md, and learning from use. Its points that we took up, beyond the actions in "Wrap-up":

- Cross-survey matching separates two tasks: ranking (given that a counterpart exists, find it), which embeddings do well, and detection (whether one exists), which they don't. That suits an agent: the model narrows millions of pairs to a few candidates, and an agent compares their wording, responses and universes. A match has kinds: replication, harmonizable by recoding, same construct, related construct, and superficial similarity. This is Task 99.
- Context comes in levels: the variable, the instrument (the CES-D), the module (ESS Health), the survey. The instrument is often the most informative and is often missing from the metadata; `cesd2` is the example. This is Task 100, useful with or without embeddings.
- Embeddings worked as a development tool: they found candidate structure, reading examples gave a rule, and the rule (variants by name suffix) needs no model. Reports of near-duplicates outside groups, missing subjects and odd group members could help whoever builds a repo.
- Round 11 corrected the third review's advice on combining queries: similarity to a query, a query's yield and what a query adds beyond the others are different things, and neither score accounts for the third. An agent searching adaptively can, so PDT provides the primitive and no aggregation.
- The subject vote share measures agreement with the publisher's tags among tagged variables; untagged variables may differ, so it isn't a calibrated probability for them. It's good enough to order a reading list.
- The cross-survey results show feasibility on this pair of surveys, not a general accuracy.
