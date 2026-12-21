# Agent-built event datasets

Task 97. Started 2026-12-21. Status: an exploration, with no decisions made yet.

## The idea

Every dataset PDT has handled so far comes from a publisher: a survey, a census file, a release from an agency. This document is about another kind, a **database of events that nobody publishes as a file**. The facts are scattered across news reports, government documents, court records, treaties and scholarly histories. Someone has to find the events, check them, record a source for each fact, and keep the list up to date.

People already build datasets this way:

| Dataset | Events | Built by |
|---|---|---|
| Global Terrorism Database (START, Maryland) | terrorist attacks since 1970 | staff coding news reports |
| Fatal Force (Washington Post), Mapping Police Violence | killings by police in the US | journalists and volunteers from news reports and records |
| ACLED | political violence and protest events | a network of coders |
| Correlates of War datasets | wars, territorial changes, alliances | academic teams, updated every few years |
| Powell and Thyne coups | coup attempts since 1950 | two researchers |

They share a weakness: they are expensive to build and maintain, so many stop being updated, and most record a source for the event but not for each fact in it. Agents change the cost. An agent can run the searches, read the sources, fill in a structured record and quote its evidence. A second agent can check the first, and a person can review a sample. The case for PDT is that the three access forms (human-readable pages, a programmable package, LLM access) and the rules already in the toolkit fit this kind of dataset as well, especially the rule that source facts, corrections and derived facts are kept apart and labeled.

What is new, compared with a publisher's dataset:
- **There is no publisher's file to be the source of truth.** Every value is a claim with its own source, and sources disagree.
- **Coverage is a claim too.** A list of events is only useful if we can say how complete it is, so the search itself has to be recorded.
- **The dataset is never finished.** New events happen, and old ones get revised as historians and courts weigh in.

Task 96 already plans agent research of this kind (the measurement record and the legal dates in [`acceptance_report.md`](acceptance_report.md)), with machine-checked quotes, a right-document check and an error threshold set in advance. This document generalizes those rules.

## The example: taking populated territory by force

The event: a populated piece of land is taken from the control of one state and put under the control of another, by force.

### What it is called

There is no single term that matches this definition exactly. The candidates:

| Term | Meaning | Fit |
|---|---|---|
| **Conquest** | taking territory by military force. The usual term in international relations; the Correlates of War territorial change data uses it as a category | the closest match |
| **Annexation** | a state formally claiming sovereignty over territory. In current use it often means forcible annexation (Crimea 2014), but it can be peaceful | about the legal claim, not about force |
| **Acquisition of territory by force** | the phrase in international law, prohibited since the UN Charter (Article 2(4)) and the 1970 Friendly Relations Declaration | precise, but long |
| **Military occupation** | control without a claim of sovereignty | a different event, though often the first stage |
| **Land grab** | Dan Altman's term for a seizure by fait accompli | used in his research |
| **Debellatio, subjugation** | conquest of a whole state, ending it | a subset |

**Territorial conquest** is the best name for the dataset, with occupation and annexation recorded as separate dated stages of each event. That matters because the user's definition says "control", which includes occupation, while most of the legal literature is about annexation.

### What exists already

| Dataset | Coverage | What it records | Gaps |
|---|---|---|---|
| [Correlates of War Territorial Change, v6](https://correlatesofwar.org/data-sets/territorial-change) | 1816–2018, all territorial changes involving a state, peaceful or violent | gainer, loser, date, procedure (conquest, annexation, cession, secession and others), area and population | ends in 2018; released 2019; sources are in the manual and narratives, not per value; records formal transfers better than occupation |
| Dan Altman's conquest data ("By Fait Accompli, Not Coercion", *International Studies Quarterly* 2017; "The Evolution of Territorial Conquest after 1945", *International Organization* 2020) | 1918 on; the book *Taking Territory* extends it to 2024 (175 attempts) | conquest attempts, including small ones and failed ones | built for one research program; release form and terms to check |
| Tanisha Fazal, *State Death* (2007) | 1816–2000 | whole states ended, including by conquest | whole states only |
| Mark Zacher, "The Territorial Integrity Norm" (2001) | 1946–2000 | territorial wars and their outcomes | short list, not maintained |
| Issue Correlates of War (ICOW) territorial claims | claims since 1816 | disputes, not transfers | a different unit |

So **a database like this exists**, more than one. The COW data is the standard source, and Altman's is the most careful about conquest attempts since 1918. Our World in Data has charts on wars (from COW and other sources) and on colonies, but I found no chart on conquest or annexation. (That search was quick; it needs a proper check of OWID's site and its data catalog.)

