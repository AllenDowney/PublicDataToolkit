# Phase 4 design: the same question, 1900–1969

Task 97, 2026-12-23. Allen's decisions of 2026-12-23 are in place: a separate "no written law" status, phase 4 declared descriptive until the human review is scheduled, and DR Congo, India and China in the dev set. The v4.1 prompts and the schema change are built (2026-12-28): `prompts/*_v4.1.md`, the `no_written_law` status, `set_early` and `entity_early` in `countries.yaml`, the prompt version kept per run in `run.json`, and a separate freeze file (`FROZEN_EARLY`) for the phase 4 held-out run. The dev run is `ext-dev1`.

Phase 4 of the pilot plan ([`../progress_datasets.md`](../progress_datasets.md), "Phases") runs the pipeline on 1900–1969 for all 24 countries. [`v4_plan.md`](v4_plan.md) lists what this design must settle: the seam with 1970, colonies and changes of sovereignty, and lapsed referrals. The pipeline is v4, as tested in [`dev_run_4.md`](dev_run_4.md). This version was revised after a cold review (see "Review").

## What is different before 1970

- **No benchmark.** WBL starts at report year 1971. Hallward-Driemeier, Hasan and Rusu cover 1960–2010 but publish no data ([`../prior_art_registry.md`](../prior_art_registry.md)). Accuracy has to come from somewhere else (see "Measures").
- **The entity changes.** In 1900 eight of the 24 countries were colonies, protectorates or under occupation: DR Congo, Senegal, Indonesia, Botswana, Morocco, India, the Philippines and Egypt. Several others were split, occupied or reconstituted: Germany, China, Russia, Türkiye, Japan, France and Belgium.
- **More breaks in the law.** Revolutions, occupations, civil wars and restorations: Russia 1917, Spain 1931–39, France 1940–44, China 1949. A rule can be voided, restored or left in force by a transitional text.
- **Older and scarcer sources.** Gazettes from before 1950 are often scanned images or not online, and secondary histories carry more of the weight.
- **Contamination is lower but not zero.** The closed-book probe asked for each country's status in 1900 and every change after it ([`probe_results.md`](probe_results.md)).

## Rules

The coding rule applies unchanged, with the additions below. Additions 1 to 3 follow from rules already decided. Allen decided addition 4 on 2026-12-23.

1. **The territory rule** (extends rule 8). On each date, code the law applied in the main business city by the authority with effective control of the city on that date: a colonial power, a protectorate, an occupying army, a state since dissolved. Other claimants are recorded as notes. Rule 5 already counts decrees from "whoever that authority was at the time".
   - **Continuity.** An occupation or a change of government leaves the existing code in force unless a text changes it. The lapse rule (rule 5) applies only when the referring instrument itself is repealed or suspended, as with a referral clause in a suspended constitution. It doesn't apply because a government changed.
   - **Examples.** Madrid stayed under Republican law until its fall in March 1939. Shanghai's Chinese residents were under the Chinese government's law, not the concessions' consular law.
