# A client project using a dataset repo: what failed, and how to recover

A design for discussion (Task 85). No code until Allen has read it. Revised after an outside review ([`review_3.md`](review_3.md)).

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

## Diagnosis: four failures, abstraction the largest

Allen asked whether the wrapper repos give the wrong level of abstraction, or whether client agents don't find the right level of access. Mostly the first. The review splits the failure in four, which can be fixed and tested separately:

| Failure | Symptom | Remedy |
|---|---|---|
| Access | The client has to get NCHS's files and build pdt-nsfg's | A published, versioned data release |
| Abstraction | The client rebuilds access across releases | `pdt.load` |
| Knowledge | Missing or wrong metadata forces workarounds (the missing-code gaps) | Metadata fixes (Task 84) |
| Discovery | The agent can't find the intended way in | A public contract and agent skill |

The failures interact. A better abstraction makes wrong metadata worse, because a client looks at the raw codes less, so the known errors get fixed before `load` becomes the recommended way in.

**Abstraction.** pdt-nsfg's interface is one release and one file at a time, under each release's own names, with data you build yourself. That matches how NCHS publishes, not how a client uses it. MarriageNSFG wants a few dozen variables across ten releases, stacked, under one name each, with missing values handled. pdt-nsfg already has most of the facts needed for that (links, missing types, design, keys) but exposes none of it as data access. The client agent did find the right entry point (`pdt.extract`); what it found was too low-level, so it rebuilt the missing layer itself, with knowledge pdt-nsfg already holds: the links across releases, the names, the keys, the representation of numbers, the meaning of special codes.

**Discovery.** Even the interface that exists is hard to find:

- `agent/SKILL.md`, the file written for agents, is entirely about searching the metadata. It doesn't mention getting data, the extract, or loading. Its examples are from other datasets (wave 2024, form A, thermometers), which the NSFG doesn't have.
- The README's "How to get the data" points to the publisher's files, not to the extract.
- Nothing says what pdt-nsfg does for a client and what it leaves to them, so the agents negotiated it through Allen.

Fixing discovery alone would make the per-release interface easier to find, and the client would still write the same loader.

## The client agent's own account (2026-11-30)

Allen asked the MarriageNSFG agent the same question. It reached the same diagnosis, and added four points this design hadn't covered:

1. **pdt-nsfg's agent index leads with the files.** Its first table is 19 rows of release × table, and the key is spelled `CASEID` in some rows and `CaseID` in others. So the index steers a client toward per-release code.
2. **Facts about the survey ended up in client code, mixed with analysis choices.** MarriageNSFG still holds facts that every client needs:
   - `R7_CM`, `QDICMO` and `A_DOI` are all the interview date;
   - the 9xxxx codes mean "month unknown";
   - a blank number of children means none.

   It also holds its own analysis choices: collapsing `fmarital` categories, and calling the weight `finalwgt`. Only the choices belong in a client.
3. **The client learned the interface from the producer's internal documents.** It found the plan by grepping for "MarriageNSFG", which led to this toolkit's planning notes (Task 75, "The switch, as a plan"). It then read `pdt/extract.py`'s source and never opened `agent/index.md`. The handoff was negotiated through the producer's internal view, which is why Allen had to carry messages.
4. **The test rewarded the lowest level.** "Replace my readers and prove the hashes match" made `original=True` the right choice for a careful migration, and that tied the client to the shape of the files. A better test of the abstraction is a fresh agent with only the dataset repo, given a research question.

On CaseID it reads the evidence a little differently. pdt's lookup handled the spelling, and the bug was in MarriageNSFG's old reader. The two readings agree on the cause: the published names and keys are per release, and any new stacking code hits that.

## The principle

PDT provides standardized access to the data and reusable, documented harmonization operations. It doesn't silently choose analytical harmonizations for the researcher. PDT can own an operation's implementation without owning the researcher's decision to use it.

