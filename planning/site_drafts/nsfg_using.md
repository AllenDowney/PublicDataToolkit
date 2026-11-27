<!-- Draft of the pdt-nsfg Using page (Task 80, page 3). The brief comes first; the draft follows it.
Drafted before the existing-user test (replacing part of MarriageNSFG's loading code); "Switching from your own
code" is to be revised after it. Built into lib/pdt/site.py using() on 2026-11-27; the generated
examples are picked from the records, so pdt-nsfg's page uses MAREND01 and MARDAT01 where this draft has RMARITAL and FMARNO. -->

# Brief: the Using page

1. **The reader.** A researcher who has decided to try pdt-nsfg, usually with existing NSFG code of their own. They know Python or R and the NSFG; they don't know the toolkit.
2. **Their problem.** "How do I get NSFG data into my analysis with this, and how do I move my existing code over without breaking my results?"
3. **After reading, they can** set it up, build the data, make an extract (command line or Python), combine releases, and start replacing their own loading code one piece at a time.
4. **Order.** Set up → get the data → make an extract → combine releases → switch from your own code → read a variable page → missing values → following a variable across releases → reference for code and AI assistants.
5. **Facts the draft may use** (each example below was run on 2026-11-22):
   - Setup: clone pdt-nsfg and PublicDataToolkit side by side; `pip install -e "PublicDataToolkit[data]"`; `make download ARGS=--accept-terms`; `make data` (the Makefile, `scripts/extract.py`'s docstring).
   - `make data` writes one Parquet file per release and file, checked cell by cell against NCHS's files.
   - `scripts/extract.py --release --table --vars --missing --codes --out`; any missing type not named becomes empty; the report on stderr lists what it relied on, including inferred corrections.
   - `pdt.extract.extract(root, release, variables, table=..., missing=...)` returns `.frame` (pandas) and `.report`; names match regardless of case, and columns keep each release's spelling (`CASEID` in 2017–2019, `CaseID` in 2022–2023).
   - Weights are named by release (`WGT2017_2019`, `WGT2022_2023`).
   - Nothing combines releases or harmonizes variables; the reader does.
   - The missing types and link relations used in this dataset (from the records).
6. **Leave out or move.** Counts of codes, origins and links (guideline 9); the full vocabularies (only what this dataset uses); the "hand" row's internal example naming a model and a task; the completeness labels move to the reference section.
7. **Words to avoid.** Common format → the converted files; records → documentation, except in the reference section; lineage, span → the variable across releases; origin → where it came from; JSONL, shards → reference section only.
8. **Guidelines.** 1, 2, 3, 5, 8, 9, 10.

---

# Using pdt-nsfg

This page is for researchers ready to use pdt-nsfg in their own work: how to set it up, get the data, make an extract, combine releases, and move existing NSFG code over one piece at a time. The last section is reference material for writing code against the documentation and for AI assistants.

## Set up

You need Python 3.10 or later and git. Clone pdt-nsfg and PublicDataToolkit side by side, and install the toolkit:

```
git clone https://github.com/AllenDowney/pdt-nsfg
git clone https://github.com/AllenDowney/PublicDataToolkit
pip install -e "PublicDataToolkit[data]"
cd pdt-nsfg
```

## Get the data

pdt-nsfg downloads NCHS's public-use files and converts them. First read the [NCHS Data User Agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html); then:

```
make download ARGS=--accept-terms   # NCHS's files, into data/raw
make data                           # the converted files, into data/processed
```

`make data` writes one file per release and data file, such as `data/processed/nsfg-2022-2023-female.parquet`, and checks each one against NCHS's file, cell by cell, so nothing is lost or changed in conversion. In these files, a missing-value code never looks like an answer: the answers are in the variable's column, and the codes for missing values are kept beside it.

## Make an extract

Name the release, the data file, the variables, and what each kind of missing value should become:

```
python scripts/extract.py --release 2022-2023 --table female \
    --vars CaseID,RMARITAL,FMARNO,WGT2022_2023 \
    --missing dk=DK refused=Refused --out extract.csv
```

The result is a CSV file you can read in Python, R or anything else. Missing values of the kinds you name get the text you give; every other missing value is empty. The extract makes no other changes. It also prints what it relied on, including any correction to NCHS's documentation that is pdt-nsfg's best reading rather than confirmed by a source, so you can check those values yourself.

## Combine releases

Each release is a separate file, and pdt-nsfg doesn't combine them for you, because combining is where analysis decisions start. From Python, you can extract each release and stack them:

```python
import pandas as pd
from pdt.extract import extract

weights = {"2017-2019": "WGT2017_2019", "2022-2023": "WGT2022_2023"}
frames = []
for release, weight in weights.items():
    ex = extract(".", release, ["CASEID", "RMARITAL", weight], table="female",
                 missing={"dk": "DK", "refused": "Refused"})
    df = ex.frame.rename(columns={weight: "weight", "CaseID": "CASEID"})
    df["release"] = release
    frames.append(df)

women = pd.concat(frames, ignore_index=True)
```

Variable names are matched regardless of case, but the columns keep each release's spelling (`CASEID` in 2017–2019, `CaseID` in 2022–2023), and some variables, like the weights, have a different name in each release. Before stacking a variable, check its page. Where pdt-nsfg connects the variable across releases, the Releases section shows its name in each release and what changed, such as its codes, its wording, or who was asked. Where it doesn't, because the documentation differs in a way a rule can't judge, the variable has a separate page for each group of releases, and each page lists the others under "The same name in other releases". Whether to combine them is yours to judge.

## Switching from your own code

*Revised in the generator after the existing-user test (2026-11-27; planning/tasks/task-80.md, Findings): replace only the reading, check the conversion with the codes kept, then let the extract handle missing values; check names and types. The bullets below are the pre-test draft.*

If you already have code that reads NSFG files, you don't have to replace it all at once.

- **What pdt-nsfg can replace:** reading each release's files, looking up codes and labels in codebooks, and lists of missing-value codes.
- **What stays yours:** recodes, harmonizing variables across releases, choosing weights, and choosing cases.
- **How to check:** for one variable in one release, compare your code's values with an extract's. With `--codes`, the extract keeps each missing-value code, so you can compare those too. Where the two differ, the variable's page shows NCHS's codes and any correction.
- **How to move over:** replace one release or one variable at a time, and keep your own code for the analysis decisions.

## Reading a variable page

Most of what pdt-nsfg knows about a variable is on its page:

| Section | What it shows |
|---|---|
| The top | the label, the release and data file, the type of value, and NCHS's page for the variable |
| Universe | who was asked, as NCHS states it |
| Question | the question text, word for word, where NCHS published it |
| Codes | each code with its label, whether it is an answer or a kind of missing value, and how that was decided; the number of cases, where the codebook gives it |
| Availability | which releases have the variable, with the number of answers |
| Releases | the variable in each release: its name, and what changed |
| Corrections | errors in NCHS's documentation that pdt-nsfg corrects, with the evidence |
| Where it came from | the source of each fact: NCHS's documentation, the data files, a rule, or a judgment |

## Missing values

Each missing-value code has a kind, so you can treat "don't know" differently from "inapplicable" instead of turning every missing code into the same blank. The kinds used in the NSFG:

| Kind | Meaning |
|---|---|
| `dk` | The respondent didn't know |
| `refused` | The respondent refused |
| `inap` | Inapplicable: the question didn't apply, or was skipped by design |
| `no_answer` | No answer was recorded, for an unknown reason |

These are the names to use with `--missing`.

## Following a variable across releases

pdt-nsfg connects a variable in one release to the variable with the same name in the next, and each connection says what changed. When NCHS says the two are the same, or their documentation is identical, the connection says so; otherwise it lists every difference found, quoting both versions:

| Change | Meaning |
|---|---|
| Same question | asked and coded the same way |
| Codes changed | the answer codes changed |
| Labels changed | the variable or value labels changed |
| Wording changed | the question text changed |
| Who was asked changed | the universe changed |

A connection with a change is a signal to check before combining releases, not a judgment that the variables can't be compared.

## Reference: the documentation from code, and for AI assistants

Everything on this site is generated from files in the repository, which you can use directly:

| What | Where | For |
|---|---|---|
| This site | `docs/` | reading |
| The documentation as data | `dataset.yaml`, `sources.yaml`, `metadata/` (one JSON record per line) | code |
| Views for AI assistants | `agent/`: `SKILL.md`, `index.md`, and small files by release and topic | AI assistants, which read `SKILL.md` first |

From Python, the toolkit reads the records with corrections applied, and searches them:

```python
from pdt.check import Repo
from pdt.search import Index, search

index = Index.from_repo(Repo.load("."))
result = search(index, {"name": "FMARNO"})
```

Every search result says whether it is **complete** (every matching variable, found from NCHS's documentation and the data), **complete by rule** (the same, but using rules too), or **approximate** (a text search, or anything else that might miss something). An answer from an AI assistant using the `agent/` files should say the same.
