# A country report on acceptance of homosexuality

Task 96. A design for turning the HomophobiaWVS site into a report: one page per country and summary pages that compare countries, possibly with a score or ranking. The model is the World Economic Forum's Global Gender Gap Report (GGGR). Written 2026-12-13, for Allen's review. Nothing is built yet.

## The idea in brief

- Phase 1 reports only the quantitative results from the WVS/EVS analysis (Task 95). It has a page for each country, comparison pages and a ranking that shows its uncertainty.
- Phase 2 adds agent-researched context to each country page: legal status and protections over time, and the events that coincide with changes in opinion. All of it is sourced, labelled as derived, and reviewed before it's published.
- Phase 3 keeps the report current. It is rebuilt when new survey waves appear, other surveys are added through PublicDataToolkit, and a scheduled check catches legal changes.

## What already exists

| Report | Publisher | What it measures | Coverage | Country pages | Updated |
|---|---|---|---|---|---|
| [LGBTI Global Acceptance Index](https://williamsinstitute.law.ucla.edu/publications/global-acceptance-index-lgbt/) | Williams Institute, UCLA | Acceptance: a latent score from many cross-national surveys, WVS/EVS among them, on a 1–10 scale | 175 countries and locations, 1981–2020 | No; a report with tables | Editions in 2019 and 2021; the [2024 work](https://williamsinstitute.law.ucla.edu/publications/lgbt-acceptance-legal-inclusion) relates it to legal indices rather than updating the ranking |
| [Legal Environment Index](https://williamsinstitute.law.ucla.edu/press/lei-press-release) | Williams Institute | Legal inclusion | Global, 1990–2023 | No | 2024 |
| [Equaldex Equality Index](https://equaldex.com/equality-index) | Equaldex (collaborative) | The average of a legal index (13 issues) and a public opinion index, 0–100 | Global | Yes, with legal histories | Continuous, edited by users |
| [Rainbow Map](https://www.ilga-europe.org/report/rainbow-map-2025/) | ILGA-Europe | Laws and policies, 0–100% | 49 European countries | Yes | Annual |
| ILGA World Database | ILGA World | Legal frameworks, with dates | Global | Yes | Continuous |
| [Global Barometer of Gay Rights](https://theconversation.com/most-countries-score-an-f-on-our-lgbt-human-rights-report-card-78732) | Franklin & Marshall | 29 factors, legal and social; letter grades | About 200 countries | No | Up to 2020 |
| [Gallup World Poll](https://news.gallup.com/poll/711716/global-acceptance-gay-lesbian-people.aspx) | Gallup | "Is your area a good place for gay or lesbian people?" | About 120–140 countries a year since 2005 | No; news articles | Annual |
| Our World in Data | OWID | Charts of WVS/EVS opinion and of laws | Global | Chart pages | Occasional |

Nothing like this exists yet. The Williams Institute's Global Acceptance Index is the closest. It also pools survey data, covers more countries and surveys, and includes the WVS and EVS. But it is a report with tables rather than a page for each country, its ranking was last updated with data through 2020, and it gives no account of who changed. Equaldex has country pages and legal histories, but its opinion score is a blend of polls with no trends or uncertainty, and anyone can edit it.

## What this report would add

- **Trends with uncertainty for each country,** from a model that says how far to trust a late change (the late-dips figure in post 1). No existing report shows a country's trajectory with bands.
- **Who changed.** For each country, how much of the change came from generations replacing one another and how much from everyone changing (post 2). Nobody publishes this by country.
- **Reproducibility and updates.** It is built from pinned dataset repos with scripts, so a new wave updates every page. That also makes it a showcase for PublicDataToolkit.
- **An honest ranking.** Ranks come with intervals and tiers, not false precision. Most indices rank countries with no uncertainty at all.

What it can't do as well as the others: it covers fewer countries (55 with enough surveys, 116 with any), and it measures one question, homosexuality's justifiability, not acceptance of LGBTI people in general or of transgender people.

## Phase 1: the quantitative report

### Pages

| Page | Contents |
|---|---|
| Home | The headline (acceptance rose in 46 of 55 countries), a world map of the latest level, and how to read the report |
| Ranking | Countries by estimated acceptance at a reference year, with rank intervals, tiers and change per decade |
| Comparisons | Regions; fastest and slowest change; the generation gap by country; the who-changed split by country |
| Country (55) | Level and rank; the trend with data points and band; change per decade; the generation gap; the who-changed split where the data support it; data notes (flagged surveys, program and mode changes) |
| Short country pages (about 61) | Countries with one or two surveys: the survey results only, with no trend or rank |
| Methods | Data, the outcome, the models, the ranking rule, limits |
| Data | Downloadable aggregate tables (the IVS terms allow figures and aggregates, not microdata) |

The country page is the core of the report, as GGGR's economy profiles are. It should be one screen with the same layout for every country, so readers can compare pages. The review figures (HomophobiaWVS review/countries/) are a first draft of its main figure.

### Scoring

The options are:

| Option | What it is | For | Against |
|---|---|---|---|
| A. Level at a reference year | The model's acceptance share in a common year (e.g. 2022), at a program-neutral level; ranked by posterior median, with a 90% rank interval | One clear quantity; uncertainty is natural | Countries last surveyed long ago need extrapolation |
| B. A composite (GGGR-style) | A weighted average of level, change and generation gap | Looks like GGGR | The weights are arbitrary, and combining a level with a rate of change muddles what the score means |
| C. Tiers only | Groups by level (e.g. below 20%, 20–40%, ...), plus momentum | Robust | Less engaging, no headline rank |

The recommendation is A, shown in tiers, with change per decade and the generation gap reported beside it, not combined into it. Mark countries whose last survey is more than about eight years before the reference year as extrapolated, or leave them out of the rank. The posterior gives rank intervals directly, and presenting ranks with intervals is itself a contribution. A legal score, if wanted, comes in phase 2 from an existing index rather than one of our own.

### Prerequisites from Task 95

- The mode question (blue's planning note, in progress) decides how the curves end. The early evidence is that EVS 2017's split-sample experiment shows a much smaller effect than the hierarchical fit's estimate (−0.10 against −0.37 logits). So the fit's estimate may be mostly real change.
- A program-neutral level for the curves, and a decision about which model draws the country curves (per-country or hierarchical).
- Per-country estimates of who changed are reliable only for long series (synthetic check S9: cohort claims are pooled). The country pages should show them only where a check supports them.

### Build

The report extends the jb/ Jupyter Book, or a separate book alongside it. Country pages are generated from a template and the aggregate tables, as dataset sites are generated in PublicDataToolkit. Fits run on Unity, and the figures and tables are committed.

## Phase 2: agent-researched context

For each country:
- a legal timeline: decriminalization, equal age of consent, anti-discrimination law, civil unions, marriage, adoption, and constitutional bans;
- events: major court rulings, referendums, campaigns, and political turns such as anti-"propaganda" laws.

These are drawn on the country's trend figure.

Rules, following this repo's rule on source facts:
- **Prefer an existing dataset over research.** Legal dates should come from a maintained database where its terms allow: the ILGA World Database, the Williams Legal Environment Index or Equaldex, with each one's terms recorded first. Agents fill gaps and check conflicts. They are not the primary source.
- **Every claim is sourced.** A link to a primary or reputable secondary source, with a retrieval date.
- **Labelled as derived.** Agent-written text is marked as such on the page, separate from the survey results.
- **Reviewed before publishing.** A second agent checks each claim against its source, and conflicts between sources are shown, not resolved silently. Allen reviews a sample.
- **No causal claims from coincidence.** The page can show that a law and a change in opinion happened close together. It doesn't say one caused the other.

This is the costliest phase and the most likely to go wrong. It should be piloted on five or six countries (the post 1 stories: the US, Spain, Japan, Poland, Russia, Peru) before it is scaled up.

## Phase 3: continuous updating

| Source of change | How the report picks it up |
|---|---|
| A new WVS or EVS release | pdt-wvs and pdt-evs are rebuilt, the fits rerun on Unity, and every page regenerates; a "what changed since the last edition" page lists moved ranks and new surveys |
| More surveys through PublicDataToolkit | The European Social Survey (an item on gays and lesbians living as they wish, every two years since 2002), LAPOP AmericasBarometer (same-sex marriage), Afrobarometer (homosexual neighbors), Pew Global Attitudes ("society should accept homosexuality") and the ISSP religion modules. Each needs its terms checked and a harmonization decision, and each is a new PDT dataset |
| Legal changes | A scheduled agent compares the legal sources with the report's timeline and opens a review item. Nothing is published without review |

Editions: an annual dated edition, as GGGR does, with the site showing the latest. Earlier editions are kept so ranks can be compared over time.

Adding other surveys is the biggest step. It would cover more countries and years, add a second measure, and give the toolkit a harmonization test across surveys. But different questions don't measure the same thing, so combining them is a modelling project in its own right, as the Williams index's latent score shows.

## Risks

- **Ranking countries on a sensitive topic.** A low rank can be used against a country or its people. The methods page and the tiers should keep the ranking from claiming more than it can support.
- **One question.** "Justifiable" is a moral judgment, and it isn't the same as support for rights or social acceptance. The report should say so on every page.
- **Agent research errors.** Invented or misdated laws would discredit the quantitative work. That is why existing datasets come first, with source checks and labels.
- **Overlap with the Williams Institute.** The report should cite the Global Acceptance Index and say how it differs, rather than compete with it.
- **Terms.** The IVS files can't be redistributed, so the report's data downloads are aggregates. Each added survey and legal database needs its terms recorded.

## Questions for Allen

1. Scope of phase 1: the 55 countries with trends only, or the short pages for the other 61 too?
2. Scoring: a level at a reference year with rank intervals and tiers (recommended), a composite, or tiers only?
3. Where it lives: grow the HomophobiaWVS jb/ book into the report, with posts as a section, or keep a separate site?
4. Phase 2 sources: may agents use Equaldex and the ILGA World Database as primary legal sources, subject to their terms?
5. Phase 3: is adding the ESS and other surveys in scope, as a PublicDataToolkit task?

## Next steps

1. A cold review of this plan by an agent.
2. Allen answers the questions above.
3. After the mode decision and post 1: a prototype country page for three countries and a draft ranking page. Blue builds them in HomophobiaWVS.
