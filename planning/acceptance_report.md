# A country report on acceptance of homosexuality

Task 96. A design for turning the HomophobiaWVS site into a report: one page per country and summary pages that compare countries, possibly with a ranking. The inspiration is the layout of the World Economic Forum's Global Gender Gap Report (GGGR). Written 2026-12-13 and revised the same day after a cold review (the triage is at the end). For Allen's review. Nothing is built yet.

## The idea in brief

- Phase 1 reports only the quantitative results from the WVS/EVS analysis (Task 95). Each country gets a page with its trend and uncertainty, and with who changed where the data support it. Comparison pages follow, and a ranking comes second.
- Phase 2 adds legal and historical context to each country page. Legal facts come from maintained databases first, and agents fill gaps under strict sourcing and verification rules.
- Phase 3 keeps the report current as new waves and possibly other surveys arrive.

## What already exists

| Report | Publisher | What it measures | Coverage | Country pages | Updated |
|---|---|---|---|---|---|
| [LGBTI Global Acceptance Index](https://williamsinstitute.law.ucla.edu/research/gai-update/) | Williams Institute, UCLA | A latent acceptance score for each country and year, pooled from many cross-national surveys including WVS/EVS (Bayesian IRT). The 2021 edition adds attitudes toward transgender and intersex people | 175 countries and locations, 1981–2020 | No; a report with per-country tables | Editions in 2019 and 2021; the [2024 work](https://williamsinstitute.law.ucla.edu/publications/lgbt-acceptance-legal-inclusion) relates it to legal indices |
| [Legal Environment Index](https://williamsinstitute.law.ucla.edu/press/lei-press-release) | Williams Institute | Legal inclusion | Global, 1990–2023 | No | 2024 |
| [Equaldex](https://equaldex.com/equality-index) | Equaldex (crowd-edited) | An Equality Index averaging a legal index (13 issues) and a public opinion index; also [per-survey pages](https://www.equaldex.com/surveys/support-for-the-right-of-gay-and-lesbian-people-to-live-freely-2020) such as the ESS item by country | Global | Yes, with legal histories | Continuous |
| [Rainbow Map](https://www.ilga-europe.org/report/rainbow-map-2025/) | ILGA-Europe | Laws and policies, 0–100% | 49 European countries | Yes | Annual |
| ILGA World Database | ILGA World | Legal frameworks, with dates | Global | Yes | Continuous |
| [Global Barometer of Gay Rights](https://theconversation.com/most-countries-score-an-f-on-our-lgbt-human-rights-report-card-78732) | Franklin & Marshall | 29 legal and social factors; letter grades | About 200 countries | No | Through 2020 (not verified) |
| [Gallup World Poll](https://news.gallup.com/poll/711716/global-acceptance-gay-lesbian-people.aspx) | Gallup | "Is your area a good place to live for gay or lesbian people?", which asks about perceived climate rather than one's own view | 120+ countries a year since 2005 | No; news articles | Annual |
| [Pew Global Attitudes](https://www.pewresearch.org/short-reads/2025/08/20/many-in-middle-income-countries-are-uncomfortable-with-hypothetically-having-a-child-who-comes-out-as-gay/) | Pew | "Should society accept homosexuality?" | 25–40 countries in some years | No; reports | Irregular |
| [Ipsos Pride Survey](https://www.ipsos.com/en/ipsos/ipsos-pride-survey-2025) | Ipsos | Online opinion on LGBT+ issues | 26 countries | No | Annual |
| Our World in Data | OWID | Per-country charts of the WVS/EVS share and of laws, with no model | Global | Chart pages | Occasional |

So country-by-country trends already exist: the Global Acceptance Index has a score for each country and year, and OWID charts the raw WVS/EVS shares. What's missing is narrower: a set of per-country pages built openly from the survey data, with modelled trends and their uncertainty, an account of who changed, and a rebuild when new data arrive. Whether the Global Acceptance Index publishes uncertainty for each country is still to be checked in Flores (2021) before the report claims anything new on that point.

## What this report would add, and what it wouldn't

It adds:
- **Modelled trends with honest uncertainty for each country,** including a principled reading of late changes (the late-dips figure in post 1).
- **Who changed:** generations replacing one another against everyone changing (post 2). It is shown per country only where a check supports it, since synthetic check S9 found cohort claims reliable only when pooled.
- **Reproducibility and updates.** It is built from pinned dataset repos with scripts, and it is a showcase for PublicDataToolkit.

It doesn't:
- **match the Global Acceptance Index on coverage.** That index covers 175 countries; this report has 55 with trends, mostly in Europe and the Americas. A "global ranking" of 55 countries on one item would read as a weaker version of that index. So the ranking is secondary, and the report cites the index and says how they differ.
- **measure acceptance of LGBTI people in general.** It rests on one moral-judgment item ("justifiable"), not support for rights or attitudes toward transgender people.

The recommendation is to lead with trends and who changed, borrow GGGR's consistent country-profile layout, and not frame the report as a GGGR-style index.

## Phase 1: the quantitative report

### Pages

| Page | Contents |
|---|---|
| Home | The headline (acceptance rose in 46 of the 55 countries studied, which is not a global sample), a map, and how to read the report |
| Country (55) | The trend with data points and band; change per decade; the generation gap; who changed, where supported; data notes (flagged surveys, program and mode changes) |
| Comparisons | Regions; fastest and slowest change; the generation gap by country |
| Ranking (secondary) | Tiers with rank intervals, as described under Scoring |
| Methods | Data, the outcome, the models, the country rule (country_rule.md), the ranking rule, limits, a use statement |
| Data | Downloadable aggregate tables, if the WVS/EVS terms allow them (to be checked) |

The country page is the core of the report. It should be one screen with the same layout for every country. The review figures (HomophobiaWVS review/countries/) are a first draft of its main figure. Short pages for the 61 countries with only one or two surveys are deferred.

### Scoring

Recommended: each country's acceptance share at a reference year (e.g. 2022), at a program-neutral level, published as tiers with 90% rank intervals. Change per decade and the generation gap are reported beside it, not combined into it. A composite score is not proposed: it would mix a level with a rate of change under arbitrary weights.

The level is fragile on these data, so before any rank is published:
- **Extrapolation:** check that each country's band widens with the gap since its last survey, so its rank interval widens automatically, rather than applying a fixed cutoff. Check that the trend model doesn't extrapolate with false confidence.
- **Offsets:** the program-neutral level depends on the EVS–WVS house effect and on the mode decision. Countries surveyed by only one program are shifted systematically. The rank intervals must carry that uncertainty.
- **Variants:** compute ranks under each sensitivity variant: DK treatment, the mode term, the house-effect prior and population weights. Publish a country's tier only if it holds across the variants, and otherwise mark it as uncertain.
- **Clustering:** posterior intervals are model-based. The posts needed clustered intervals, and the rank intervals need the same check.

### Prerequisites from Task 95

- The mode decision (blue's planning note, in progress). EVS 2017's split-sample experiment shows a much smaller effect than the hierarchical fit's estimate (−0.10 against −0.37 logits), so the fit's estimate may be mostly real change.
- A program-neutral level, and which model draws the country curves: per-country or hierarchical.
- The sensitivity runs listed under Scoring.

### Build

The report extends the jb/ Jupyter Book, or a separate book next to it. Country pages are generated from a template and the aggregate tables. Fits run on Unity, and the figures and tables are committed.

## Phase 2: legal and historical context

For each country, the page gets:
- a legal timeline: decriminalization, equal age of consent, anti-discrimination law, civil unions, marriage, adoption, and constitutional bans;
- notable events: court rulings, referendums, anti-"propaganda" laws.

### Rules

1. **Existing datasets first.** Legal dates come from a maintained database (the ILGA World Database or the Williams Legal Environment Index), with its terms recorded before use. Equaldex is crowd-edited, so it is a lead to check, not a source. Agents fill gaps and check conflicts.
2. **Structured records.** Each entry records:
   - the event type and jurisdiction, national or subnational;
   - the dates of enactment, ruling, effect and repeal, with their precision;
   - its status: de jure, de facto or contested.

   Most misdating comes from mixing these dates up. Repeals and reinstatements are kept as a sequence.
3. **Quoted evidence.** Each claim stores a quoted passage from its source, the URL, an archived copy and the retrieval date.
4. **Independent verification.** A verifier that didn't write the entry checks each claim against its quote. It is a different model or prompt, and a person for a sample.
5. **A measured error rate.** The pilot is labelled by hand, and scaling up waits until its error rate is below a stated threshold.
6. **Gaps stay gaps.** A missing entry is shown as missing, not as "none".
7. **No story for every dip.** A period with no events is allowed and expected.
8. **No causation by placement.** Events go on a separate timeline strip under the trend, not on the curve, and the page says that closeness in time isn't evidence of cause.
9. **Labelled as derived.** Agent-researched text is marked as such on the page, separate from the survey results.

Pilot on the six post 1 stories: the US, Spain, Japan, Poland, Russia and Peru. Include at least one country where sources conflict, to test the verifier. The US needs subnational handling.

## Phase 3: keeping it current

| Source of change | How the report picks it up |
|---|---|
| A new WVS or EVS release | Rebuild pdt-wvs and pdt-evs, rerun the fits on Unity, regenerate every page, and write a page on what changed |
| Legal changes | A manual quarterly check against the legal database; a scheduled agent only once someone owns its review queue |
| Other surveys | One survey first, as a validation test rather than for coverage: the ISSP religion modules ask about "sexual relations between two adults of the same sex", the item closest to WVS F118 |

Other surveys don't ask the same question:
- the ESS asks whether gays and lesbians should be free to live as they wish (a rights item; its rounds need checking);
- LAPOP asks about same-sex marriage (rights);
- Afrobarometer asks about homosexuals as neighbours (social distance; Rounds 7–9);
- Pew asks whether society should accept homosexuality, in some years only.

Pooling them is a latent-variable project, which is what the Global Acceptance Index already does. So they are deferred. Each would also need its terms checked and would be a new PublicDataToolkit dataset.

Dated annual editions are deferred until the pilot shows the pages are used.

## Risks

- **Misuse of a ranking.** A ranked list of countries on this topic can be quoted as a shaming table or as asylum evidence. The site needs a use statement: the ranking reflects one survey item and is not a safety assessment. In repressive countries, answers may also be biased by fear and refusal.
- **Selection.** The 55 countries aren't a global sample. Every summary has to say so.
- **One item.** "Justifiable" is a moral judgment. Every page says what the item asks.
- **Errors in legal facts.** These would discredit the quantitative work. That is the reason for the rules above.
- **Maintenance.** Rebuilds, fits and legal checks are a standing cost. The plan names no owner beyond the current threads, so phase 3 is scoped to what can be rerun from scripts.
- **Terms.** The IVS forbids redistributing the data files. Check what it says about derived aggregates published per country, and record the terms of every legal database before use.
- **Overlap with the Williams Institute.** Cite the Global Acceptance Index and state the difference.

## Questions for Allen

These come after the mode decision and the sensitivity runs, since the ranking depends on them.

1. **Framing:** lead with country trends and who changed, with the ranking secondary (recommended), or a ranking-led index?
2. **Ranking:** tiers with rank intervals, published only where stable across variants (recommended), or no ranking?
3. **Where it lives:** grow the HomophobiaWVS jb/ book into the report, with the posts as a section, or keep a separate site?
4. **Phase 2:** go ahead with the pilot on six countries under the rules above, once the legal databases' terms are recorded?
5. **Phase 3:** test the ISSP as a second survey (a PublicDataToolkit dataset), or defer all other surveys?

## Next steps

1. Check whether the Global Acceptance Index publishes uncertainty (Flores 2021), and what the WVS/EVS terms say about per-country aggregates.
2. After the mode decision: rank-stability runs across the variants.
3. Allen answers the questions.
4. A prototype country page for three countries. Blue builds it in HomophobiaWVS.

## Review triage (2026-12-13)

A cold review (Sonnet agent) made nine findings. All were accepted except where noted.

| Finding | Decision |
|---|---|
| "Nothing like this exists" was too strong; the Global Acceptance Index is a per-country time series and its 2021 edition covers transgender and intersex attitudes; Pew, Ipsos, Equaldex survey pages and OWID charts were missing | Accepted; the claim is narrowed, and the rows are added. The index's uncertainty is to be checked |
| Table details (Gallup's construct, Equaldex's method) | Accepted |
| The gap is real for openness, who changed and honest intervals, but the ranking is the weakest point | Accepted; the ranking is secondary, and the framing borrows GGGR's layout, not its index |
| Scoring is fragile: extrapolation, offsets, mode, DK, clustering | Accepted; ranks are published only where stable across variants. The reviewer's figures for the house effect by overlap and for DK effects on curvature weren't checked here, so they aren't repeated in the plan |
| Phase 2 rules not enough | Accepted; structured records, quoted evidence, independent verification, a measured error rate, gaps, subnational law, no causation by placement |
| Phase 3 surveys measure different things | Accepted; the ISSP as a validation test, the rest deferred |
| Risks understated: misuse and asylum, selection, maintenance, terms | Accepted |
| Cuts: composite option, short pages, annual editions, scheduled legal agent | Accepted; the composite is dropped, and the rest deferred |
| Process: decide the ranking after mode and the sensitivities | Accepted |
