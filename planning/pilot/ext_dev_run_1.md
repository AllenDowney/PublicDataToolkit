# Phase 4 development run 1 (prompts v4.1, 1900–1969)

Task 97, 2026-12-28. The first run of the phase 4 design ([`phase4_design.md`](phase4_design.md)) on its 9 development countries: the 6 original dev countries plus DR Congo, India and China, which are labeled "rule-tuned, not held out". Prompts v4.1 add the territory rule, the colonial-status rule, voiding and restoration, the three ordered questions before "no written law", and lines on regime changes and scanned texts. Same harness as dev run 4: an extractor (Opus) and a blind verifier (Sonnet) per country, each agent's claims checked by the other model. Results are in `pipeline/runs/ext-dev1/`.

Phase 4 is descriptive (Allen, 2026-12-23): there is no benchmark for these years, so this report gives agreement, the seam with 1970, claim checks and cost, not accuracy.

## Histories

Report years 1901–1970 (the law on 1 October of the year before), 70 per country.

| Country | Extractor | Verifier | Years agreeing |
|---|---|---|---|
| Spain | restricted throughout | same | 70 |
| Germany | restricted throughout; from 1 July 1958 on a condition only on the wife (§ 1356) rather than the husband's veto (§ 1358) | same | 70 |
| France | restricted; not restricted from 1 February 1966 (law of 13 July 1965) | same | 70 |
| Japan | restricted; not restricted from 3 May 1947 (Law 74 of 1947) | same | 70 |
| Egypt | restricted throughout, through the referral to Hanafi doctrine (Art. 280, 1897, 1910, 1931) | same | 70 |
| DR Congo | unknown; restricted from 1910 (native labour-contract decree) | same | 70 |
| China | unknown; restricted from 21 January 1904 (Qing commercial rules); not restricted from 5 May 1931; unknown from 27 May 1949; not restricted from 29 September 1949 | unknown to 4 May 1931; not restricted from 5 May 1931; unknown from 27 May 1949; not restricted from 1 May 1950 | 42 |
| India | not restricted throughout (Contract Act 1872, s. 11; the Bombay referral to personal law covers contract) | unknown throughout | 0 |
| Senegal | not restricted throughout (the 1857 referral to Muslim law; Maliki law sets no work restriction) | unknown throughout | 0 |

The agents agree on every year in 6 of 9 countries. The three disagreements are all between a found answer and "unknown", never restricted against not restricted:
- **China 1905–1931.** The extractor found the Qing General Rules for Merchants of 1904 (Art. 4: a married woman needs her husband's written authorization to trade) and the 1914 Beiyang rules (Art. 6). The verifier found nothing for those years. A one-year difference in 1949–50 comes from the extractor dating "not restricted" from the Common Programme and the verifier from the Marriage Law.
- **India.** Both agents found the Contract Act. The verifier couldn't find a source stating the Hindu-law rule on a wife's work and stopped at "unknown". The extractor read the Bombay referral as covering contract, so the Contract Act governs. Both note a 1962 Punjab ruling that upheld a husband's demand that his wife give up her job (a court's reading of a statute that treats both spouses the same, not written law under rule 5, and not binding in Bombay).
- **Senegal.** Both agents ask whether a Muslim woman in Dakar was by default a citizen of the commune, under the Civil Code, or a "native" under Muslim law and custom. The extractor answers "Muslim law" and finds no restriction in it. The verifier leaves it unsettled. A study the extractor couldn't open (a 404 error) reportedly ties maintenance to obedience in Saint-Louis rulings, which could make it restricted under rule 3.

**No agent used "no written law."** Where an agent found no written rule, it found a referral whose content it couldn't establish, which rule 5 makes "unknown". Examples are DR Congo before 1910 (the 1886 ordinance's referral to local custom) and India for the verifier. So the new status was neither misused nor tested.

**Regime changes.** The v4.1 line was followed. Agents recorded the texts that kept law in force at DR Congo's annexation (Colonial Charter, 1908) and independence (Loi fondamentale, 1960), and at India's independence (1947 Act, s. 18(3); Constitution, Art. 372). They also recorded the French ordinance validating the 1942 law, and the clause in Egypt's 1955 law keeping Art. 280 in force. Gaps remain: Germany 1918, 1933 and 1945; China 1937–45; and Spain, where neither agent addressed the Republic's voiding laws. The Republic's own 1931 labour law kept marital authorization, so the status doesn't change.

## The seam with 1970

| Country | 31 Dec 1969 (extractor / verifier) | 1 Jan 1970 (later run, extractor / verifier) | |
|---|---|---|---|
| Spain, Germany, Egypt, DR Congo | restricted / restricted | restricted / restricted | match |
| France, Japan, China | not restricted / not restricted | not restricted / not restricted | match |
| India | not restricted / unknown | not restricted / not restricted (ho1) | unknown on one side |
| Senegal | not restricted / unknown | unknown / restricted (dev4) | mismatch |

Seven of 9 match on both sides. Senegal's 1969–70 statuses don't line up across the four agents. All four rest on the same unsettled question, which law applied to a local woman in Dakar. Adjudication should settle it once for both periods. As the design says, the seam is a necessary check, not evidence of accuracy.

