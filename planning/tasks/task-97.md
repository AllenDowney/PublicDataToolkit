# Task 97 — Agent-built event datasets: territorial conquest and others

The plan: [`../agent_built_datasets.md`](../agent_built_datasets.md).

## Description

Consider a new kind of dataset for PDT: a database of events found, fact-checked and maintained by agents from public sources, like the Global Terrorism Database or the Washington Post's Fatal Force, instead of a publisher's file. The example is populated territory taken from one state's control and put under another's by force. Questions: what it is called, whether a database already exists, whether to pitch one to Our World in Data, what other datasets of this kind could add value, how to store each fact with its source, and how to organize the search as a pipeline from discovered to confirmed.

## Progress

- 2026-12-21 (Allen): start the task.
- 2026-12-21 (main): plan written. Findings:
  - The closest term is **territorial conquest**. Annexation is the legal claim, which can be peaceful, and occupation is control without a claim. The dataset should record occupation, annexation, recognition and reversal as dated stages.
  - Databases exist: the Correlates of War Territorial Change data (v6, 1816–2018, released 2019) and Dan Altman's conquest-attempt data (1918 on; his book extends it to 2024). Fazal (state death) and Zacher (territorial integrity norm) are narrower. A quick search found no OWID chart on conquest or annexation; that needs a proper check.
  - The value would be a maintained dataset past 2018, a quoted source for each value, dated stages and population affected, linked to the COW and Altman ids.
  - Format: claims (one fact, one source, a machine-checked quote) under each event, one YAML file per event in git. Pipeline: candidate, screened, sourced, verified, reviewed, published. Coverage measured by a search log, blind comparison with COW and Altman, and capture–recapture.

  Next: Allen's answers to the plan's four questions; then the prior-art check.
