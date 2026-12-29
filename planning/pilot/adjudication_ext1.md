# Adjudication of the phase 4 development run

Task 97, 2026-12-29. This settles the three disagreements of [`ext_dev_run_1.md`](ext_dev_run_1.md) with the blind procedure of [`adjudication.md`](adjudication.md). One thing differs: there is no benchmark before 1970, so every case is one agent against the other. The run is `adj-ext1` in [`pipeline/runs/adj-ext1/`](pipeline/runs/adj-ext1/).

## Setup

| Case | Country | Report years | Positions |
|---|---|---|---|
| E01 | Senegal | 1901–1973 | ext-dev1: extractor not restricted, verifier unknown; dev4 (1971–73): extractor unknown, verifier restricted |
| E02 | India | 1901–1970 | extractor not restricted, verifier unknown |
| E03 | China | 1905–1931 | extractor restricted, verifier unknown |

- **Senegal runs to 1973.** That is the status on 1 October 1972, the last date before the Family Code. So the one case also settles the seam with dev4.
- **China 1950.** The one-year difference over the Common Programme was not adjudicated.
- **The case file.** As before, it lists the statuses found in a fixed order, and the cited texts in one sorted list. A position that is "unknown" is stated as "one or more could not settle the status from the texts". Nothing says who found what.
- **The rule.** The adjudicators get rule v4.1, with the phase 4 entity notes. They use adjudicator prompt v2, which adds the "no written law" status to the verdict.
- **Two adjudicators per case.** Opus 5.5 and Sonnet 5.5, blind to each other.

Code changes in `adjudicate.py`:

- It accepts "unknown" positions.
- It takes the entity note and rule version for the case's period.
- When a run has no benchmark side, `classify` classes each agent year as right, wrong, agent unknown or ambiguous. A case's `runs` field says which run's histories cover which report years.

adj1's classification reproduces byte for byte.

## Verdicts

| Case | Opus | Sonnet | Result |
|---|---|---|---|
| E01 Senegal | restricted, 1901–1973 | disputed, 1901–1973 | ambiguous |
| E02 India | not restricted, 1901–1970 | disputed 1901–1961; not restricted 1962–1970 | ambiguous 1901–1961; not restricted 1962–1970 |
| E03 China | restricted, 1905–1931 | restricted, 1905–1931 | restricted |

Classification against the result (agent years):

| Case | Extractor | Verifier |
|---|---|---|
| E01 Senegal (73 years) | 73 ambiguous | 73 ambiguous |
| E02 India (70 years) | 9 right, 61 ambiguous | 9 agent unknown, 61 ambiguous |
| E03 China (27 years) | 27 right | 27 agent unknown |

No agent year was wrong. Every settled year went to the agent that took a position, and the agents that said unknown missed something findable.

## The cases

### E03 China: settled, restricted

Both adjudicators found the same chain.

- **1905–1915.** Art. 4 of the Qing General Rules for Merchants (商人通例, approved 21 January 1904) let a married woman trade only with her husband's written permit. That is a husband's veto (rule 1). The Republic kept the Qing commercial law in provisional use in 1912.
- **1916–1931.** Art. 6 of the 1914 General Rules for Merchants kept the requirement.
- **Report year 1931.** The only reading that has the Civil Code's General Principles (1929) ending Art. 6 is a 1932 petition from the Shanghai Social Affairs Bureau. That is an agency's reading. The Judicial Yuan's answer (院字第878号, 1933) dealt only with another article. Under rule 12 the restriction runs until the Family Book took effect in May 1931.

The verifier had found the 1904 article only for the period before 1904, and left the rest unknown. The extractor's history stands for these years. On rule 12 the adjudicators read the case as the claim checker did: an agency's reading doesn't end the restriction before the Family Book.

**Doubts.**
- Art. 6 of 1914 is known only from the 1932 petition and from a Wikisource transcription. Nobody fetched the 1914 gazette text.
- The date the 1914 Rules entered into force is not established. It doesn't change any year.

### E02 India: settled from 1962, ambiguous before

- **Opus: not restricted throughout.** Its reasoning:
  - The Indian Contract Act 1872, s. 11, governs her contract of employment or trade. It sets no marital disqualification.
  - The referral in the Government of India Act 1915, s. 112, sends Bombay courts to Hindu law for inheritance, succession and contracts. It doesn't cover a wife's marital duties, so the Hindu obedience doctrine isn't written law here.
  - That doctrine, and the Hindu Marriage Act 1955, s. 9, attach consequences to where she lives, not to her work.