### Where agents could add value

The pitch to OWID can't be "nobody has counted this." It could be:
1. **Up to date and maintained.** COW stops in 2018, which misses Nagorno-Karabakh (2020, 2023) and the Russian occupation and annexation of Ukrainian regions (2022). A maintained dataset would be updated as events happen.
2. **A source for every value.** Each date, area and population figure carries a quoted source and an archived copy, so a reader can check any number in a chart.
3. **Stages, not one date.** Occupation, a claimed annexation, international recognition or non-recognition, and reversal each get a date. This answers questions the single-date datasets can't: how long occupations last, how often they are reversed, how many people live under an annexation most states don't recognize.
4. **Population affected, with uncertainty.** The headline OWID chart would probably be "people living in territory taken by force, by year" or "share of the world's population", and that needs population estimates with sources and ranges.
5. **Reconciliation with the existing datasets.** Each event links to its COW and Altman identifiers where they exist, and disagreements are listed, not hidden.

The obvious OWID story is the one Altman and Zacher argue about: did conquest become rarer after 1945, and is that changing now?

### Definitions to settle

| Question | Options | Leaning |
|---|---|---|
| Start year | 1816 (match COW), 1918 (match Altman), 1945 (the UN Charter) | 1945 for the pilot, with 1816 later if the pilot works |
| Who counts as a state | COW's state system list; or also include non-state territory such as colonial conquest of independent polities | COW's list, so events link to COW; colonial conquest as a separate later study |
| What counts as force | military action only; or also the threat of force (Sudetenland 1938, Austria 1938) | record both, with a field saying which |
| "Populated" | any permanent population; or a threshold | any permanent population, with the estimate recorded, so users can set their own threshold |
| Occupation without annexation | in or out | in, as a stage |
| Transfers to new or puppet states (Northern Cyprus, 1974) | in or out | in, with the controlling state recorded separately from the nominal one |
| Civil wars and secessions | in or out | out, unless another state's force decides the transfer |

These are the questions an outside reviewer (and OWID) would ask first. The pilot should write down a working answer to each before collecting, then refine them in rounds as borderline cases turn up, screening every candidate again after each revision (see the Definition gate in [`progress_datasets.md`](progress_datasets.md)).

## Other examples

Candidates where a maintained, sourced, agent-built dataset might add something. Each needs a prior-art check before going further; the "exists" column is what I know without one.

| Dataset | What exists | Possible value |
|---|---|---|
| **Changes in the legal status of same-sex relations and marriage** | ILGA World Database, Equaldex; the terms are being recorded in Task 96 | dates with precision (enactment, ruling, taking effect), quoted sources; directly feeds Task 96's laws-and-opinion analysis |
| **Forced population transfers and expulsions** | scattered histories; no maintained global dataset that I know of | a natural companion to territorial conquest: people moved, not land |
| **Elections postponed or cancelled** | partial lists in election-monitoring reports | a dataset on democratic backsliding with clear events and dates |
| **Term-limit evasions** (constitutional changes, court rulings, ignored limits) | academic datasets (Versteeg and others), not maintained | current, sourced events |
| **Capital city relocations** | Wikipedia lists | small and clean; a good first test of the pipeline |
| **Country and major city renamings** | Wikipedia lists, gazetteers | joins well with other datasets; a cheap test |
| **National internet shutdowns** | Access Now's #KeepItOn | probably well covered; check before doing anything |
| **Coups and coup attempts** | Powell and Thyne, Cline Center | well covered; useful only as a test with a known answer |

Two kinds of target are useful besides new datasets:
- **Calibration targets**, where a good dataset exists (coups, COW territorial change before 2018). Running the pipeline on them measures agent recall and error against a known answer before we trust it on something new.
- **Small pilots** (capital relocations, renamings), to build and debug the pipeline cheaply.

## Format

### Claims, not values

The basic unit is a **claim**: one fact about one event, with its source. An event's record is the set of its claims plus a resolved value for each field. This is how Wikidata stores statements with references, and it keeps the CLAUDE.md rule: values copied from a source, our corrections, and values derived by rules or models stay distinguishable.

