# Prior-art registry

Task 97. 2026-12-21. The prior-art checks for the 18 candidates sent on by the screen ([`progress_screen.md`](progress_screen.md)), plus the check of Frank, Camp and Boutcher for the penal-code family. Four Sonnet agents did the checks in parallel, one per family; this file compiles their reports. It is the first version of the registry proposed under "Shared infrastructure" in [`progress_datasets.md`](progress_datasets.md).

## How far to trust it

Each fact in the reports was tagged as verified at a URL, seen only in a search snippet, or from memory. The registry keeps that distinction in its last column: **V** verified, **S** snippet, **M** memory. Several sites refused automated access, and none was bypassed: the IPU's data portal, SSRN, the ACE project, SSA's site, the WeSISpedia wiki, Clio Infra, Project MUSE, JSTOR, the University of Melbourne's statelessness pages, and the INED Laws and Families site (which didn't resolve), and EUI's Cadmus repository (which refused connections in the follow-ups as well). Facts from those sources are S or M. Licences were often not stated; "none stated" means the agent found no licence text, not that the data is unlicensed.

## Verdicts

| Candidate | Gap | Main prior art | Benchmark for a pilot | Verdict |
|---|---|---|---|---|
| Legal equality of married women | 2 before 1960; 1 for 1960–70 | Women, Business and the Law, 1970–2023, CC BY 4.0 (V); Hallward-Driemeier, Hasan and Rusu, about 100 countries 1960–2010, no download found: the World Bank record's only data link is the generic data.worldbank.org portal (V) | **Women, Business and the Law**: strong | still the best pilot; the gap is before 1960, plus sources per value |
| Divorce legalization | 2 | tables for 18 European countries, 1950–2010, in papers (V) | the European tables, for one region | **up**: no worldwide dataset |
| Minimum marriage age; age of consent | 2 for marriage-age history; 1 for consent | WORLD Policy Analysis Center snapshots, 2019 and 2023, CC BY-NC, with a legislative repository (V); a consent-age panel 1965–2005 (S) | the 2019 snapshot as an end point | up; same civil-code sources |
| Equal status of children born outside marriage | 2 | nothing found | none | gap is clear; Definition risk; best as a strand of family law |
| Women's independent nationality | 2 | snapshots: UNHCR and Melbourne (S), Pew 2014 (S); GLOBALCIT back-codes only dual-citizenship modes, and its mode names don't distinguish women from men or mothers from fathers (V); no historical dataset found | snapshots and the 1957 convention's ratification dates | stays high; costly (back to the 1800s, colonial law) |
| Death penalty in detail | 1 | **Comparative Death Penalty Database** (Anckar and Denk 2024): 206 countries, 1800–2022, five ordered statuses at year end, CC0 (V), 370 changes including reinstatements (S); Amnesty, Hands Off Cain, DPIC snapshots | CDPD: strong | **down**: the core is done; what remains is detail (crimes, juveniles, last executions) and sources per value |
| Criminal penalties for attempted suicide | 2 | snapshots that disagree: Mishara and Weisstub (2012 status), UnitedGMH, IASP (S) | the 2012 snapshot and the current one | stays; coding is hard (sharia law, partial offences) |
| Repeal of "marry-your-rapist" provisions | 2 | Equality Now's campaign list; UNFPA 2021 snapshot; WomanStats (S) | current snapshot; repeals since 2014 | stays; small (about 20 current, a few dozen past) |
| Compulsory sterilization laws | 2 outside the US | Kaelber on US states (S); no cross-national data | Kaelber for US states | stays, but small (15 to 25 countries) and interpretive |
| Voting age; age of candidacy | 0 for voting age; 1 for candidacy | **V-Dem** `v2elage`, 1789–2024; candidacy age to 1968 (V, codebook v15) | V-Dem | **dropped** |
| The secret ballot | 1 | V-Dem de jure 1789–1920 and de facto 1789–2010 (V); PIPE to 2008 (V) | V-Dem, PIPE | **down**: an audit target, not a build |
| Presidential term limits | 2 | CCP constitutional texts to 2025, no licence stated (V); Versteeg and others, 234 evasion events 2000–2018, not public (V); Baturo; Cassani for Africa 1990–2019 (S) | CCP; the Africa set | **up**: the clearest gap in its group |
| Leaders and how they left office | 0 | **Archigos 5.0**, 1875–2025 (V); Leader Survival, 1789–2022 (S); REIGN, stopped 2021 (V) | Archigos | **dropped**; a calibration source |
| Women in cabinets | 1, closing | WhoGov v4, 1966–2025, gender inferred from names (V); **HistGov** (Oslo, ERC grant 2026–2031) is building 1789–1966 (V) | WhoGov | **down**: a funded project is building the gap |
| Social insurance introductions | 0 | **WeSIS** (Bremen), all countries from the 1880s, login-gated (V for the site); GWIP work-injury laws 1838–2020, CC0 (V); welfare-state stages, 164 countries 1880–2019, CC0 (V); SSA's "first law" dates (S) | GWIP, WeSIS | **dropped**; an audit target and a benchmark for neighbouring candidates |
| Compulsory schooling | 0 to 1 | **EPSM** (Oslo), 157 countries 1789 to now, CC0, compulsory and free schooling coded (V); Paglayan's first-law dates, CC0 (V) | EPSM | **dropped** as a build; a free-schooling add-on at most |
| Bans on harmful substances | 1 overall; 2 for lead paint | OWID leaded petrol 1986–2021, CC BY 4.0 (V); WHO lead paint status, no dates (S); IBAS asbestos chronology, maintained, no reuse terms (V); Rotterdam Convention notifications (S) | OWID, IBAS | stays as a "lead and asbestos" slice; the one table across substances is new |
| Internal movement controls | 2 | V-Dem domestic movement, an expert level 1789–2024 (V); no dated laws anywhere | V-Dem's level, to test whether dated laws match its jumps | **up**: the clearest gap in its group; narrow (20 to 40 countries) |

