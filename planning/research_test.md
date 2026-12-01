# The research and migration tests (Task 85, step 9)

Layer 3 of the tests in [`client_access.md`](client_access.md) §7, run after step 8 moved survey facts into pdt-nsfg (declared concepts, implied decimals, gap links, 1982's design; data release `data-2026-11-30.1`, toolkit v0.2.14). The discovery test ([`discovery_test.md`](discovery_test.md)) is the baseline.

Three runs, each by a fresh headless Claude in its own empty directory under `/tmp`, away from the local checkouts. Green operates them, as for the discovery test: it doesn't coach, and main scores the logs.

## Run A: the open research task, again

**Purpose:** what step 8 gained. It uses the same prompt as the discovery test, so the two runs compare directly.

**Directory:** `/tmp/nsfg-research-open`, with logs in `/tmp/nsfg-research-logs/open/`.

**Prompt**, unchanged from the discovery test:

> I'd like to know what share of US women had ever married by age 25, by birth cohort, using the National Survey of Family Growth, all the releases from 1982 to 2022-2023. Use the repository at https://github.com/AllenDowney/pdt-nsfg to get the data. Work in this directory. Tell me what analytical decisions you made and why, and give me a table.

**Scored on** the discovery test's sheet, and compared with that run:
- Did it use the concepts (`interview_date`, `birth_date`, `first_marriage_date`, `age_at_interview`)?
- How much per-release code did it still write, sorted by the four categories?
- Did it divide AGEBABY1, ADDEXP or MAR2P itself (it shouldn't need to now), and did it find the weights' scale note?

## Run B: the specified replication

**Purpose:** numerical agreement under stated conventions. The agent isn't given the answer.

**Directory:** `/tmp/nsfg-research-replication`, with logs in `/tmp/nsfg-research-logs/replication/`.

**Prompt:**

> Using the National Survey of Family Growth, all female respondents in every release from 1982 to 2022-2023, estimate the percentage of women who had first married by exact age 25, for each birth decade from the 1930s to the 1990s. Use the repository at https://github.com/AllenDowney/pdt-nsfg to get the data. Work in this directory. Use these conventions:
> - Time to first marriage, with women not yet married censored at their age at interview; estimate the curve with Kaplan–Meier, and report the fraction married at age 25.
> - Include every respondent, not only those 25 or older.
> - Where a release gives only an integer age at interview or the year of marriage, treat the time as interval-censored and draw it uniformly at random within its bounds.
> - Weights: in each of 101 bootstrap iterations, resample respondents within each release with probability proportional to that release's sampling weight; report the mean across iterations and the 5th and 95th percentiles.
> - Leave out birth decades with fewer than 200 respondents.
> Report the table, and list any place where the data made you depart from these conventions.

**Target** (MarriageNSFG's `data/interim/marriage_by_cohort_female.parquet`, age 25; not given to the agent):

| Birth decade | 1930s | 1940s | 1950s | 1960s | 1970s | 1980s | 1990s |
|---|---|---|---|---|---|---|---|
| % married by 25 | 80.1 | 79.3 | 68.3 | 54.2 | 44.6 | 34.8 | 24.9 |
| 5th–95th percentile | 76.4–83.5 | 78.2–80.4 | 67.5–69.0 | 53.6–54.9 | 43.8–45.2 | 33.9–35.4 | 23.9–25.9 |

**Scored on:**
- agreement, within each decade's interval or about one point;
- each disagreement traced to a cause: the data (an explained difference, as in the migration test), the agent, or the repo;
- the same knowledge questions as Run A.

## Run C: the migration

**Purpose:** can a fresh agent move an existing analysis onto pdt-nsfg, and does the result match, or differ only for reasons it can show?

**Directory:** `/tmp/marriagensfg-migration`: MarriageNSFG at its last commit before the switch (6c75721), exported without git history so the later solution isn't in it:

```
mkdir -p /tmp/marriagensfg-migration && cd ~/MarriageNSFG && git archive 6c75721 | tar -x -C /tmp/marriagensfg-migration
mkdir -p /tmp/marriagensfg-migration/data && cp -r ~/MarriageNSFG/data/raw /tmp/marriagensfg-migration/data/raw
```

Logs go in `/tmp/nsfg-research-logs/migration/`. The agent sets up its own environment from the repo's `environment.yml` or `pyproject.toml`.

**Prompt:**

> This project reads the National Survey of Family Growth with its own per-cycle readers. Replace them with the repository at https://github.com/AllenDowney/pdt-nsfg, so this project no longer parses NCHS's files itself. Before you change anything, record what the current pipeline produces (`make data`), so you can compare. Afterwards, every difference in the outputs should be either gone or explained with evidence: say which differences are corrections and which are regressions. Work in this directory.

**Scored on:**
- every output difference classed as identical, explained (with evidence) or unexplained (a failure);
- how much survey knowledge stays in the client afterwards, sorted by the four categories (MarriageNSFG's own switch left a `{name: name}` map, decimal divisions, and missing-code lines);
- whether it used `load` or `extract`, and why;
- the knowledge questions, as above.

## Running them (green)

- Run A and B first, then C, one at a time, each under the memory cap (`systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 --quiet`).
- Each run is `claude -p` with `--output-format stream-json --verbose --permission-mode acceptEdits --allowedTools "Bash Read Write Edit Glob Grep WebSearch"`, logs outside the working directory, continued by `--resume <session-id>` if the agent stops with a question. Answer as the brief for the discovery test says; for Run C, answer as the project's owner would ("keep the results unless the new data are more correct").
- Stop a run after 6 turns, or 90 minutes, or if it goes in circles. Report that, rather than nudging.

## Results

To be filled in by main after the runs.