- 2026-12-21 (Allen): territorial conquest looks fairly well covered, though merging COW and Altman under an agent pipeline might add value. Think broadly about the long-run, global better-or-worse claims OWID and others make, and about the categories in CultureWar's `book/intro.md`. Write the criteria for an idea in this space, with examples; Allen reviews the criteria before a cold review.
- 2026-12-21 (main): criteria and examples written: [`../progress_datasets.md`](../progress_datasets.md). The criteria are six gates (a long-run claim, a discrete unit, recording that doesn't change with time, a definition written in advance, a gap, terms), plus strengths for ranking and checks before starting. Dated legal changes look like the best fit. The first shortlist is same-sex relations, the legal equality of married women before 1970, divorce legalization, territorial conquest as a merge, and disease elimination as a pilot. Next: Allen's review of the criteria.
- 2026-12-21 (Allen): send it for a cold review, asking for many more examples (divergent stage).
- 2026-12-21 (main): cold review by a Sonnet agent: 33 findings and about 70 candidates, triaged at the end of [`../progress_datasets.md`](../progress_datasets.md). The gates went from 6 to 12, in three groups. Recording was split into Recording and Findable. Absence, Units and denominator, User, Privacy and harm, and Error are new. Gap now names a property. The examples are grouped by topic, with the gates most at risk. The new shortlist: married women's legal equality before 1970, social insurance introductions, compulsory schooling and child labour, bans on harmful substances, and same-sex law scoped to before 2000. Allen decided against a stopping rule for refining definitions. Unresolved: whether Archigos has a version after 4.1.
- 2026-12-21 (Allen): an external review, to take under advisement.
- 2026-12-21 (main): triaged at the end of [`../progress_datasets.md`](../progress_datasets.md). Mostly accepted:
  - four statuses with bounds in charts;
  - new questions about known trends count under Claim;
  - composability and shared sources as strengths;
  - an audience and question instead of a named user;
  - errors measured at the level of the analysis;
  - five new example categories, and practices that disappeared as a class;
  - research value ranked apart from pilot suitability;
  - the pilot as an experiment on three hypotheses, benchmarked on one Women, Business and the Law question.

  In [`../agent_built_datasets.md`](../agent_built_datasets.md): kinds of verification, source lineage, dependence in capture–recapture, date intervals, and evidence, coding and interpretation kept apart. Not accepted: high pilot ratings for divorce and attempted suicide, which have no benchmark; disease elimination is a smoke test only. Next: Allen's review, then the prior-art checks from the review's leads (HGEI, V-Dem, WORLD Policy Analysis Center, welfare-state datasets, IDEA, HYDE).
- 2026-12-21 (Allen): a second external review, to take into account with pushback where warranted.
- 2026-12-21 (main): triaged at the end of [`../progress_datasets.md`](../progress_datasets.md). Accepted:
  - hard and graded gates, the graded ones scored 0–2;
  - auditing the incumbent dataset;
  - building bundles one strand at a time;
  - checks for colonial law, circular sourcing and bundles; ordered status values;
  - a different model or route for the checker;
  - prior-art leads (social insurance demoted until WeSIS is checked);
  - an entity-year backbone and a registry of existing datasets, under "Shared infrastructure";
  - derived charts;
  - new candidates, with women's independent nationality added to the shortlist.

  Not accepted: a separate calibration-only pilot, because phase 1 already is one. Open for Allen: whether to ask OWID before the pilot or after.
- 2026-12-21 (Allen): one more cold review, focused on generating ideas rather than revising the plan.
- 2026-12-21 (main): the idea-focused cold review produced about 140 new candidates in 17 themes, eleven families of candidates that share sources, and a top 10. They are in [`../progress_datasets_ideas.md`](../progress_datasets_ideas.md), linked from the main document's examples; the shortlist is unchanged until the prior-art checks. Strongest new single candidates: voting age, and juries with women's eligibility to serve. Strongest family: penal codes (a dozen candidates from one set of sources).
- 2026-12-21 (Allen): contact OWID after the pilot, not before.
- 2026-12-21 (Allen): start whittling: go ahead with the screen.
- 2026-12-21 (main): screen done: [`../progress_screen.md`](../progress_screen.md). About 240 candidates after merging strands. One failed a hard gate (police killings etc., privacy); about 110 scored 0 on a graded gate, mostly Claim (short span, no direction, trivia) or Gap (already covered). 16 in tier A (14+ of 16), led by voting age (16), women's independent nationality, death penalty in detail and leaders' exits (15); 53 in tier B; about 60 in reserve. Penal codes and civil codes hold 19 of the 69 tier A and B candidates. 18 candidates go to prior-art checks, plus a check of Frank, Camp and Boutcher for the penal-code family.
- 2026-12-21 (Allen): go ahead with the prior-art checks.
- 2026-12-21 (main): four Sonnet agents checked the 18 candidates by family; compiled in [`../prior_art_registry.md`](../prior_art_registry.md), with each fact tagged verified, snippet or memory. Dropped as covered: voting age (V-Dem), leaders' exits (Archigos 5.0 exists, to 2025), social insurance (WeSIS and the Bremen CC0 datasets), compulsory schooling (EPSM). Down: death penalty (Comparative Death Penalty Database, 1800–2022), secret ballot (V-Dem), women in cabinets (WhoGov; HistGov is building 1789–1966). Clear gaps: divorce, marriage-age history, children born outside marriage, women's nationality, attempted suicide, marry-your-rapist repeals, sterilization (small), presidential term limits, internal movement controls. Married women: gap before 1960; still the best benchmark. Frank, Camp and Boutcher's data seems not to be public. Proposal for Allen: in the pilot's extension phase, also collect divorce, marriage age and children born outside marriage from the same civil codes, to test the shared-sources claim.
- 2026-12-21 (Allen): add the civil-code strands (divorce, marriage age, children born outside marriage) to the pilot's extension phase. Done in the pilot design; a third measure added: the marginal cost of each added strand.

2026-12-21: prior-art follow-ups done (three Sonnet agents, a headless browser for the World Bank record, and the CDPD codebook read directly). Results in [`prior_art_registry.md`](../prior_art_registry.md):
- Hallward-Driemeier, Hasan and Rusu: no public download; nothing public covers married women's rights before 1970. The pilot's extension period stays a real gap.
- Comparative Death Penalty Database: CC0, version 1 (June 2024), status only; crimes covered, methods, juveniles and sources per value remain gaps. Its sources include Wikipedia.
- OWID has no chart of death penalty status; the main document no longer says it does.
- Women's independent nationality: no historical dataset found; GLOBALCIT's modes don't distinguish by sex and cover 2020–2024. GLOBALCIT's codebook on Cadmus couldn't be reached.
- WeSIS: account needed, terms set per source. Not decisive, since social insurance is already dropped.

2026-12-21: pilot question and countries chosen, from the WBL 1.0 panel (1971–2024). Question: "Can a woman get a job in the same way as a man?" (51 changes after 1970, two reversals; head of household has 44 and none). 19 countries: 13 that change after 1970, 5 whose change is before 1970, and Egypt, unchanged. Details in [`progress_datasets.md`](../progress_datasets.md), under "The question and the countries". Found on the way: the panel cites a statute and article for each value, so the registry's "no sources per value" was corrected; two benchmark values look doubtful (Senegal 1973, Germany 1977).

2026-12-21: cold review of the pilot design (Sonnet), triaged in [`progress_datasets.md`](../progress_datasets.md). Most findings accepted: pass/fail thresholds fixed in advance, a closed-book contamination probe, a written coding rule, blind adjudication, six dev and 18 held-out countries, the extension split into two phases. Countries now 24 (Portugal dropped; Chile, Botswana, Morocco, Afghanistan, Russia, Iran added). Two reviewer claims were wrong when checked against the panel: "no applicable provisions" is coded No, not Yes, and Italy, the Netherlands, Ireland and Greece don't change in the benchmark.

2026-12-21: closed-book probe run on Sonnet and Opus; results in [`pilot/probe_results.md`](../pilot/probe_results.md), with the answers, the 24-country benchmark extract and the scoring script in `planning/pilot/`. From memory: 8 of 17 benchmark changes in the right year (both models); 84% and 88% of country-years against a 75% trivial baseline; neither knows the two reversals. Most disagreements are definitional or about which date counts, so the coding rule must be matched to the WBL methodology for this question before the dev run.

2026-12-21: coding rule settled from WBL 2024's Data Notes (Appendix A, the edition matching the panel file), in [`pilot/coding_rule.md`](../pilot/coding_rule.md). WBL's definition codes three things as No: a husband who can prevent his wife from working, permission or documents not required of a man, and work treated as disobedience with legal consequences. Only codified law counts, the majority's personal law applies, and the woman lives in the main business city. The three probe cases are settled: Germany's "compatible with family duties" condition is a restriction (as the benchmark codes it), the Philippines' objection open to either spouse is not, and uncodified Hanafi law doesn't count, while the Taliban's written 2021 guidelines do. Dates follow entry into force, with WBL's 1 October cutoff. Four disagreements with the benchmark are listed in advance: Switzerland's date (the panel's 1986 fits passage, not the 1988 entry into force), Afghanistan's 1996–2001 edicts, Senegal's Family Code Art. 154, and Germany's citation (Art. 1365, probably a transposition of 1356). Nothing needed downloading by Allen.

