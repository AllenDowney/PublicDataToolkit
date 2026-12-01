# The `load` contract

Task 85, step 2: what `pdt.load` takes, returns, refuses and reports, before any code. It's tested on paper against three datasets that differ in the ways that matter: the NSFG, the GSS and the CPS ASEC. The design this implements is [`client_access.md`](client_access.md), §3; the review behind it is [`review_3.md`](review_3.md).

## The three datasets, as `load` sees them

| | NSFG | GSS | CPS ASEC |
|---|---|---|---|
| Releases | 10, each one survey period, all current | 2 revisions of one cumulative file (7224r3a current, 7224r3 superseded) | 7, each one ASEC year, all current |
| Wave | the release (no wave column) | `year`, a column | the release (no wave column) |
| Tables | female, male (from 2002), pregnancy (2017–2023) | one | household, family, person |
| Key | `CASEID`; pregnancy `CASEID, PREGORDR` | not declared (year and id) | `H_SEQ`; `FH_SEQ, FFPOS`; `PH_SEQ, P_SEQ` |
| Same key value in two waves | a different person (independent samples): 1,898 of 1988's CASEIDs are also in 1982 | — (one file) | often the same household, under a different `H_SEQ`: the CPS keeps a household in the sample for consecutive years, and the files don't link them |
| Weights | one per release, under a different name in each (FINALWT 1982, W5 1988, POST_WT 1995, FINALWGT 2002, WGTQ1Q16, WGT2011_2013, …), each declared (at the table level before 2017-2019) | five, for different analyses and years (wtssps, wtssnrps, wtssall, wtss, wtssnr) | one per table (HSUP_WGT, FSUP_WGT, MARSUPWT), with two implied decimals |
| Strata and PSU | per release (VEST/VECL, SEST/SECU; 2002 female SECU_R); none in the public files for 1982–1995 | vstrat, vpsu, from 1975 | none; replicate weights for persons, in a file the repo doesn't hold |
| Forms | — | ballots A–D: a variable asked on some ballots in a year | — |

## The call

```python
from pdt import load

result = load(
    repo,                 # a local clone's path, or "owner/name" on GitHub
    variables,            # names: lineage names, aliases, or any member's name (CaseID, age_r)
    table=None,           # required when the releases have tables
    releases="current",   # "current", a list of release ids, or one id
    waves=None,           # for a dataset with a wave column: the waves to keep
    version=None,         # the data release tag; None: local files if present, else the latest release
    design=False,         # True: add the declared weight, strata and PSU of each release
    weight=None,          # which declared weight, where a release declares several
    missing=None,         # as in extract: {"dk": "DK", ...}; every other missing value is null
    unresolved=None,      # as in extract
    codes=False,          # as in extract: keep each column's code column
)
frame = result.data       # a pandas DataFrame
report = result.report    # a LoadReport (below); str(report) renders it, report.to_dict() for code
```

What isn't here, on purpose: `original=True` (use `extract` to see the publisher's values exactly), recodes, partial dates, derivations, joins across tables, and pooled designs. Those go on top of `load` later, where clients show the need (client_access.md §3).

## What it does, in order

1. **The data.** The pinned data release (`version=`), checked against its manifest. With no version, the repo's local `data/processed/` files if their identity matches the repo's records, else the latest data release. The report says which, and an unpinned load says so as a warning.
2. **The releases.** `"current"` means every release with status `current`. Superseded releases come only when named. If the releases chosen hold overlapping waves, `load` stops (below).
3. **The names.** Each name resolves, in its table, to one lineage (`metadata/lineages.jsonl`): by lineage name, then alias, then any member's name, its `published_name`, or ignoring case when that's unambiguous. The output column is the lineage name.
4. **One column per release.** In each release, the lineage's member there supplies the column. A release with no member gets nulls, and the availability matrix says why.
5. **Values.** As `extract` gives them: missing values typed from the records (null unless `missing=`), implied decimals applied, text answers stripped of padding. Each transform is listed in the report.
6. **Identity.** The frame always has a `release` column, the table's key columns (requested or not), and the wave column when the dataset has one. The report states the frame's key: `(release, *table key)`, or the declared key for a cumulative file.
7. **Design** (`design=True`). Three columns, `design_weight`, `design_strata` and `design_psu`, filled per release from what the release declares, under those fixed names because the publisher's names differ by release. They don't make a pooled design. Strata and PSU codes can repeat across releases, so they must be combined with `release` to pool. The report says both, with each release's design note.