Frank, Camp and Boutcher (*ASR* 2010) coded rape, sodomy, adultery and child sexual abuse laws in 194 countries, 1945–2005, as counts of revisions and their direction (S). No replication files were found, and their sources and marital-rape coding couldn't be confirmed. So the penal-code family has no public benchmark beyond snapshots.

## The registry

Existing datasets found, by family. Coverage and terms as reported.

### Civil codes and gender

| Dataset | Maintainer | Coverage | Codes | History | Sources per value | Maintained | Terms | Tag |
|---|---|---|---|---|---|---|---|---|
| Women, Business and the Law panel | World Bank | 190 economies, 1970–2023 | yes/no on legal restrictions in 8 areas | yes | a statute and article for each value, in the indicator sheets of the 1971–2024 panel; no quotes (V, corrected 2026-12-21) | yes (catalog updated April 2026) | CC BY 4.0 in the catalog; none on the download page | V |
| Women's Legal Rights over 50 Years (WP 6616, 6617) | Hallward-Driemeier, Hasan, Rusu | about 100 countries, 1960–2010, traced back from current law | property and legal capacity, 14 to 17 indicators (S) | yes | unknown | no | no download found; the paper is CC BY 3.0 IGO | V (paper) |
| Gender-equal inheritance | DataverseNL, doi:10.34894/0ZG6Q3 | about 1920 (from the Ethnographic Atlas), 1960, 1980, 2000 | inheritance only; the later years taken from the 50-years data | snapshots | unknown | version 1.1, 2026 | CC0 | V (via b2find) |
| Gender-equal Inheritance | Carmichael, Dilli, Rijpma (DataverseNL) | c. 1920, 1960, 1980, 2000 | inheritance by gender | four points | unknown | 2026 | CC0 | V |
| Historical Gender Equality Index | Dilli, Carmichael, Rijpma | 129 countries, 1950–2003 (extended to 1900–2010) | a composite index | yes | no | v2.1, 2026 | unknown | V (partial) |
| V-Dem women's property rights, domestic movement | V-Dem | 1789–2024 | expert ordinal scores | yes | no | yes | CC BY-SA 4.0 (S) | S |
| Divorce-law tables (González and Viitanen; CREI) | academic | 18 European countries, 1950–2010 | legalization, no-fault, unilateral | yes | no | no | paper tables | V |
| Child Marriage Laws | WORLD Policy Analysis Center | 193 countries, 2019 and 2023 snapshots | minimum marriage age by sex, exceptions | no | yes (legislative repository) | snapshots | CC BY-NC 4.0 | V |
| LGBTI National Policy Dataset | Velasco | 197 countries, 1991–2025 | includes consent ages | yes | unknown | yes | unknown | S |
| GLOBALCIT Citizenship Law Dataset v3.0 | EUI | 191 states, 2020–2024; back-coding 1960–2024 for three dual-citizenship modes | 28 modes of acquisition, 15 of loss; marriage (A08), spousal co-acquisition (A13), loss by extension to a spouse (L12), descent (A01a, A01b), none split by sex | partial | not stated | yes | EUI terms; no licence stated | V |
| Gender-discriminatory nationality laws | UNHCR; University of Melbourne | current, about 25 countries | mothers' transmission | no | — | January 2026 | — | S |

### Penal codes