- **Sonnet: disputed until 1961, then not restricted.** It found no restriction, but no source covering Hindu law on the point. Its 1962 start rests on a footnote about the 1959 extension of the Married Women's Property Act. The footnote doesn't show that the Act's exclusion of Hindus was removed, so this span is weak too.
- **What would settle it.** Both name the same missing text: *Nathubhai Bhailal v. Javher Raiji* (1876, ILR 1 Bom 121). It reportedly holds that a Hindu wife may contract without her husband's consent. Indian Kanoon serves it behind a bot challenge, which the fetch layer doesn't pass.
- **Doubt for 1956–1970 (Opus).** Under s. 9, the Punjab (1962) and Madhya Pradesh (1966) High Courts ordered a wife who worked away from home back to her husband. The Allahabad High Court (1969) held the opposite. No Bombay decision was found before 1970. Whether such orders count as a consequence of her working is the same reading question as Senegal's.

### E01 Senegal: ambiguous, and a rule question

- **Opus: restricted throughout.** Its reasoning:
  - **Which law governed her.** A Muslim woman of Dakar kept her personal status, under Muslim (Maliki) law in marriage matters. The basis is the 1857 decree, Art. 29 of the 1903 decree, the Dakar Muslim court re-established in 1905 and 1932, the 1946 Constitution Art. 82, and Ordinance 60-56, Art. 10.
  - **The rule in that law.** Khalil's Mukhtasar: a wife who goes out without her husband's permission loses her right to maintenance. Opus reads this as rule 3.
  - **The second route.** Outside marriage matters she was under the Code civil, whose Art. 217 required the husband's consent. Both routes restrict.
  - **Its doubts.** Most of the chain rests on one 2024 thesis (Diallo), and no decree text was fetched. A commentary on Khalil (al-Hattab), seen only in search snippets, says the husband may forbid her to go out but not to trade.
- **Sonnet: disputed throughout.** It treats her as a subject under native justice until 1946, under the 1903 decree, Art. 75 (local custom). It found no source on custom or Maliki doctrine about a wife's work. It found no proof that the Code civil or the Code de commerce, Art. 4, applied to her by default. Its unverified lean is restricted.

Opus takes the doctrine as given, and its reading turns on one question of the rule. Rule 3 asks whether "her working, or working without his consent, is treated as disobedience". The Maliki rule penalizes going out without permission, and work outside the home means going out. Whether that counts is a reading of the rule, not a finding about the texts. It is the same question as India's s. 9 orders and the "obedience and residence" line in rule 3's notes. Earlier cases don't decide it: Egypt's Hanafi texts name work outright.

### Decision (Allen, 2026-12-29)

A rule on going out or on residence counts under rule 3 only where a text or a court applies it to her working. Leaving the home is WBL's separate question. The decision is recorded in [`coding_rule.md`](coding_rule.md), rule 3, and in rule v4.2.

What it does to the cases:

- **Senegal.** The Maliki route in the Opus verdict no longer gives restricted on its own. Its second route, Code civil Art. 217, holds only if the Code civil applied to her by default, which is the point Sonnet found unshown. Senegal stays ambiguous for 1901–1973, now for one factual question: which regime governed a Muslim woman of Dakar outside marriage matters.
- **India.** The s. 9 orders of 1962 and 1966 concern where she lives, and no court applied them to her work in Bombay, so they don't make 1956–1970 restricted. India is unchanged: not restricted 1962–1970, ambiguous 1901–1961 for want of the 1876 case.

## What it says about the agents

- **"Unknown" was the costly answer.** In China and in India after 1961, the verifier stopped at unknown where a findable text settled the year. Rule 5's demand for positive evidence is working: no agent claimed not restricted without a text. But the verifier's searches before 1931 missed a code article the extractor and both adjudicators found.
- **Colonial and personal law stay hard.** Senegal and India both turn on which personal law governed the coded woman and what it said, where the texts are doctrine rather than statute. Two adjudicators with the same tools split on both.
- **Blocked sources decide cases.** The deciding texts are behind bot checks or blocked hosts: the Bombay case on Indian Kanoon, and the French colonial decrees on Cairn, OpenEdition, Afrilex and Criminocorpus.
- **Wikisource.** The China adjudicators cited Wikisource transcriptions of the 1904 code and the 1933 interpretation. The prompts say wikis are leads only, but Wikisource holds transcriptions of primary texts, not articles. For v4.2 the prompts should say so: a Wikisource transcription may be cited, and the claim names it as one.

## Effort

The six adjudicators used about 510k tokens: Opus 81k to 118k per case, Sonnet 40k to 104k.

## Next

v4.2 changes:

- the inline-history line;
- the rule 12 agency line, in the rule and check prompts;
- the rule 3 going-out line;
- reading Chinese-numeral, ROC and Qing years;
- the Wikisource line.

Then freeze and run the 15 held-out countries.