## What it refuses

`load` raises `LoadError`, with a message that says what to do, rather than guess:

| Case | Message says |
|---|---|
| A name that resolves to no lineage | the name, and close matches by lineage name and label |
| A retired name | its successors (the lineage was split) |
| A lineage with more than one member in a release and table | the candidates; name the publisher's column for that release instead |
| Releases whose waves overlap (GSS 7224r3 with 7224r3a; CES cumulative with its yearly files) | which releases overlap, and that stacking them would repeat respondents; pick one, and use `waves=` for years |
| `table=` missing where the releases have tables | the tables |
| `design=True` where a release declares more than one weight and `weight=` isn't given | the weights and each one's note |
| `design=True` where a release declares no design | the releases, and that the dataset repo should declare it (an issue) |
| A pinned version whose files don't match its manifest | which files |

## The report

A dataclass, `LoadReport`, with `to_dict()` (JSON-ready) and `__str__` (for people). Fields:

| Field | Holds |
|---|---|
| `dataset`, `toolkit_version`, `data_version`, `metadata_sha256` | what was read; `data_version` is the tag, or `"local"` with the files' identity |
| `releases` | asked for, and used |
| `key` | the frame's key columns, and why (independent samples: `release` plus the table's key) |
| `columns` | per output column: its lineage, and per release `{status, source}`: the publisher's column and table, or none |
| `availability` | per column, per release: `present`, `not_in_repo` (no record here; the publisher's file may have it), `absent_from_release` (the repo holds the whole file, and it isn't there), or `not_connected` (a record of that name exists, not linked to this lineage). For a dataset with a wave column, also per wave: the count, or `not_asked` from the record's availability, and the forms it was asked on |
| `transforms` | per column and release: implied decimals, text stripped, missing types replaced, with counts |
| `corrections` | each correction used: id, column, release, field, confidence |
| `cautions` | the "check before combining" items for each lineage (the links' relations and notes), the dataset's wave caution, each release's design note, and what a row is (the table's `description`; v0.3.1) |
| `design` | per release: the weight, strata and PSU used, and the publisher's columns |
| `availability_by_wave` | for a dataset with a wave column: per column, per wave, the respondent count where the records give one, and the forms (ballots) that asked it (added in step 10) |
| `references` | the table's references: which columns join another table, within each release (added in step 10) |
| `warnings` | anything else, e.g. an unpinned version |

A null in the frame is never ambiguous: `availability` says whether the variable was there.

## The three datasets, on paper

### NSFG: MarriageNSFG's call

```python
r = load("AllenDowney/pdt-nsfg", ["CASEID", "FMARITAL", "AGEBABY1", "CMBIRTH"], table="female",
         version="v1.0.0", design=True)
```