| Dataset | Maintainer | Coverage | Codes | History | Sources per value | Maintained | Terms | Tag |
|---|---|---|---|---|---|---|---|---|
| Worldwide trends in the criminal regulation of sex | Frank, Camp, Boutcher | 194 countries, 1945–2005 | revisions to rape, sodomy, adultery, child abuse laws | yes | unknown | no | no replication files found | S |
| Comparative Death Penalty Database v1 | Anckar, Denk (Harvard Dataverse, doi:10.7910/DVN/LI3WYK, June 2024) | 206 countries, 1800–2022, about 19,200 country-years | five ordered statuses at 31 December, last year's status, change flag and direction, series breaks, COW and V-Dem codes; no crimes covered, methods or juvenile executions | yes | no: about 40 sources listed in the codebook, including Wikipedia | every four years (planned) | CC0 1.0 | V (record and codebook) |
| Abolitionist and retentionist countries | Amnesty International | annual, from about 1976 | status, abolition dates | snapshots | no | yes | — | S |
| Hands Off Cain database | Hands Off Cain | from 1993 | status, year-end snapshots | snapshots | — | daily (claimed) | — | S |
| Death Penalty Worldwide | Cornell Law School | country reports | law and practice | narrative | yes, in reports | unclear | — | V (site) |
| Legal status of suicide | Mishara and Weisstub | 192 countries, 2012 status | criminalization of attempts | no | in paper | 2024 chapter | — | S |
| Marry-your-rapist campaign | Equality Now | current; repeals since 2014 | repeals | list | press | yes | — | S |
| Compulsory sterilization in 50 states | Kaelber (UVM) | US states | laws and counts | yes | yes | — | — | S |

### Franchise, state and power

| Dataset | Maintainer | Coverage | Codes | History | Sources per value | Maintained | Terms | Tag |
|---|---|---|---|---|---|---|---|---|
| V-Dem (`v2elage`, `v3canage*`, `v3elsec`, `v3elecsedf`, `v2cldmove*`) | V-Dem Institute | 1789–2024 | voting and candidacy age, ballot secrecy, domestic movement | yes | no | yes | CC BY-SA 4.0 (S) | V (codebook v15) |
| PIPE | Przeworski | through 2008 | secret ballot, leader entry and exit, others | yes | no | no | none stated | V |
| Comparative Constitutions Project | Elkins, Ginsburg | 1789–2025 | constitutional text, including term limits | per constitution | text | yes | none stated | V |
| Term-limit evasion data | Versteeg and others | 106 countries, 2000–2018 | 234 term-expiry events | yes | on file | no | not public | V |
| Africa Executive Term Limits | Cassani | 49 countries, 1990–2019 | term limits | yes | — | no | supplement | S |
| Archigos 5.0 | Goemans, Gleditsch, Chiozza | 1875–2025 | leaders, entry and exit manner, with narratives | yes | narratives | yes | none stated; citation asked | V |
| Leader Survival | Stockholm University | 1789–2022 | 10,662 leader spells | yes | — | 2025 codebook | — | S |
| REIGN | One Earth Future | 1950–2021 | leaders | yes | — | **stopped 2021** | none stated | V |
| WhoGov v4 | Nyrup, Bramwell | 177 countries, 1966–2025 | cabinet members, gender from names | July snapshots | no | yes (June 2026) | none stated | V |
| HistGov (GETGOV project) | University of Oslo | 1789–1966, in progress 2026–2031 | governing elites, including gender | — | — | building | — | V |

### Social policy, health and movement

| Dataset | Maintainer | Coverage | Codes | History | Sources per value | Maintained | Terms | Tag |
|---|---|---|---|---|---|---|---|---|
| WeSIS | CRC 1342, Bremen | countries over 500,000 people, from the 1880s | about 1,300 social policy indicators, including introduction years | yes | per indicator | yes (December 2026) | an account needed for data; no overall licence found; WeSISpedia says each source keeps its own terms (S) | V (site) |
| Global Work-Injury Policy Database | Breznau, Lanver | 186 countries, 1838–2020 | first laws, types, coverage | yes | codebook | 2025 | CC0 | V |
| Stages of welfare state development | CRC 1342 | 164 countries, 1880–2019 | policy adoption | yes | — | 2025 | CC0 | V |
| Social Security Programs Throughout the World | US SSA | about 180 countries | first-law dates per programme | editions | no | biennial | public domain (M) | S |
| SPIN / SIED / SCIP | Stockholm University | 18 to 37 countries | benefit levels | yes | — | yes | public domain | V |
| EPSM | del Río, Knutsen, Lutscher (Oslo) | 157 countries, 1789 to now | compulsory and free schooling, years, centralization | yes | source list per country; notes per value | yearly (README) | CC0 | V |
| First education laws | Paglayan | about 109 countries, 200 years | year of first laws | yes | sources PDF | — | CC0 | V |
| Leaded petrol bans | OWID | 1986–2021 | yes/no per country-year | yes | "various sources" | 2021 | CC BY 4.0 | V |
| Lead paint controls | WHO GHO | current | yes/no; no adoption dates | no | — | 2023 | — | S |
| Chronology of asbestos bans | IBAS (Kazan-Allen) | about 110 countries, 1972–2027 | dated events | yes | often cites decrees | February 2026 | no reuse terms | V |
| Rotterdam Convention final regulatory actions | PIC Secretariat; FAO | notifying countries | bans and restrictions of chemicals | yes | notifications | yes | — | S |
| HYDE 3.5 | Klein Goldewijk (Utrecht) | 10,000 BCE to 2025, gridded | population, land use | yes | — | 2025 | check each record | V |
| Gapminder population v8 | Gapminder | countries 1800–2100 | population | yes | documented | yes | none stated (CC BY 4.0, M) | V |

