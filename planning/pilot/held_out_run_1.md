# Held-out run 1

Task 97, 2026-12-22. The frozen pipeline was run once on the 18 held-out countries. It was frozen at commit 46511c9, with prompts v3.1, recorded in [`pipeline/wblpilot/FROZEN`](pipeline/wblpilot/FROZEN). The harness is the same as in [`dev_run_3.md`](dev_run_3.md). For each country, an extractor (Opus) and a blind verifier (Sonnet) ran as Claude Code subagents. Then each agent's claims were checked by the other model. Results are in `pipeline/runs/ho1/`.

Nothing in the code, prompts or rule changed during the run. The problems found while it ran are listed under "Problems found", for a later version.

## Against the thresholds

The thresholds were fixed before phase 1, in [`../progress_datasets.md`](../progress_datasets.md) ("Analysis plan and thresholds"). These figures are raw: no blind adjudication has been done.

| Measure | Pass | Fail | Extractor | Verifier |
|---|---|---|---|---|
| Country-year agreement, raw | ≥ 95% | < 90% | 899 of 972 (92.5%) | 887 of 972 (91.3%) |
| Benchmark changes found within one year | ≥ 12 of 14, both reversals included | ≤ 10 of 14 | 9 of 14 (95% interval 39–84%), one reversal | 9 of 14, one reversal |
| Claims whose quote fully supports them | ≥ 95% | < 90% | 255 of 355 for the two agents together (72%, interval 67–76%) | |

**Country-year agreement** falls between pass and fail on the raw figures. Afghanistan accounts for 52 of the extractor's 73 wrong years, and 52 of the verifier's 85 years that are wrong or unknown. Without it, agreement is 97.7% for the extractor and 96.4% for the verifier.

**Recall** is the measure after adjudication removes benchmark errors. The raw 9 of 14 is not the measure the threshold applies to. Of the five changes missed, two are disagreements anticipated in the coding rule: Switzerland's date and Afghanistan. Three are to adjudicate: Belgium, Indonesia, and one of Bolivia's two changes for each agent.

**Claims** fail if "partly" counts as unsupported. No claim was judged unsupported. As in the dev runs, "partly" mostly means the claim's sentence says more than its quote (see "Claims"). These verdicts come from a model checking every claim, not from the sampled human review that the threshold calls for.

## Against the benchmark

The table counts report years 1971–2024 (54 per country). "Changes" means the benchmark's changes found within one report year, with the number found in the same year in brackets.

| Country | Extractor right | Verifier right | Agents agree | Changes found (same year) | Note |
|---|---|---|---|---|---|
| Botswana | 54 | 54 | 55 of 55 | 1 of 1 (1) | |
| Chile | 54 | 54 | 55 of 55 | 1 of 1 (1) | |
| Mexico | 54 | 54 | 55 of 55 | 1 of 1 (1) | |
| Philippines | 54 | 54 | 55 of 55 | 1 of 1 (1) | |
| United Kingdom | 54 | 54 | 55 of 55 | none to find | |
| India | 54 | 54 | 55 of 55 | none to find | |
| China | 54 | 54 | 55 of 55 | none to find | |
| Russia | 54 | 54 | 55 of 55 | none to find | |
| Iran | 54 | 54 | 55 of 55 | none to find | restricted throughout, as in the benchmark |
| Brazil | 53 | 53 | 55 of 55 | 1 of 1 (0) | date offset |
| DR Congo | 53 | 53 | 55 of 55 | 1 of 1 (0) | date offset |
| Morocco | 53 | 53 | 55 of 55 | 1 of 1 (0) | date offset |
| Türkiye | 53 | 53 | 55 of 55 | 1 of 1 (0) | date offset |
| Switzerland | 51 | 51 | 55 of 55 | 0 of 1 | anticipated: entry into force |
| Indonesia | 50 | 50 | 55 of 55 | 0 of 1 | to adjudicate: majority's law |
| Belgium | 47 | 47 | 55 of 55 | 0 of 1 | to adjudicate: the 1958 law |
| Bolivia | 51 | 39 | 40 of 55 | 1 of 2 (1) for each agent | to adjudicate |
| Afghanistan | 2 | 2 | 48 of 55 | 0 of 1 | anticipated: statutory referral |

The two agents agree on every report year in 16 of the 18 countries. Where both were wrong, they were wrong the same way, from the same reading of the same texts. So the verifier's agreement is not independent evidence for those years.

### The disagreements, with my preliminary reading

This is my reading, not the blind adjudication of phase 3. The benchmark's legal basis is quoted from the panel file; I read it only after the run was scored.

