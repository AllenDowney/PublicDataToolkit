# Closed-book probe: results

Task 97, pilot step 0. Run 2026-12-21. The design is in [`../progress_datasets.md`](../progress_datasets.md), under "Contamination".

## What was run

Two models were asked, with no tools, for the history of one rule in each of the 24 pilot countries from 1900 to 2024: could a married woman take or keep a job without her husband's permission? They got the pilot's coding rule and the country list, not the benchmark. Each answered with a status in 1900, a list of dated changes with the law and a confidence, and a status in 2024.

| File | Contents |
|---|---|
| [`probe_sonnet.json`](probe_sonnet.json) | Sonnet's answers, as returned |
| [`probe_opus.json`](probe_opus.json) | Opus's answers, as returned |
| [`wbl_get_a_job_24.json`](wbl_get_a_job_24.json) | the benchmark for the 24 countries: World Bank, Women, Business and the Law 1.0 panel, report years 1971–2024, question "Can a woman get a job in the same way as a man?", with the legal basis for each value (CC BY 4.0 per the World Bank data catalog) |
| [`score_probe.py`](score_probe.py) | the scoring; run `python score_probe.py wbl_get_a_job_24.json probe_sonnet.json probe_opus.json` |

Scoring: report year Y describes the law as of the previous year, so a benchmark change between report years Y−1 and Y is matched by a change in the same direction dated Y−2 or Y−1 ("in window"), or Y−3 to Y ("within a year"). Country-years are 1970–2023, the benchmark's status in year t being its value in report year t+1.

## Results

| | Sonnet | Opus | Trivial baseline |
|---|---|---|---|
| Benchmark changes found, in window (all 24 countries) | 8 of 17 | 8 of 17 | — |
| Within a year | 8 of 17 | 9 of 17 | — |
| Held-out countries, in window | 7 of 14 | 7 of 14 | — |
| Changes claimed 1970–2023 that the benchmark doesn't have | 3 | 3 | — |
| Country-years agreeing, all | 83.6% | 88.3% | 74.8% |
| Country-years agreeing, held out | 84.1% | 86.8% | — |

The trivial baseline holds each country at its 2023 status for every year. Holding it at its 1970 status gives 56.2%.

**The contamination floor is high.** From memory alone, both models place about half the benchmark's changes in the right year and get 84 to 88% of country-years right. Many of the laws they name are the ones the benchmark cites (Spain's Ley 14/1975, Chile's Ley 18.802, Botswana's Abolition of Marital Power Act, DR Congo's Loi 16/008, Brazil's Lei 7.855 in Sonnet's answer). The pilot's recall threshold (12 of 14 held-out changes) is well above the probe's 7 of 14, so the threshold still tests what retrieval adds, but agreement with the benchmark on these items can't be read as evidence of finding.

## Where the probes and the benchmark disagree

Every disagreement falls into one of the pilot's disagreement classes. Three classes dominate, and two of them are about the coding rule, not about memory.

| Country | Benchmark (report year) | Sonnet | Opus | Likely class |
|---|---|---|---|---|
| Germany | No until 1977 | free from 1958 | free from 1953 | **definitional**: both models say the 1957 law ended the husband's veto and left only a duty to reconcile work with family duties (§1356), which the coding rule doesn't count; the benchmark counts something until 1977 (and cites §1365) |
| Philippines | Yes from 1989 | restricted to 2024 | free from 1988 | **definitional**: the 1988 Family Code lets either spouse object on serious grounds; whether a gender-neutral objection counts isn't in the rule |
| Afghanistan | Yes until 2022, No from 2023 | restricted throughout | restricted throughout | **definitional**: both models count uncodified Hanafi law as a restriction; the benchmark codes the written commercial law as Yes until the 2021 guidelines |
| Switzerland | Yes from 1986 | 1988 | 1988 | **which date**: the revision was passed in 1984 and took effect in 1988; the benchmark's date fits passage, the models' the date in force |
| Senegal | Yes from 1974 | restricted to 2024 | free from 1989 | **agent or benchmark**: Opus says the 1972 Family Code kept the husband's objection (art. 154) until 1989; for the pilot to settle |
| Bolivia | No from 1974, Yes from 2016 | free from 1973 | free from 1973 | **agent missed**: both models think the 1972 Family Code freed married women; the benchmark cites its article 99 as the restriction. Both reversals in the benchmark are missed by both models |
| Brazil | Yes from 1991 | 1989 | 1962 | Opus **missed** the labour-law rule (CLT art. 446) that Sonnet names |
| Indonesia | Yes from 1975 | 1974 | 1963 | Opus dates the end to a 1963 Supreme Court circular; **which source counts** |
| Morocco | Yes from 1997 | 2004 | 1996 | Sonnet **missed**; Opus names the 1996 commercial code the benchmark cites |
| Belgium | Yes from 1978 | 1958 | 1976 | Sonnet **missed** the right to object kept by the 1958 law |

## What this changes in the pilot

- **The coding rule needs three more cases**, decided before the dev run and matched to the benchmark's definition where possible: a duty to reconcile work with family duties (Germany), an objection open to either spouse (Philippines), and uncodified religious or customary law (Afghanistan). Without them, the calibration would mostly measure definitional differences. Settled on 2026-12-21 from WBL's Data Notes, in [`coding_rule.md`](coding_rule.md): Germany's condition counts as a restriction, an objection open to either spouse doesn't, and only written law counts.
- **"Which date" applies to the benchmark too.** Switzerland suggests the benchmark dates some changes by passage, not by taking effect. The pilot records both dates for every change and compares on each.
- **The probe-wrong set for stratification**, by the probe on held-out countries: Switzerland, Bolivia (both reversals), Afghanistan, Philippines and Brazil for at least one model, plus Indonesia, Morocco and Belgium for one. Accuracy on these is the better estimate of what retrieval adds.
- **The reversals are the hardest test.** Neither model knows either reversal, which supports choosing this question for them.
- **Opus remembers more than Sonnet** (88% against 84% of country-years) and names more of the benchmark's laws, so the probe should be repeated for whichever models the pipeline finally uses, at the time it runs.

The historical claims in the models' answers are unverified: they are what the models said, kept as data for the comparison, not facts.
