# Blind adjudication of the held-out disagreements

Task 97, phase 3 of the pilot plan ([`../progress_datasets.md`](../progress_datasets.md), "Phases"), 2026-12-22. The plan:

> Report raw agreement before any adjudication. Then classify every disagreement into one of: date offset, definitional, agent missed, agent unsupported, benchmark wrong, ambiguous. Adjudication is blind: the adjudicator sees the two values unlabelled, with the statute text, and the primary text decides; unresolved cases stay disputed. A second adjudicator repeats a random 20% of cases, and their agreement is reported. Benchmark errors are never silently counted as agent wins.

Raw agreement is reported in [`held_out_run_1.md`](held_out_run_1.md). This document fixes the adjudication procedure before any case is opened.

## Cases

A case is one country and one span of report years where at least one agent's status differs from the benchmark's. For each report year the question is the status on 1 October of the year before. A case's years can come out mixed: the verdict is given per report year, in spans.

| Case | Country | Report years | Rule-dependent |
|---|---|---|---|
| A01 | Afghanistan | 1971–1977 | yes: the statutory referral (rule 5) |
| A02 | Afghanistan | 1978–2022 | yes: the statutory referral, and whether Art. 122 reaches work |
| A03 | Belgium | 1971–1977 | |
| A04 | Bolivia | 1971–1973 | |
| A05 | Bolivia | 2004–2015 | |
| A06 | Brazil | 1990 | |
| A07 | DR Congo | 2017 | |
| A08 | Indonesia | 1971–1974 | |
| A09 | Morocco | 1997 | |
| A10 | Switzerland | 1986–1988 | |
| A11 | Türkiye | 1992 | |

The rule-dependent cases are named now, before any verdict, and not chosen afterwards. For these, recall is reported both with and without them. Every other case is treated as one the text decides. What counts as "entry into force" for a court's annulment or a published law is a question of that country's law, so the adjudicator settles it from the text.

## The positions

- **Sources.** The sources are the benchmark, the extractor and the verifier. Each position is one source's status for the span with its cited legal basis, written as structured fields: status, and the law and article cited, with no reasoning, quotes or hedges. A position of "unknown" or "disputed" is left out: it takes no side on the law, and the adjudicator decides the status anyway. The positions and their sources are kept in `runs/adj1/positions.yaml`.
- **The case file.** The script `wblpilot/adjudicate.py build` writes the public case file, `runs/adj1/cases.json`, and the key, which maps each status to its sources, in a separate file. The case file gives two things:
  - the statuses found, always in the order "restricted, not restricted";
  - every text any position cited, in one alphabetical list.

  Nothing ties a citation or a wording to a status or a source. The adjudicator checks every cited text and looks for others.
- **Neutrality check.** A first version gave each position its own citation, in shuffled order. A reviewer with neither the key nor the benchmark (Sonnet, 2026-12-22) could pick out the odd position in 10 of the 11 cases. The tells were the number of laws cited, the level of detail, and whether a year or a decision number was given. Rewording each position wouldn't reliably remove these, so the citations were pooled instead.
- **What the adjudicator isn't told:** who found which status, that a benchmark exists, or anything from the agents' claims or explanations.

## What the adjudicator does