- **Date offsets (Brazil, Türkiye, Morocco, DR Congo).** Each agent found the right law, and the gap is which date counts.
  - **Türkiye.** The benchmark's report year matches the Constitutional Court's decision (29 November 1990). The agents date the change from its publication in the Official Gazette (2 July 1992).
  - **Morocco.** The benchmark matches the dahir of 1 August 1996. The agents use the date the Bulletin Officiel published it, 3 October 1996, two days past the 1 October cutoff.
  - **Brazil.** The benchmark cites Lei 7.855 of 24 October 1989. The verifier used the provisional measure the law converted (MP 89, 25 September 1989). The extractor applied rule 12 to the 1988 Constitution. Both dates fall one report year early.
  - **DR Congo.** Both agents give Loi 16/008 of 15 July 2016, which converts to report year 2017; the benchmark has 2018. The reason is not yet known.

  The coding rule says the change counts from entry into force. In Türkiye and Morocco, the agents' dates look like the right reading of that rule.
- **Switzerland.** Both agents give 1 January 1988, the date of entry into force, as the coding rule anticipated. The benchmark has report year 1986.
- **Afghanistan (both agents, 1971–2022).**
  - **The agents.** Both code Civil Code Art. 122 (1977) as disobedience with a legal consequence: a wife who leaves the home without permission loses maintenance. They base this on the Max Planck Manual's reading that the article covers working outside the home. For the years before 1977, the extractor uses the 1964 Constitution's referral to Hanafi law, and the verifier codes them unknown.
  - **The benchmark** codes no restriction until the Taliban's guidelines of December 2021, citing the Commercial Law, Art. 4. It never treats Art. 122 as a restriction.
  - **The cause.** This is the consequence of the statutory-referral addition to rule 5. That addition replaced rule 5's original reading of Afghanistan, and coding_rule.md flagged this outcome before the run. The 2023 reversal can't be found when the status is already restricted.
  - **The extractor's doubt.** It also flagged 2009–2021 as possibly disputed: the 2009 law on violence against women makes it a crime to prevent a woman from working.
- **Belgium, 1971–77.** Both agents read the 1958 law (former Civil Code Art. 215) as treating the spouses alike: each may work without the other's consent, and either may go to court if the other's work causes serious harm. The benchmark cites the same law (Arts. 215 and 226 quinquies) as a restriction until the 1976 reform. It is to settle from the 1958 text whether the court recourse belonged to the husband alone. If it did, the agents misread it.
- **Indonesia, 1971–74.** The benchmark cites the colonial Civil Code, Art. 113. Both agents hold that the Civil Code bound only Europeans and Chinese, so the majority's law was uncodified Islamic and adat law (rules 5 and 7). They add that a 1963 Supreme Court circular (SEMA 3/1963) declared the authorization articles inapplicable. This is a definitional difference, unless a statutory referral to Shafi'i doctrine is found.
- **Bolivia.**
  - **The extractor** coded 1970–73 as restricted under the 1834 Commercial Code, Art. 3: a married woman could trade only with her husband's authorization by public deed. The benchmark has no restriction for those years, citing the 1830 Civil Code. The benchmark may have left out the Commercial Code, or "pursue a trade" may not have been read to cover it. Because the status was already restricted, the extractor has no change in 1974.
  - **The verifier** found the 1973 Family Code, Art. 99, in the same report year as the benchmark. It then ends the restriction in 2003, citing Constitutional Tribunal ruling 0058/2003 as striking down Art. 99, para. 2. The benchmark keeps the restriction until Ley 603. The ruling's text decides this.

Against the closed-book probe ([`probe_results.md`](probe_results.md)): from memory, the models placed 7 of the 14 held-out changes in the right year and got 84–87% of country-years right. Retrieval raised country-year agreement by about 5 to 8 points.
- **Changes the probe got right** (Chile, Mexico, Botswana, DR Congo, Türkiye): the pipeline found all five within one year.
- **Changes the probe got wrong** (Switzerland, Bolivia, Afghanistan, Philippines, Brazil, Indonesia, Morocco, Belgium): it fixed the Philippines, Brazil, Morocco and one of Bolivia's changes. The rest are mostly differences of definition or date convention, which retrieval doesn't change.

## Claims

355 claims; 36 of them were corrected in place with `correct_claim`.

| Verdict | Held-out run | Dev run 3 |
|---|---|---|
| Supports the claim | 255 (72%) | 77 (67%) |
| Partly | 100 (28%) | 38 (33%) |
| Doesn't support it | 0 | 0 |
| Dates judged unsupported | 19 of 221 claims with dates | 7 of 73 |
| Effect or clause judged wrong | 11 | 2 |

