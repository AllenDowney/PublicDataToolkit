# Development run 2 (prompts v2)

Task 97, 2026-12-22. The six development countries, run with the pipeline in [`pipeline/`](pipeline/README.md) as Claude Code subagents: for each country an extractor (Opus) and a blind verifier working from primary texts (Sonnet), then each agent's claims checked by the other model. Results are in `pipeline/runs/dev2/`; run `dev1` was a first test on Spain with prompts v1.

## Against the benchmark

Raw, before any adjudication. Report years 1971–2024.

| Country | Agent | Years right | Unknown | Wrong | Benchmark changes found | Extra changes |
|---|---|---|---|---|---|---|
| Spain | extractor | 54 | 0 | 0 | 1 of 1, same year | 0 |
| Spain | verifier | 54 | 0 | 0 | 1 of 1, same year | 0 |
| Germany | extractor | 54 | 0 | 0 | 1 of 1, same year | 0 |
| Germany | verifier | 54 | 0 | 0 | 1 of 1, same year | 0 |
| France | both | 54 | 0 | 0 | none to find | 0 |
| Japan | both | 54 | 0 | 0 | none to find | 0 |
| Senegal | extractor | 35 | 3 | 16 | 0 of 1 | 2 |
| Senegal | verifier | 35 | 3 | 16 | 0 of 1 | 2 |
| Egypt | extractor | 45 | 0 | 9 | none to find | 1 |
| Egypt | verifier | 39 | 15 | 0 | none to find | 1 |

The extractor and the verifier agree on every report year in five countries; in Egypt they agree on 40 of 55.

**Spain and Germany.** Both agents date the change to the entry into force of the reform (Spain 25 May 1975, Germany 1 July 1977), and the 1 October conversion puts both in the benchmark's report year. Germany confirms rule 2 of the coding rule: both agents coded the "compatible with her duties in marriage and family" condition as a restriction until 1977, as the benchmark does. The closed-book probe had both models wrong here.

**Senegal: the disagreement listed in advance.** Both agents, independently, find that the Family Code (in force 1 January 1973) let a husband object to his wife's separate profession (Art. 154) until Law 89-01 of 17 January 1989 repealed it. The benchmark has no restriction from report year 1974, citing Art. 371. That is the anticipated disagreement in [`coding_rule.md`](coding_rule.md), now found by both agents; the wording of the original Art. 154 comes only through secondary sources (law lecture notes, a commentary), so adjudication needs the 1972 text. Both agents coded 1970–72 as unknown: they found no written rule reaching the majority before the code, and couldn't fetch the Civil Code as applied in Senegal.

**Egypt: a definitional case not yet in the rule.** The benchmark has Egypt restricted throughout. The extractor codes 1970–79 as not restricted: Law 25/1920 Art. 1 said nothing about a wife's work, and Decree-Law 78/1931 Art. 280 only directed courts to apply the dominant Hanafi opinions where statutes were silent, which rule 5 excludes as uncodified. It codes the restriction from Decree-Law 44/1979 (21 June 1979), the first statute to write the husband's objection, re-enacted by Law 100/1985. The verifier codes 1970 unknown and the restriction from 1985. The question for the rule is whether a statute that sends courts to a named body of religious doctrine makes that doctrine written law.

## Claims

114 claims; the other model judged each against the archived text around its quote.

| Verdict | Claims |
|---|---|
| Supports the claim | 78 (68%) |
| Partly | 36 (32%) |
| Doesn't support it | 0 |

Effect or rule clause judged wrong: 6. Dates judged unsupported: 18 of the 71 claims that recorded dates.

Almost every "partly" is one of three things:
- **Dates not shown by the quote.** Agents attach a law's dates to every claim about it, and sometimes dates from memory. Prompts v2 asked them to record only dates the quote shows; they still often didn't.
- **Continuity asserted, not shown.** "Unchanged through 2024" from the current text of one article.
- **Bill text for enacted text.** Where the official site (Légifrance) blocked the fetch, agents quoted a bill and assumed it was enacted unchanged.

Against the pilot's accuracy threshold (95% of sampled claims supported), 68% would fail, so this is the main thing to fix before freezing. Most of it can be enforced in code.

## Sources and fetching

- No fetch of a blocked site was attempted, and no claim cited a flagged document.
- Official sites that demanded a human check: Légifrance (France), eastlaws (Egypt), cairn.info, dejure.org, persee.fr. The fetch layer stops at these, as designed. France's history rests largely on one commentary site and the Senate's bill texts.
- Japan's e-Gov law site returned pages with no text (it needs JavaScript).

## Effort

Twelve research agents and twelve checkers.

| | Extractors (Opus) | Verifiers (Sonnet) |
|---|---|---|
| Tokens | 623,000 | 427,000 |
| Agent time | 35 minutes | 20 minutes |
| Per country, average | 104,000 tokens, 6 minutes | 71,000 tokens, 3 minutes |

The checkers used about 650,000 tokens more. All agents ran in parallel; the whole run took about 25 minutes of wall time.

## Changes for prompts v3, before freezing

Enforced in code:
1. A recorded date must be shown: its year must appear in the claim's quote, or the date note must name, by id, a claim whose quote shows it.
2. A claim's effect and rule clause must agree (no "restricts" with "obedience_clause_no_effect" or "same_for_both_spouses").
3. A command to correct a recorded claim (agents twice recorded wrong cross-references they couldn't fix).
4. Check packs of 5 claims, not 8 (two checkers couldn't read a part in one go).

In the prompts:
5. Continuity: a period that lasts to 2024 needs a quote from the current consolidated text, or the status is left as it is but marked in the notes as unverified after the last text found.
6. Bill text: a bill is evidence of what was proposed; to code the enacted law, find the enacted text or a source that says it passed unchanged.

And a decision for the rule (Allen): whether a statutory referral to religious doctrine counts as written law (Egypt; it would also decide Afghanistan before 2021, a held-out country).
