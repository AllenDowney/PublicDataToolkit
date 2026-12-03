# Task 91 — Declare NCVS's survey design

## Description

Found by blue in Task 82 step 2 (2026-12-02). pdt-ncvs (local only, ICPSR's terms) declares no `design`. Each file has two to five weights, two replicate sets (the regular weights and the collection-year ones; incident has four sets), and no replicate method in the ICPSR codebook, though the schema requires one. The strata V2117 and PSU V2118 are only in the household file. BJS's publications use the collection-year weights: WGTHHCY, WGTPERCY and WGTVICCY.

Declare the design from BJS's documentation (the NCVS user guide and technical documentation): the weights for each file, with `applies_to` or a note where they differ in use; the replicate sets and their method; `design.table: household`, `key [YEARQ, IDHH]` and `table_holds [V2117, V2118]` for the person and incident files.

## Progress

- 2026-12-02 (Allen): assigned to blue.
- 2026-12-02 (blue): done in pdt-ncvs 528167e (local, no remote), on the tagged v0.4.1. `pdt check`: 0 failures, C13 0 inferred. The data checks (C3-C5, C12) ran on rebuilt data and pass, including the design join. Details below.

## Evidence

The ICPSR user guide (38603-User_guide.pdf, in the documentation zip) is now its own source, `ncvs-2022-user-guide`, with its sha256 and size. The Census Bureau's Source and Accuracy Statement for the 2022 NCVS (the technical documentation) is bound into it.

- **Which weight:**
  - The adjusted weights "should be used to directly calculate counts of households, persons, and victimizations". These are WGTHHCY and WGTPERCY, which are V2116 and V3080 adjusted for the collection year.
  - For victimizations: "To calculate a victimization count to match recent BJS reports, users should use variable SERIES_WEIGHT".
  - In the data, SERIES_WEIGHT is WGTVICCY times the series count, capped at 10, in every row. WGTVICCY equals V4532 in every row of this collection-year file.
- **Replicates:**
  - "The 2022 data files contain 8 sets of replicate weights", 160 each, one per weight.
  - "The methodology used to form the replicate weights is not traditional orthogonal replicates, but instead uses Fay's methodology". The SUDAAN example gives `ADJFAY=4`, so the factor is 0.5, since ADJFAY = 1/(1-k)^2. The SAS example gives `VARMETHOD=BRR(Fay)`.
  - The technical documentation says: "Fay's balanced repeated replication formula (Fay, 1989) with 160 replicate weights".
  - In the file, the ratios of replicate to full-sample weight cluster at 0.29, 1 and 1.71. Those are the Census Bureau's successive-difference factors, which give the same 4/160 multiplier.
- **Strata and PSU:** "pseudo-strata and half sample coding - V2117 and V2118". V2117 has 160 strata. V2118 takes the values 1, 2 and 3 (4,509 household rows have 3), within the codebook's range of 1 to 3.
- **Keys:** every person and incident row finds its household row on (YEARQ, IDHH), and that key is unique in household.

## Declared (dataset.yaml)

| File | Weights, first is the default | Replicates (Fay, 0.5, 160) | Strata, PSU |
|---|---|---|---|
| household | WGTHHCY, V2116 | HHREPWGTCY | V2117, V2118 |
| person | WGTPERCY, V3080 | PERREPWGTCY | from household, key [YEARQ, IDHH], `table_holds` [V2117, V2118] |
| incident | SERIES_WEIGHT, WGTVICCY, SERIES_IWEIGHT, V4527, V4532 | SERIESVICREPWGT | from household, as for person |

Each other weight's note names its own replicate set: HHREPWGT, PERREPWGT, VICREPWGT, SERIESINCREPWGT and INCREPWGT. V4532 has no set of its own. `publisher.short_name: BJS` was added, so the pages say "BJS's documentation" instead of the publisher's full name.

## Load and checks

`load(..., design=True, weight=<first weight>)` gives design_weight, design_strata and design_psu for every row of each file. For person and incident, the report says strata and PSU are joined from household.

| File | Rows | Weight | Sum |
|---|---|---|---|
| household | 257,272 | WGTHHCY | 131,259,549 |
| person | 277,892 | WGTPERCY | 282,304,639 |
| incident | 9,545 | SERIES_WEIGHT | 20,213,622 |

The sums equal the user guide's Table 1: 131,259,549 households and 282,304,639 persons. The victimization sum is the person total (6,786,936) plus the household total (13,426,686). By quarter, WGTHHCY is 32.4, 33.0, 33.5 and 32.4 million.

The published figures are reproduced from the loaded data:

| Estimate | From the loaded data | BJS |
|---|---|---|
| Violent victimizations, type of crime 1-20, in the US | 6,624,953 | |
| Violent rate per 1,000 persons | 23.5 | 23.5 (technical documentation, Table 10) |
| Property victimizations, type of crime above 23, in the US | 13,373,327 | 13,373,327 (the user guide's worked example) |
| Property rate per 1,000 households | 101.9 | 101.9 |

Pages, against the v0.4.1 build without a design:
- every variable page now names BJS's weight (WGTHHCY, WGTPERCY or SERIES_WEIGHT) instead of V2116, V3080 or V4527;
- person and incident pages show how to join V2117 and V2118 from household;
- release pages list the weights with their notes;
- Using lists the weights by file and the replicate set.

## Findings for the batched toolkit release

1. **A replicate set per weight.** `design.replicates` holds one set per table, but each NCVS weight has its own set: two in household, two in person, four in incident. For now, `replicates` names the set for the first weight, and notes name the others. Main's direction: probably a `replicates` entry on a weight object.
2. **`load(design=True)` refuses several weights.** With several weights declared, `load(design=True)` raises "declares 2 weights ...; choose one with weight=". STANDARD §2.1 says a variable takes the first weight unless an `applies_to` names it. Either `load` should take the first weight (and say so in the report), or the standard should say that `load` requires `weight=`.
3. **The replicate extract command lists all 160 names.** When the replicate weights have records, as NCVS's do, Using's replicate-weight command lists all 160 in `--vars`. It's correct but long. PISA's doesn't, because its replicate weights have no records.
4. **A personal name on the pages (pdt-ncvs's data, not the toolkit).** pdt-ncvs's sources.yaml notes say "Downloaded by Allen Downey", and the release pages show them. The rule is no personal names on sites. The site isn't published (no remote), but the notes should change before it ever is. Not changed here; it's the repo's data, for Allen to decide.
- 2026-12-02: done; see task-82.md (the phase 2 sweep).
