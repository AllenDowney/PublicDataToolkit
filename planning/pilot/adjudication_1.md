# Adjudication run 1: results

Task 97, 2026-12-22. These are the results of the blind adjudication set out in [`adjudication.md`](adjudication.md), procedure commit a2379cf. It covers the 11 cases where the held-out run ([`held_out_run_1.md`](held_out_run_1.md)) disagreed with the benchmark.
- **Adjudicators.** Two per case, Opus 5.5 and Sonnet 5.5, blind to each other. Neither saw who held which position, or that one came from a benchmark.
- **Files.** Verdicts, claims and the classification are in `pipeline/runs/adj1/`.

**Allen's decisions (2026-12-23).**
1. **Dates.** Entry into force stays the rule, because it is the date that matters in practice. But when checking against another source, a source that uses a different date (passage, promulgation, a court's decision) has a different definition, not an error. So the five date cases (Switzerland, Türkiye, Morocco, Brazil, DR Congo) are classed as **definitional**, not as benchmark errors. The agents' dates count as finding the change.
2. **Afghanistan 1978–2022: restricted, as adjudicated.** The 45 years count as benchmark errors. They are rule-dependent, so they are also reported without Afghanistan.
3. **Every agreed verdict is accepted as confirmed:** Belgium 1971–77, Bolivia 1971–73, Bolivia 2004–15, Afghanistan 1978–2022 and 1971–73.
4. **The two ambiguous cases stay ambiguous:** Indonesia 1971–74 and Afghanistan 1974–77.

The classification and measures below apply these decisions.

## Verdicts

| Case | Country, report years | Opus | Sonnet | Agree | Matches |
|---|---|---|---|---|---|
| A01 | Afghanistan 1971–1977 | restricted 1971–73; disputed 1974–77 | restricted | 1971–73 only | the extractor, for 1971–73 |
| A02 | Afghanistan 1978–2022 | restricted | restricted | yes | both agents |
| A03 | Belgium 1971–1977 | not restricted | not restricted | yes | both agents |
| A04 | Bolivia 1971–1973 | restricted | restricted | yes | the extractor |
| A05 | Bolivia 2004–2015 | not restricted | not restricted | yes | the verifier |
| A06 | Brazil 1990 | not restricted | not restricted | yes | both agents |
| A07 | DR Congo 2017 | not restricted | not restricted | yes | both agents |
| A08 | Indonesia 1971–1974 | restricted | not restricted | no | — |
| A09 | Morocco 1997 | restricted | restricted | yes | both agents |
| A10 | Switzerland 1986–1988 | restricted | restricted | yes | both agents |
| A11 | Türkiye 1992 | restricted | restricted | yes | both agents |

**Agreement between the adjudicators.** They agree on every year in 9 of the 11 cases. In A01 they agree on 3 of 7 years. In A08 they agree on none.

**Against the agents and the benchmark.** In every year where both adjudicators reached the same status, it matched at least one agent. They found no year where the benchmark was right and the agents wrong.

### What decided each case

- **Date cases (A06, A07, A09, A10, A11).** The agents found the right law and dated it from entry into force; the benchmark used another date.

  | Case | Benchmark's date | Date of entry into force |
  |---|---|---|
  | Switzerland | the 1984 Act's passage | 1 January 1988 |
  | Türkiye | the Constitutional Court's decision, 29 November 1990 | publication of the decision, 2 July 1992 |
  | Morocco | promulgation, 1 August 1996 | publication, 3 October 1996 |
  | Brazil | the converting law, 25 October 1989 | Provisional Measure 89, published 25 September 1989 |
  | DR Congo | a year late | Law 16/008, in force on promulgation, 15 July 2016 |

  In Morocco, both adjudicators found that Art. 726 of the Code of Obligations, which the agents cited, had been repealed in 1995. The restriction in 1996 was instead the 1913 Commercial Code's consent rule for trade. The status is the same, but the agents' basis was wrong.
- **Belgium (A03).** The 1958 law let either spouse object in court to the other's work. Art. 226 quinquies, which the benchmark cites, only settled whose property a working wife's debts bound. Both adjudicators flag the same weakness: they read the 1958 text only in scholarly paraphrase.
- **Bolivia 1971–73 (A04).** The 1834 Commercial Code, Art. 3, required the husband's authorization by public deed for a wife to trade. It stayed in force until 1973. The 1936 decree giving women the right to work is recorded as never applied. The benchmark cites the Civil Code, which has no rule on a wife's work.
- **Bolivia 2004–15 (A05).** Constitutional Tribunal ruling SC 0058/2003 (25 June 2003) struck down Family Code Art. 99, para. 2, the husband's power over his wife's work. Neither adjudicator fetched the ruling itself; its holding comes from scholarly articles and a thesis. Neither found its publication date, which decides report year 2004 only.
- **Afghanistan 1978–2022 (A02).** Civil Code Art. 122 takes away maintenance from a wife who leaves the home without permission. The Max Planck Manual, and a study of the courts of the Islamic Republic, read it as covering work.
  - **Doubts.** Both adjudicators name the same doubt: Art. 122 doesn't mention work. Both also name the 2009 law against violence towards women as the best argument for "not restricted" from 2010.
  - **The Taliban period.** Both found the Taliban edicts of 1996 a general bar on women working outside the home. That puts report years 1998–2002 restricted even without Art. 122.
- **Afghanistan 1971–77 (A01).** The 1964 Constitution's referral to Hanafi jurisprudence makes the Hanafi rule written law. The Opus adjudicator found that the referral lapsed with the 1964 Constitution after the July 1973 coup. It found no other referral in force until 1977, so it coded 1974–77 disputed.
- **Indonesia (A08).** The adjudicators split.
  - **Opus** reads the majority's law as Islamic law. Religious courts applied it under colonial statutes, and a 1958 circular named Shafi'i texts for them, under which a wife who goes out without consent loses maintenance. It adds that Civil Code Art. 113 was never covered by the 1963 circular.
  - **Sonnet** reads the majority's law as customary law, which gave the wife full capacity.
  - **The evidence.** Both lean on secondary sources for the decisive link.

## Classification

Each disagreeing country-year is classified per agent, by who the adjudicated status says is right. A year is "ambiguous" where the adjudicators differ or code it disputed.

| Class | Extractor | Verifier |
|---|---|---|
| Benchmark wrong | 58 | 64 |
| Definitional: a different date convention (decision 1) | 7 | 7 |
| Agent wrong | 0 | 0 |
| Both wrong | 0 | 0 |
| Agent coded unknown or disputed | 0 | 6 |
| Ambiguous | 8 | 8 |
| Total disagreeing years (raw) | 73 | 85 |

**Disagreeing years the adjudicators decided for the agents, by reason type** (the Opus adjudicator's). The "date" row is the definitional class above:

| Reason type | Years for the extractor | Of which |
|---|---|---|
| date | 7 | Switzerland 3, Brazil, DR Congo, Morocco, Türkiye 1 each |
| reading | 38 | Afghanistan 28, Belgium 7, Bolivia 3 |
| unsupported | 20 | Afghanistan, from the citing of the Labour Law |

The verifier has 12 more, Bolivia 2004–15. The Opus adjudicator gave the reason as "date" and the Sonnet adjudicator as "missing text". It is a benchmark error, not a convention: the benchmark missed the 2003 ruling. The rule-dependent cases, A01 and A02, account for 48 of the extractor's 58 benchmark-wrong years.

## The headline measures, three ways

The benchmark had 14 changes in the held-out countries.
- **Not real (3):** Belgium 1978, where there was no restriction to remove; Bolivia 1974, where the status was already restricted (one of the two reversals); and Afghanistan 2023, where the status was already restricted (the other reversal, rule-dependent). Under the plan these leave the denominator, which becomes 11.
- **Real, but dated differently (5):** Brazil, DR Congo, Morocco, Switzerland and Türkiye. The difference is definitional (decision 1), so the agents' dates count as finding the change.
- **Real, but dated wrongly by the benchmark (1):** Bolivia's end of restriction was in 2004, not 2016. The benchmark missed the 2003 ruling.
- **Ambiguous (1):** Indonesia 1975.

| Measure | Raw | After adjudication | Text-decided cases only |
|---|---|---|---|
| Changes found within one year, extractor | 9 of 14 | 9 of 11 (82%); 9 of 10 without Indonesia | the same: the one Afghan change was removed above |
| Changes found within one year, verifier | 9 of 14 | 10 of 11 (91%); 10 of 10 without Indonesia | the same |
| Country-years, extractor | 899 of 972 right (92.5%) | 957 right, 7 definitional, 8 ambiguous, 0 wrong | without Afghanistan: 907 right, 7 definitional, 4 ambiguous, 0 wrong, of 918 |
| Country-years, verifier | 887 of 972 right (91.3%) | 951 right, 7 definitional, 6 unknown, 8 ambiguous, 0 wrong | without Afghanistan: 904 right, 7 definitional, 3 unknown, 4 ambiguous, 0 wrong, of 918 |

The definitional years are the seven report years of the five date cases. Counting them as agreement gives 964 of 972 (99.2%) for the extractor and 958 of 972 (98.6%) for the verifier.

- **The recall threshold.** It was 12 of 14, both reversals included. Both reversals turn out to be benchmark errors, so the threshold has to be read as a proportion, 86%. The extractor is at 82% (9 of 11) and the verifier at 91% (10 of 11). Indonesia, the one change both miss, is ambiguous. Without it the figures are 90% and 100%. With 11 changes, one change moves the result by 9 points.
- **The country-year threshold** is 95%. Both agents pass it after adjudication. This measure is generous: years where the agents agreed with the benchmark weren't adjudicated, so an error the agents and the benchmark share is invisible here.

## How much weight this can bear

- **Every decided year went the agents' way.** That is what a good pipeline and a weak benchmark would produce. It is also what adjudicators sharing the agents' blind spots would produce. The adjudicators are the same model families, found many of the same web sources, and the pooled citations pointed them to the agents' texts as well as the benchmark's.
- **Some benchmark errors look solid** because they rest on dated primary texts the adjudicators fetched: Switzerland, Türkiye, Morocco, Brazil, DR Congo, and Bolivia 1971–73.
- **Others rest on paraphrase or secondary sources:**
  - Belgium (the 1958 text);
  - Bolivia 2004–15 (the 2003 ruling, not fetched);
  - Afghanistan (whether Art. 122 reaches work).
- **The agents had the wrong basis but the right status in Morocco.** The checks don't catch this: the claim check looks at each quote, not at whether the article was in force.
- **The Taliban edicts of 1996** came up in both Afghan adjudications. Neither agent coded them. They don't change any status, because the years were already restricted, but they would matter for a country without a standing restriction.

## Still open

- **Rule questions** from [`held_out_run_1.md`](held_out_run_1.md): rule 12's source, commercial codes, and the majority's law with a colonial code. Dates and Afghanistan are decided above.
- **The sampled human review of claims.** This is for the accuracy threshold, and it is the only check on years where the agents and the benchmark agree.

## Effort

22 adjudicators: Opus 872,000 tokens and Sonnet 807,000, about 1.7 million in all, or 76,000 per adjudication. Each took 2 to 10 minutes of agent time; all ran at once and were done in about 10 minutes. The Afghanistan and Indonesia cases used the most, up to 76 tool calls and 114,000 tokens.