The partial verdicts are of the kinds seen in dev run 3:
- **What a repealed text said.** The claim states the old article's wording, but the quote shows only that it was repealed.
- **Continuity.** "Unchanged to 2024" is inferred from an undated or unofficial text.
- **Absence.** "No restriction" is inferred from a provision that doesn't address the question.

The lowest shares were for:
- Afghanistan's extractor: 4 of 13 fully supported. Its claims combine the statute, the commentary and the inference.
- India's extractor: 5 of 12.
- DR Congo's extractor: 9 of 15.

The two fixes proposed in dev run 3 were deliberately left out of the frozen version: claim scoping, and checking the day and month. Both are still the main lever on this measure.

## Sources and fetching

- **Attempts.** 435 fetch attempts, 323 of them successful. 251 documents were archived.
- **Human checks: 43 attempts stopped.** juristeca.com (5), Studocu (3), and two each for pasal.id, indiankanoon.org, the Philippine Official Gazette, garant.ru and several Chilean law sites. The agents found another route in each case.
- **Connection failures: 33.** Most were government sites in Botswana (e-laws.botswanalaws.com), DR Congo (leganet.cd), China (moj.gov.cn), Mexico and Bolivia.
- **Browser retry for pages built with JavaScript.** It was used 5 times.
- **Benchmark leaks.** No fetched page was flagged as citing WBL.
- **Secondary sources.** Several countries rest partly on them:
  - Botswana before 2005 (law-journal articles, a Human Rights Watch report);
  - the wording of old articles in Bolivia and DR Congo (scholarly texts);
  - China's 1950 and 1980 texts (database reprints).

## Effort

| | Extractors (Opus) | Verifiers (Sonnet) | Checkers |
|---|---|---|---|
| Tokens | 1,347,000 | 1,022,000 | 1,818,000 (Opus 804,000; Sonnet 1,014,000) |
| Agent time | 141 minutes | 97 minutes | about 20 minutes |
| Per country, average | 75,000 tokens, 7.8 minutes | 57,000 tokens, 5.4 minutes | 101,000 tokens for both checks |

About 4.2 million tokens in all, or 233,000 per country. The research agents ran in two waves of nine countries. No human time went into the histories. Review and adjudication, the human cost the threshold measures, are still to do.

## Problems found

These were seen while the frozen run was going and not fixed. They are candidates for v4.

1. **Hyphenation in the quote check.** The quote check refused a sentence that the extracted text broke across a line with a hyphen (Belgium's verifier). The agent fell back to a weaker quote. Fix: normalize line-end hyphenation before matching.
2. **Solar Hijri years.** The date check doesn't read them (Iran's verifier tried 1398-05-22). Fix: map 13xx and 14xx solar years, and years marked ش, to Gregorian, and tell the agents that recorded dates are Gregorian.
3. **Repeated submissions.** DR Congo's extractor submitted three times, the first a placeholder used to test the checks. The last accepted submission is kept. Fix: add a validate-only command, or allow one submission.
4. **Rule 12 without a source that reads it.** Brazil's extractor applied implied repeal to the 1988 Constitution with no source saying the Constitution ended the labour-code rule. Rule 12 only says such a source is preferred; it should say whether one is required.
5. **The notes field.** It isn't checked, and Botswana's extractor left a garbled sentence in it.

## Rule questions for Allen

1. **Afghanistan.** Should the statutory-referral addition stand, given that it puts the pilot at odds with the benchmark for 52 years? Should Art. 122 count when the restriction rests on a commentator's reading that "leaving the home" covers work? Should 2009–2021 be coded disputed, because of the 2009 law?
2. **Date convention.** Does a court's annulment count from the decision or from publication (Türkiye)? Does a law count from promulgation or from publication (Morocco)? The rule says entry into force, which the agents followed. If the benchmark consistently uses the earlier date, its departures can be listed as such, as was done for Switzerland.
3. **Rule 12, the source.** Should rule 12 require a source that reads the general provision as ending the restriction?
4. **Commercial codes.** Does a husband's authorization to trade count, when the civil code leaves employment free? This arose in Bolivia before 1974. It also arose in Belgium before 1958 and Morocco before 1996, but there it doesn't change the result.
5. **Majority's law with a colonial code.** Should rules 5 and 7 apply where the colonial code bound only a minority (Indonesia)?

## Next steps

Phase 3 of the plan:
- blind adjudication of every disagreement above, with the primary text deciding and a second adjudicator repeating 20% of cases;
- the sampled human review of claims, for the accuracy threshold;
- the time log for both.

The texts to fetch for adjudication:
- Belgium's 1958 law;
- Bolivian Constitutional Tribunal ruling 0058/2003;
- Indonesia's SEMA 3/1963;
- DR Congo's Journal Officiel entry for Loi 16/008.
