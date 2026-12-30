# Embedding search for survey variables: what we did after your review

An update for the reviewer of rounds 1 to 8 (2026-12-29). The full design and every round's findings are in [`embeddings_design.md`](embeddings_design.md); this note covers only what's new since your review, and ends with questions for you.

## What we did with your advice

You advised building an experimental `similar` filter now, without a larger benchmark, and then looking at question families, follow-up questions and cross-survey matching. We did those in that order, plus the two cheap checks you suggested. We didn't do the things you advised against for now (model choice, geometry, a benchmark, hybrid search, central builds).

## The `similar` filter

`pdt search` has a `similar` filter key that selects the N variables (default 50), among those the other keys select, most similar to a phrase. Its results are labeled `approximate`. A separate option, `--order-similar PHRASE`, sorts any result by similarity without dropping anything, so the result keeps its label: the Religion subject ordered by "life after death" is still `complete` (405 variables).

- Model bge-small-en-v1.5 on the CPU; raw normalized vectors; brute-force search.
- An optional extra of the library (`pip install 'pdt[embed]'`), so the base library doesn't need PyTorch. Without it, a `similar` search prints a one-line error.
- `pdt embed REPO` builds the vectors into the user's cache, keyed by a hash of each variable's text, so a record whose text changes is embedded again and nothing is written into the dataset repository. The vectors are derived from the publisher's text; whether they can be published is still open.
- On the laptop, embedding the GSS's 6,943 variables takes three to four minutes; a search takes about five seconds, mostly loading the model.
- It's described in the standard as experimental, and not yet in the instructions agents read (SKILL.md).

## Question families outside batteries

A report for pdt-gss of round 7's 578 groups of near-duplicates (similarity 0.94 or more, not in a shared battery; 1,940 variables), each pair classified by rules fixed before reading: slots in a loop or roster (121 groups, 614 variables), versions (72, 188), identical question text (62, 150), other (323, 988).

The battery rule in pdt-gss groups only lettered items under an identical stem, so loops, rosters and versions fall outside it by construction. The report is a reading list: what pdt-gss could adopt from it are name rules (numbered names asked in the same waves; version suffixes), which don't need embeddings. Embeddings served to find the candidates.

## Follow-up questions and the module name

Your third kind of miss, missing context, was the follow-ups: `agerborn` ("How old were you when this occurred?") follows the born-again question, and nothing in its own text says religion. Allen decided:

- pdt-gss now builds module groups from NORC's survey modules, which its records had carried only in an extension: 97 groups. `agerborn` is in "Spirituality and Religion". A follow-up can now be reached by topic through its module.
- No link from a follow-up to its antecedent yet; the gap is noted in the standard.
- pdt-gss also builds `variants` groups by a name rule, from the version suffixes the families report found (`bible`, `biblenv`, `biblev`, `bibley`): 96 groups, with two pairs excluded by hand because the suffix there doesn't mark a version.
- The embedded text gets the module name, after a check that it helps the follow-ups without hurting the rest.

The check (round 9): template C plus a line "Module: ..." against template C, on the specific queries from round 6, with what to read fixed beforehand.

| Variable | Module | Rank, C | Rank, C + module |
|---|---|---|---|
| `agerborn` | Spirituality and Religion | 287 | 13 |
| `numrborn` | Spirituality and Religion | 119 | 4 |
| `relmhsp1` | Mental Health | 713 | 558 |
| `cesd2` | ESS Health | 1,657 | 1,660 |

The follow-ups move up when their module's name names the topic; `cesd2`'s doesn't, so it doesn't move. Recall overall barely changes (religion 0.19/0.44/0.90 at 100/200/500 before and 0.17/0.46/0.91 after; mental health 0.65/0.87/0.96 and 0.66/0.86/0.97), except that mental health with the specific queries alone drops from 0.61 to 0.56 at 100. The hits that move down most are in modules with off-topic names (`bmitzvah` in "Jewish Identity", 527 to 807). The module line doesn't pull whole modules into the top. We judged that small enough and put the module line into the library's text.

