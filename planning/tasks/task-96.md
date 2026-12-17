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
- 2026-12-13 (Allen): decisions on the plan:
  - the estimates first, then the measurement record pilot, then the laws and opinion timing pilot;
  - add replacement-only drift now;
  - design for the Williams Institute and OWID as possible users, contacting no one;
  - A124_09 as the second item, with the other items a long-run aim;
  - the laws and opinion timing is a good choice.

  The second cold review was triaged in the plan. Changes:
  - drift is a counterfactual curve over f;
  - the timing analysis uses survey-level cells, placebo tests and a European replication;
  - the measurement record cites Survey Data Recycling, makes no equivalence claim, uses machine-checked quotes and a right-document check, and sets its threshold in advance (about 60 per key field);
  - step 0 is the IVS terms for aggregates.
- 2026-12-13 (Allen): go ahead with step 0 and start blue on step 1. Step 0 is done (the plan's "Step 0"). The IVS Conditions of Use forbid redistributing data files and require non-profit use and citations; they don't mention derived aggregates, so we proceed on a dated basis, with OWID and the Williams Institute as precedents. The outputs are CC BY 4.0 with a notice on the underlying data. No cells below about 30 respondents. The legal databases' terms are still to be recorded before Output 3. Blue started on step 1, estimates version 0.1.
- 2026-12-13 (blue, HomophobiaWVS 36f583c, 8db7941): the estimates v0.1 plan (planning/estimates_v01.md) is written and reviewed cold. All 16 findings are accepted, and nothing is built. On the Global Acceptance Index: only 2017–2020 is tabular and there's no licence, so we publish our values at its country keys and copy none of its scores. Allen is moving HomophobiaWVS to a new coordinator thread, handed off with planning/handoff.md. Open for it: calendar years against OWID's wave-end years, and whether to refit the synthetic checks at production settings.
- 2026-12-13 (Allen, via the HomophobiaWVS coordinator; HomophobiaWVS 231b2f2): the two judgment calls in estimates v0.1 are decided. The main table uses calendar years of fieldwork, with an OWID-ready side file on wave-end years. New synthetic fits run at production settings (S2, S7 and an S9 variant, about three Unity jobs) for the support checks. Work is split in HomophobiaWVS under its new coordinator: green builds the tables and release files; purple runs the refits, support checks and drift; red writes the post 2 brief, which waits for Allen.
- 2026-12-13 (HomophobiaWVS coordinator; HomophobiaWVS 3d0384a–3765dfb, 6139f3d, a7341d8, 9d42047): estimates v0.1 are built in HomophobiaWVS estimates/, and the 11 checks pass. The tables reproduce post 1, with the who-changed share 50.8% at f = 0. The production-setting synthetic refits (S2, S7, S9n; Unity 3126947) pass. Support checks:
  - per-country who-changed and drift fail;
  - who-changed by region passes, so the table has four regions plus the 55-country average;
  - drift is given as the average only. On S2 the main drift variant reads low, traced to a young-cohort bend. Allen: publish the main variant and a variant with cohorts frozen after 1985, side by side.

  Spearman correlation with GAI 2021 Table A.2 is 0.93 over 52 countries, computed locally, with no GAI values published. Post 1's age count, recounted, is 311 of 317. Allen: posts are on hold; the focus is the results and the one-page-per-country site.
- 2026-12-13 (Allen, via the HomophobiaWVS coordinator): the country pages move ahead of the posts and of Outputs 2 and 3. The plan's order of work is updated. The country pages plan is HomophobiaWVS planning/country_pages.md (3edc382, a927116), cold-reviewed with 20 of 21 findings accepted; mock-ups are in review/country_pages_mock/. Purple's cohort_bend.md (29757f3) finds the young-cohort bend consistent with chance. Per-country who-changed still fails narrowly without it, so the pages show regional figures for now.
- 2026-12-14 (HomophobiaWVS coordinator): HomophobiaWVS now has a public remote (github.com/AllenDowney/HomophobiaWVS). Estimates 0.2.0 is pushed (207af7c). The five countries whose surveys switch from one program to the other (Albania, Bosnia and Herzegovina, North Macedonia, Canada, the US) were refitted with h ~ N(0.35, 0.34). 45 of 55 are rising, against post 1's 46, because Albania's direction is now unclear. Post 1's own fits and numbers are unchanged. Teal is building the country site from estimates 0.2, kept local until Allen has seen it.
- 2026-12-14 (HomophobiaWVS coordinator): estimates 0.2.2 is pushed. It is a text-only fix: NOTICE's first line still said version 0.1, and check_estimates now has a check 10 that every file names the current version (16 checks pass). The country site is republished from 0.2.2. The citation copy for EVS/WVS, required by the IVS Conditions of Use, now cites 0.2.2 and waits for Allen to send it.
- 2026-12-15 (main): GESIS's Data Usage Terms (valid as of 2026-02-04) are read. They restrict the use of AI systems on data provided by GESIS, with exceptions granted on request. That covers the EVS Trend File (ZA7503); the WVS Trend File comes from the WVS and isn't covered. EVS data is used only in ways the terms allow, and Allen has asked GESIS for an exception. The toolkit's `llm_processing` field covers documentation only; a field for AI processing of the data files is to be added once GESIS replies.
- 2026-12-17: the publication notices for estimates 0.2.2 and the country pages went to the EVS (copied to GESIS data services) and the WVS on 2026-12-16. The EVS bibliography team replied that they will include it in the next EVS bibliography, expected on the EVS website in February 2027. Estimates 0.3.0 will need its own notice.
- 2026-12-17: GESIS answered the exception request. An AI system may process the EVS data only if it is under the user's control (local devices, the user's institution's servers, or a public scientific data center in the EEA). A hosted model may be used with the datasets' structural information, such as variable names, labels and codebooks, to write analysis code. Work with the full datasets happens on the user's local machine. The reply is kept outside the repo. How this applies to pdt-evs and HomophobiaWVS is being decided.
- 2026-12-17 (Allen): GESIS's answer discussed. The way we work already fits: agents write code from the datasets' structure and run it locally, and only aggregates leave the machine. One habit closes the remaining gap, for all survey microdata: code prints structure and aggregates, never individual records. EVS work resumes. Toolkit follow-up: a terms field for AI processing of data files, separate from `llm_processing` (documentation).
- 2026-12-17: Allen replied to GESIS to confirm that he understands the answer and will work that way.
