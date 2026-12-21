# Agent-built datasets for long-run progress: criteria and examples

Task 97. Written 2026-12-21; revised the same day after a cold review and two external reviews (triage of all three at the end). Status: brainstorming, with criteria for Allen to review.

## The idea

Is the world getting better or worse? Organizations like Our World in Data answer with long-run, worldwide charts: child mortality since 1800, the share of people in extreme poverty, the number of countries where women can vote. Those charts are only as good as the datasets behind them. Some of those datasets are kept up by statistical agencies. Others were assembled by hand, by researchers or advocacy groups who read laws, treaties, news reports and histories and recorded what happened in each country and when.

Datasets of the second kind are expensive to build, so many are never built, and many that are built stop being updated. Many also record a source for an event as a whole but not for each date or number in it, so a reader can't check a single value.

AI agents could change that. An agent can search public sources, read them, fill in a structured record and quote the passage that supports each value. A second agent can check the first independently, and a person can review a sample to measure the error rate. With that pipeline, a dataset that once took a research team years could be built, sourced value by value and kept current.

This document asks which datasets are worth building that way. It sets out criteria for a good candidate and lists examples, organized around the categories of progress in Allen Downey's book in progress, *You Would Choose Now*. A companion document, [`agent_built_datasets.md`](agent_built_datasets.md), covers the general approach and one worked example: territorial conquest, populated land taken from one state by another by force. That example turned out to be fairly well covered already by the Correlates of War territorial change data and Dan Altman's data, so an agent pipeline could add something there only by merging the two, sourcing each value and keeping them current. That finding is the reason for criteria: a good idea for a dataset isn't enough if the dataset already exists, or if its trend would be misleading.

### What one of these datasets looks like

Take the legalization of divorce as an example. The dataset has one record per change in each country's law: the country, the date the law took effect, what it allowed, and a quote from a source (the statute, a legal history) supporting each of those values. A repeal is another record. The published forms are a table with one row per country and year saying whether divorce was legal, the full list of changes with their sources, and pages for reading. The headline chart is "the share of the world's people living where divorce is legal, 1800 to now."

Each dataset lives in its own repository, with one structured file per record and a release for each version. The companion document gives the record format: every value is a **claim**, with its source and its quote.

Two terms used below:
- **Calibration**: running the pipeline blind on a period an existing good dataset already covers, and comparing, to measure how many records the agents miss (**recall**) and how many values they get wrong.
- **Denominator**: what a count is divided by to make a share, such as the number of countries or the world's population in that year.

## The kind of claim

Our World in Data, Hans Rosling's Gapminder, and books like *Factfulness* and Hannah Ritchie's *Not the End of the World* make one kind of claim: **over the long run, across the whole world, is this thing getting better or worse?** The claims rest on a few kinds of measure. The last column is a judgment: agents add most where the facts are public but scattered, each fact can be quoted, and nobody publishes the dataset as a file.

