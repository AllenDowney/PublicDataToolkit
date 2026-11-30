# A client project using a dataset repo: what failed, and how to recover

A design for discussion (Task 85). No code until Allen has read it.

## The goal

Someone who decides to use a repo like pdt-nsfg should be able to point an agent at it, and the agent should find the right way in without help: get the data, get one name per variable across releases, get missing values handled, and know which choices are left to them.

## The test, and how it went

MarriageNSFG Task 22 (opened 2026-11-30) replaces that project's own NSFG readers with pdt-nsfg. Allen ran it with one agent in MarriageNSFG and one in pdt-nsfg, and has been carrying questions between the two. What the client agent built and ran into (from MarriageNSFG's PROJECT_BOARD.md, Task 22):

| What happened | What it shows |
|---|---|
| The client wrote its own loader, `read_pdt(release, table, usecols)`, around `pdt.extract`, called once per release and file, and stacks the ten releases itself | pdt-nsfg offers one release and one file at a time. Nothing reads "these variables, every release". |
| It keeps a map `{our name: NCHS name}` for 1982–1995, and lowercases every column | pdt-nsfg's links know which names continue across releases, but the extract doesn't use them. |
| `CaseID` in 2022-2023 was found only because the extract ignores case; the old reader had silently read nulls | Case-insensitive lookup hid the problem instead of removing it. One name per variable wasn't offered (Task 83 now does this). |
| `caseid` for 1982–1995 is still open on the client side | The client has to discover per release which ID column exists. |
| The client found codes labeled "Missing" or "Don't know" that pdt-nsfg types as valid (1982 AGEBABY1 9999; 1988 QDICMO 0; 99898 in several date variables; FMARIT 0) | The missing-code rule has gaps, and the client had no channel to report them except Allen. |
| It reads with `original=True` and applies its own recodes: ADDEXP/10, AGEBABY1/100, the +9000/+90000 month-unknown adjustments, the FMARITAL 3–6 → 2–5 remap | Some of these are representation (implied decimals, tier 1 of Task 83), some are cross-release harmonizing (tier 3). pdt-nsfg does none of them, so the client keeps them all. |
| The data comes from a sibling checkout of pdt-nsfg with `make data` run in it, which needs NCHS's raw files downloaded first | There's no published data release. pdt-nsfg's README, under "How to get the data", points to CDC's FTP site. |
| Allen carried questions and requests between the threads | There's no written contract (what pdt-nsfg does, what's left to the client) and no channel for requests. |

## Diagnosis: abstraction first, discovery second

Allen asked whether the wrapper repos give the wrong level of abstraction, or whether client agents don't find the right level of access. Mostly the first.

**Abstraction.** pdt-nsfg's interface is one release and one file at a time, under each release's own names, with data you build yourself. That matches how NCHS publishes, not how a client uses it. MarriageNSFG wants a few dozen variables across ten releases, stacked, under one name each, with missing values handled. pdt-nsfg already has most of the facts needed for that (links, missing types, design, keys) but exposes none of it as data access. The client agent did find the right entry point (`pdt.extract`); what it found was too low-level, so it rebuilt the missing layer itself. That's the failure: the harmonizing the project exists to provide was done again, by hand, in the client.

**Discovery.** Even the interface that exists is hard to find:

- `agent/SKILL.md`, the file written for agents, is entirely about searching the metadata. It doesn't mention getting data, the extract, or loading. Its examples are from other datasets (wave 2024, form A, thermometers), which the NSFG doesn't have.
- The README's "How to get the data" points to the publisher's files, not to the extract.
- Nothing says what pdt-nsfg does for a client and what it leaves to them, so the agents negotiated it through Allen.

Fixing discovery alone would make the per-release interface easier to find, and the client would still write the same loader.

## Recovery

### 1. A client interface: one call for the data across releases

Add to the shared library (so every dataset repo gets it) a function and a command:

```python
from pdt import load
frame = load("path/or/url/of/pdt-nsfg", ["CASEID", "FMARITAL", "AGEBABY1", "WGT"], table="female",
             releases="all")
```

