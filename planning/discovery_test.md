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

## Results

To be filled in after the run.
