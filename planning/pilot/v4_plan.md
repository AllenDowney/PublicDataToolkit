# Pipeline v4: changes before the extension

Task 97, 2026-12-23. The frozen v3.1 pipeline ran on the held-out countries ([`held_out_run_1.md`](held_out_run_1.md)), and its disagreements were adjudicated ([`adjudication_1.md`](adjudication_1.md)). Allen chose v4 next, then the extension: phase 4 of the plan, 1900–1969 for all 24 countries.

This document lists what v4 changes and why. v4 is tested on the six dev countries, as v3 was, before it runs on anything else. The held-out results stand as the v3.1 results and are not rerun.

## Changes

### Rules (prompt only)

The coding rule given to the agents (`prompts/rule_v4.md`) adds Allen's decisions of 2026-12-23:

| Rule | Change | Case that raised it |
|---|---|---|
| 1 | A husband's authorization to trade is a husband's veto | Bolivia, Morocco |
| 5 | A referral must be a statute naming the doctrine; jurisdiction plus a circular isn't one | Indonesia |
| 12 | Implied repeal needs a source that reads the general provision as ending the restriction | Brazil |
| 5 | A referral lapses with its instrument unless a text keeps the existing law in force; otherwise the gap is unknown | Afghanistan 1974–77 |

The checking note on dates in rule 11 is for scoring, not for the agents, so it is left out.

### Claims (prompt and checks)

1. **Claim scoping.** This was dev run 3's point 1 and the main reason claims were judged "partly".
   - `supports` states only what the quote shows.
   - What an earlier text said, that a provision continued unchanged, and that a restriction is absent are each separate claims with their own quotes, or are left to the history's explanation.
   - The check prompt asks the same.
2. **Day and month.** This was dev run 3's point 2. When a claim records a full date, and its quote shows one or more full dates in that year, the recorded date must match one of them.
   - This is checked per field, for `in_force_date` and `promulgation_date`. `passage_date` isn't checked, because it often differs from the dates a gazette quote shows.
   - A date note that explains how the recorded date follows (for example, 30 days after publication) exempts it. A bare "see C005" doesn't.
   - Quotes that show no full date in that year aren't checked.
   - The pass criterion is the replay: under 2% of previously accepted claims refused.
   - **Result (built).** The replay of the 470 dev3 and ho1 claims refused none (0%).
     - 119 claims recorded a full date that their quote also showed in that year.
     - In 114 the dates matched; in 5 the date note explained the difference.
     - So the check catches contradictions, not dates the quote doesn't show.
     - Dev run 3's 7 unsupported dates were of that second kind, and remain a matter for the checker.
3. **Repeal dates in the context.** This comes from Morocco, where the agents cited an article repealed the year before. The check prompt asks the checker to report any repeal or amendment date it sees in the context that falls inside the span a claim is used for. A stronger "show it was in force" requirement was considered and dropped: it can't be checked in code, and a consolidated-text quote would satisfy it without showing anything about the span.
4. **Decrees and edicts.** This comes from Afghanistan, where neither agent coded the Taliban edicts of 1996. The prompt says to look for decrees, edicts and published guidelines from whoever governed the main business city, not only codes and statutes.

### Tools

5. **Solar Hijri years** (built). The years check reads Iranian solar years (13xx or 14xx marked ش, ه‍.ش or "SH", and unmarked years in Persian documents) as Gregorian +621/622. The prompt says recorded dates are Gregorian.
6. **Hyphenation** (built). The quote check joins words that the extracted text broke across a line with a hyphen ("re-\nstriction") before matching. This comes from Belgium's verifier.
7. **Validate before submitting.** (Already built.) A new `check_history` command runs every history check without submitting, so a placeholder submission is no longer needed. DR Congo's extractor made one.
8. **The period is a parameter** (built; ho1 and dev3 rescore identically). The extension codes 1900–1969, which v3.1 can't, because 1970 and 2024 are fixed in the schema and checks. In v4:
   - the period is set per run (`--period 1900-1969`);
   - the history fields become `status_at_start` and `status_at_end`;
   - one function, `load_history()`, reads both the old and the new field names. history, score, adjudicate and cli all use it, and a test loads every dev3 and ho1 history through it;
   - the years fixed in `score.py`, `compare()` and `run.py` come from the period.