## What this changes

**Four candidates drop out of the shortlist.** Voting age (V-Dem), leaders' exits (Archigos 5.0), social insurance (WeSIS and the Bremen datasets) and compulsory schooling (EPSM) are covered. Two more fall: the death penalty, now that the Comparative Death Penalty Database exists, and the secret ballot (V-Dem). All six become benchmarks or audit targets: their incumbents are exactly what a calibration run needs.

**The civil-code family is now the strongest.** Divorce, marriage age, children born outside marriage and married women's legal equality all have clear gaps, and they are read from the same codes. Women, Business and the Law gives a benchmark for one strand, and the WORLD Policy Analysis Center's 2019 snapshot gives an end point for another.

**The revised shortlist, by research value:**

| Candidate | Gap | Family | Benchmark |
|---|---|---|---|
| Civil-code bundle: married women before 1960, divorce, marriage age, children born outside marriage | 2 | civil codes | Women, Business and the Law; WORLD 2019 |
| Women's independent nationality | 2 | nationality codes | snapshots; the 1957 convention |
| Presidential term limits | 2 | constitutions | CCP; the Africa set |
| Attempted suicide; marry-your-rapist repeals | 2 | penal codes | current and 2012 snapshots |
| Internal movement controls | 2 | nationality and movement | V-Dem's level |
| Lead and asbestos bans | 1 to 2 | health and safety | OWID; IBAS |

**A proposal for the pilot.** The pilot design stays: blind reconstruction of one Women, Business and the Law question from 1970 in 15 to 20 countries, then calibration, then extension before 1970. The checks suggest one addition. In the extension phase, collect divorce, marriage age and the status of children born outside marriage from the same civil codes in the same countries. That tests the shared-sources claim directly: how much cheaper is the second and third dataset once the codes are found? It also produces the start of the strongest family. Allen agreed (2026-12-21); the pilot design in `progress_datasets.md` now includes it.

**Audit targets.** The incumbent audit (about 50 values checked against primary sources) now has natural targets: first-law dates in WeSIS, GWIP and SSA; V-Dem's voting age and secret ballot codings; WhoGov's gender inferred from names; OWID's leaded petrol dates; and the Comparative Death Penalty Database. Any of these would also serve as a small first test of the pipeline's extraction accuracy.

## Open follow-ups

Checks that weren't possible this time, or that need a decision:
- **GLOBALCIT's codebook**: the mode lists are gender-neutral, and the codebook on Cadmus couldn't be reached (403 to the agent, connection refused to the headless browser). Whether the country files record a sex difference in transmission is still open. It doesn't change the verdict: the coding covers 2020–2024 only.
- **Frank, Camp and Boutcher; Hallward-Driemeier, Hasan and Rusu**: neither dataset is public. Asking the authors is outreach, so it is Allen's decision.
- **HistGov**: whether to avoid its period or coordinate with it, if women in cabinets is pursued. Also outreach.
- **Archigos 5.0**: no licence is stated; it asks only for citation.
- **WeSIS**: data needs an account, and terms are set source by source. It matters only if WeSIS becomes an audit target; GWIP and the welfare-state stages data are CC0.

Resolved in the follow-ups (2026-12-21):
- **Hallward-Driemeier, Hasan and Rusu**: no download. The World Bank record (checked with a headless browser) has a CC BY 3.0 IGO paper and a link to the generic data portal. A CC0 inheritance dataset on DataverseNL reuses its 1960, 1980 and 2000 values, which suggests the authors share it on request. No public dataset found covers married women's rights before 1970.
- **Comparative Death Penalty Database**: CC0 on Harvard Dataverse, version 1, June 2024. It codes status only, so crimes covered, methods, juvenile executions and sources per value remain gaps. Its source list includes Wikipedia, which matters for the circular-sourcing check if it is used as a benchmark.
- **OWID and the death penalty**: OWID's search finds no chart of death penalty status, only one of countries where same-sex acts are punished by death. OWID isn't a source here; the CDPD and Amnesty are.
- **Women's independent nationality**: no historical dataset found. GLOBALCIT, MACIMIDE, OECD SIGI, UNHCR and the Women, Business and the Law panel are snapshots or don't code it. The candidate's gap is confirmed.
