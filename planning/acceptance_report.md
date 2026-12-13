# Measuring change in acceptance of homosexuality: what we can contribute

Task 96. Written 2026-12-13 and revised three times the same day: after a first cold review, after Allen's direction, and after a second cold review together with Allen's decisions. The history is at the end. Nothing is built yet.

## Direction (Allen, 2026-12-13)

Don't compete with existing reports or try to synthesize across them. Contribute measurement and analysis that an existing report could take in. Two capabilities make it novel:
1. **Modelling,** a step beyond descriptive statistics. It gives trends with honest uncertainty and decompositions like age, period and cohort.
2. **Agents doing qualitative research** that would be too expensive to do with people.

## Decisions (Allen, 2026-12-13)

| Question | Decision |
|---|---|
| Order | The estimates first, then the measurement record pilot, then the laws and opinion timing pilot |
| Replacement projection | Add it to the estimates now |
| Audience | Design for the Williams Institute and OWID as possible users: their country codes and year conventions. Contact no one yet |
| Other items | A124_09 (homosexuals as neighbours) soon, as the second item. The other justifiability items are a long-run aim |
| Laws and opinion | A good choice to pursue |

## Who already does what

| Work | What it provides | What it lacks that we could supply |
|---|---|---|
| [Williams Institute, Global Acceptance Index](https://williamsinstitute.law.ucla.edu/research/gai-update/) | A latent acceptance score for 175 countries, 1981–2020, pooled across surveys; the 2021 edition adds attitudes to transgender and intersex people. A [Legal Environment Index](https://williamsinstitute.law.ucla.edu/press/lei-press-release), 1990–2023 | Who changed; survey-level corrections; documented item wording for each survey; updates after 2020 |
| Our World in Data | Per-country charts of the raw WVS/EVS share, and of laws | A model, and the corrections (its chart has Sweden 1996 reversed) |
| [Survey Data Recycling](https://wp.asc.ohio-state.edu/dataharmonization/?p=1266) (Ohio State and Polish Academy of Sciences) | Harmonization controls and source-item properties for 23 survey projects, including WVS and EVS | Quoted wording and translations of this item in each national questionnaire, and its mode and show card |
| [Equaldex](https://equaldex.com/equality-index); ILGA World Database; ILGA-Europe [Rainbow Map](https://www.ilga-europe.org/report/rainbow-map-2025/) | Legal histories and frameworks; a European ranking of laws; Equaldex is crowd-edited | Opinion trends with uncertainty; how laws and opinion move together |
| Studies of laws and attitudes: [Aksoy, Carpenter, De Haas and Tran](https://www.iza.org/publications/dp11743) (ESS 2002–2016, same-sex union recognition, about +3.6 points); Abou-Chadi and Finnigan; Flores and Barclay (the last two still to be checked) | Designs that identify effects, mostly in Europe | Wider coverage, beyond Europe and over a longer span |
| [Gallup](https://news.gallup.com/poll/711716/global-acceptance-gay-lesbian-people.aspx), [Pew](https://www.pewresearch.org/short-reads/2025/08/20/many-in-middle-income-countries-are-uncomfortable-with-hypothetically-having-a-child-who-comes-out-as-gay/), [Ipsos](https://www.ipsos.com/en/ipsos/ipsos-pride-survey-2025) | Their own polls | Not our place |

Decompositions of attitude change into cohort replacement and change within cohorts exist for single countries, such as the US General Social Survey. A per-country set across 55 countries, with uncertainty and checks, doesn't.

## Step 0: terms

Before building anything, read the IVS conditions of use for published aggregates by country and year. The data files can't be redistributed, but the question is whether a downloadable table of estimates can be. Record the answer with its date. Then choose an open licence for our outputs (OWID needs one).

**Done, 2026-12-13.** The IVS Conditions of Use apply to both trend files. They are recorded in pdt-wvs and pdt-evs dataset.yaml, from the copies saved on 2026-12-09. They say: "The data are available without restrictions, provided that 1. They are used for non-profit purposes (scientific publications, research, teaching and similar) 2. Data files are not redistributed 3. Correct citations are provided wherever results based on the data are published." In addition, a citation or copy of each completed report goes to the EVS and WVS.

- **Aggregates are allowed.** A table of model estimates by country and year is a result based on the data, not a data file. The Conditions forbid redistributing data files and require citations wherever results are published, so they expect results to be published. They don't mention derived aggregates explicitly. Under the terms rule (comply; where the terms are silent, proceed with a dated basis), we proceed. The precedents: OWID publishes WVS/EVS-derived country-year shares, and the Williams Institute publishes country scores built partly from the WVS and EVS.
- **What we must do:**
  - Our use must stay non-profit: research and publication, no commercial product.
  - Every release and page cites both trend files as the publishers specify, in a references section.
  - A citation of each completed publication goes to the EVS and WVS repositories, as HomophobiaWVS's CLAUDE.md already requires.
  - No row-level data, and no tables fine enough to reconstruct respondents. Cell counts by country, year and age band are aggregates, but don't publish cells below about 30 respondents.
- **Our licence:** CC BY 4.0 for the estimates and the measurement record, the licence OWID uses, with a notice that the underlying survey data are under the IVS Conditions of Use and must be obtained from the publishers. The Conditions bind our use of the data. They don't restrict how others use our published results.
- **Still to record:** the terms of the legal databases (ILGA World, the Williams Legal Environment Index) before Output 3 uses them, and the terms of each questionnaire source for the quotes in Output 2. Short quotations with citation are ordinary scholarly use.

## Output 1: the estimates dataset

A versioned table of estimates for each country, in a PublicDataToolkit-style repository with a schema, a codebook, versions and recorded terms. Countries use ISO3 codes and OWID entity names (HomophobiaWVS already has owid_entities.csv), and years are calendar years of fieldwork, with an OWID-ready side file on OWID's wave-end years (Allen, 2026-12-13).

| Indicator | What it says | Notes |
|---|---|---|
| Trend with uncertainty | Acceptance in each country and year, with a band | Program and mode offsets estimated and published. Bands are too narrow near sharp turns (synthetic check: about 71% coverage), so each country carries a "sharp turn" caveat where its data show one |
| Change per decade | Momentum | |
| Generation gap | How much more accepting the young are | |
| Who changed | The shares of change from replacement and from change within cohorts | Stated with its assumption; per country only where synthetic check S9 supports it, otherwise pooled or by region |
| Replacement-only drift | A counterfactual: how much acceptance would change over the next 10, 20 and 30 years if cohort profiles stayed fixed and the population aged (UN WPP 2024) | Not a forecast. It leaves out change within cohorts, which was 56–61% of past change. It depends on the age-versus-cohort assumption f: near zero if the whole age gap is aging. It is published as a curve over f, with the headline at f ≈ 0, matching the posts' framing. Per country only where supported |
| Survey flags, from the model | Surveys that read off as a whole (large shocks) | Labelled as model-derived |
| Survey flags, from documentation | Reversed coding, wording variants, date conflicts | Labelled as documented, with the source; kept separate from the model's flags |
| Comparison with the Global Acceptance Index | Our level against theirs for each country and year where both exist | Makes the series easy to compare and absorb |

No ranks or tiers: users can make their own.

## Output 2: the measurement record

What it is: for each survey that asks F118, documentation quoted from the national questionnaire and method reports:
- the item's wording in the original language;
- the scale and its labels;
- the show card;
- the mode and fieldwork dates;
- differences from the master questionnaire.

It complements Survey Data Recycling, which documents harmonization at the project level, and cites it. It doesn't claim measurement equivalence, which a single item can't establish. What it gives is the evidence needed to judge comparability, survey by survey.

### Verification

1. **Machine-checked quotes.** Each quoted field is stored with the document's archived copy and a content hash. A script checks that the quote appears as a string in the archived text. For scans, the check runs against an OCR text whose page image is kept.
2. **Right-document check.** A second agent, with a different prompt, finds the document again from the survey identifier and confirms it is the national questionnaire for that survey and year. Quote matching can't catch an error like the wrong survey year, the master questionnaire in place of the national one, or a back-translation.
3. **A threshold set in advance.** Key fields are the wording, the scale and the mode. The record is extended beyond the pilot only if the upper 95% bound on each key field's error rate is below 5%. With zero errors, that needs about 60 records per field type. The sample is stratified by language, script and region, because errors cluster. Allen or a delegate checks the sample by hand.
4. **Translations aren't evidence.** English glosses are marked as agent translations and used only as aids. Where possible, a few languages get a spot-check by a bilingual reader.

Its value to the estimates is a hypothesis. Survey covariates from the record go into the model only if a fit with them beats one without.

## Output 3: laws and opinion, timing

For each country with a legal change (decriminalization, civil unions, marriage, anti-"propaganda" laws): what opinion did around the change. The aim is a descriptive comparison with wider coverage than the European studies, not a new causal estimate.

The design avoids building in the answer. A smoothed curve bends before a step, so it would make opinion look as if it led the law by construction. Therefore:
- **Use survey-level cells,** not the smoothed trend, for the timing comparison.
- **Require a survey within about 3 years on each side** of the change; other countries are listed but not analysed.
- **Run placebo tests:** random dates, and a synthetic step run through the same pipeline, to show what the method finds when there is no effect and when there is one.
- **Replicate first:** an Aksoy et al.-style staggered-adoption design on the WVS/EVS for European countries, to check that our data give their answer, before extending beyond Europe.
- **Legal dates** come from the ILGA World Database or the Williams Legal Environment Index, once their terms are recorded. Each entry stores separately the dates of enactment, court ruling, taking effect and repeal, with their precision, and whether the change was national or subnational. It has a quoted source and an archived copy. Agents reconcile conflicts and fill gaps under the same verification as Output 2.
- **No lead or lag claims beyond what the placebo tests support,** and no causal language.

## Second item: A124_09

"Would not like to have homosexuals as neighbours" is recorded in Task 95's plan for later analysis. It measures social distance, a different construct from "justifiable". It is the second item, after Output 1 for F118. Afrobarometer asks a similar neighbours question (Rounds 7–9), so it is the bridge to African countries, which the WVS/EVS cover thinly. That bridge needs Afrobarometer as a PDT dataset, with its terms checked. The other justifiability items remain a long-run aim.

## Order of work

Reordered by Allen on 2026-12-13: the country pages now come right after the estimates, ahead of the posts and the other outputs. They start with the estimates alone, and each later output adds its section when it exists.

0. Terms for aggregates, and our licence. Done.
1. Output 1, version 0.1, for the 55 countries from the current fits, including replacement-only drift and the comparison with the Global Acceptance Index. Released as a data repository with a methods page. Built (HomophobiaWVS estimates/).
2. Country pages, one per country, generated from Output 1. Plan: HomophobiaWVS planning/country_pages.md. Who changed appears by region until a per-country check passes.
3. Output 2 pilot: about 60 surveys per key field, stratified, with the threshold above.
4. Output 3 pilot: placebo tests, the European replication, then the six post 1 countries.
5. A124_09 through Output 1.

The posts are on hold.

Deferred:
- the survey-quality audit across all surveys, which comes mostly from Output 2; meanwhile problems go to the publishers one survey at a time, Sweden 1996 style;
- other surveys;
- a scheduled agent for legal changes.

Each step goes through a planning doc and a cold review in HomophobiaWVS. Fits run on Unity.

## Keeping it current

A new WVS or EVS release triggers a rebuild of pdt-wvs and pdt-evs. The fits rerun, the estimates get a new version with a note on what changed, and the measurement record is extended to the new surveys under the same verification. Legal dates are rechecked against the source database at each release.

## Risks

- **Misuse.** The methods page states that the estimates measure one survey item and are not a safety assessment. Answers in repressive countries may be biased by fear and refusal.
- **Selection.** The 55 countries aren't a global sample.
- **One item.** "Justifiable" is a moral judgment, not support for rights.
- **Assumptions.** Who changed and replacement-only drift depend on the age-versus-cohort assumption. They are always published with it stated and with the curve over f.
- **Agent errors.** That is the reason for the verification and the threshold set in advance.
- **Uptake.** The Williams Institute already has a pooled score, and its incentive to use ours is low unless the difference is clear. Hence the comparison and the per-country corrections. Publishers respond better to specific, verifiable error reports than to a whole record.
- **Maintenance.** Everything has to be rerunnable from scripts.

## History

- **First draft:** a report in the style of the Global Gender Gap Report, with a ranking.
- **Cold review 1:** nine findings, all accepted. The prior-art claim was too strong. A ranking is fragile on these data. The rules for agent research needed to be stricter. Other surveys ask different questions. The misuse risk was understated.
- **Allen's direction:** a contribution others can take in, built on modelling and agent research.
- **Cold review 2 (Sonnet agent) and Allen's decisions:**

| Finding | Decision |
|---|---|
| Replacement-only drift is only partly novel and depends on f; it isn't a forecast | Accepted: defined as a counterfactual, published as a curve over f with the headline at f ≈ 0 (the posts' framing, where the reviewer preferred no single f), with a capped horizon, per country only where supported. Allen: add it now |
| The laws timing analysis can't be defended as written, because smoothing makes opinion appear to lead | Accepted: survey-level cells, surveys on both sides, placebo tests, a European replication first, no causal claims. Kept, not cut (Allen) |
| The measurement record's novelty must be narrowed; cite Survey Data Recycling; no equivalence claim | Accepted |
| Verification is not enough: a second agent shares errors, wrong-document errors go uncaught, sample size, translations | Accepted: machine-checked quotes with hashes, a right-document check, a threshold set in advance (about 60 per key field), stratified sampling, translations not used as evidence |
| Order: defer the timing analysis, the audit, the country pages and other items | Partly: the audit and country pages are deferred; the timing pilot and A124_09 stay (Allen) |
| Keep model-derived and documented flags separate; caveat for sharp turns | Accepted |
| Uptake: a comparison with the Global Acceptance Index, ISO3 and OWID codes, an open licence, terms first | Accepted |
| Some table rows not rechecked | Noted; Abou-Chadi and Finnigan, and Flores and Barclay, are to be checked |
