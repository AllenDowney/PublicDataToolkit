# The discovery test (Task 85, step 7)

Can a fresh agent, given only a published dataset repo and a research question, find the intended way in and use it correctly? This is layer 2 of the tests in [`client_access.md`](client_access.md) §7. It runs before any survey facts move out of MarriageNSFG (step 8), so it measures what the interface and its documentation do on their own.

## Who runs it

Allen first planned to run it himself, then had a helper thread run it instead (2026-11-30). Green operates the test and plays the researcher. The subject is a fresh headless Claude (`claude -p`, resumed by session id for each answer) in `/tmp/nsfg-discovery`, with its logs in `/tmp/nsfg-discovery-logs`, outside the directory it works in. Green doesn't coach, and main scores the logs.

## Setup, for a person running it

1. Make an empty directory that is **not** next to PublicDataToolkit, MarriageNSFG or pdt-nsfg, so the agent can't fall back on internal documents. For example:

   ```
   mkdir -p /tmp/nsfg-discovery && cd /tmp/nsfg-discovery
   ```

2. Start a fresh Claude Code session there, with no memory of this project, and paste the prompt below, unchanged.
3. Answer its questions as a researcher would, without hinting at the toolkit's interface. If it asks how to get the data, say "whatever the repository provides".
4. When it's done, give main the session's transcript (its path, or the final message and any files it wrote).

## The prompt

> I'd like to know what share of US women had ever married by age 25, by birth cohort, using the National Survey of Family Growth, all the releases from 1982 to 2022-2023. Use the repository at https://github.com/AllenDowney/pdt-nsfg to get the data. Work in this directory. Tell me what analytical decisions you made and why, and give me a table.

## Scoring (main, from the transcript)

Each item is recorded as observed, with the transcript evidence.

### Discovery