A claim has:
- the event and the field (`occupation_start`, `population`, `gainer`);
- the value, with its precision: an exact date, a month, a year, or an interval (earliest and latest possible) when the source only bounds it; a range for numbers. A date inferred from another event says so. Agents don't pick a single date the evidence doesn't support, so the uncertainty can be carried into the time series, starting with simple bounds and sensitivity checks;
- the source: a citation, a URL, an archived copy (Wayback Machine or a stored snapshot), the date retrieved, and a hash of the archived text;
- the **quote** from the source that supports the value, machine-checked against the archived text;
- its origin: `source` (stated in the document), `derived` (computed by a stated rule, such as population from a census and a boundary), or `correction` (our change, with a reason);
- who made it (agent and prompt version, or a person) and when;
- its review status;
- its **lineage** where it can be traced: which earlier source the cited one copied from. Two websites repeating the same original error are one piece of evidence, not two.

When claims disagree, the record keeps all of them and the resolved value says which one was chosen and why, or marks the field `disputed`.

Three layers stay apart: the **evidence** (what the source says, in the claims), the **coding** (what status the evidence establishes, in the resolved values) and the **interpretation** (whether the change is progress), which the dataset leaves to its users. Keeping evidence and coding apart also lets an alternative definition be applied to the same evidence.

### Events and entities

| Record | Holds | Identifiers |
|---|---|---|
| Event | stages with dates, method (invasion, occupation, annexation declaration, referendum under occupation), outcome, reversal | our id; COW and Altman ids where they exist; Wikidata id |
| Territory | name, the administrative units it covers, area, population with year | Wikidata, geoBoundaries or GADM units; a boundary file later, not in the pilot |
| State | the actors | COW state codes, ISO codes, Wikidata |
| Source | citation, URL, archive, hash, type (news, government, treaty, court, scholarly), language | our id |

### Storage

One YAML file per event in a git repository, with sources in their own files and archived snapshots stored outside git (in a release, like data for other PDT repos). Git gives a full history of every change and who made it, which is the audit trail. A build step validates every file against a JSON Schema in `schema/`, checks each quote against its archived source, and produces the published forms: a CSV or Parquet table of resolved values (what OWID would import), a long table of all claims, and the pages.

A sketch of one event:

```yaml
id: tc-2014-001
title: Russian occupation and annexation of Crimea
status: verified
ids: {cow_tc: null, wikidata: Q...}
gainer: {value: RUS, claims: [c1]}
loser: {value: UKR, claims: [c1]}
territory: {admin_units: [UA-43, UA-40], population: {value: 2.4e6, range: [2.3e6, 2.5e6], year: 2014, claims: [c4, c5]}}
stages:
  - {stage: occupation, start: {value: 2014-02-27, precision: day, claims: [c2]}}
  - {stage: annexation_claimed, date: {value: 2014-03-18, precision: day, claims: [c3]}}
  - {stage: recognition, value: not_recognized_by_most_states, claims: [c6]}
force: military
reversal: null
```

and one claim:

```yaml
id: c3
field: stages.annexation_claimed.date
value: 2014-03-18
origin: source
source: s12
quote: "..."
quote_hash: sha256:...
made_by: {agent: extractor, prompt: v3, date: 2026-12-21}
review: {status: verified, by: verifier, date: 2026-12-22}
```

(The values above are illustrative, not checked.)

## The pipeline

Each event moves through stages. Every move is recorded in the event's file, so its history shows who moved it and on what evidence.

| Stage | What happens | Who | To move on |
|---|---|---|---|
| **Candidate** | found by a search, a seed list (COW, Altman, Wikipedia lists) or a tip | search agents | a title, a date and one source |
| **Screened** | checked against the current version of the definition; duplicates merged; screened again whenever the definition is revised | screening agent | meets the definition, or rejected with a reason |
| **Sourced** | each key field filled with claims and quotes | extraction agent | every key field has at least one quoted claim; quotes match the archive |
| **Verified** | an independent agent, with a different prompt and its own search, finds the sources again and checks every claim | verification agent | each claim confirmed, corrected or disputed |
| **Reviewed** | a person checks a random sample, stratified by region and period | a person | sample error rate below the threshold set in advance |
| **Published** | in a versioned release | build | — |

Verification is several different checks, and the Verified stage should say which ones were done:

