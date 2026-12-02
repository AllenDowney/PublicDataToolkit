# Task 91 — Declare NCVS's survey design

## Description

Found by blue in Task 82 step 2 (2026-12-02). pdt-ncvs (local only, ICPSR's terms) declares no `design`. Each file has two to five weights, two replicate sets (the regular weights and the collection-year ones; incident has four sets), and no replicate method in the ICPSR codebook, though the schema requires one. The strata V2117 and PSU V2118 are only in the household file. BJS's publications use the collection-year weights: WGTHHCY, WGTPERCY and WGTVICCY.

Declare the design from BJS's documentation (the NCVS user guide and technical documentation): the weights for each file, with `applies_to` or a note where they differ in use; the replicate sets and their method; `design.table: household`, `key [YEARQ, IDHH]` and `table_holds [V2117, V2118]` for the person and incident files.

## Progress

- 2026-12-02 (Allen): assigned to blue.