### Not changed

- **Models, budgets and the two-agent design.** These stay as they are, so v4 can be compared with v3.1.
- **The notes field** stays unchecked. One garbled sentence in 36 histories doesn't justify a check.
- **Unmarked Persian years** aren't read as Solar Hijri. Only marked ones are (ش, ه.ش, SH), so a bare 13xx year can't pass wrongly.
- **No word-list check on `supports`** (for example refusing "unchanged since"). It would be easy to game, so claim scoping stays a prompt and check-prompt change, measured as below.

## Testing

- **Offline.** Each check gets a test that passes and one that is refused: the day-month match, Solar Hijri, the hyphenation join, `check_history`, a 1900–1969 history, and loading every old history.
- **Replay.** The ho1 and dev3 claims are replayed under the v4 checks. That shows what would now be refused, so a check that refuses good claims is caught before a live run. The replay runs only the checks; it calls no agent.
- **Dev run 4.** All six dev countries, 1970–2024, compared with dev run 3. Claims and years are reported separately, because v4 changes the rules and the claim prompts together:
  - **Claims:** the share fully supported, claims per history, and the share of changes and starting statuses that cite at least one fully supported claim. The last two show whether a higher share comes from establishing more or from stating less.
  - **Years right:** any change is attributed to a rule or to the pipeline. The expected movement is written down before the run. Spain is the one dev case a new rule touches: its 1975 change rests on rule 12 (Law 14/1975). If the agents find no source reading that law as ending the authorization rule, the stricter rule 12 moves the change to 1976 (Law 16/1976), one report year from the benchmark. That would be a rule effect, not a regression. Rule 1 (trade) and rule 5 (naming the doctrine) touch no dev country as far as dev run 3 shows.
- **Rule-tuned check.** Bolivia, Morocco, Indonesia and Brazil, the held-out countries the new rules came from, are rerun under v4. They are labeled "rule-tuned, not held out": they show the rules work as meant, not that v4 generalizes. No held-out set remains clean for v4. That is said in any report on it.

## Phase 4

Phase 4 runs on 1900–1969 for the 24 countries. It needs its own short design first: the benchmark doesn't cover those years, so accuracy comes from the sampled human review. That design must settle:
- **The seam.** A 1900–1969 history's status on 31 December 1969 must equal the 1970–2024 history's status on 1 January 1970. It is reported per country, and a mismatch is investigated, since v4's rules can differ from v3.1's.
- **Colonies and changes of sovereignty.** What "the main business city" and rules 6 and 7 mean before independence (DR Congo, Indonesia, Botswana, Senegal, Morocco), and when a city's name or state changed.
- **Lapsed referrals.** Decided (Allen, 2026-12-23): a referral ends with its instrument unless a text keeps the existing law in force. Phase 4 has many more constitutional breaks, so the agents are told to look for such texts.

## Review

A cold review (Sonnet, 2026-12-23) found ten points.

**Taken:**
1. **Rules and claims change together** in this version. Dev run 4 reports them separately, and the expected movement is written down first (Spain).
2. **No clean held-out set remains.** A labeled rule-tuned check is added.
3. **Afghanistan 1974–77 had no fix.** Allen decided it: a referral lapses with its instrument. It is now in rule 5.
4. **Claim scoping could raise the share by saying less.** Two measures are added to catch that. A word-list check was not taken.
5. **The day-month check could refuse good claims.** It is now checked per field, passage dates are only warned, and the replay has a pass criterion.
6. **The "in force" requirement was untestable.** It is replaced by a check-prompt line on repeal dates.
7. **Field names.** One loader for old and new names, a test on every old history, and the fixed years removed.
8. **The seam and colonies.** Listed for phase 4.
10. **Hyphen joining could break compounds.** Hyphens inside words are now dropped on both sides, so "re-election" and "reelection" match. Unmarked Persian years aren't read.

**Not taken:**
9. **A `--dry-run` flag in place of `check_history`.** The two are equivalent, and the separate command was already built and is clearer in the brief.