| Kind of measure | Example claim | Where the data comes from | Room for agents |
|---|---|---|---|
| Rates from vital and administrative statistics | child mortality fell from about 40% to under 5% since 1800 | publishers: UN, WHO, national statistics offices, historical reconstructions | little: the work is demographic estimation |
| Survey estimates | the share in extreme poverty fell | publishers: World Bank, national surveys | little, except documenting how each survey asked (Task 96's measurement record) |
| Expert-coded indices | the share of people living in democracies | V-Dem, Polity, Freedom House | some, but the expert judgment is the product |
| Counts of discrete events | wars, famines and disaster deaths became rarer | academic datasets, often stale | a lot |
| Dated legal and policy changes | the number of countries where women can vote, where same-sex relations are legal, where the death penalty is abolished | advocacy groups, academic projects, Wikipedia | a lot |
| Firsts, introductions and representation | women in parliaments; the year each country introduced old-age pensions | IPU, scattered lists | a lot |

Of these, **dated legal changes** may be the best fit. Every country has laws, laws are written down, and their dates are recorded in official gazettes, court records and legal histories, so a dataset can approach complete coverage, and the denominator is known. OWID already makes charts of this kind, such as maps of women's suffrage and of laws on same-sex relations, and they are among its clearest pictures of progress.

## The categories from *You Would Choose Now*

The book ([`../../CultureWar/book/intro.md`](../../CultureWar/book/intro.md)) starts from Obama's list: nationality, gender, race, wealth, sexual orientation and faith. Its chapters cover homosexuality, gender, segregation, equal opportunity, ethnicity, religion, nationality and immigration, poverty, religious participation, and personal autonomy (sex, abortion, the end of life). Its section "No one likes good news" lists the global trends: life expectancy, maternal and child mortality, vaccination, sanitation, safety, violence (homicide and war), disaster deaths, poverty, food, education (especially for girls), clean air and water, lead, and access to electricity and the internet.

The book uses US survey data. The datasets in this document are the global, long-run counterpart: what happened to the *rules and events* in each category, in every country, over a century or two. That pairs with opinion data, which is Task 96's analysis of laws and opinion.

Most of the "No one likes good news" trends are rates published by agencies (life expectancy, vaccination coverage, access to electricity), so they are outside this document's scope. What is in scope is the dated side of them: when each country made schooling compulsory, banned leaded petrol, introduced a vaccine, or was certified free of a disease.

| Book category | Global question | Kind of data |
|---|---|---|
| Sexual orientation and gender identity | where same-sex relations, marriage, protections and gender recognition became legal, or illegal | legal changes |
| Gender | suffrage and the right to stand for office; legal equality in marriage, work, property and inheritance; criminalizing marital rape and domestic violence; access to universities and professions | legal changes, firsts |
| Race and segregation | bans on interracial marriage; segregation and racial citizenship laws; abolition of slavery; anti-discrimination laws | legal changes |
| Ethnicity | groups excluded from power; expulsions; language rights | events, status |
| Religion | state religions; blasphemy and apostasy laws | legal changes |
| Nationality and immigration | mass expulsions; citizenship, statelessness and asylum laws | events, legal changes |
| Poverty | famines; the introduction of pensions, unemployment and health insurance; minimum wages | events, introductions |
| Autonomy | divorce, contraception, abortion, assisted dying, cannabis | legal changes |
| Violence | wars, conquest, mass killings, coups, the death penalty, conscription | events, legal changes |
| Children and education | compulsory schooling; child labour; minimum marriage age; corporal punishment | legal changes |
| Health, safety and environment | disease elimination; vaccine introductions; bans on lead, asbestos and other substances; road-safety and tobacco laws | events, legal changes |

## Criteria

A candidate has to pass all the **gates**. The **strengths** rank the candidates that pass. The **checks** are questions to answer before starting, not reasons to reject.

Gates come in two kinds. **Hard gates** are pass or fail: Unit, Terms, Privacy and harm, and Error. **Graded gates** are matters of degree, so each gets a score: 0 (fails), 1 (doubtful) or 2 (clearly passes). These are Claim, Gap, Audience and question, Definition, Recording, Findable, Status and absence, and Units and denominator. A 0 on any graded gate rules a candidate out, and the total helps rank the rest, along with the strengths. The scores are judgments, not measurements; their use is to make a ranking explicit enough to argue with.

### Gates about the question

1. **Claim.** The dataset supports a long-run, worldwide claim about better or worse, and it lets us answer something current data can't. That can be the headline trend itself, or how sure we are of it, but it can also be a new question about a known trend: how long partial rights came before full ones, whether reforms came in international waves, whether progress was gradual or concentrated, how often rights were withdrawn, whether progress weighted by population differs from progress counted by countries. A question that is settled and well charted, with nothing new to ask of it, fails.
   - Test: write the headline chart's title and axis, and name a question it could answer that current charts can't. Three derived charts are worth trying for every legal dataset, because current charts rarely show them: diffusion (years from the first adopter to each country), reversals by decade, and the share of the world's population covered.
   - **Audit the incumbent.** Where a dataset exists and the only gap is sourcing, have agents check about 50 of its values, chosen at random, against primary sources. If around 10% are wrong, or dates are off by years, Claim passes and the audit is itself a result worth publishing. If around 1% are wrong, the candidate drops to maintenance only. The audit is cheap and settles the tension between Claim and Gap when sourcing is the only gap.

2. **Gap.** The dataset would be the first to have at least one of these properties, and the gap names which: worldwide coverage; a longer reach; more detail (stages, reversals) over the same period; a history of changes, not a snapshot of current status; a source for each value; maintenance; open terms; a reconciliation of datasets that disagree. If an existing dataset has all the properties the candidate would add, it fails, though it may still serve for calibration. The kinds of gap are in the table below.

3. **Audience and question.** Before building past a pilot, there is a plausible audience (OWID, the Williams Institute, a research community) and a research question the dataset makes possible. A specific organization or researcher who has said they would use it is a strength, not a requirement: requiring one would favour extensions of established research over new datasets whose users don't yet know the data could exist.

### Gates about the records

4. **Unit.** Each record is an event or a dated change of status, with a date and a place, not a level. An income level or a vaccination rate fails; the date a vaccine was introduced passes. Some candidates mix the two (a minimum wage law and its level); the dated change is the record, and the level is a field.

5. **Definition.** The definition can be made precise and stable. It doesn't have to be precise at the start. Often the only way to find where the lines are is to collect examples, including borderline ones, and see which cases a working definition handles badly. The dataset can then start with a working definition and refine it in rounds:
   - collect broadly, keeping the borderline cases and flagging them;
   - revise the definition where the cases show it is unclear, as a new numbered version with the reason;
   - screen every candidate again against the new version, so every record is judged by the same rules.

   This may be a comparative advantage of the agent approach. A team of human coders has to fix its definition early, because recoding everything after each change costs too much; for agents, screening every candidate again is cheap, so the definition can be fitted to the cases instead of the cases being forced into a definition made in advance.

6. **Recording.** How completely events were recorded can be estimated, by period and region. If events were recorded less completely in the past, a dataset of reported events shows a rising trend that is only better reporting. Laws, wars, famines and the deaths of heads of state were recorded thoroughly; police killings, hate crimes and small incidents were not, and a long-run global series of them would be misleading. Every dataset publishes a coverage statement, by period and region, using the companion document's methods (the search log, blind comparison, capture–recapture).
   - Test: for an event in 1900 or 1950, would it have left a record? If the answer depends on the country, the coverage statement says so and the charts show it.

7. **Findable.** The records that exist can be found and read by agents: online, scanned, in a language agents read reliably, and not behind a paywall. This is a property of the pipeline, not of the events. A 1920 law may be recorded only in a printed gazette that was never scanned. Primary sources (statutes, treaties, gazettes, official records) are much better than secondary accounts, and a candidate that can only be documented from secondary accounts needs a reason.

8. **Status and absence.** For legal-status datasets, the coded value can be binary (legal or not) or ordered (the grounds on which abortion is allowed, the stages of suffrage, the crimes the death penalty covers); the record format allows ordered values from the start. For a binary value, every country-year has one of four statuses, and the difference between them is carried through to the published charts:

   | Status | Meaning |
   |---|---|
   | Present | evidence establishes that the law was in effect |
   | Absent | evidence establishes that it was not |
   | Unknown | not enough evidence to decide |
   | Disputed | the evidence supports conflicting readings |

   Much of a legal-history dataset is absence: no divorce law in 1900. There is no sentence to quote for an absence, so an `absent` record cites a source that covers the period comprehensively (a dated legal history stating that the first law came in a given year); without one, the status is `unknown`. Charts show unknowns as bounds rather than guessing: if divorce was legal for 60% of the world's population, illegal for 25% and unknown for 15%, the share is between 60% and 75%, with no assumption about the missing part. A dataset fails this gate only if the bounds are too wide to answer its question.

9. **Units and denominator.** When the claim is a share, the dataset has a rule, fixed before collecting, for which entities count in each year (current borders, or the states and colonies of the time) and a source for the denominator. A world-share chart from 1800 can change by tens of percentage points with the rule. This gate is the same work for every dataset, so it should be solved once: see the entity-year backbone under "Shared infrastructure".

### Gates about doing it responsibly

10. **Terms.** The sources can be read and quoted, and existing datasets can be linked or reused under their terms.

11. **Privacy and harm.** The records are about states, laws and public events. Public officials acting in office (leaders, ministers, judges) are fine; private individuals are out of scope for now, and a dataset that names them (victims of police shootings, for example) needs its own rules first. Each candidate also gets an explicit decision, written down, on whether the dataset could be used against the people it describes, such as a list of where a group is criminalized or excluded. That someone already publishes a similar list is a reason to think the risk is small, not a reason to skip the decision.

12. **Error.** The error rate can be measured: at least by a person reviewing a random sample against the sources, and better by calibration against an existing dataset. Errors are measured at the level of the intended analysis, not only per record. Review samples several units: claims (dates, values, citations), whole country histories (missed changes and reversals), country-years (the reconstructed status), and country-years weighted by population (the headline trend). Five wrong dates out of 500 sounds good, but one wrong date for a major reform in China can move a population-weighted world curve, while other errors barely matter. The kinds of verification, and why two agents aren't fully independent, are in the companion document.

### Kinds of gap

| Gap | Meaning | Example |
|---|---|---|
| None exists | no dataset covers it | a global history of divorce legalization (to check) |
| Out of date | it exists but stopped being updated | the Religion and State project's main series ends in 2014; REIGN, on leaders, stopped in 2021 |
| Too short | it starts too late for a long-run claim | the World Bank's Women, Business and the Law starts in 1970 (report year 1971); the Religion and State project starts in 1990 |
| A snapshot | current status only, no history | many legal maps show where something is legal today, not when it became legal |
| Too coarse | it records one date where the interesting facts are several | women's suffrage recorded as one date, where suffrage often came in stages, with restrictions by race, property or age |
| Unsourced | no source for each value | most Wikipedia lists; many academic codings |
| Restricted | the terms prevent reuse | datasets with no licence, or a license that forbids this use |
| Split | the facts are in several datasets that disagree | territorial conquest: COW and Altman |

### Strengths

| Strength | Why it matters |
|---|---|
| **A named user and a chart** | beyond the gate: the user is specific and has shown interest in the topic |
| **Calibration** | part of the period is covered by a good dataset, so the pipeline's recall and error can be measured against it before it is trusted on the new part |
| **Composability** (weighted heavily) | it joins well with other data: rates of marriage and divorce, fertility, employment, religious participation, survey opinion. That is what makes it possible to ask whether laws follow or lead behaviour and attitudes, as Task 96 does for opinion. A set of legal histories that join to the WVS, other surveys and demographic data may be the most valuable eventual product |
| **Shared sources** | it can be built from sources already collected for another dataset. A country's civil codes cover divorce, marital property, inheritance, legal capacity, parental authority and marriage age, so once they are found and read, the next dataset costs much less. Sometimes the right unit of work is ten related laws in twenty countries, not one law in two hundred |
| **Long reach** | the records go back a long way, so the claim is about the long run. Not decisive: fifty years of detail with reversals can be worth more than two hundred years of first-adoption dates |
| **It changes** | new events keep happening, so maintenance matters and a dataset kept current adds value |
| **Fits the author's work** | it pairs with the book's categories, Task 96's opinion estimates, or another PDT dataset |
| **Can be reported neutrally** | the dataset keeps three layers apart: the evidence (what the source says), the coding (what status the evidence establishes) and the interpretation (whether the change is progress). It records the first two and leaves the third to its users. Abortion law, for example, is coded by permitted grounds, gestational limits and procedural requirements, with no overall score, so researchers with different views can use the same data and alternative definitions can be applied to the same evidence |
| **A pilot slice is feasible** | a slice (one region, or one period) can be built in weeks, to measure cost and error before committing to the whole |

### Checks before starting

- **Languages.** Which languages are the primary sources in, and can agents reliably read and translate that language? Where a quote is in a translation, the record keeps the original text as the evidence and marks the translation as an aid.
- **Subnational law.** In federal countries (the US, India, Australia), laws change state by state. Record subnational changes, or only national ones, and say which.
- **Which date.** Enactment, promulgation, taking effect, a court ruling: record each that applies, with its precision, as the companion document does.
- **De jure and de facto.** A law on the books is not the same as enforcement, and a state's formal status is not the same as who controls it. Record the law, say that it is the law, and leave enforcement to other datasets unless it can be documented.
- **Reversals.** Laws are repealed and reinstated. Each change is a record, not just the first.
- **Colonial and imperial law.** When a metropole extends a law to its colonies, or a colonial code survives independence, whose law is it, and from what date? This is separate from the denominator rule, and it decides much of the map before 1960 for Africa and Asia.
- **Circular sourcing.** Agents find Wikipedia and its mirrors first, and those often copy from the very dataset used for calibration. Tertiary sources (encyclopedias, wikis, aggregator sites) are leads, never evidence. A secondary source that cites the calibration dataset is flagged, and is excluded during a blind calibration run; otherwise calibration measures agreement with a copy of the benchmark.
- **Bundles.** Several candidates are bundles: "legal equality of married women" is six to eight datasets (property, work, travel, head of household, inheritance, marital rape, domestic violence), each with its own sources and its own absence problem. A bundle can be ranked as a whole, but it is built one strand at a time.

## Examples

This is the divergent stage, so the list is long and includes long shots. About 140 more candidates, from a cold review focused on ideas, are in [`progress_datasets_ideas.md`](progress_datasets_ideas.md), with families of candidates that share sources. Unless marked otherwise, the "exists" column is unchecked: it is what the author or the reviewer knew without a search. The last column names the gates most at risk, as a first guess. **LS** marks a long shot.

### Legal changes: gender

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Legal equality of married women** (property, work and travel without a husband's permission, head-of-household rules, inheritance) | when women gained legal equality in marriage | Women, Business and the Law from 1970 (checked); a World Bank working paper (Hallward-Driemeier, Hasan and Rusu, around 2013) may push it back to about 1960 | before 1960 or 1970 | Findable, Status and absence |
| **Criminalization of marital rape** | where it became a crime | Women, Business and the Law; UN Women; Frank, Camp and Boutcher, "Worldwide trends in the criminal regulation of sex, 1945–2005" (*ASR* 2010) | before 1970; sources per value | Absence |
| **Criminalization of domestic violence** | where it is a specific offence | Women, Business and the Law; UN Women | before the 1990s | Definition |
| **Women's suffrage by stage** (partial, restricted, universal) and **the right to stand for office** | when women could vote, and stand, on equal terms | OWID, from Paxton and others and V-Dem | too coarse: stages and restrictions; candidacy | Claim (largely charted) |
| **Women's access to universities** | when universities admitted women | scattered | probably none | Findable, Definition |
| **Women's access to professions** (law, medicine, police, combat roles) | when professions opened to women | scattered; Women, Business and the Law partly | before 1970 | Definition, Findable |
| **Paid maternity and paternity leave** | when leave was introduced | ILO, Women, Business and the Law | long history; sources | Unit (the number of weeks is a level) |
| **Women's independent nationality**: whether a woman lost her citizenship by marrying a foreigner; whether a mother can pass nationality to her children | when nationality stopped depending on a woman's marriage | UNHCR's campaign on gender-discriminatory nationality laws (a current snapshot) | history back to the 1800s | Colonial law |
| **Bans on FGM/C and on honour-killing defences** | harmful practices outlawed | UNICEF, WHO | dated history | Privacy and harm, De jure and de facto |

### Legal changes: sexual orientation and gender identity

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Same-sex relations, marriage, protections**, scoped to the history before 2000 and to reversals | where it became legal, or illegal, and for how many people | ILGA World Database and its State-Sponsored Homophobia reports (terms being recorded in Task 96); Equaldex (crowdsourced); Frank, Camp and Boutcher (*ASR* 2010), 1945–2005 | sources per value; precise dates; early history | Gap (ILGA and Equaldex cover recent years) |
| **Legal recognition of gender identity** | when legal gender change became possible, and on what terms | TGEU, ILGA | dated history of requirements | Privacy and harm |
| **Bans on conversion therapy** | recent protections | scattered | dated | Claim (short span) |

### Legal changes: race, ethnicity, religion and nationality

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Abolition of slavery**, law and practice separated | when each country abolished slavery | widely published dates; scattered | a sourced, reconciled table | Gap (check OWID) |
| **Bans on interracial marriage** | where they existed and when they ended | US state histories; global coverage unclear | global, long-run | Gap, Absence |
| **Anti-discrimination law by ground** (race, religion, sex, disability, age) | where discrimination is banned | scattered | history | Definition |
| **Caste discrimination; abolition of untouchability** | South Asia | scattered | small | Claim (regional) — LS |
| **State religion and disestablishment** | is the separation of church and state spreading? | Religion and State project, 1990–2014 (checked) | before 1990; after 2014 | Absence |
| **Removal of religious disabilities** (Jewish and Catholic emancipation, religious tests) | did legal equality of faiths spread? | histories, country by country | a dated global table before 1990 | Findable |
| **Blasphemy and apostasy laws**, enactments and repeals | are these laws retreating? | Pew snapshots; USCIRF | history | Findable |
| **Official and minority language rights** | linguistic recognition | scattered | probably none | Definition — LS |
| **Indigenous land rights and recognition** | legal recognition of indigenous peoples | scattered | none known | Definition — LS |
| **Dual citizenship and statelessness laws** | is citizenship becoming more inclusive? | GLOBALCIT, MACIMIDE | maintenance | Gap |
| **Asylum and refugee laws** | do countries accept refugees in law? | UNHCR snapshots | history | Definition |

### Legal changes: autonomy

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Divorce legalization** | where divorce became legal | Wikipedia lists | possibly none | Gap (to check), Absence |
| **Contraception legalization** | where contraception became legal | scattered | possibly none | Absence |
| **Abortion law** | when and how it changed | Center for Reproductive Rights; WHO Global Abortion Policies Database (current) | a history of changes | Definition (grounds vary) |
| **Assisted dying** | where it became legal | a short list | small; an easy pilot | Claim (short span) |
| **Alcohol prohibition**, enactments and repeals | a case study in reversals | histories | a dated global table | Subnational law |
| **Cannabis decriminalization and legalization** | where legal, and when | scattered | dated history | Subnational law |

### Legal changes: children, education and work

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Compulsory schooling laws** | the share of the world's children covered by a schooling law, 1800 to now | Benavot and Riddle; Agustina Paglayan's cross-national dates; UNESCO | maybe little: check first | Gap, Findable (early laws) |
| **Abolition of primary school fees**, separate from compulsory schooling | when school became free | scattered; UNESCO | history | Definition |
| **Minimum age for military recruitment** | children kept out of armies | Child Soldiers International reports | history | Gap |
| **Child labour minimum-age laws** | when each country set a minimum age | ILO | before 1950 | Findable |
| **Minimum marriage age and age of consent** | are child-marriage laws tightening? | UN Women, Girls Not Brides (snapshots) | history | Absence |
| **Corporal punishment**: at home, in schools, as a judicial sentence | where it is banned | End Corporal Punishment tracks bans at home | schools and judicial flogging, history | Gap (home) |
| **Factory acts, the eight-hour day, weekly rest** | working hours limited by law | ILO; labour histories | dated global table | Definition |
| **Minimum wage laws** | when wage floors were introduced | ILO | history of enactment | Unit (the level is a field) |
| **Right to strike; legality of unions** | labour rights | ILO; ITUC Global Rights Index (snapshots) | long history | Definition |

### Legal changes: state, justice and violence

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Death penalty**: abolition for ordinary and for all crimes, de facto abolition, reinstatements, juvenile executions, crimes such as drugs or adultery | is the death penalty narrowing? | Amnesty International; Cornell Center; the Comparative Death Penalty Database (Anckar and Denk 2024, CC0, 1800–2022, checked) | the detail: stages, reinstatements, crimes covered | Gap (abolition itself is charted) |
| **Abolition of conscription; conscientious objection** | where conscription ended | scattered | long history | Findable |
| **Decriminalization of defamation; repeal of sedition laws** | is press freedom spreading in law? | scattered | probably none | Definition |
| **Freedom of information laws** | the spread of the right to information | Global RTI Rating (partial) | dates and sources | Gap |
| **Data protection laws** | the spread of privacy law | Greenleaf's tables | maintenance | Gap |
| **States of emergency** | the use of emergency powers | Bjørnskov and Voigt | stale | Definition |
| **Truth commissions and atrocity prosecutions** | the spread of transitional justice | Transitional Justice Database | stale | Gap |
| **Electoral quotas for women and minorities** | quota spread | International IDEA Gender Quotas Database | dated history | Gap |
| **Electoral system changes** | the spread of proportional representation | International IDEA | sources per value | Gap, Claim (better or worse is unclear) |
| **Constitutional rights** (education, health, environment) | which constitutions guarantee what | Comparative Constitutions Project | updates; sources per value | Gap — LS |

### Legal changes: health, safety and environment

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Bans on harmful substances**: leaded petrol, lead paint, asbestos, DDT, CFCs | when each substance was banned, country by country | UNEP (petrol, phase-out completed 2021); WHO (paint); IARC | dated, sourced bans across substances | Gap (petrol) |
| **Tobacco control**: bans on smoking in public places, advertising | the spread of smoking bans | WHO FCTC reports | dated history | Gap |
| **Road safety laws**: seatbelts, helmets, drink-driving | safety law adoption | WHO road safety reports (snapshots) | history | Subnational law |
| **Food fortification laws** (iodized salt, folic acid) | nutrition policy | Global Fortification Data Exchange | historical dates | Gap |
| **Bans on single-use plastics** | environmental law spread | UNEP | dates | Claim (short span) |
| **Coal exit dates** | energy transition | Global Energy Monitor; Beyond Coal | maybe covered | Gap, Claim (short span) |
| **Net-zero laws and targets** | — | Net Zero Tracker (maintained) | none | Gap, Claim (short span) |

### Introductions and firsts

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Social insurance introductions**: old-age pensions, unemployment, health insurance, child benefits | the spread of the welfare state | WeSIS, from the Bremen CRC 1342 "Global Dynamics of Social Policy" project (introduction dates worldwide); Carina Schmitt's introduction data; US SSA *Social Security Programs Throughout the World* | maybe none: check first | Gap, Definition (what counts as a programme) |
| **Universal health coverage laws** | healthcare access | WHO | history | Definition |
| **Vaccine introductions by country** | when each vaccine reached each country | WHO and UNICEF schedules (current) | history | Findable (early records) |
| **Disease elimination** (WHO certifications for polio, Guinea worm, trachoma, malaria and others) | how many countries are free of each disease | WHO lists, one per disease | one table across diseases, with sources | Gap (probably small) |
| **First rail line, electricity grid, telephone, mobile and broadband network** | technology reached every country | ITU; CHAT (ends around 2003) | first dates, sources | Gap |
| **First census and birth registration** | counting people | UN statistics | dates | Claim (weak) |
| **Women heads of state and government** | how many countries have had one | lists and academic data | probably little | Gap |
| **Women in cabinets, by portfolio, long-run** | women in executive power | UN Women and IPU snapshots | before the 1990s | Findable |
| **Women on supreme and constitutional courts** | gender and judiciaries | partial | probably none | Findable |
| **First members of minority groups in high office** (first openly gay minister; first head of government from an ethnic or religious minority) | representation is spreading | scattered | possibly none | Definition (who counts as a member), Privacy and harm |
| **First national meteorological service or emergency number** | — | none known | — | Claim — LS |
| **Firsts among prize winners** | — | prize lists | — | Claim — LS |
| **Metric system and daylight saving time** | — | Wikipedia | — | Claim (no better or worse) — LS |

### Events

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Territorial conquest** | is conquest rarer since 1945, and is that changing? | COW territorial change (to 2018), Altman | split; sources; stages; maintenance | Units and denominator |
| **Mass expulsions and forced population transfers** | are mass expulsions rarer? | scattered histories | possibly none | Definition |
| **Famines** | famine deaths have fallen | World Peace Foundation data (Alex de Waal), which OWID uses | maintenance; sources per value | Gap |
| **Leaders and how they left office** (peaceful transfer, coup, assassination, exile) | are transfers of power becoming more peaceful? | Archigos 4.1 (to 2015; check for a later version); Przeworski's PIPE | maintenance; sources | Gap |
| **Elections cancelled or postponed** | democratic backsliding | NELDA; V-Dem (partial) | maintenance | Definition |
| **Countries giving up nuclear, chemical or biological weapons programmes** | proliferation reversed | scattered; FAS | none known | Claim (small) |
| **Peace agreements** | peacemaking | UCDP Peace Agreement dataset; PA-X | probably covered | Gap |
| **Major industrial and nuclear accidents** | is industry safer? | scattered | thresholds | Recording, Definition — LS |
| **Mass protests and their outcomes** | is nonviolent resistance succeeding? | NAVCO | updated rarely | Recording (small protests) — LS |
| **Mass releases of political prisoners** | — | none known | — | Recording, Definition — LS |
| **Coups** | are coups rarer? | Powell and Thyne; Cline Center | none | Gap (a calibration target) |
| **Decolonization and independence dates** | — | well covered | none | Gap (a calibration target) |
| **Nuclear tests; treaty ratifications** | — | well documented | none | Gap |
| **Mass killings and genocides** | are they rarer? | several academic datasets | contested definitions | Definition |
| **Police killings, hate crimes, terrorism** | — | several | — | Recording, Privacy and harm |

### Personal freedom and status at birth

Added after the external review.

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Equal legal status of children born outside marriage** (inheritance, citizenship, parental rights) | the share of children with equal rights whatever their parents' marital status | unknown | possibly none | Definition (the areas of law differ) |
| **Equal parental authority** | where mothers and fathers have equal legal authority | Women, Business and the Law partly | before 1970 | Findable |
| **Legal recognition of unmarried cohabitation** | the spread of protections for unmarried partners | scattered | history | Definition (many dimensions) |
| **Criminal penalties for adultery** | where adultery is not a crime | Frank, Camp and Boutcher (*ASR* 2010), 1945–2005 | history | De jure and de facto; laws that differ by sex |
| **Criminal penalties for attempted suicide** | where attempted suicide is not a crime | scattered; advocacy reports | history | Absence |
| **Imprisonment for debt** | where ordinary civil debt can't lead to prison | scattered | probably none | Definition (debt against fraud and unpaid fines) |
| **Freedom to leave one's country** | the share of people living without general exit-visa rules | V-Dem has a related indicator (to check) | dates and sources | De jure and de facto |

Equal status for children born outside marriage would also join NSFG's marriage and fertility data.

### Disability rights

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Compulsory sterilization laws**: enactment and repeal | where it was authorized, and when it ended | histories of eugenics laws, mostly in Europe and North America | global, sourced | Findable, Privacy and harm |
| **The right of children with disabilities to attend school** | the spread of that guarantee | UN CRPD reports | history | Definition |
| **Disability discrimination laws** | the share of people covered | CRPD reports | history | Definition |
| **Legal recognition of sign languages** | countries recognizing them | World Federation of the Deaf lists | sources | Claim (short span) |
| **Voting rights for people under guardianship** | equal political rights | scattered | history | Findable |
| **Accessibility standards for public buildings** | national standards adopted | scattered | history | Definition |

The UN Convention on the Rights of Persons with Disabilities could organize this category and start the search for sources.

### Criminal justice and the state

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Abolition of judicial torture** | torture retreated as a legal judicial practice | legal histories | a dated global table | Findable (early) |
| **Abolition of public executions** | public punishment retreated | scattered | dated | Findable |
| **Forced confessions inadmissible; the right to counsel** | procedural protections spread | constitutional texts (Comparative Constitutions Project) | history beyond constitutions | De jure and de facto |
| **Separate juvenile justice** | children treated separately by law | scattered | dated | Definition |
| **Abolition of serfdom and of colonial forced labour** | unfree labour ended in law | histories; ILO forced labour conventions | a dated global table | Colonial law, De jure and de facto |
| **Leprosy segregation laws** and their repeal | the end of compulsory isolation | histories | probably none | Findable |
| **Vagrancy laws** | the criminalization of poverty retreated | scattered | probably none | Definition |
| **Limits on pretrial detention; independent prison inspection** | protections against indefinite detention | scattered | history | Definition — LS |

The strongest of these name a specific legal practice that was once widespread and was then abolished.

### Consumer protection and everyday safety

Much progress is things people no longer have to worry about. These are the institutional changes behind the falling death rates the book describes.

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Food adulteration laws; mandatory pasteurization** | the spread of food safety law | scattered | dated global table | Definition, Subnational law |
| **Drinking water standards** | enforceable standards adopted | WHO | history | Definition |
| **Workplace safety legislation** | statutory protections spread | ILO | history | Definition |
| **Product safety regimes** | consumer safety law spread | scattered | history | Definition |
| **Seismic building codes; mandatory smoke alarms** | building safety spread | scattered | history | Subnational law |
| **Rules against misleading medical claims** | fraudulent treatments regulated | scattered | history | Definition — LS |

### Political institutions

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **The secret ballot** | the spread of secret voting | V-Dem and electoral histories (to check) | a dated, sourced table | De jure and de facto |
| **Abolition of property qualifications for voting** | equal participation spread | V-Dem; overlaps with suffrage by stage | detail | Gap |
| **Abolition of religious tests for office** | eligibility regardless of faith | scattered | probably none | Findable |
| **Removal of literacy qualifications for voting** | equal participation spread | V-Dem (partly) | sources per date | Gap |
| **Independent electoral commissions** | independent election administration | International IDEA | history | Gap |
| **Merit-based civil service** | patronage retreated | academic work on civil-service reform | dates | Definition |
| **Abolition of hereditary legislative seats** | inherited power retreated | a short list | small | Claim (small) |
| **National human rights institutions** | formal oversight spread | the UN accreditation list (GANHRI) | none | Gap |

### Animal welfare

The book doesn't cover animals, but OWID does, so a user exists.

| Candidate | Headline claim | What exists | Gap | Gates at risk |
|---|---|---|---|---|
| **Anti-cruelty laws** (from the UK's 1822 act) | animals protected by law | histories; World Animal Protection index (current) | dated global history | Definition |
| **Bans on cosmetics testing, fur farming, battery cages** | fast-changing bans | OWID charts (sources to check) | sources per value; history | Gap |

### A class of its own: practices that disappeared

Many things that were once normal are now rare or unthinkable: imprisonment for debt, judicial flogging, duelling, public executions, commercial whaling, compulsory sterilization, human zoos at colonial exhibitions, routine corporal punishment in institutions, restrictions on women travelling alone.

Each has two dates for each country: when the practice was prohibited, and when it was last documented. The first is a legal change, and fits the gates above. The second is much harder: the last occurrence usually fails Recording, because the absence of a later report isn't evidence. But the interval between abolition and disappearance is interesting in its own right, and even where the data can't support a worldwide count, the material could serve the book.

## A revised shortlist

**Superseded by the prior-art checks**: see [`prior_art_registry.md`](prior_art_registry.md), whose revised shortlist leads with the civil-code bundle, women's independent nationality and presidential term limits, and drops voting age, leaders' exits, social insurance and compulsory schooling. The table below is kept as it stood before the checks.

The best eventual dataset and the best first experiment are different questions, so they are ranked separately. None of these has had its prior-art check. The judgments are provisional.

| Candidate | Research value | As a pilot |
|---|---|---|
| Legal equality of married women (one strand at a time) | very high | **best**: one question in Women, Business and the Law gives calibration from 1970 (perhaps 1960) and an extension before it |
| Women's independent nationality | very high | medium: close to binary, good primary sources (nationality codes), back to the 1800s and still changing, but no known historical benchmark |
| Same-sex law, history before 2000 and reversals | very high | medium: ILGA gives partial calibration |
| Equal status of children born outside marriage | very high | medium: no known calibration |
| Divorce legalization | high | medium: clear, but no known calibration |
| Social insurance introductions | demoted until WeSIS and Schmitt's data are checked; they may close the gap | — |
| Secret ballot and voting qualifications | high | medium: V-Dem may calibrate |
| Compulsory schooling | high, if Paglayan and Benavot and Riddle leave a gap | medium |
| Bans on harmful substances | high | medium |
| Criminal penalties for attempted suicide | high | low: no known calibration |
| Disease elimination | modest | a smoke test only: well defined, with authoritative sources, but it tests none of the hard parts (old laws, absence, translation) |

A pilot needs a known answer to measure against, which is why married women's legal equality leads: it is the only candidate where a respected dataset covers the recent period and nothing covers the earlier one. Women's independent nationality is the strongest addition for research value.

A "labour and social law" bundle is another way to choose: ILO's NATLEX covers social security, minimum wage, child labour, maternity leave and the right to strike, so the second dataset built from it would cost much less than the first (how far back NATLEX reaches is to check).

## The pilot as an experiment

The pilot's first job is to find out whether the approach works, not to produce a useful dataset. The project rests on three hypotheses, and success on one doesn't establish the next:

| Hypothesis | Test |
|---|---|
| Agents can extract historical facts accurately | compare their claims with a person's reading of the same documents |
| Agents can find most of the relevant events | blind reconstruction of an existing dataset |
| Agents can extend coverage at a reasonable cost | apply the frozen pipeline to a period, and to strands, nothing covers |

With 24 countries the pilot estimates feasibility, not precise rates: if the agents find 12 of 13 benchmark changes, the 95% interval for recall runs from about 64% to 99%. Every result is reported with its interval, and accuracy is estimated over claims (hundreds), not countries. The design was revised after a cold review; the triage is at the end of this document.

### The question

**"Can a woman get a job in the same way as a man?"**, from the World Bank's Women, Business and the Law 1.0 panel (report years 1971–2024, downloaded from the WBL data page on 2026-12-21). The rule behind it is whether a husband's permission is needed, or whether he can object to his wife's work. It was chosen over "Can a woman be head of household in the same way as a man?":

| | Get a job | Head of household |
|---|---|---|
| Economies answering No, 1971 → 2024 | 67 → 19 | 72 → 28 |
| Economies that change after 1970 | 51 | 44 |
| Reversals | 2 (Bolivia 1974, Afghanistan 2023) | none |
| What it joins | women's employment, directly | household and family data |

Both rules sit in the civil code, so either starts the civil-code family. The reversals decide it. Head of household can be the second strand. A single binary question shows little about ordered or multi-date strands, and the report will say so.

What the panel gives as a benchmark: Yes or No for each economy and report year, with a statute and article for each value (for Spain in 1976, "Ley 14/1975 modifica Código Civil, Art. 2"). Three properties of the benchmark shape the comparison:
- **Report years lag the law.** Each report year is current as of the previous year (WBL 2024 as of 1 October 2023). The pilot records the law's own dates and converts before comparing.
- **The benchmark codes one city.** For Mexico it cites the civil code of the Federal District (Mexico City), consistent with WBL's stated practice of coding the main business city (WBL 2024 Data Notes, Box A.1). The pilot codes the same jurisdiction for comparison and records other states' codes only as notes.
- **Unwritten restrictions are coded No.** Senegal before 1974 and Botswana before 2006 are No with "No applicable provisions could be located"; where no provision restricts, the text is "No restrictions could be located" and the value is Yes. WBL's Data Notes say only codified law counts, so these values reflect received general law (French colonial law, Roman-Dutch marital power) treated as written law; the coding rule follows that. Germany's citation of Civil Code Article 1365, where Article 1356 is the article on a wife's work, is probably a transposition of digits.

### The coding rule

Settled before any run, in [`pilot/coding_rule.md`](pilot/coding_rule.md), from the definition in WBL 2024's Data Notes. In short:
- **Restricted** if a husband can prevent his wife from working (even if a court can override him), if her work is subject to a condition not placed on his (Germany's "compatible with her duties in marriage and family"), if her working counts as disobedience with a legal consequence such as the loss of maintenance, or if women in general are barred from working outside the home.
- **Not restricted** if a rule treats both spouses the same (the Philippines' objection open to either spouse), or an obedience clause has no stated effect on work. Bans on particular occupations are not coded.
- **Written law only**: codes, statutes, decrees and published official guidelines, plus received general law (a colonial code or common law still applied) when a source shows it was applied; never uncodified religious or customary law. The majority's personal law; the main business city.
- **Dates**: record passage and entry into force; the status changes at entry into force, converted to a report year with WBL's 1 October cutoff.
- Four disagreements with the benchmark are listed in advance (Switzerland's date, Afghanistan 1996–2001, Senegal's Article 154, Germany's citation), so they can't be explained away after the run.

### Countries

24 countries, in three groups, so the benchmark tests changes, stability and rules still in force. The benchmark column is from the panel. The historical notes in the last column are from memory, for the pilot to check, not facts it starts from.

| Country | Benchmark, report year | Language of sources | Set | Why |
|---|---|---|---|---|
| Spain | Yes from 1976 | Spanish | dev | civil-code reform under late Franco; divorce legal 1932, abolished 1939, restored 1981 |
| Germany | Yes from 1978 | German | dev | earlier reform in 1957; West and East Germany test the entity rule; a doubtful citation |
| Senegal | Yes from 1974 | French | dev | French colonial law before the 1972 family code; the "no applicable provisions" convention |
| Switzerland | Yes from 1986 | German, French, Italian | held out | late reform; its civil code was copied by Turkey |
| Belgium | Yes from 1978 | French, Dutch | held out | metropole for the Congo |
| Mexico | Yes from 1976 | Spanish | held out | federal: civil codes are state law; the benchmark codes Mexico City |
| Brazil | Yes from 1991 | Portuguese | held out | the change came through labour law; the 1962 Married Women's Statute is earlier |
| Chile | Yes from 1990 | Spanish | held out | the panel cites the Código Civil of 1885 (the code dates from 1855); divorce only in 2004 |
| Bolivia | Yes, No from 1974, Yes from 2016 | Spanish | held out | a reversal by the 1972 family code |
| Indonesia | Yes from 1975 | Indonesian, Dutch | held out | colonial civil code of 1847; plural legal systems; large population |
| Türkiye | Yes from 1992 | Turkish | held out | civil code adopted from Switzerland in 1926 |
| Morocco | Yes from 1997 | Arabic, French | held out | the change came through labour and commercial codes; Islamic family law |
| Botswana | Yes from 2006 | English | held out | Roman-Dutch marital power, abolished by statute; English-speaking Africa |
| DR Congo | Yes from 2018 | French | held out | Belgian colonial code; thin online sources, chosen to be hard |
| Philippines | Yes from 1989 | English, Spanish | held out | Spanish, then American law; still no general divorce law (Muslim personal law allows it) |
| Afghanistan | Yes, No from 2023 | Dari, Pashto | held out | a reversal by decree (the panel cites the Taliban's guidelines of December 2021) |
| France | Yes throughout | French | dev | the restriction ended before 1970 (reforms of 1938 and 1965) |
| Japan | Yes throughout | Japanese | dev | the 1898 Meiji code made wives legally incapable; the 1947 reform ended it |
| United Kingdom | Yes throughout | English | held out | common law and the Married Women's Property Acts; the easy control |
| India | Yes throughout | English, others | held out | personal law differs by religion; colonial law; large population |
| China | Yes throughout | Chinese | held out | 1930 Republican civil code, 1950 Marriage Law; the split with Taiwan tests the entity rule |
| Russia | Yes throughout | Russian | held out | Soviet family codes from 1918; the change, if any, is before 1970 |
| Egypt | No throughout | Arabic | dev | a rule still in force (the panel cites the Personal Status Law of 1929) |
| Iran | No throughout | Persian | held out | a rule still in force (Civil Code Article 1117) |

Together: sixteen countries that change after 1970, with seventeen changes in all (Bolivia changes twice; two changes are reversals), of which fourteen are in held-out countries; six histories whose change, if any, falls before 1970, and two that haven't changed. Fifteen languages; the French, German, Spanish, Portuguese and Roman-Dutch civil-law families, common law, Islamic and other religious personal law, and socialist law; about half the world's population.

- **Development and held-out sets.** Six countries (dev) are used to build and tune the pipeline. The pipeline, its prompts and the matching rules are then frozen, and the 18 held-out countries are run once. The held-out numbers are the headline; the dev numbers are reported but not counted.
- **Difficulty, measured.** Before any extraction, a fixed search budget is run for each country and the number of primary-source pages found is recorded. Results are reported by that measure, so "hard" is measured, not assumed.

### Contamination

The models have probably seen WBL, Wikipedia's tables and the World Bank's citations in training, so blind sources don't make a blind model.
- **A closed-book probe first.** With no tools, the model is asked for each country's history on the question; its answers are scored against the benchmark. That is the contamination floor.
- **Accuracy stratified by the probe.** The pipeline's accuracy is reported separately for items the probe got right and items it got wrong. The second group is the better estimate of what retrieval adds.
- **Every claim from a retrieved text.** Each value needs a quote from a fetched source; the sampled review checks that the quote supports it, not just that the value is right.
- **Blocked and logged sources.** worldbank.org and known mirrors of WBL data are blocked at the fetch layer, every URL fetched is logged, and sources citing WBL are flagged (the circular-sourcing check).
- **The uncontaminated test.** 1900–1969 and the added strands have no benchmark in the training data in this form, so hypothesis 3 is tested there.

**Probe run, 2026-12-21** ([`pilot/probe_results.md`](pilot/probe_results.md)). From memory, Sonnet and Opus place 8 of the 17 benchmark changes in the right year and get 84% and 88% of country-years right (holding each country at its 2023 status gives 75%). Neither knows either reversal. Most disagreements are definitional (Germany's duty to reconcile work and family, the Philippines' objection open to either spouse, Afghanistan's uncodified law) or about which date counts (Switzerland), so the coding rule was then settled against the WBL methodology ([`pilot/coding_rule.md`](pilot/coding_rule.md)).

### Phases

1. **Development.** Build the pipeline on the six dev countries, from 1970. The checking agent uses a different model from the extracting agent, or reaches each value by a different route (from the statute rather than a legal history). Then freeze.
2. **Blind reconstruction.** Run the frozen pipeline once on the 18 held-out countries, from 1970.
3. **Calibration.** Compare with the benchmark. Report raw agreement before any adjudication. Then classify every disagreement into one of: date offset, definitional, agent missed, agent unsupported, benchmark wrong, ambiguous. Adjudication is blind: the adjudicator sees the two values unlabelled, with the statute text, and the primary text decides; unresolved cases stay disputed. A second adjudicator repeats a random 20% of cases, and their agreement is reported. Benchmark errors are never silently counted as agent wins.
4. **Extension, same strand.** Run the frozen pipeline on 1900–1969 for all 24 countries. A sampled human review measures its error with the same method as phase 3, so cost and accuracy are measured together.
5. **Extension, added strands.** On eight countries spanning the measured difficulty, collect three more strands for their whole history: the legalization of divorce, the minimum marriage age, and the legal status of children born outside marriage (Allen, 2026-12-21). The order of the strands is rotated across countries, so that learning and order effects can be separated from strand difficulty. This tests the shared-sources claim: the cost of each added strand against the first. Benchmarks are thin: the WORLD Policy Analysis Center's 2019 and 2023 snapshots for marriage age (comparison only, non-commercial licence), the 18-country European tables for divorce, nothing for children born outside marriage, whose error comes from the sampled review alone.
6. **Evaluation.** Publish the data, the raw claims, the review and adjudication logs (so others can re-score), the coverage statement, the error estimates, the costs, and a report on what worked, even if the dataset itself is not new.

Phase 2 is itself the calibration-only run, so a separate pilot on a fully covered topic (the death penalty against the Comparative Death Penalty Database, coups against Powell and Thyne) isn't needed first. It stays an option if phase 2 is hard to read.

### Analysis plan and thresholds

Fixed before phase 1; the numbers are judgments, chosen so a pass would justify a 190-country run and a fail would stop it.

| Hypothesis | Measure (held-out countries) | Pass | Fail |
|---|---|---|---|
| Accurate extraction | share of sampled claims whose quote supports the value | ≥ 95%, lower 95% bound ≥ 90% | < 90% |
| Recall | benchmark changes found within one year, after adjudication removes benchmark errors | ≥ 12 of the 14 changes, including both reversals | ≤ 10 of 14 |
| Recall | country-year agreement, raw | ≥ 95% | < 90% |
| Economical extension | human minutes per verified country history, first strand | ≤ 60 (about 190 hours for every country) | > 180 |
| Economical extension | marginal cost of an added strand | ≤ half the first strand | ≥ the first strand |

Between pass and fail, the result is "revise and rerun on new countries", not success. Results are also reported:
- with and without China and India, since they dominate any population-weighted error;
- by measured difficulty and by language;
- against the closed-book probe.

### Measures

- **A time log by task**: review, adjudication, rescuing a failed search, maintaining prompts, each with the reviewer's expertise. Human minutes per verified country history is computed from it, at a stated review sampling rate.
- **A one-agent baseline** on eight held-out countries, with the same prompts and search budget, to measure what the second agent buys.
- **The second agent's disagreements**: how often it disagrees with the first, and which was right.
- **Escalations**: the share of claims sent to a person.
- **Agent cost and wall time**, with the model versions and dates.
- **Run-to-run variance**: three countries run three times.
- **Search failures by language.**

## Shared infrastructure

Two things are worth building once, because every dataset needs them.

**An entity-year backbone.** Every share chart needs the same spine: which entities exist each year, their borders, and their populations, with a documented rule for colonies. Existing pieces could make it: CShapes 2.0 for borders, the Gleditsch–Ward state list, and population from Gapminder or HYDE. That turns the Units and denominator gate from a cost every dataset pays into a solved problem, and it may be the most reusable thing the project produces. It fits PDT: a published dataset with documented metadata. Build it with the first dataset that needs a world share, not before.

**A registry of existing datasets.** The prior-art checks produce a table of existing datasets, each scored on coverage, reach, history, sourcing, maintenance and terms. That table is useful on its own, OWID among others might use it, and publishing it costs little extra. It is also PDT's kind of work: metadata about datasets.

## Further out

Two ideas that depend on the pilot working.

**A historical policy database.** If several legal datasets get built, shared conventions for jurisdictions, dates, sources and legal events would let them be combined: sources, then claims, then events (enactments, repeals, rulings), then status histories, then country-year indicators. That would allow questions none of the current datasets can answer: do countries expand different rights together, which reforms precede which, has the diffusion of reforms sped up, how common are reversals, has the gap between opinion change and law change shrunk, are countries converging in law while staying different in attitudes? As with PDT, the first few datasets should set the requirements for the shared tools, not the other way round.

**Progress by birth cohort.** The same data could show the legal environment each birth cohort grew up in: what fraction of women were born where married women had equal property rights, at what age a typical person first gained a particular freedom, how much of a lifetime was spent under a given law. This needs historical population data (HYDE is a lead) and care with migration, but even rough versions connect the datasets to the book's question: what it would have meant to be born at a different time.

## Next steps

1. Allen reviews the criteria.
2. Screen the candidates against the gates: done, in [`progress_screen.md`](progress_screen.md). 16 in tier A, 53 in tier B, about 60 in reserve, about 110 dropped; 18 go to the prior-art checks.
3. Prior-art checks: done for the 18 candidates, in [`prior_art_registry.md`](prior_art_registry.md). Open follow-ups are listed there. The original plan for this step was: first the items that could knock out a shortlisted candidate: WeSIS and Schmitt (social insurance), Hallward-Driemeier, Hasan and Rusu (married women before 1970), Frank, Camp and Boutcher (sex laws), Paglayan and Benavot and Riddle (schooling). Then the broad leads: the Historical Gender Equality Index (Clio Infra), V-Dem's historical indicators (back to 1789), the WORLD Policy Analysis Center, International IDEA, and HYDE. V-Dem in particular may overlap with many candidates.
4. Incumbent audits where the only gap is sourcing.
5. Design the pilot as above: one Women, Business and the Law strand as the benchmark ("Can a woman get a job in the same way as a man?", 24 countries, revised after a cold review, 2026-12-21), with divorce, marriage age and children born outside marriage added in the extension phase (Allen, 2026-12-21).
6. Contact OWID after the pilot, not before (Allen, 2026-12-21).

## Cold review and triage

A cold review (Sonnet agent, 2026-12-21) made 33 findings and suggested about 70 candidates. Most of the candidates are in the examples above; near-duplicates were merged. The findings, grouped:

| Finding | Decision |
|---|---|
| Recording (old gate 3) mixed two things: whether events were recorded, and whether agents can find the records | Accepted: split into Recording and Findable. Recording now requires a published coverage statement. "Primary sources" moved from the strengths into Findable |
| The gap gate was vague and applied inconsistently to the shortlist | Accepted: Gap now lists the properties a dataset would be first to have, and each gap names one. Added "too coarse" to the kinds of gap |
| Missing gate: could a better dataset change the answer? | Accepted, as part of Claim |
| Units and denominator should be a gate for share claims | Accepted: new gate |
| Negative facts (no law yet) can't be quoted | Accepted: new Absence gate |
| Terms mixed reuse terms with privacy; harm was only a check | Accepted: separate Terms and Privacy and harm gates; public officials in office are fine; a written harm decision for each candidate |
| The definition gate needs a stopping rule | Rejected (Allen, 2026-12-21): the gate stays without one |
| Unit and Definition overlap | Partly accepted: Unit now asks only whether a record is a dated change, not a level |
| A named user should be a gate | Accepted, before building past a pilot |
| Calibration should be required | Partly accepted: the Error gate requires a sampled human review; calibration stays a strength |
| "Direction of better is clear" conflicts with Claim and the book's neutral stance | Accepted: now "can be reported neutrally" |
| Checks missing translation, which date, de jure and de facto | Accepted |
| "Modest size" works against the point of agents | Accepted: now "a pilot slice is feasible" |
| Archigos may have a version after 4.1 | Resolved by the prior-art checks: Archigos 5.0, to the end of 2025, exists. The reviewer was right |
| Women, Business and the Law: year labels; Religion and State ends in 2014 | Accepted (both checked by the reviewer) |
| Suffrage and the death penalty have gaps in detail | Accepted: moved from "fails" to candidates with a "too coarse" gap |
| The shortlist wasn't tied to the gates; same-sex law at the top conflicts with Gap; disease elimination has little gap | Accepted: shortlist revised |
| The book's rate trends weren't explained as out of scope | Accepted |
| Undefined terms; no picture of the output | Accepted: added a worked example and two definitions |
| "Allen's book" in a document meant for review | Accepted |
| No cost estimate | Deferred: measured in the pilot slice |

## External review and triage

An external review (2026-12-21) suggested refining the criteria toward agents' comparative advantage, adding underrepresented categories, and designing the pilot as an experiment. It also said further abstract refinement of the criteria has diminishing returns, which I agree with.

| Suggestion | Decision |
|---|---|
| Four statuses (present, absent, unknown, disputed), with unknowns shown as bounds in charts | Accepted: the Absence gate became Status and absence, and fails only if the bounds are too wide |
| Count new questions about a known trend as changing the answer | Accepted, in Claim |
| Don't overweight a century of coverage | Accepted: Gap counts more detail as well as longer reach; Long reach is a strength, not decisive |
| Add composability as a heavily weighted strength | Accepted |
| Add shared source infrastructure as a strength; work can be organized as many laws in a few countries | Accepted |
| Require an audience and a research question, not a named user | Accepted. This reverses part of the cold review's point, for the reviewer's reason: a named-user gate favours extensions of existing research |
| Kinds of verification; source lineage; dependence between searches biases capture–recapture | Accepted, in the companion document |
| Measure errors at the level of the analysis, including population-weighted country-years | Accepted, in Error |
| Uncertain and conflicting dates as data | Accepted, in the companion document's claim format |
| Keep evidence, coding and interpretation apart | Accepted, in the neutrality strength and the companion document |
| New categories: status at birth, disability, criminal justice, everyday safety, political institutions | Accepted, as new example tables |
| Practices that disappeared, with the date abolished and the date last documented | Accepted as a class. The last-documented date usually fails Recording, so it is material for the book more than for worldwide counts |
| Rank research value and pilot suitability separately | Accepted |
| Divorce and attempted suicide have very high or high pilot suitability | Not accepted: neither has a known benchmark, and a pilot's first need is a known answer. Rated medium and low |
| Disease elimination as a good engineering test | Partly: a smoke test only, because it avoids the hard parts (old laws, absence, translation) |
| Social insurance may not be snapshots only | Accepted: the assumption is withdrawn until the prior-art check |
| Prior-art leads (HGEI, V-Dem, WORLD Policy Analysis Center, welfare-state datasets, IDEA, HYDE) | Accepted, as the first next step |
| The pilot as an experiment on three hypotheses; diverse countries; human minutes per country history; a one-agent baseline | Accepted, as the proposed pilot design |
| A historical policy database as the eventual product, not built prematurely | Accepted, under "Further out" |
| Progress measured by birth cohort | Accepted, under "Further out" |

## Second external review and triage

A second external review (2026-12-21) raised issues with the criteria, named prior art for the shortlist, suggested process changes and added candidates.

| Suggestion | Decision |
|---|---|
| Twelve gates without thresholds: split into hard gates and graded gates scored 0–2 | Accepted, with the scores described as judgments to argue with, not measurements |
| Claim and Gap conflict when the only gap is sourcing: audit the incumbent on about 50 values | Accepted, in Claim and as a next step |
| Bundles hide definition risk; pilot one strand | Accepted: a Bundles check, and the pilot uses one strand |
| Missing checks: colonial law, ordered status, circular sourcing, checker independence | Accepted: three checks here; ordered values in Status and absence; checker independence (a different model or a different route) in the companion document and the pilot |
| Prior art: Hallward-Driemeier and others, WeSIS and Schmitt, Paglayan and Benavot and Riddle, Frank, Camp and Boutcher, Anckar | Accepted as leads, all unverified. Social insurance is demoted until WeSIS is checked; schooling is at risk |
| Build an entity-year backbone once | Accepted, under "Shared infrastructure", built with the first dataset that needs a world share |
| Choose candidates that share sources (NATLEX) | Accepted, as a way of choosing |
| A calibration-only pilot on a fully covered topic first | Not accepted: phase 1 of the proposed pilot already is a calibration-only run on a benchmark. Kept as an option if phase 1 is hard to read |
| Publish the prior-art survey as a registry | Accepted |
| Ask OWID which charts it wants before the pilot | Not accepted (Allen, 2026-12-21): contact OWID after the pilot. The pilot is first a test of the method, and an approach with a measured error rate is more credible |
| Derived charts: diffusion, reversals by decade, population covered | Accepted, in the Claim test |
| New candidates: women's independent nationality, alcohol prohibition, serfdom and colonial forced labour, religious disabilities, literacy qualifications, leprosy segregation, school fees, recruitment age, animal welfare, factory acts | Accepted as examples; the others the review named were already listed |
| Add women's independent nationality to the shortlist | Accepted, for research value; as a pilot it lacks a known benchmark |

## Pilot cold review and triage

A cold review of the pilot design (Sonnet agent, 2026-12-21) made ten findings. The reviewer didn't check the web; two of its factual claims were checked against the WBL panel and were wrong.

| Finding | Decision |
|---|---|
| No thresholds, sample sizes or analysis plan; nothing counts as failure | Accepted: an analysis plan with pass and fail thresholds, fixed before phase 1, and a middle band meaning "revise and rerun" |
| 13 changes and one reversal are too few for rates | Accepted: results reported as intervals, accuracy over claims, the pilot framed as feasibility. Countries added: Chile, Botswana, Morocco and Afghanistan (a second reversal) bring the changes to 16. Partly rejected: Italy, the Netherlands, Ireland and Greece, which it proposed as more changes, don't change in the benchmark |
| Contamination is handled for sources but not for models | Accepted: a closed-book probe, accuracy stratified by it, WBL blocked at the fetch layer, every URL logged |
| The benchmark's definition and the matching rule are underspecified | Accepted: a written coding rule, two tolerances, a fixed list of disagreement classes. Rejected in part: the reviewer said absence of a provision is coded Yes; the panel codes "No applicable provisions could be located" as No (Senegal, Botswana) and "No restrictions could be located" as Yes |
| Adjudication is unblinded | Accepted: unlabelled values with the statute text, the primary text decides, a second adjudicator on 20%, raw agreement first. Sending confirmed benchmark errors to WBL is outreach, Allen's decision after the pilot |
| The extension phase changes three things at once | Accepted: split into the same strand on 1900–1969 (all countries) and added strands on eight countries, with strand order rotated, and a sampled review of the extension period |
| Tuning on the test countries | Accepted: six dev countries, then a frozen pipeline run once on 18 held-out countries |
| The sample leans to Iberian civil law and misses kinds of country | Accepted: Portugal dropped; Iran (still restricted), Botswana (English-speaking Africa), Morocco, Russia (socialist law) and Afghanistan added. Difficulty is measured by a fixed pre-run search, not assumed. Not added: Nigeria and Kenya, which have no restriction in the benchmark at any time |
| Cost measures are underspecified | Accepted: a time log by task, a one-agent baseline with identical budgets, escalation share, second-agent disagreements, agent cost, run-to-run variance, failures by language |
| Other risks: one binary question, a thin absence control, federal dates, population weighting, publishing raw logs | Accepted: all five addressed; Iran joins Egypt as a rule still in force; for Mexico the benchmark's own jurisdiction (Mexico City) is coded |

