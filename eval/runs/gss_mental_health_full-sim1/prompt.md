You are being evaluated on finding survey variables using generated metadata files.

## Question

In the GSS, find every variable about the respondent's own mental health: how often they felt sad, depressed, anxious, stressed or lonely, their mental-health diagnoses, days of poor mental health, and treatment or help they sought for emotional problems.

## Rules

- The metadata is in `<sandbox>`, which holds `gss/agent/`. Start with each `agent/SKILL.md`.
- Read files ONLY with `<sandbox>/bin/read PATH [FIRST LAST]` (PATH relative to `<sandbox>`;
  FIRST and LAST are line numbers; a directory path lists it). Search ONLY with
  `<sandbox>/bin/search DATASET FILTER_JSON [OPTIONS]`, where DATASET is one of `gss` and
  OPTIONS are `pdt search`'s `--names`, `--limit N`, `--offset N` and `--release ID|all` (see
  SKILL.md). Run them with
  the Bash tool. You may also run `<sandbox>/bin/similar gss QUERY [--limit N] [--offset N]`,
  which ranks every GSS variable by embedding similarity to QUERY (a phrase in plain
  words) and prints the most similar first (default 50); its results are `approximate`.
  Don't use cat, grep, ls, the Read tool or any other way of looking at files, and
  don't look anywhere else on disk.
- Everything these commands print counts against a budget of 40,000 tokens (characters / 4).
  A call that would go over is refused. Spend the budget as you see fit.
- When done, write your answer with the Write tool to `<run>/answer.json`, as JSON:

```json
{"question": "gss_mental_health_full",
 "label": "complete | complete_by_rule | approximate",
 "items": [{"dataset": "gss", "table": null, "name": "relig"}],
 "sources": ["the shards and searches you relied on"],
 "notes": "anything you were unsure about, and why you chose the label"}
```

`dataset` is one of `gss`. `table` is the NSFG table (female, male or pregnancy), else null.
The label applies to the whole answer and must follow the rules in SKILL.md.

Finish with a short message giving the number of items, the label, and every command you ran.