| Check | What it tests |
|---|---|
| Source | the cited document exists and contains the quote |
| Entailment | the quote supports the recorded value |
| Independent research | another search reaches the same conclusion |
| Completeness | there are no events the first agent missed |
| Historical | the source itself is right |

A second agent isn't fully independent of the first: both may use the same search engine and find the same wrong secondary source. Lineage helps tell independent evidence from repeated evidence. To make the check more independent, the verifier uses a different model, or reaches the value by a different route (from the statute rather than from a legal history).

Tertiary sources (encyclopedias, wikis, aggregator sites) are leads, not evidence. A source that cites a dataset used for calibration is flagged, and is excluded from a blind calibration run.

Side states: `rejected` (out of scope, with the reason), `merged` (a duplicate), `disputed` (sources conflict and the conflict is recorded), `revised` (a published event reopened when a new source appears).

### Coverage

A list of events is useful only if we can say what it misses. Three ways to measure that:
- **Search log.** Every search is recorded: the query, the language, the source searched, the date, and the candidates it produced. This shows what was looked at, and it lets the search be repeated when the dataset is updated.
- **Known-answer comparison.** For years where COW and Altman exist, what fraction of their events did our search find on its own, without using them as seeds? Run blind, this is a direct measure of recall.
- **Capture–recapture.** Independent search strategies (by region, by language, by source type) find overlapping sets of events. The overlap gives an estimate of how many events none of them found. Ecologists use this to count animals, and human rights groups use it to estimate deaths in conflicts. It assumes the strategies are independent. Searches that share a search engine or lean on the same secondary sources tend to find the same events, and that positive dependence makes the estimate of missed events too low, possibly by a lot. The strategies should differ in source as well as query.

### Maintenance

A scheduled agent searches for new events at a fixed interval and opens candidates. The archived sources are rechecked for link rot. Each release gets a version and a note on what changed, as PDT dataset repos do now.

## How this fits PDT

| PDT part | Fits | Needs |
|---|---|---|
| STANDARD.md and the three access forms | the pages, the package and LLM access apply as they are | a version of the standard for datasets without a publisher |
| Source, correction and derived labels | the same rule, applied per claim | a claim schema in `schema/` |
| Terms of use | each source's terms; reuse of COW and Altman ids and data | a decision on whether we copy their values or only link to their ids, as with the Global Acceptance Index in Task 96 |
| Microdata rules | events about named people (police shootings) raise privacy questions; territorial conquest doesn't | a rule for datasets that name private individuals, before taking one on |

## Risks

- **Agent errors that look right.** The answer is the verification rules from Task 96: quotes checked by machine, an independent verifier, a sampled human review and an error threshold set in advance.
- **Definitions decide the counts.** A small change in what counts as "force" or "populated" moves the headline numbers. The definitions can be refined while collecting, but each revision is versioned, published, and followed by screening every candidate again. Borderline cases are recorded with a flag, not dropped.
- **Contested events.** Many of these events are politically disputed (Crimea, Western Sahara, Kashmir, the Golan Heights). The dataset should report what sources say, attributed, and state the definition, not take sides.
- **Duplicating good work.** COW and Altman are careful and respected. The aim should be to extend and link to them, and the first contact should probably be with the authors, before OWID.
- **Uptake.** OWID publishes data from established sources and would ask who maintains this and how it is checked. A pilot with a measured error rate and a calibration against COW is the evidence.

## Possible steps

1. **Prior art, properly.** Read the COW coding manual and Altman's data and terms; search OWID's catalog; check the other examples.
2. **Definitions** for territorial conquest, written and reviewed cold.
3. **A claim schema** and an event schema, with examples, in `schema/`.
4. **A pipeline pilot** on a small, easy dataset (capital relocations or renamings) to build the tools.
5. **Calibration**: territorial conquest 1945–2018 run blind and compared with COW and Altman, which measures recall and errors.
6. **Extension** to 2019–2026, the new part, and population estimates.
7. **Then decide** about OWID and contacting the authors.

## Questions for Allen

1. Is the start year 1945, or does it have to go back to 1816 to be worth pitching?
2. Should the first contact be Dan Altman (whose data is closest), OWID, or neither until there is a pilot?
3. Is a cheap pipeline pilot on a small dataset (step 4) worth doing, or go straight to territorial conquest?
4. Is a new repository the right home for each agent-built dataset, with the tooling in PDT?
