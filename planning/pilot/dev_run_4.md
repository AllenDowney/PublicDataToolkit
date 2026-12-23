# Development run 4 (prompts v4)

Task 97, 2026-12-23. The six development countries, rerun on the v4 pipeline described in [`v4_plan.md`](v4_plan.md): prompts v4, the stricter rules decided on 2026-12-23 ([`coding_rule.md`](coding_rule.md)), the day-month date check, `check_history`, and the period parameter (1970–2024 here). Same harness as run 3: Claude Code subagents, an extractor (Opus) and a blind verifier (Sonnet) per country, then each agent's claims checked by the other model. Results are in `pipeline/runs/dev4/`.

v4 changes the rules and the claim prompts together, so years and claims are reported separately, as the plan says.

## Years, against the benchmark

Raw, before adjudication. Report years 1971–2024.

| Country | Agent | Years right | Unknown | Wrong | Benchmark changes found | Extra changes | Run 3 (right) |
|---|---|---|---|---|---|---|---|
| Spain | both | 54 | 0 | 0 | 1 of 1, same year | 0 | 54 |
| Germany | both | 54 | 0 | 0 | 1 of 1, same year | 0 | 54 |
| France | both | 54 | 0 | 0 | none to find | 0 | 54 |
| Japan | both | 54 | 0 | 0 | none to find | 0 | 54 |
| Egypt | both | 54 | 0 | 0 | none to find | 0 | 54 |
| Senegal | extractor | 35 | 3 | 16 | 0 of 1 | 2 | 38 |
| Senegal | verifier | 38 | 0 | 16 | 0 of 1 | 1 | 35 |

Every year is the same as in run 3. Only Senegal's two agents swapped places: this time the extractor has 1970–72 unknown and the verifier has them restricted.

**Spain, the expected movement, didn't happen.** The plan said the stricter rule 12, which needs a source reading the general provision as ending the restriction, might move Spain's change from 1975 to 1976. Both agents kept 25 May 1975, by different routes:
- The extractor found the source rule 12 now asks for: a legal historian (Amich Elías, *Historia Contemporánea* 36) who reads the new Civil Code Art. 62 as ending the labour-contract authorization rule in 1975. It recorded 22 April 1976 (Law 16/1976) as the alternative if that reading is rejected.
- The verifier rested the change on the trade rule instead. Law 14/1975 rewrote the Commercial Code directly, so a married woman no longer needed her husband's authorization to trade. Under the trade decision (rule 1), that is the end of a husband's veto, with no implied repeal needed.

So the rule change was tested and the date held, through a cited reading and through a direct amendment.

**Senegal** is the disagreement with the benchmark anticipated in the coding rule. Both agents find Art. 154 of the Family Code let a husband oppose his wife's profession from 1 January 1973 until Law 89-01 (published 18 February 1989). The benchmark has no restriction from report year 1974. For 1970–72:
- The extractor says unknown. The 1960 ordinance referring most people to customary law names no customs (a 1961 order does), so under the rule 5 decision it isn't a statutory referral, and no source says what the customs or the received Civil Code provided.
- The verifier says restricted, on one thesis about the French Civil Code as applied in Senegal.

The original wording of Art. 154 still comes only from secondary sources, in both histories.

The extractor and verifier agree on every report year in five countries. In Senegal they differ only on 1971–73.

## Claims

140 claims (115 in run 3).

| Measure | Run 4 | Run 3 |
|---|---|---|
| Fully supported | 126 (90%) | 77 (67%) |
| Partly | 14 (10%) | 38 (33%) |
| Not supported | 0 | 0 |
| Claims per history, average | 11.7 | 9.6 |
| Starting statuses and changes citing at least one fully supported claim | 19 of 19 | 17 of 19 |
| Dates judged unsupported | 5 of 76 claims with dates | 7 of 73 |
| Effect or clause judged wrong | 4 | 2 |

The plan asked whether a higher share would come from establishing more or from stating less. It came from establishing more. Agents recorded more claims, each saying less, and every starting status and change now cites at least one fully supported claim. This is the "one fact per claim" change in the v4 prompts working as meant. Run 3 named it as the main lever on the 95% target, and run 4 moves from 67% to 90%.