- Releases: all ten. Key: `(release, CASEID)`.
- `FMARITAL` and `AGEBABY1` come from one lineage each, every release. The report carries their "check before combining" items (FMARITAL's codes change).
- `CMBIRTH`: `present` where the lineage has a member; elsewhere `not_in_repo` or `not_connected`.
- `design=True`: `design_weight` is each release's declared weight (FINALWT, W5, POST_WT, FINALWGT, WGTQ1Q16, …). `design_strata` and `design_psu` are SEST and SECU from 2002 (SECU_R in the 2002 female file) and null for 1982–1995, whose public files have none; the report gives each release's design note. (Corrected in step 3: an earlier draft said these releases declared no design. They declared weights at the table level; what was missing was the strata and clusters for 2002–2015-2017, now added.)
- **The interview date** (`R7_CM`, `QDICMO`, `A_DOI`, `CMINTVW`) is four lineages today. Asking for `CMINTVW` gives 2002–2023 and `not_connected` or `not_in_repo` before. Joining them is step 8 (hand links), not `load`'s job.

### GSS: one release, years by `waves=`

```python
r = load("AllenDowney/pdt-gss", ["abany", "sex", "age"], waves=range(2000, 2025), design=True)
```

- Releases: `"current"` is 7224r3a alone. Asking for `releases="all"`, or naming both revisions, stops: their waves overlap.
- Columns: `year` (the wave column), the key, `abany`, `sex`, `age`.
- **Stops:** five declared weights, no `weight=`. With `weight="wtssps"`, `design_weight` is wtssps and `design_strata` and `design_psu` are vstrat and vpsu.
- `abany` was asked on some ballots: `availability` gives the years and ballots, and a null in a year it wasn't asked is `not_asked` there. The extract's `not_asked_from_availability` option is the way to type it; `load` passes it through.
- **Stops today:** the GSS declares no key, so the frame's key is unknown, and the report can't state one. A knowledge gap.

### CPS ASEC: three tables, seven years

```python
r = load("AllenDowney/pdt-cps-asec", ["A_AGE", "PERLIS"], table="person", releases=["2024", "2025"], design=True)
```

- Key: `(release, PH_SEQ, P_SEQ)`. Both key columns are always included, because the person file's key is two columns.
- `design_weight` is MARSUPWT divided by 100, an implied decimal the report lists. `design_strata` and `design_psu` are null, and the design note says why: no strata or PSU in the public file, and replicate weights in a separate file the repo doesn't hold.
- **Joining** a household variable means a second call with `table="household"` and a join on the references the report lists (`PH_SEQ` → `H_SEQ`, with `release`). `load` doesn't join tables in v1.
- **A caution `load` can't give today:** many households are in two consecutive ASEC years under different `H_SEQ`s, so stacked years aren't independent samples. `dimensions.wave.caution` exists for this but pdt-cps-asec doesn't declare it. A knowledge gap.

## What the paper test found

The contract holds for all three without dataset-specific options. What it exposed are gaps in what the dataset repos declare, which `load` turns into errors or missing cautions:

| Gap | Repo | Effect on `load` | Where it's fixed |
|---|---|---|---|
| No strata or clusters for 2002–2015-2017 | pdt-nsfg | `design_strata` and `design_psu` null there | Added in step 3 |
| No key declared | pdt-gss | the report can't state the key | Declare `key: [year, id]` |
| Consecutive ASEC years share households | pdt-cps-asec | no caution in the report | Declare `dimensions.wave.caution`, citing Census |
| The cumulative file and the yearly files are all `current` | pdt-ces | `releases="current"` stops on overlap | Correct behaviour; `USING.md` should say to pick one. A later `releases[].kind` (v0.3) could choose the default |
| The interview date is four lineages | pdt-nsfg | no single column | Hand links (step 8) |

Before `load` becomes the recommended entry point, step 3 fixes the NSFG's missing-code errors (Task 84) and adds the strata and clusters for 2002–2015-2017. The GSS and CPS ASEC gaps wait until `load` reaches those datasets (step 10).

## Tests (layer 1)

pytest, on small fixture repos built in the test, as `test_extract.py` does:
- two releases with a renamed variable, joined in one lineage;
- a variable absent from one release;
- a `published_name`;
- an implied decimal;
- a cumulative release with a wave column and a superseded revision;
- a release with two weights.

Each error above gets a test, and so does each report field. One test runs on pdt-nsfg's real records, without data, and checks the column resolution for MarriageNSFG's variables.

## Decisions (Allen, 2026-11-30)

1. The stacked design columns are `design_weight`, `design_strata` and `design_psu`.
2. `releases="current"` is the default, and `load` stops if the current releases' waves overlap.
3. `design=True` stops on a release with no declared design rather than filling nulls.