## GSS against ANES

Round 10 matched every variable of the ANES cumulative data file (1,028 with question text) against the 6,943 GSS variables, document to document, template C on both sides. Before computing any similarity, we wrote down the expected GSS counterpart for 33 ANES variables: 18 have one, 15 have none.

- 12 of the 18 have their counterpart first among all GSS variables, including party ID, liberal-conservative, death penalty, church attendance, the Bible and the liberal and conservative thermometers. Most of the others lose first place to another version of the same GSS question (`hlpminr` ahead of `helpblk`, `cappun` ahead of `capfirm`). The worst is age, 39th, behind the ages of household members.
- The best similarity doesn't tell whether a counterpart exists. Items with none score 0.77 to 0.87 (median 0.82), items with one 0.74 to 0.99 (median 0.86). Items with none match by format: every ANES thermometer finds the GSS thermometers, whatever the group.
- Over the whole file, the pairs at 0.90 or more (46) are nearly all the same question, often across very different wording. From 0.85 to 0.90, same questions mix with near misses: the president's position on the liberal-conservative scale matches the respondent's own; torture matches the death penalty. The model doesn't separate whose position is asked, or what a favor-or-oppose question is about from its format.

So for harmonizing two surveys, embeddings give a good candidate list and don't decide a match. A person, or an agent reading the records, would confirm each pair.

## The two checks

Combining queries by best rank (round 11). You suggested taking each query's top results separately rather than the highest similarity to any query. We scored each variable by its best rank under any one query, which interleaves the queries' results:

| Topic | Score | R@100 | R@200 | Median rank of hits |
|---|---|---|---|---|
| religion | highest similarity | 0.19 | 0.45 | 222 |
| religion | best rank | 0.22 | 0.43 | 229 |
| mental health | highest similarity | 0.61 | 0.87 | 84 |
| mental health | best rank | 0.44 | 0.65 | 146 |

Best rank brings back the religion items that no query named (`ancestrs` from 2,789 to 753, `nirvana` from 1,935 to 864), but costs mental health a lot: every query gets an equal share of the top, so the two queries that found few hits fill as many places as depression and anxiety. Neither score is better in general. An agent reading each query's results, as in round 8, gets the benefit of the second without its cost, because it can move past a weak query's results.

Subject suggestions without near-duplicates. You expected versions to inflate round 7's 95%. Leaving out each variable's family (its near-duplicate group, its variants group, names with the same stem) as well as its battery lowers accuracy by about 0.04 in each band: 0.95 to 0.94 above 80% of the votes, 0.82 to 0.78 at 60% to 80%, 0.73 to 0.69 overall. Families are common (2,535 of 5,632 tagged variables have one among their ten nearest), but they inflated the numbers only a little; the vote share still works as a measure of confidence.

## Where it stands

All the steps from your review are done. The filter exists and is experimental. Two dataset-side changes came out of the exploration (module groups and variants groups in pdt-gss), and neither needs embeddings. We haven't decided whether the work goes further.

## Questions for you

1. Should the `similar` filter go into the instructions agents read now, and if so, with what advice? Round 8's agents used it well with one line and no advice; the risk we see is an agent claiming completeness for an answer that rests on a ranked list.
2. The module line helps only where a dataset has modules with topical names. Most of our other repositories have sections or nothing. Is there a general version of "add the context the item's own text lacks" that you'd try, short of an antecedent link?
3. For cross-survey matching, with no usable threshold: is a candidate list with confirmation by an agent the right shape, and how would you measure it without a hand-built crosswalk?
4. Does round 11 change your advice on combining queries? Is there a combination between the two scores that you'd expect to keep both benefits, or is that the agent's job?
5. What would you want to see before the filter stops being experimental?