The 14 partial verdicts:
- **Absence or continuity** (5): an article that says nothing about the wife's work, read as showing there is no restriction (Japan Art. 752, Spain Art. 70 and Workers' Statute Art. 7), or a consolidated text not shown to be the one in force at the end of 2024 (Spain's Commercial Code).
- **What the old text said** (4): a repeal is shown, but not the content of the repealed provision (Germany § 1358, Japan's Commercial Code Arts. 5–6 and Act 222, Japan Art. 14 item 3).
- **An inference beyond the quote** (5): for example, that working without consent costs maintenance (Egypt), or that a 1961 order listed the customs (Senegal).

Three of the four "effect wrong" verdicts are Japan's extractor reading Meiji Civil Code Art. 14, which ended in 1948, as a husband's veto on work. They don't touch any year in the period. The fourth is a Spanish claim citing a general repeal clause as ending the restriction, where rule 12 now needs a source; the history rests on other claims for that.

### Dates

The checker judged 5 dates not shown, against 7 in run 3. The new day-month check refused none during the run. It refuses only when the quote shows a different full date in the same year. When a quote shows only the year, or none, a full date passes on the year check. That leniency was chosen so as not to refuse good claims, and the 5 remaining cases fall in this gap:
- Egypt (3): a 1997 court session date and a news article's date, with only the year in the quote.
- Senegal: publication in the gazette taken as entry into force; the date note admits this was not verified.
- Spain: an in-force date drawn from a claim about another provision.

During the run, the year check refused 12 claims, which the agents then fixed (5 in run 3).

Passage dates are only warned about, by design. Senegal's extractor recorded 1972 as the passage year of the Family Code with no quote showing it, and the warning didn't stop it. This doesn't affect any status.

## The new checks in use

- **`check_history`:** 11 of the 12 agents ran it before submitting; the Japan verifier went straight to `submit_history`. All 12 histories were accepted on the first submission.
- **Period:** `runs/dev4/run.json` records 1970–2024. Scoring, comparison and finalizing use it.
- **Solar Hijri and hyphen normalization:** not triggered by the dev countries, as expected. They come into play in Afghanistan and Iran.

## Sources and fetching

- 142 fetch attempts: 111 returned text, 27 failed and 4 were empty. 88 documents archived (82 in run 3).
- Human checks stopped 18 attempts (9 in run 3). Légifrance, Pappers and Lexbase blocked every fetch, so France again rests on a law-commentary site, the Sénat archives and a private transcription of the 1985 law. Both French agents say so.
- The browser retry was used 8 times (4 in run 3). Japan's e-Gov site gave the Civil Code as in force on 31 December 2024.

## Effort

| | Extractors (Opus) | Verifiers (Sonnet) | Checkers |
|---|---|---|---|
| Tokens | 482,000 | 365,000 | 663,000 |
| Agent time | 47 minutes | 38 minutes | about 9 minutes |
| Per country, average | 80,000 tokens, 8 minutes | 61,000 tokens, 6 minutes | |

About 1.5 million tokens in all, slightly fewer than run 3's 1.6 million. Agent time is longer: the agents spent more time searching, and wall time was about 10 minutes for the research agents (the Senegal extractor took the longest, at 10 minutes). One checker misreported its count (10 yes for 11 stored); the figures here come from the stored verdicts.

## Open points

1. **Dates shown only as a year.** The day-month check could also refuse a full date when the quote shows only the year and the date note doesn't explain it. That would catch 4 of the 5 remaining unsupported dates. It needs a replay first, as in v4, so that good claims aren't refused.
2. **Absence claims.** Five of the 14 partial verdicts infer that no restriction exists from an article that says nothing about it. One option is to let an agent state an absence only in the history's explanation, not as a claim.
3. **Senegal 1970–72.** The two runs split the same way, with the agents' roles swapped. Under the rule 5 decision the extractor's "unknown" is the better-founded reading. The benchmark has restricted.
4. **Next, per the plan:** the rule-tuned rerun of Bolivia, Morocco, Indonesia and Brazil, labeled "rule-tuned, not held out", then the phase 4 design.
