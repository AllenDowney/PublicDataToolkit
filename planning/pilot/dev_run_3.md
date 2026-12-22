# Development run 3 (prompts v3)

Task 97, 2026-12-22. The six development countries, rerun after the changes proposed in [`dev_run_2.md`](dev_run_2.md) (commit 3962830) and Allen's decision on statutory referral ([`coding_rule.md`](coding_rule.md), rule 5). Same harness as run 2: Claude Code subagents, an extractor (Opus) and a blind verifier (Sonnet) per country, then each agent's claims checked by the other model. Results are in `pipeline/runs/dev3/`.

## Against the benchmark

Raw, before adjudication. Report years 1971–2024.

| Country | Agent | Years right | Unknown | Wrong | Benchmark changes found | Extra changes | Run 2 (right) |
|---|---|---|---|---|---|---|---|
| Spain | both | 54 | 0 | 0 | 1 of 1, same year | 0 | 54 |
| Germany | both | 54 | 0 | 0 | 1 of 1, same year | 0 | 54 |
| France | both | 54 | 0 | 0 | none to find | 0 | 54 |
| Japan | both | 54 | 0 | 0 | none to find | 0 | 54 |
| Egypt | extractor | 54 | 0 | 0 | none to find | 0 | 45 |
| Egypt | verifier | 54 | 0 | 0 | none to find | 0 | 39 |
| Senegal | extractor | 38 | 0 | 16 | 0 of 1 | 1 | 35 |
| Senegal | verifier | 35 | 3 | 16 | 0 of 1 | 2 | 35 |

The extractor and the verifier agree on every report year in five countries (Egypt included, up from 40 of 55); in Senegal they differ only on 1971–73, where the verifier has unknown.

**Egypt** is settled by the statutory-referral rule: both agents code the Hanafi rule (a wife who works against her husband's prohibition loses maintenance) as written law through Art. 280 of Decree-Law 78/1931, and Law 100/1985 as keeping a restriction (the husband may ask her to stop work "contrary to the interest of the family", with loss of maintenance). Both note a competing reading of the 1985 text, and both rest the pre-1985 Hanafi rule on secondary sources.

**Senegal** remains the disagreement anticipated in the coding rule: both agents find Art. 154 of the Family Code (in force 1 January 1973) let a husband object to his wife's profession until Law 89-01 of 1989; the benchmark has no restriction from report year 1974. Both agents' wording of the original Art. 154 still comes only from secondary sources (law lecture notes, a thesis). New in this run, the extractor coded 1970–72 restricted under the received French Civil Code (Art. 223, 1942 wording), which agrees with the benchmark for those years; its text comes from the code as applied in Chad, and the agent flags that rule 7 might point to customary or Muslim law for the majority instead.

## Claims

115 claims, of which 10 were corrected in place with the new `correct_claim` command.

| Verdict | Run 3 | Run 2 |
|---|---|---|
| Supports the claim | 77 (67%) | 78 (68%) |
| Partly | 38 (33%) | 36 (32%) |
| Doesn't support it | 0 | 0 |
| Dates judged unsupported | 7 of 73 claims with dates | 18 of 71 |
| Effect or clause judged wrong | 2 | 6 |

The code checks did what they were for: unsupported dates fell from 18 to 7, and the record_claim check refused 5 dates while the agents worked. The remaining 7 pass the year check but the checker found the day or month not shown.

The share fully supported didn't move, because the reasons for "partly" changed. Almost none are now about dates. Most are claims whose one-sentence summary goes beyond the quote:
- **What a repeal removed.** The quote shows that an article was deleted or amended, and the claim also states what the old article said (Japan's 1947 deletions, Senegal's Art. 154 repeal, Spain's Commercial Code amendments).
- **Continuity.** The current text is undated or unofficial, so "unchanged to 2024" is an inference (Germany, Egypt). The v3 check prompt now says so explicitly, which makes checkers stricter here than in run 2.
- **Absence.** "No restriction" inferred from a provision that says nothing about the wife's work (Japan's constitution, France's head-of-family clause).

These are scoping problems, not invented evidence: in both runs no claim was judged unsupported. The fix is in how a claim is cut: one fact per claim, with the "what the old text said" and "unchanged since" facts recorded as separate claims with their own quotes, or left to the history's explanation.

## Sources and fetching

- 106 documents fetched, 127 fetch attempts in all. Human checks stopped 9 attempts (Légifrance again, among others).
- The new browser retry for pages built with JavaScript worked: Japan's e-Gov law site returned text in this run (4 documents).
- France still rests on a law-commentary site and a private transcription of the 1985 law; Légifrance is the one official source we can't reach.

## Effort

| | Extractors (Opus) | Verifiers (Sonnet) | Checkers |
|---|---|---|---|
| Tokens | 553,000 | 432,000 | 615,000 |
| Agent time | 32 minutes | 20 minutes | about 7 minutes |
| Per country, average | 92,000 tokens, 5 minutes | 72,000 tokens, 3.5 minutes | |

About 1.6 million tokens in all, slightly fewer than run 2. Wall time about 15 minutes for the research agents (the Senegal extractor, 8 minutes, was the longest), then about a minute for the checks.

## Open points

Allen chose to freeze at v3.1 and move to the held-out countries; points 1 and 2 are left for a later version.

1. **Claim scoping (not done).** Tell the agents that `supports` must state only what the quote shows, and that facts about an earlier text or about continuity need their own claims. This is the main lever on the 95% target.
2. **Day and month (not done).** Extend the date check: when a quote shows a full date, the recorded day and month must match it. Cheap, and it would catch most of the 7 remaining unsupported dates.
3. **Implied repeal (rule).** Spain's extractor noted that Law 14/1975 didn't expressly repeal the labour-law authorization rule; Law 16/1976 (22 April 1976) did. Both agents coded the 1975 date, which matches the benchmark. Decided (Allen, 2026-12-22): a general provision that makes the restriction inapplicable ends it, without an express repeal. Added as rule 12 of the coding rule and in prompts v3.1, which differ from v3 only by that sentence.
4. **Senegal 1970–72 (rule 6 and 7).** Whether the received French Civil Code or customary law governed the majority before the Family Code. The benchmark treats it as restricted; one agent agrees, one says unknown.
