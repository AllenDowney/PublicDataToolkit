# Task 96 — A country report on acceptance of homosexuality

The plan: [`../acceptance_report.md`](../acceptance_report.md).

## Description

Make the HomophobiaWVS site a report in the style of the WEF Global Gender Gap Report. It has one page per country summarizing the results, summary pages comparing countries, and possibly a score or ranking.
- Phase 1 is quantitative, from Task 95's analysis.
- Phase 2 adds agent-researched context: legal status, protections and historical events.
- Phase 3 keeps the report updated as new survey waves and sources arrive.

## Progress

- 2026-12-13 (Allen): start the task; look for existing reports; think about the immediate opportunity and the potential for agent research and continuous updating. Plan written by main ([`../acceptance_report.md`](../acceptance_report.md)). The closest existing work is the Williams Institute's LGBTI Global Acceptance Index (175 countries, data through 2020, no country pages, last ranked in 2021). Equaldex has country pages with legal histories and a blended opinion score. Next: a cold review, then Allen's answers to the plan's five questions.
- 2026-12-13: the plan was reviewed cold and revised (triage at the end of the plan). Changes:
  - The prior-art claim is narrowed: the Global Acceptance Index is a per-country time series, and Pew, Ipsos and OWID were added.
  - The report leads with trends and who changed; the ranking is secondary, and published only where a country's tier holds across the sensitivity variants.
  - Phase 2 has stricter rules: structured records, quoted evidence, independent verification and a measured error rate.
  - Phase 3 tests one survey (the ISSP) first.
  - Allen's questions wait for the mode decision.
- 2026-12-13 (Allen): agreed with leading with trends and who changed. The direction is not to compete with or synthesize existing reports, but to contribute measurement and analysis they could take in, built on modelling and agent research. The plan is rewritten around three outputs:
  - a versioned estimates dataset: trends with uncertainty, change, the generation gap, who changed, built-in change from replacement, and survey-quality flags;
  - an agent-built record of how each survey asked the question, quoted from national questionnaires and verified;
  - analyses that need both: the timing of laws against opinion, and a survey-quality audit fed back to the publishers.

  The machinery generalizes to the other justifiability items.