## Claims

| Measure | Phase 4 dev run 1 | Dev run 4 (1970–2024) |
|---|---|---|
| Claims | 227 | 140 |
| Fully supported | 195 (86%) | 126 (90%) |
| Partly | 32 (14%) | 14 (10%) |
| Not supported | 0 | 0 |
| Claims per history | 12.6 | 11.7 |
| Statuses and changes (other than unknown) citing a fully supported claim | 29 of 29 | 19 of 19 |
| Dates judged unsupported | 7 of 136 | 5 of 76 |
| Effect or clause judged wrong | 6 | 4 |

Older and scarcer sources show in the share fully supported, which is 4 points lower than dev run 4. They also show in the reliance on theses and secondary histories: DR Congo rests on one student thesis for 1910–1954, and the Hanafi rule in Egypt on two scholarly statements. The checks found no claim unsupported. The checker judged 2 effects wrong in the China extractor's history. One was the 1931 end of the restriction, which rests on a city agency's reading, where rule 12 asks for a court or a scholar. The other was a general equality clause coded as a rule treating both spouses the same.

## Problems found

1. **A shared scratch file swapped a history.** Several agents wrote their draft history to the same file in the session's scratch folder before piping it to `submit_history`. The Japan extractor submitted after the India extractor had overwritten the file. Its accepted history was India's text with Japan's claim ids, and the comparison showed a false 47-year disagreement. The agent was resumed and resubmitted its own history inline. A check of every history in every run (dev2, dev3, dev4, ho1, ext-dev1) found no other case. Fixed in code: `check_history` and `submit_history` now refuse a history identical to another agent's in the same run. For v4.2, the tools prompt should say to pass the history inline, never through a file.
2. **A source whose terms forbid AI use.** The Germany extractor found that a Nomos eLibrary PDF (inlibra.com) forbids any use "im Zusammenhang mit, für oder in KI-Systemen". The Germany verifier had cited it in 3 claims. Under the standing terms rule, this is a clear prohibition:
   - inlibra.com and nomos-elibrary.de are blocked at the fetch layer;
   - any fetched text that forbids use with AI systems is now refused and not archived;
   - the archived copy was deleted, and the 3 claims and their checks were withdrawn, with the withdrawal recorded in the state file, the fetch log and the history's notes.

   A scan of every snapshot in every run found no other such document. The Germany verifier's status still rests on its BGB claims, but its explanation for 1958–69 has lost its scholarly support. Three agents read the text before the clause was found (both Germany agents and the verifier's checker), and that can't be undone. The operator read only the clause, to confirm it.
3. **Years the date check can't read.** The check doesn't read years in Chinese numerals (一九四九年) or Republic of China years (民國19年). China accounts for 11 of the 27 year refusals. The China verifier had to use an English Library of Congress note for 1930–31. This is a v4.2 candidate, like the Japanese era and Hijri years already read.
4. **One agent read a file.** The Spain extractor grepped a saved tool-output file once, to recover a document id cut from truncated output. It reported this itself. Its claims rest on documents fetched through the pipeline.
5. **Blocked sources.** 38 fetches hit human checks, and 67 failed with HTTP errors: Légifrance, Cairn, HAL, OpenEdition, Gallica, Criminocorpus, Indian Kanoon and, intermittently, Wikisource. French colonial law and Indian case law suffered most.

## Against the closed-book probe

Matched within 2 years, as a contamination descriptor only:
- **Found by both agents and given by both probe models:** France 1965–66, Japan 1947–48.
- **Given by one probe model:** China 1931 (Opus).
- **Found by agents, not given by either probe model:** DR Congo 1910 and China 1904 (extractor). China's 1949 gap was also found by both agents, and no probe model gave it.
- **Given by the probe, not found by the agents:** Germany 1953 or 1958, which is definitional. The agents code § 1356's condition on the wife as a restriction under rule 2, as the benchmark does for 1958–77.

## Effort

| | Extractors (Opus) | Verifiers (Sonnet) | Checkers |
|---|---|---|---|
| Tokens | 999,000 | 665,000 | 943,000 |
| Agent time | 103 minutes | 68 minutes | about 15 minutes |
| Per country, average | 111,000 tokens, 11 minutes | 74,000 tokens, 8 minutes | |

About 2.6 million tokens in all, close to the design's estimate of 3 million. The Japan extractor's resubmission added about 130,000 more. Per country this is about 40% more than dev run 4 (290,000 against 250,000), for 70 years against 55 and more regime changes. Fetches: 306 attempts, 218 returned text, 165 documents archived. No agent reached the fetch budget of 45; the most used was about 25. Wall time was about 17 minutes for the research agents; the China extractor took the longest.

## Next

1. **Adjudicate the three disagreements:** Senegal 1901–1970, India 1901–1970 and China 1905–1931. Use the same blind procedure, with no benchmark side. Senegal's adjudication should also settle 1970–72 for the seam.
2. **v4.2 changes:** an inline-history line in the tools prompt; reading Chinese-numeral and Republic of China years; and a reminder that rule 12 needs a court or scholar, not an agency's reading. Then freeze (`FROZEN_EARLY`) and run the 15 held-out countries.