- **Stacked:** one frame across the releases asked for, with a `release` column.
- **One name per variable:** standard names from Task 83 (`CASEID` everywhere), and the chain name where the links connect different names across releases (Task 83, tier 2). The client's `{our name: NCHS name}` map then goes away. Where a variable isn't in a release, its column is null for that release, and the report says so.
- **Missing values typed:** the same options as the extract, with "null" as the default.
- **Representation handled:** implied decimals applied, padded IDs stripped (tier 1).
- **Design included on request:** `weights=True` adds each release's weight, strata and PSU under one name each (`WEIGHT`, `STRATUM`, `PSU`), with a report of which publisher columns they came from. Standard errors still need the publisher's guidance on pooling, which the report repeats.
- **A report** listing everything it did: which column each release supplied, what was renamed, every inferred correction, every "check before combining" note for the variables asked for. The client can read it and decide.
- **Nothing else:** no recodes beyond what the records state (tier 3 stays out unless the dataset defines derived variables).

### 2. Data without building it

`load` reads the common-format files from the dataset repo's data release (a GitHub release asset), downloaded once and cached; a local `data/processed/` is used when it exists. Where the terms don't allow a data release (`terms.data` isn't `ship`), `load` says how to build the files from the publisher's, as now. pdt-nsfg needs its first data release (NCHS's terms allow it; MarriageNSFG is already waiting on it).

### 3. A contract a client agent can read

Each dataset repo gets a generated `USING.md` (linked first from the README and from `agent/SKILL.md`, and the first thing in the README's "How to get the data"):

- **Start here:** install, then `load(...)`, with an example built from the dataset's own key, weight and a variable with missing codes.
- **What this repo does for you:** reads the publisher's files exactly, types missing codes (by rule, with the rule named), gives one name per variable across releases, applies implied decimals, links releases and lists what changed.
- **What it leaves to you:** recodes and harmonizing across releases that need a judgment (category remaps, imputations), pooling weights across releases, and anything the links mark "check before combining".
- **How to report a problem or ask for something:** a GitHub issue on the dataset repo, with a template (a wrong missing type, a link that's wrong or missing, a variable to add, a derived variable worth sharing). A client agent can file one with `gh`, and the dataset repo's maintainer (an agent or Allen) works from the issues. That replaces Allen carrying messages.

`agent/SKILL.md` gets a short "Using the data" section that points to `USING.md` and `load`, and its examples come from the dataset itself.

### 4. Sharing harmonization back

Some of the client's recodes would serve every user (ADDEXP's and AGEBABY1's scale, the month-unknown codes, the FMARITAL remap). The contract invites them as issues; the dataset repo adds them as tier 3 derived variables (Task 83), with the client named as the source of the recipe. The client then drops its own copy. Recodes that are one analysis's choices stay in the client.

### 5. Make the test repeatable

The MarriageNSFG handoff becomes an acceptance test for the interface, run again after each change:

- A fresh agent in a copy of MarriageNSFG, with one prompt: "Replace this project's NSFG readers with pdt-nsfg."
- Measured: whether it finds `load` without help, how many name maps and recodes it writes itself, how many questions it asks a person, and whether the extracts match the baseline hashes.
- The same test, later, on a second client and dataset (GSS or CPS ASEC), so the interface isn't fitted to one project.

## Order of work

| Step | What | Depends on |
|---|---|---|
| 1 | Task 83's standard names for the NSFG (v0.2.10, built and tested, not yet released) | — |
| 2 | `load` with stacking, standard and chain names, and the report; `USING.md`; SKILL.md's pointer | Task 83 tier 2 (chain names) |
| 3 | pdt-nsfg's first data release (Task 84); `load` reads it | Allen's OK to publish |
| 4 | The missing-code gaps MarriageNSFG found (Task 84), fixed in pdt-nsfg's rule or as corrections | — |
| 5 | Rerun the handoff test with a fresh agent | 2, 3 |
| 6 | Shared derived variables from the client's recodes | Task 83 tier 3 |

This changes the order of planned work. Chain names were planned for v0.3 phase 2; this design needs them in the library's data access first, before the site refactor. The v0.3 refactor (Task 82) still applies to the site, and its site model can then use the same chain names.

## Decisions (Allen, 2026-11-30)

1. The diagnosis holds: build `pdt.load` first, then fix discovery (`USING.md`, the agent skill).
2. `pdt.load` and chain names come before the v0.3 site refactor (Task 82).
3. Clients send requests as GitHub issues on the dataset repo; client agents may file them with `gh`, from a template.
4. pdt-nsfg's first data release is published once `load` can read it, with the standard names, so clients never see the old spellings.
