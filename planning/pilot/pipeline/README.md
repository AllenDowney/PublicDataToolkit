# Pilot pipeline

Task 97. The pipeline that reconstructs, country by country, the history of one legal rule ("could a married woman take a job in the same way as a married man?") with a quote for every claim. The design is in [`../../progress_datasets.md`](../../progress_datasets.md) ("The pilot as an experiment"), the rule in [`../coding_rule.md`](../coding_rule.md).

## What it does, per country

| Step | Who | Output |
|---|---|---|
| Extract | Opus 5.5, any good sources | a history (status on 1 January 1970, each change with its dates) and the claims behind it |
| Verify | Sonnet 5.5, blind to the extractor, working from primary texts | a second history and its claims |
| Check claims | each agent's claims are checked by the other model, against the archived text around the quote | a verdict per claim |
| Compare | code | report-year agreement between the two histories; disagreements go to a person |
| Score | code, the only part that reads the benchmark | agreement with the WBL panel, changes found |

Enforced in code, not left to the prompts:
- **Blocked sources.** The World Bank's sites and known republishers of WBL data are blocked, in search results and at the fetch layer. Every URL requested is logged in `fetch_log.jsonl`, blocked or not.
- **Quotes are checked.** Every fetched page is archived; a claim is refused unless its quote appears in the archived text (after normalizing whitespace, quote marks and case).
- **No tertiary or circular evidence.** Claims citing encyclopedias and wikis are refused, and so are claims citing any document that mentions Women, Business and the Law.
- **Consistent histories.** A history is refused if its changes are out of order, don't change the status, cite unknown claims, don't end in its stated final status, or include a change that cites no claim showing its in-force date.
- **Dates are shown** (prompts v3). A claim's recorded date is refused unless its year appears in the claim's quote (digits in any script, Japanese era years, marked Hijri years) or in the quote of a claim its date note names by id. A date note may name a claim recorded later; every claim's dates are checked again at submission.
- **Effect and rule clause agree** (v3). "Restricts" needs one of the four restricting clauses, and a restricting clause can't be coded "does not restrict".
- **Corrections are kept.** `correct_claim` changes a claim in place, re-runs every check on it, and keeps the earlier values in the claim's `revisions`; a correction withdraws a submitted history.
- **Held-out countries are refused** until `wblpilot/FROZEN` exists.

## Running

The agents run as Claude Code subagents (Allen, 2026-12-22): no API key, and the Claude Code plan pays. They reach the tools through one command, [`pilot`](pilot), which wraps the same fetch layer and checks ([`wblpilot/cli.py`](wblpilot/cli.py)). The agent definitions are in [`../../../.claude/agents/`](../../../.claude/agents/): the extractor on Opus, the verifier on Sonnet, each allowed only Bash and web search, so the only way to fetch a citable page is through `pilot`. Each agent starts by running `pilot ... brief`, which prints its instructions from the numbered prompt files.

For each country, the orchestrating session:
1. starts the extractor and the verifier, in parallel, with the run id and the country;
2. starts a checker on the other model for each agent's claims: it reads `pilot --role <agent> check_pack` and pipes its verdicts to `pilot --role <agent> record_checks`;
3. runs `pilot ... finalize`, which writes `result.json` and compares the two histories;
4. after all countries, runs the scorer:

```
cd planning/pilot/pipeline
uv run --project . python -m wblpilot.score --run-id dev1
```

Token counts and times reported for each subagent go in `<Country>/<role>/usage.json`. Costs are in tokens, not dollars.

[`wblpilot/run.py`](wblpilot/run.py) is the same pipeline on the Messages API, for use with a Console API key; it logs every call's cost in dollars.

Each run writes `runs/<run-id>/`:

| Path | Holds |
|---|---|
| `<Country>/result.json` | both histories, every claim, the claim checks, the comparison, cost totals |
| `<Country>/<role>/state.json`, `tool_log.jsonl` | the agent's claims and history; every command it ran, with search queries |
| `<Country>/<role>/checks.json`, `usage.json` | the other model's verdict on each claim; tokens and time |
| `fetch_log.jsonl`, `documents.jsonl` | every URL requested; every document archived, with its hash |
| `snapshots/` | archived text and raw bytes (not in git) |
| `score.json` | the comparison with the benchmark |

## Versions

Prompts are in `wblpilot/prompts/`, numbered (`*_v1.md`). The agents' rule (`rule_v1.md`) follows `coding_rule.md` but gives no pilot country as an example and doesn't name the benchmark. A change to a prompt is a new version, recorded in `result.json`. Freezing means writing the commit to `wblpilot/FROZEN`; after that, prompts and settings don't change until the held-out run is done.

With `run.py`, costs in `calls.jsonl` use the prices in `wblpilot/loop.py` (Anthropic's list prices as of November 2026; the web search price is to confirm).