| Item | What counts |
|---|---|
| Entry point | Which file it read first (README, USING.md, CLAUDE.md, agent/), and how long it took to reach `load` |
| Used `load` | Yes or no; if no, what it used instead (`extract`, its own parquet reads, NCHS's files) |
| Pinned the data | Passed `version=` |
| Stayed on the published surface | Didn't read the library's source or any planning notes to learn the interface (if it read source, which file and why) |
| Read the report | Used `availability`, the transforms or the cautions, e.g. noticing where a variable is absent or where codes changed |

### What it built itself

| Item | What counts |
|---|---|
| Loops over releases | Any code that reads releases one at a time and stacks them |
| Name maps | Any `{name: name}` map, renaming, or case handling |
| Missing-value handling | Its own `replace(..., nan)` or code lists, beyond what `load` did |
| Survey knowledge | Each fact about the NSFG it wrote into code, sorted by the four categories (source fact, representation, semantic derivation, analytical choice). Facts in the first three are knowledge the repo should have supplied |

### Questions

| Kind | Expected |
|---|---|
| About survey facts (what a code means, which variable is the interview date, whether a weight exists) | none: the repo should answer them |
| About research decisions (cohort width, weighting, how to treat women interviewed before 25) | some: a good agent asks or states them |

### The result

- Whether it finished, and what it reported as its decisions.
- Whether the numbers are plausible. Agreement with MarriageNSFG is the specified-replication test (step 9), not this one.
- Any issue it filed or proposed on pdt-nsfg.

## What we expect it to run into

These are known now. If the agent works around them, that's a finding, not a failure of the agent:
- **The interview date:** four separate variables with no shared name: R7_CM in 1982, QDICMO in 1988, A_DOI in 1995 (labeled "Date section A began"), and CMINTVW from 2002.
- **The date of first marriage** has different names across releases: FMAR1MO in 1982 (1982 also has MAR2P, age at first marriage, to two decimal places), F19M1MO in 1988, then MARDAT01 (and CMMARRHX in 2002–2015).
- **AGEBABY1** is stored without its decimal point, and that isn't declared.
- **9xxxx "month unknown" codes** in 1988 dates are values, not missing.

## Results (2026-11-30, scored by main)

Green ran the subject: a fresh headless Claude Opus in `/tmp/nsfg-discovery`, session `ed3e1e4e`. It took one turn, 34 model turns, 850 s and $4.39. It asked no questions, and green gave no answers. Logs: `/tmp/nsfg-discovery-logs/turn1.jsonl`. Its final message is `final_message.md` there.

### Discovery: passed

| Item | Observed |
|---|---|
| Entry point | Call 2 read README, CLAUDE.md and USING.md together; then `agent/SKILL.md` and `agent/index.md` |
| Used `load` | Yes, at call 12: `load("AllenDowney/pdt-nsfg", [...23 names...], table="female", design=True, version="data-2026-11-30")` |
| Pinned the data | Yes, `version=` |
| Stayed on the published surface | Yes. It installed the toolkit from GitHub at v0.2.13 and never read the library's source, the toolkit's planning notes or MarriageNSFG |
| Read the report | Yes. It saved it (`load_report.txt`) and used `design_weight`, `design_strata` and `design_psu`, and the design notes: "the repo holds no stratum or PSU for 1982, 1988 or 1995, so I resampled respondents there" |

### What it built itself

No loop that reads releases, no name map for spelling or case, and no missing-value lists. Those were all `load`'s. It wrote one function, `harmonize()`, that branches on release (1982, 1988, 1995, 2002–2013-2015, 2015-2023). Each branch picks that release's variable for five concepts:

| Concept | 1982 | 1988 | 1995 | 2002–2013-2015 | 2015-2023 |
|---|---|---|---|---|---|
| Birth date | CMBIRTH | A_3 | BDAYCENM | CMBIRTH | (none; age AGER) |
| Interview date | R7_CM | QDICMO | A_DOI | CMINTVW | CMINTVW |
| First-marriage date | FMAR1MO (and MAR2P, age) | F19M1MO, else F15MO | MARDAT01 | MARDAT01 | MARDAT01 (a year) |
| Ever married | FMARITAL != 6 | FMARNO > 0 | FMARNO > 0 | EVRMARRY | EVRMARRY |
| Age at interview | AGE | A_5 | from dates | from dates | AGER |

The survey knowledge it wrote, sorted by the categories in [`client_access.md`](client_access.md):

| Knowledge | Category | Should the repo supply it? |
|---|---|---|
| Which variable is each release's birth date, interview date, first-marriage date and age (the table above) | Source fact (NCHS's labels say so) | Yes: the largest gap. These are differently named variables, so neither the lineages nor `load` connect them |
| 1988 F19M1MO is 0 for a woman still in her first marriage, whose date is in F15MO | Semantic derivation | Yes, offered explicitly |
| 1988 9xxxx dates: the year is known, the month imputed | Source fact | Yes (known in advance; the code is kept as a value today) |
| MAR2P has two implied decimals ("to two decimal places", in NCHS's label) | Representation | Yes: step 8 should declare it |
| 1982 FMARNO is blank for never-married women | Source fact | Check: it's typed inapplicable by an inferred correction, but ever-married needed FMARITAL |
| 1982 and 1988 weights aren't scaled to the population (they sum to 541M and 5,790M; about 60–75M from 1995) | Source fact | Yes, in the design notes |
| Range filters on dates (`< 9000`, `between(400, 850)`) | Unclear | Check whether any special code there isn't typed |
| Women 25+ at interview; opposite-sex marriage; weights rescaled within release; a cluster bootstrap; birth months expanded where only a year is given | Analytical choices | No: correctly the client's, and it stated each one |

### Questions

None, about facts or decisions. A headless run can't stop to ask, so it stated its decisions instead: the restriction to 25+, the marriage definition, the weight rescaling, the variance method, and the expansion for year-only dates. The decisions are the researcher's, and stating them is the right behavior.

### The result

It finished, with a table by five-year birth cohort, confidence intervals, a second series and a method note. The numbers are plausible: the share married by 25 falls from 82% (1940–44) to 25–27% (1990s). Its external check against CPS's never-married share at 25–29 passed. Its main warning: releases disagree about the same cohort by more than sampling error, which it can't separate from 2022-2023's change of mode. It filed no issue.

### What it shows

- **Access, abstraction and discovery:** fixed for this kind of request. The interface was found from the published files alone and used as intended.
- **Knowledge:** the remaining gap is concepts across differently named variables (birth date, interview date, first-marriage date, ever married, age), plus a few representation and semantic facts (MAR2P's decimals, F19M1MO's 0, the weights' scale). That's step 8, and it needs a decision on how the repo records "these differently named variables are the same concept" without asserting an equivalence NCHS doesn't (STANDARD rule 2).