- **Tools.** It works through the pilot's tools under the role `adjudicator` (or `adjudicator2`) in the run `adj1`. It gets the same fetch layer, with the World Bank and WBL republishers blocked, the same archive, and the same quote and date checks on claims. It reads no files.
- **The rule.** It has the coding rule as the agents had it (prompts v3.1) and the status gate: a "not restricted" status needs a source that covers the period, not merely a failure to find a restriction.
- **Sources.** Primary texts decide. A secondary source may establish a date or how courts read a text, and the claim says so.
- **The verdict.** After recording claims, it records a verdict with `record_verdict`. The verdict covers every report year of the case in spans. Each span gives:
  - the status: restricted, not restricted, or disputed;
  - the claims it rests on;
  - the reason;
  - a reason type: date (which date counts), reading (the same text read differently), missing text (a text that decides it was left out by some), unsupported (a cited text doesn't say what it would need to), or unsettled.
- **When the evidence is thin,** the status is "disputed". Unresolved cases stay disputed.
- **Budget.** 40 fetches and 40 searches per case.

## Who adjudicates

- **Two adjudicators, blind to each other, each on all 11 cases:** Opus 5.5 and Sonnet 5.5. The cases are small, so a second adjudication of every case costs little. It gives more than a 20% sample of three cases, which could show at most one or two disagreements.
- **Agreement** is reported as counts of cases and spans, not as a percentage. A percentage by report year would be dominated by Afghanistan's 45 years, which are one decision.
- **A case where the two adjudicators differ** is "ambiguous" unless Allen resolves it from the claims.
- **Limits.** The plan counted adjudication as human time. The adjudicators come from the same model families as the agents, and both may recall WBL from training. Their agreement with an agent is weaker evidence than a human verdict. Allen reviews every verdict, and his minutes are logged as the human time. He is not blind: he has read the preliminary reading in [`held_out_run_1.md`](held_out_run_1.md).

## Unblinding and classification

After every verdict is in, `wblpilot/adjudicate.py classify` reads the key and the benchmark. It is the only adjudication code that does. It classifies each report year for each agent in two steps.

First, by who is right, from the adjudicated status:

| Adjudicated status | Agent's status | Benchmark's status | Class |
|---|---|---|---|
| equals the agent's | | differs | benchmark wrong |
| equals the benchmark's | differs | | agent wrong |
| differs from both | | | both wrong |
| disputed, or the adjudicators differ | | | ambiguous |

Second, the reason type is reported beside the class, not folded into it: date, reading, missing text, unsupported, or unsettled. "Benchmark wrong" with reason "date" is counted on its own line, as "benchmark's date departs from the stated rule". Switzerland was anticipated as one.

The headline measures are reported three ways, each removal listed by name with its evidence:

| | Raw | After adjudication | Text-decided cases only |
|---|---|---|---|
| Benchmark changes found within one year | of 14 | of 14 less benchmark errors | as before, without A01 and A02 |
| Country-year agreement | | with the adjudicated status in place of the benchmark's | |

A benchmark error leaves the denominator only once Allen has confirmed it from the claims. Until then it stays in, and is listed as pending.

## What this doesn't cover

- **Years where the agents agree with the benchmark.** They aren't adjudicated, although both could be wrong in the same way. The sampled human review of claims is the check on those.
- **The accuracy threshold.** The claim threshold needs the sampled human review. That is a separate step: a random sample of the 355 claims, which Allen reviews against the archived text.

## Review

A cold review (Sonnet, 2026-12-22) of the first draft found nine problems; the changes below were made before any case was built.

1. **Classification.** The draft's classification mixed outcome and reason. Now the class comes from who is right, and the reason is a separate column.
2. **Mixed spans.** Spans whose verdict is mixed had no row. The verdict is now given per report year.
3. **Rule questions.** "Rule question" could be decided after seeing the key. The rule-dependent cases are now named in advance (A01, A02).
4. **Blinding.**
   - Citations written by hand could leak their source. A script now builds the case file, and a reviewer without the key checks it. That check led to pooling the citations (see "The positions").
   - The date cases' "by 1 October / only after" framing showed which position took the earlier date. Every case now asks for the status on 1 October.
5. **Second adjudicator.** A 20% sample of 11 cases measures nothing. Now both adjudicators do every case, and agreement is reported as counts.
6. **Recall after adjudication.** Recall could rise on a model's say-so. Now it is reported three ways, and Allen confirms each benchmark error first.
7. **Not taken: a simpler path for the date cases** (settle them as a rule question and only verify the dates). Taking that path would decide by rule what the country's law decides. They are cheap to adjudicate the same way as the rest.
8. **Budget.** 30 fetches was thin for Afghanistan; raised to 40.
