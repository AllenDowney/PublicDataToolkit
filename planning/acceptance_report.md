# Measuring change in acceptance of homosexuality: what we can contribute

Task 96. Written 2026-12-13 and revised twice the same day: after a cold review, and after Allen's direction (below). For Allen's review. Nothing is built yet.

## Direction (Allen, 2026-12-13)

Don't compete with existing reports or try to synthesize across them. Aim instead for a kind of measurement and analysis that an existing report could take in. Two capabilities make it novel:
1. **Modelling,** a step beyond descriptive statistics. It gives trends with honest uncertainty and decompositions like age, period and cohort.
2. **Agents doing qualitative research** that would be too expensive to do with people.

So the product is not a GGGR-style index. It is three things that others can use:
- a versioned set of estimates;
- a documented record of how each survey asked the question;
- analyses that need both.

Country pages are how people see them, not the point.

## Who already does what

| Work | What it provides | What it lacks that we could supply |
|---|---|---|
| [Williams Institute, Global Acceptance Index](https://williamsinstitute.law.ucla.edu/research/gai-update/) | A latent acceptance score for 175 countries, 1981–2020, pooled across surveys; the 2021 edition adds attitudes to transgender and intersex people. A [Legal Environment Index](https://williamsinstitute.law.ucla.edu/press/lei-press-release), 1990–2023 | Who changed (cohort or period); survey-level corrections; documented item wording for each survey; updates after 2020 |
| Our World in Data | Per-country charts of the WVS/EVS share, and of laws | A model: its chart shows raw shares, including Sweden 1996 reversed, which we reported to the WVS |
| [Equaldex](https://equaldex.com/equality-index) | Country pages, legal histories, a blended opinion index; crowd-edited | Sourced and verified evidence; trends with uncertainty |
| ILGA World Database; ILGA-Europe [Rainbow Map](https://www.ilga-europe.org/report/rainbow-map-2025/) | Legal frameworks with dates; an annual European ranking of laws | Opinion; how laws and opinion move together |
| [Gallup](https://news.gallup.com/poll/711716/global-acceptance-gay-lesbian-people.aspx), [Pew](https://www.pewresearch.org/short-reads/2025/08/20/many-in-middle-income-countries-are-uncomfortable-with-hypothetically-having-a-child-who-comes-out-as-gay/), [Ipsos](https://www.ipsos.com/en/ipsos/ipsos-pride-survey-2025) | Their own polls, reported as articles | Not our place; their data could enter later |
| The publishers (WVS, EVS) | The data and the documentation | Systematic checks across surveys; we have already found a reverse-coded survey and date errors |

Each of these has a gap that our work fills, so the outputs are designed to plug into them, not to replace them.

## What we can contribute

### 1. Modelled estimates: a dataset, not a ranking

A versioned table of estimates for each country, published with its methods. Each indicator, and why it is hard to get without a model:

| Indicator | What it says | Why it needs the model |
|---|---|---|
| Trend with uncertainty, by country and year | Acceptance in any year, with a band | Surveys are years apart, programs and modes differ, and single surveys can be off as a whole. The model separates these and says how far to trust a late change |
| Change per decade | Momentum | Same |
| Generation gap | How much more accepting the young are | Needs age-band curvature and survey effects |
| Who changed | The share of change from generations replacing one another, and from everyone changing | The age, period and cohort decomposition. It is stated with its assumption, and reported per country only where a check supports it (synthetic check S9 found cohort claims reliable only when pooled) |
| Built-in change from replacement | How much acceptance would rise if no one changed their mind and older cohorts were replaced by younger ones (UN WPP population by age) | Cohort profiles plus demographic projection. This forward-looking number appears in none of the reports above. It inherits the age-versus-cohort assumption, so it is reported at the headline assumption with the sensitivity range |
| Survey quality flags | Surveys that look reversed, read off as a whole, or have conflicting dates | Survey shocks from the model, plus the checks that found Sweden 1996 |

The program and mode offsets are estimated with their uncertainty and published, so a user can see how the WVS and EVS compare. Ranks are left to users. If the report shows any, they are tiers that hold across the sensitivity variants (DK treatment, offsets, population weights).

The release would go out as a PublicDataToolkit-style repository: a schema, a codebook for the estimates, versions, and terms checked. It holds aggregates only, since the IVS forbids redistributing the data files; first check what its terms say about per-country aggregates.

### 2. How each survey asked: an agent-built measurement record

Orange documented India's item in four surveys in an afternoon. It found the national questionnaires, quoted the item in English and Hindi, recorded the scale, and showed that a published note didn't apply to the surveys we use. A person would take days for that. Doing it for all 449 surveys that ask F118 would give a record no one has. For each survey it would hold:
- the item's wording in the original language and in English, quoted from the national questionnaire;
- the scale and its labels, and the order and format of the show card;
- how the survey was conducted (mode, fieldwork dates, sample), quoted from the method reports;
- differences from the master questionnaire, such as India 2001 and 2006, and anything odd (Sweden 1996).

Why it matters:
- **For the estimates:** survey-level covariates (mode, dates, wording variants) improve the model, and odd surveys are flagged with evidence rather than by eye.
- **For others:** measurement equivalence across countries and languages is the standard objection to cross-national attitude comparisons. A documented, quoted record of wording and translations is useful to the Williams Institute, OWID and the publishers themselves.
- **For the toolkit:** it is the natural extension of PDT's source documentation to the survey level, and it reuses the headless-browser and source-recording workflow orange already uses.

Rules:
- every field is a quotation with a document, page and archived copy;
- a second agent checks each record against its quote;
- a hand-checked sample gives the error rate before the record is published;
- translations into English are marked as agent translations.

### 3. Analyses that need both

**Do laws follow opinion, or lead it?** For each country, the timing of legal changes (decriminalization, civil unions, marriage, anti-"propaganda" laws) set against the modelled trend, with its uncertainty, around each change.
- The question has a literature; for example, studies of same-sex unions in Europe asking whether recognition shifted attitudes. Our addition would be wider coverage, trend bands in place of before-and-after points, and dates that are sourced.
- Legal dates come from the ILGA World Database or the Williams Legal Environment Index, once their terms are recorded. Agents reconcile conflicts and add sourced evidence. Each entry records separately the dates of enactment, court ruling, taking effect and repeal, with their precision, and whether the change was national or subnational.
- The results describe timing. They don't make causal claims, and the pages say so.

**Survey-quality audit, fed back to the publishers.** Run the model's checks and the agent's documentation checks over every survey, and report the problems as documented findings, as was done for Sweden 1996. That improves the data for everyone, including the other reports. Correspondence is drafted outside this repo.

### 4. Generality: the same machinery for other items

The pipeline doesn't depend on homosexuality. The other justifiability items run on the same 1–10 scale over the same surveys: abortion, divorce, euthanasia, suicide, prostitution, casual sex. So do the "neighbours" items (A124_09 and the rest). Once the first item is done, each further one costs little. A set of estimates and a measurement record for many items is a larger contribution than any one report. It also tests the claim that PDT makes this kind of work cheap. This is worth stating as the long-run direction, without committing to it yet.

The nearest next item is already planned. Task 95's plan records A124_09, "would not like to have homosexuals as neighbours", for later analysis. It is a social-distance item, a different construct from "justifiable". Afrobarometer asks a similar neighbours question (Rounds 7–9), so it is also the bridge to African countries, which the WVS/EVS cover thinly.

## What people see

A modest site: a page for each country (trend with data points and band, the indicators above, the survey record, later the legal timeline), a methods page, and the data downloads. GGGR's consistent country-profile layout is the model. Its index is not. The review figures (HomophobiaWVS review/countries/) are a first draft of the country figure.

## Order of work

1. **Estimates dataset, version 0.1:** the indicators above for the 55 countries, from the current fits. Add the built-in-change projection first, since it's new. Run the sensitivity variants, and check the terms for aggregates.
2. **Measurement record pilot:** about 30 surveys (the six post 1 countries, all their surveys), with verification and an error rate. If the error rate is low, extend to all 449.
3. **Law and opinion timing pilot:** the same six countries, legal dates from an existing database, with the full record format.
4. **Country pages,** generated from 1–3.
5. **Afterwards:** the audit across all surveys; then other items.

Each step goes through a planning doc and a cold review in HomophobiaWVS, as before. Fits run on Unity.

## Keeping it current

- A new WVS or EVS release triggers a rebuild of pdt-wvs and pdt-evs. The fits rerun, the estimates get a new version with a note on what changed, and the measurement record is extended to the new surveys.
- Legal dates are checked against the source database on each release, not by a scheduled agent, until someone owns a review queue.
- Other surveys (ISSP first, as the closest item) are deferred. Pooling different questions is what the Global Acceptance Index already does.

## Risks

- **Misuse.** Estimates on this topic can be quoted as a shaming table or as asylum evidence. The methods page states that this is one survey item and not a safety assessment. Answers in repressive countries may be biased by fear and refusal.
- **Selection.** The 55 countries aren't a global sample.
- **One item.** "Justifiable" is a moral judgment, not support for rights.
- **Agent errors.** Misquoted wording or misdated laws would undermine the estimates. That is the reason for the quotes, the verification and the measured error rates.
- **The decomposition's assumption.** Who changed and built-in change both depend on the age-versus-cohort assumption. They are published with it stated and with the sensitivity range.
- **Maintenance.** Everything has to be rerunnable from scripts. Nothing depends on manual curation that no one owns.
- **Terms.** Check the IVS terms on per-country aggregates, and record the legal databases' terms, before publishing anything built from them.

## Questions for Allen

1. **Order:** estimates first, then the measurement record pilot, then the law and opinion timing pilot. Or is the measurement record, the most distinctive use of agents, the place to start?
2. **Built-in change:** is the replacement projection worth adding to the estimates now?
3. **Audience:** should the outputs be designed with the Williams Institute and OWID in mind as possible users, which would mean matching their country codes and year conventions, without contacting anyone yet?
4. **Other items:** keep the generalization to other justifiability items as a stated long-run aim only, or plan a second item soon?

## History

- First draft (2026-12-13): a GGGR-style report with a ranking.
- Cold review (Sonnet agent, same day): nine findings, all accepted. The prior-art claim was too strong, since the Global Acceptance Index is a per-country time series. A ranking is fragile on these data (extrapolation, offsets, mode, DK). The rules for agent research needed structured records, quoted evidence, independent verification and a measured error rate. Other surveys ask different questions. The misuse risk was understated.
- Allen's direction (same day): contribute measurement and analysis that existing reports could take in, built on modelling and agent research. That produced this version. The rejected composite score, the short pages for countries with few surveys and the annual editions are gone.