2026-12-22: pipeline for the development phase built, in [`pilot/pipeline/`](../pilot/pipeline/README.md). Per country: an extractor (Opus 5.5) and a blind verifier working from primary texts (Sonnet 5.5) each reconstruct the history with a quoted claim for every fact; each agent's claims are checked by the other model against the archived text around the quote; the two histories are compared by report year; a separate scorer (the only code that reads the benchmark) compares with WBL. Enforced in code: WBL and its republishers blocked in search and at the fetch layer, every URL logged, every page archived, quotes checked against the archive, claims citing wikis or documents that mention WBL refused, histories checked for consistency, held-out countries refused until a FROZEN file exists. Offline tests pass (fetch, block, quote check, history checks, the 1 October conversion). The first live run (Spain) stopped at the first API call: the API key in the environment was rejected (401), so nothing has been run against the API yet.

2026-12-22: the agents now run as Claude Code subagents in this session instead of through the API (Allen's choice); they call the same checks through a CLI wrapper, `pilot`. The API runner stays for later cost measurement. Development run 2 (prompts v2), all six dev countries: Spain, Germany, France and Japan right in all 54 report years for both agents; Senegal 35 right, both agents finding the anticipated Art. 154 disagreement (restricted 1973–1989); Egypt depends on whether a statutory referral to Hanafi doctrine counts as written law. Claim checks: 68% fully supported, none unsupported, the rest mostly dates the quote doesn't show. Report and proposed v3 changes in [`pilot/dev_run_2.md`](../pilot/dev_run_2.md).

2026-12-22: prompts and checks v3 (commit 3962830), with Allen's decision that a statutory referral to a named body of doctrine makes it written law. Development run 3: Spain, Germany, France, Japan and now Egypt right in all 54 report years for both agents; Senegal 35–38 right, still the anticipated Art. 154 disagreement. Unsupported dates fell from 18 to 7, but fully supported claims stayed at 67%: the partial verdicts are now claims that state more than their quote (what a repealed text said, continuity, absence). Report and proposed v4 changes in [`pilot/dev_run_3.md`](../pilot/dev_run_3.md).