2. **The woman under colonial law** (extends rule 7). The woman is the one WBL describes, a local adult woman of the majority religion, living in the city. She is married under the regime that applied to her by default. Where colonial law split people by status (citizens or Europeans under the metropolitan code, "natives" or "subjects" under another regime), the regime for a local woman applies, not the one for Europeans. The metropolitan code is recorded as a note, unless a source shows it applied to local women by default (Dakar's *originaires*, for example). Which group is the majority needs a dated source, such as a census or a legal history.
3. **Voiding and restoration.** A text that declares earlier law void changes the status from its own entry into force, in the territory where it applied. For the years before, the status follows the law applied then by the authority in control (addition 1). Examples are France's ordinance of 9 August 1944 and Spain's laws of 1938–39 voiding Republican legislation, which reached Madrid only in 1939.
4. **When no written law applies to her.** Before a status is set this way, the agent must answer three questions in order, and record each answer as a claim or as an open question:
   1. Does a statute or constitution refer courts to a named body of law (rule 5)? Examples to check include colonial statutes directing courts to Hindu or Muslim law, Iran's 1907 Supplementary Fundamental Law, and Egypt's regulations before 1931.
   2. Does a received code or common law apply to her (rule 6)?
   3. If neither, no written law applies to her.

   **The third case gets its own status, "no written law"** (Allen, 2026-12-23; now in the coding rule after rule 6). It is scored as unknown for coverage, never as "not restricted", and charted separately. This is consistent with the lapse rule (a gap is unknown, not freedom) and with the Senegal 1970–72 reading in dev run 4. It also avoids showing codification as a step backwards: Senegal 1973 and Indonesia 1974 would otherwise appear as freedom followed by a new restriction. The options set aside were "not restricted, with a flag" (the earlier Indonesia decision, which conflicts with the lapse rule) and "restricted" (the panel's "no applicable provisions" practice, which conflicts with rule 5).

   Indonesia 1971–74 is recoded to the new status. The benchmark's 1975 change stays not real, so the changes found don't move, but Indonesia's 4 country-years per agent move from "right" to "no written law" ([`adjudication_1.md`](adjudication_1.md), decision 9). The schema and scorer need the new status before any phase 4 run.

## Main business city

Pinned before any run. The city matters only where the law differed within the country or its territory over time.

| Country | City | Where the city matters |
|---|---|---|
| Germany | Berlin | Before 1900, Prussian law (the BGB entered into force on 1 January 1900, the period's first day). Four-power rule 1945–49. West Berlin under Federal Republic law from 1949 |
| Switzerland | Zurich | Zurich cantonal law before the Civil Code (1 January 1912) |
| Mexico | Mexico City | Federal District codes, as in the panel |
| China | Shanghai | Concessions; Japanese occupation from 1937 |
| Morocco | Casablanca | The French zone of the protectorate, not Tangier or the Spanish zone |
| Botswana | Gaborone | The Bechuanaland Protectorate's law before the city existed (1964) |
| India | Mumbai | The Bombay Presidency |
| Indonesia | Jakarta | Batavia |
| DR Congo | Kinshasa | Léopoldville; the Congo Free State until 1908 |
| Türkiye | Istanbul | Ottoman law to 1923; the Republic's law after |
| Others | Madrid, Dakar, Paris, Tokyo, Cairo, Brussels, São Paulo, Santiago, La Paz, Manila, Kabul, London, Moscow, Tehran | National law throughout |

## The seam

A 1900–1969 history ends on 31 December 1969. The 1970–2024 history starts on 1 January 1970.
- **What it is compared with.** For dev countries, the dev run 4 histories. For held-out countries, the status on 1 January 1970 after adjudication ([`adjudication_1.md`](adjudication_1.md)).
- **What it shows.** The seam is a necessary check, not evidence of accuracy. It is 24 data points, mostly where nothing changed around 1970, and a history wrong throughout the 1900s can still end right. The 1970 side is itself agent work, adjudicated only where it disagreed with the benchmark.
- **Blind, as far as possible.** The extension agents don't see the 1970 histories. Sources about the 1960s often describe the 1970s too, so blindness is partial.
- **Mismatches** are classed in advance as: a rule difference (v3.1 against v4, or the no-written-law status), one side wrong, or unknown on one side. Changes within five years of 1970 are reported separately, since those are the ones the seam can test.

## How it runs

- **Dev set** (Allen, 2026-12-23). The 6 dev countries have one colony (Senegal) and one country under occupation (Egypt) in this period. The colonial and revolution rules would get their first real test in the frozen held-out run. So three hard countries join the phase 4 dev set: DR Congo, India and China. They are labeled "rule-tuned, not held out" in every phase 4 result. The held-out set becomes 15 countries.
- **Order.**
  1. The prompt changes below are written before the dev run (v4.1).
  2. The 9 dev countries run on 1900–1969 (`ext-dev1`).
  3. Any fixes from that run make v4.2, which is frozen.
  4. The 15 held-out countries run once (`ext-ho1`).
- **Prompt changes in v4.1:**
  - the four additions above, with the three questions of addition 4 as a required step;
  - "look for transitional texts at each change of regime: what did they keep in force?";
  - "a scanned gazette with no text layer can't be quoted; find a transcription or a secondary source that quotes it".

  The brief names the city, not the regimes. The agents find the regimes themselves.
- **Budget.** The fetch budget stays at 45, so that cost compares directly with the 1970–2024 runs. In dev run 4 no agent used more than about 20. Use is reported. If dev agents hit the cap, it is raised for v4.2 and the change is reported.
- **Adjudication.** Disagreements between the two agents go to blind adjudication, as in phase 3 ([`adjudication.md`](adjudication.md)). The case file has only the two agents' statuses, with no benchmark side.

## Measures

| Measure | What it shows |
|---|---|
| Agent agreement by year, and adjudication outcomes | How often two independent routes reach the same status, and which was right when they didn't |
| Claims fully supported (model check) | Whether the quotes support the claims. Not whether the claim is about the right regime, city or date |
| Seam agreement, per agent | Consistency with the 1970 statuses (a necessary check) |
| Agreement with the closed-book probe, within 2 years | A contamination descriptor, not accuracy. The probe was free-form and scored against the benchmark, not the coding rule, so many differences will be definitional |
| Share of years unknown or "no written law", per country | Coverage. A country with more than half its years unknown or without written law is reported as not covered |
| Tokens, agent time, fetches | Cost, against the 1970–2024 runs |

**Accuracy needs the sampled human review.** Model checks and adjudication share the agents' model families and sources, so they can share errors. The plan's accuracy threshold needs a human sample. Allen deferred that review on 2026-12-23 and chose to declare phase 4 descriptive in advance: it reports the measures above and doesn't pass or fail hypothesis 3. When the review is scheduled:
- **Sample.** Countries, then changes and starting statuses within them, stratified by regime break and by unknown or no-written-law status, rather than loose claims.
- **Bound.** A cluster-aware lower bound, since claims within a country aren't independent.
- **Size and time.** About 150 items. At 2 to 4 minutes each, older and non-European texts being slower, that is 5 to 10 hours. The review also measures human minutes per verified history.

## Cost

Dev run 4 used about 1.5 million tokens for 6 countries over 55 years. Estimates:
- **Dev run (9 countries):** about 3 million tokens.
- **Held-out run (15 countries):** about 5 to 6 million tokens.
- **Adjudication:** more disagreements are likely than in phase 3, where 11 cases used about 1.7 million tokens. Budget 2 to 4 million.

In all, about 10 to 13 million tokens.

## Not decided here

- **Phase 5** (added strands on eight countries) waits until phase 4 is scored.
- **Second cities.** WBL collects a second city for some large economies. The pilot codes one city, as in phases 1–3.

## Review

A cold review (Sonnet, 2026-12-23) found ten points.

**Taken:**
1. **The recommended no-law option contradicted the lapse rule and dev run 4.** The recommendation is now a separate "no written law" status, scored as unknown.
2. **The no-law case wasn't bounded against rule 5.** Addition 4 now has three ordered questions, each recorded.
3. **The city's majority and the territory's majority could differ.** Addition 2 now codes WBL's woman, a local woman in the city, with a dated source for "majority".
4. **Colonial rules would first be tested in the frozen run.** DR Congo, India and China move to the dev set, labeled rule-tuned.
5. **Competing authorities and continuity.** The authority with effective control is coded. Codes continue through occupation, and the lapse rule is limited to repealed or suspended instruments.
6. **The seam is weaker than it looked.** It is now called a necessary check, mismatches are classed in advance, and changes near 1970 are reported separately.
7. **The probe comparison.** It is now a contamination descriptor, matched within 2 years. Rescoring the probe under the coding rule is not taken: for 1900–1969 there is nothing to rescore it against.
9. **The run could produce no readable result.** Phase 4 is declared descriptive unless the review is scheduled, adjudication is in the cost, and a coverage cutoff is set.
10. **Versions, budget and cities.** The versions are now v4.1 before the dev run and v4.2 frozen. The budget stays at 45. Cities are pinned.

**Partly taken:**
8. **"No benchmark" is overstated.** The reviewer's candidate benchmark (Hallward-Driemeier, Hasan and Rusu, 1960–2010) was checked on 2026-12-21: there is no public data. That part is not taken. Sampling changes and statuses with a cluster-aware bound is taken. Dates of famous reforms from memory aren't used as anchors, for the reason the probe exists.