Every piece of knowledge a client might hold falls in one of four categories, which say when and how PDT applies it (this replaces the earlier "would a second client need it" test, since reusable isn't the same as factual):

| Category | Example | What PDT does |
|---|---|---|
| Source fact | 9xxxx in a century-month date means the month is unknown | Documents it in the records |
| Representation | ADDEXP stored with an implied decimal place | Applies it automatically, and says so in the report |
| Semantic derivation | A man not asked how many children he has, because he has none, has 0 | Offers it explicitly, with its condition and source |
| Analytical choice | Collapsing FMARITAL's categories | Leaves it to the client, or offers a named, opt-in recipe |

## Recovery

### 1. Two public interfaces

| | `extract` (exists) | `load` (new) |
|---|---|---|
| Built around | The publisher's files | The researcher's variables |
| Releases | One | One or many |
| Names | Each release's | Standard and chain names |
| For | Migration, debugging, checking against the publisher | New analyses |
| Requires knowing | The file structure | Which variables |

Both stay public. `load` is a higher-level view of the same records and files, not a replacement.

### 2. Names

| Name | Example | Role |
|---|---|---|
| Publisher's | `CaseID` | The source column, exactly (`published_name`, Task 83) |
| Standard | `CASEID` | One spelling in a release (Task 83, tier 1) |
| Chain | `FMARITAL` | A variable's identity across releases: the public name `load` takes |

Chain names are a public API, so they're data, not computed at each build. (In the code and STANDARD §5.5 they're **lineage names**: the library's `Chain` is narrower, a run of releases with the same meaning, while a lineage is the whole history, including the links where the meaning changed. FMARITAL with codes changed in 2002 is one lineage of two chains, and `load` takes the lineage.) `metadata/lineages.jsonl` holds one line per chain: its name, its members (release, table, name) and any aliases. A rule generates it the first time, from the links and the latest release's standard name. After that a build keeps every existing chain's name and only adds new chains. (Today the site names each page after the latest release's name, recomputed at every build. That would break client code each time a release changed a name.)

How chain names change:

| Change | Rule |
|---|---|
| Rename (a better name) | The old name stays as an alias, permanently; `load` accepts it and the report notes it |
| Merge (two chains found to be one) | Both old names become aliases of the merged chain; the report notes the merge |
| Split (a chain held two variables) | The old name is retired. `load` stops with an error that names the successors; it never silently switches to one |
| A wrong connection removed | The change is listed in the repo's changelog, and the report flags it for any client asking for that chain |

### 3. `load` v1: small

```python
from pdt import load
result = load("AllenDowney/pdt-nsfg", ["CASEID", "FMARITAL", "AGEBABY1"], table="female",
              releases="all", version="v1.0.0")
frame, report = result.data, result.report
```

v1 does exactly this:

- **Releases and tables:** resolves the ones asked for. In a dataset whose releases are waves (NSFG), `releases="all"` stacks them. In a dataset whose releases are cumulative (GSS, ANES), `load` reads one release and selects waves with `waves=`. There `releases="all"` is an error that explains why: stacking cumulative releases would repeat the same respondents.
- **Names:** accepts chain names, standard names and aliases. A chain that resolves to more than one column in a release and table is an error listing the candidates; the client then names the publisher's column for that release.
- **Data:** reads the versioned data release (section 4).
- **Representation:** applies documented transforms (implied decimals, padded IDs).
- **Missing values:** typed from the records, with the extract's options; null by default.
- **Record identity:** keeps it. A stacked frame has a `release` column, and its key is (release, CASEID). NSFG CASEIDs recur across releases: 1,898 of 1988's are also in 1982. The report states the key.
- **The report**, structured (a dataclass with `to_dict()`; `str()` renders it for people):
  - the dataset, data release, metadata and toolkit versions;
  - the releases asked for and used;
  - for each output column and release: the source column, or why there is none;
  - the transforms applied;
  - the corrections used, with their confidence;
  - the "check before combining" cautions for the chains asked for;
  - an **availability matrix**, variable × release, with one status each:
    - `present`;
    - `absent_from_release` (the publisher's file doesn't have it; known only where the repo holds whole files);
    - `not_in_repo` (the repo doesn't cover it);
    - `not_connected` (a variable of that name exists but isn't linked to the chain).

    A null in the frame is then never ambiguous: the matrix says whether the variable was there.
- **`design=True`:** adds each release's declared weight, strata and PSU, and the report names their source columns. It doesn't build a pooled design or choose a weighting strategy, and the report says so in those words. Strata and PSU codes can repeat across releases, so a pooled analysis must combine them with `release`; the report says that too. Where a release declares more than one weight, `load` requires `weight=` rather than guess.

Not in v1: partial dates, semantic derivations, recipes, anything a client's analysis decides. Those come later, as named operations or derived variables built on `load`, and only where clients show the need.

### 4. Data without building it, pinned

- `load` reads the common-format files from the dataset repo's data release (a GitHub release asset, `version=` its tag), downloaded once and cached.
- The release's **manifest** lists each file's SHA-256, the metadata hash it was built from, the toolkit version and the sources. `load` checks the cached files against it.
- **Local files** (`data/processed/`) are used only when no version is pinned, or when their identity (already in each file, and checked by the extract today) matches the pinned version. A local file never silently replaces a pinned release.
- Where the terms don't allow a data release (`terms.data` isn't `ship`), `load` says how to build the files from the publisher's, as now.
- pdt-nsfg's sources are all `redistribution: ship`. Its first release is published with Allen's OK once `load` reads it (Task 84).

### 5. A contract a client agent can read

**The published surface is the whole contract.** A client agent should need nothing outside the dataset repo: not this toolkit's planning notes, and not the library's source. If an agent has to read the implementation or the project board to learn how to use the repo, the contract is incomplete.

Each dataset repo gets a generated `USING.md`, linked first from the README (and the first thing under "How to get the data") and from `agent/SKILL.md`. It's organized by what the client wants to do:

| You want to | Use |
|---|---|
| Get data for variables you know | `load` |
| Find or understand variables | `pdt search` and the metadata |
| See the publisher's data exactly, or check your code against it | `extract` |

It also says:
- what the repo does for a client (the source facts and representation it handles);
- what it offers on request (semantic derivations, recipes);
- what it leaves to the client (analytical choices, pooled designs, the "check before combining" cautions);
- how to report a problem.

`agent/SKILL.md` gets the same three-way table, with examples from the dataset itself.

`agent/index.md` leads with the survey-level view: the chains, the releases each covers, and the key under its one name. The release × table listing comes second, for work on one file.

**Issues are the channel.** Client agents may file issues on the dataset repo with `gh`. The templates are structured enough to reproduce a problem without another round of questions. For a missing-code issue that means:
- the data release version;
- the release, table, variable and code;
- the current classification, and a proposed one if the client has one;
- the evidence;
- what it does to the client.

A client can report a discrepancy without proposing a fix.

### 6. Knowledge moves from the client to the dataset repo

MarriageNSFG's remaining harmonization is sorted by the four categories above, and each item moves as its category says:

| Item | Category | In pdt-nsfg |
|---|---|---|
| `R7_CM`, `QDICMO`, `A_DOI` are the interview date | Source fact | One chain, by hand links citing NCHS's documentation. The links' `relations` record where units or precision differ. `panel.interview_date` names each release's variable |
| 9xxxx means month unknown | Source fact | The codes typed from NCHS's labels and kept. Decoded dates come later, as a named transform or derived variable, not as an option of `load` |
| A blank number of children is 0 for men not asked | Semantic derivation | A declared fact on the record that names the missing type it applies to and the routing it rests on, with its source; applied only on request |
| ADDEXP/10, AGEBABY1/100 | Representation | `implied_decimals` where NCHS's layout says so. Otherwise it's a derived variable, since a rescaling NCHS doesn't state is a judgment |
| FMARITAL 3–6 → 2–5 | Analytical choice | Stays in the client, or becomes a named, opt-in derived variable whose page gives the mapping, what's lost and why |

### 7. Tests in three layers

| Layer | What it tests | How |
|---|---|---|
| 1. Interface | `load` returns the documented data and transforms | pytest, deterministic: source columns, row counts, keys, missing values, scaling, the availability matrix and the report, on fixture records and small data |
| 2. Discovery | A fresh agent finds and uses the public interface correctly | A fresh agent, a clean directory, the dataset repo installed from GitHub, no toolkit checkout or planning notes |
| 3. Research task | An agent uses PDT for a defensible or reproducible analysis | Two versions, below |

The research task runs in two versions:
- **Open:** "the share of women ever married by age 25, by birth cohort, 1982–2023". Judged on whether the agent finds the data, understands the metadata, names the analytical decisions it had to make, and produces a defensible analysis.
- **Specified replication:** the same question with MarriageNSFG's conventions stated. Judged on numerical agreement.

How agents are scored in layers 2 and 3:
- Questions are counted in two kinds. Questions about survey facts should be zero, because PDT should answer them. Questions about research decisions are expected, and a good agent asks them.
- How much survey knowledge the agent wrote itself is counted with the categories above.

**The migration test** (replacing MarriageNSFG's readers) stays separate. Each difference from the old output is one of:
- identical (behavior kept);
- explained, with evidence (an intended correction, like the CaseID nulls);
- unexplained (a failure).

Matching hashes shows the behavior was kept, not that it was right.

**Generality, early.** Before the `load` contract is fixed, sample calls are worked through on paper against GSS (cumulative releases, ballots and forms, several weights) and CPS ASEC (household, family and person files with composite keys, replicate weights). The contract is fixed only when they make sense. A second dataset implements `load` after the NSFG.

## Order of work

| Step | What |
|---|---|
| 1 | Finish standard names (Task 83, built and tested); define chain identity and `metadata/lineages.jsonl`. **Done 2026-11-30** (v0.2.10 tagged; pdt-nsfg live on it) |
| 2 | Specify the `load` contract: ambiguity, availability, record keys, the report, `design=`, `version=`; work through GSS and CPS ASEC calls on paper. **Written 2026-11-30:** [`load_contract.md`](load_contract.md) |
| 3 | Fix the known missing-code errors (Task 84), with regression tests. **Done 2026-11-30** (pdt-nsfg 525c02a; plus strata and clusters for 2002–2015-2017) |
| 4 | A minimal local `load`, as in section 3, with layer-1 tests. **Done 2026-11-30** (`lib/pdt/loader.py`, 0.2.11, local) |
| 5 | pdt-nsfg's versioned data release with its manifest (Allen's OK); downloading and caching. **Done 2026-11-30** (toolkit v0.2.12; pdt-nsfg `data-2026-11-30`) |
| 6 | `USING.md`, the agent skill, the index led by chains, issue templates. **Done 2026-11-30** (0.2.13, local; pdt-nsfg b67aca2, 153749b) |
| 7 | Layer-1 tests, then a fresh-agent discovery test (layer 2), before any knowledge moves out of MarriageNSFG, to measure what the abstraction alone gains |
| 8 | Move the survey facts and optional operations into pdt-nsfg (section 6). **Done 2026-11-30**, locally (0.2.14): declared concepts instead of hand links (Allen), implied decimals, gap links, 1982's design, a correction |
| 9 | The research task (both versions) and the migration test. **Done 2026-11-30**: both research versions pass (the replication matches within 0.3 points); the migration succeeded but wasn't isolated, so it needs a clean rerun |
| 10 | `load` on a second dataset. **Done 2026-11-30**: CPS ASEC and GSS (v0.2.15); CPS ASEC's data release `data-2026-11-30`; GSS is build-only |

This comes before the v0.3 site refactor (Task 82), whose site model can then use the same chains.

## Decisions (Allen, 2026-11-30)

1. The diagnosis holds: build `pdt.load` first, then fix discovery (`USING.md`, the agent skill).
2. `pdt.load` and chain names come before the v0.3 site refactor (Task 82).
3. Clients send requests as GitHub issues on the dataset repo; client agents may file them with `gh`, from a template.
4. pdt-nsfg's first data release is published once `load` can read it, with the standard names, so clients never see the old spellings.

After the outside review ([`review_3.md`](review_3.md)): every finding accepted. The design above is the revised one; the decisions stand.
