# Coding rule for the pilot question

Task 97. Written 2026-12-21, before any pipeline run, after the closed-book probe ([`probe_results.md`](probe_results.md)) showed that most disagreements with the benchmark were about definitions. This rule replaces the draft in [`../progress_datasets.md`](../progress_datasets.md) ("The coding rule"). It is given to the agents without the benchmark, without the list of anticipated disagreements at the end, and without the WBL citations quoted here.

The pilot's rule follows the benchmark's definition wherever the benchmark states one, so that calibration measures finding and reading the law, not a difference in definitions. Where the benchmark's own values depart from its stated rule, the pilot follows the stated rule and lists the departure in advance.

## The source

The question is "Can a woman get a job in the same way as a man?" from the Women, Business and the Law (WBL) 1.0 index. The definition is in WBL 2024, Appendix A, "Data Notes" (World Bank, 2024), pages 103–108. It is the edition that goes with the panel file (version of 4 March 2024). The document was downloaded on 2026-12-21 from https://wbl.worldbank.org/content/dam/sites/wbl/documents/2024/WBL2024-Data-Notes.pdf and is not kept in this repo.

What it says about this question (quoted):

> A score of 1 is assigned if there are no restrictions on a woman's legal capacity and ability to get a job or pursue a trade or profession. A score of 0 is assigned if a husband can prevent his wife from working or if permission or additional documentation is required for a woman to work that is not required for a man. A score of 0 is also assigned if a woman's work is considered a form of disobedience with legal consequences, such as loss of maintenance.

The general rules that apply to every question (quoted, p. 103):

> Answers to the questions in these indexes are based only on codified law. Customary law is not considered unless it has been codified. When the answers differ according to the legal system (for example, in mixed legal systems in which different laws govern different groups of people within an economy), the answer used is the one that applies to the majority of the population. Supranational law, such as that enacted by the Organization for the Harmonization of Business Law in Africa (OHADA), is not considered when domestic law contravenes supranational rules and limits the legal capacity of women.

The assumptions (Box A.1, p. 104). The woman lives in the economy's main business city. She is an adult citizen and is in a registered, monogamous first marriage. She is of the same religion as her husband. She is married under the default marital property regime, or under the most common one. De facto marriages and customary unions are not measured. Each report year describes the law in force on 1 October of the year before.

The Data Notes don't say how the historical panel (1971–2023) treated a period with no written provision. The panel's own values settle part of that question (see rule 6).

## The rule

The woman is the one described in the assumptions above. For each date, her status is:

**Restricted** if any of these is in force:
1. **A husband's veto.** A rule requires her husband's permission or authorization for her to take or keep a job or pursue a trade or profession, or lets him object to it, or lets him have her contract ended. This counts even if a court can override him: absent a court, he can prevent her from working. Example: Swiss Civil Code Art. 167 before the 1984 reform.
   **Trade counts (Allen, 2026-12-23).** A rule that a married woman may trade, or be a merchant, only with her husband's authorization is a husband's veto under this clause, even where the civil code leaves employment free. "Pursue a trade" is part of the question (Bolivia's Commercial Code of 1834, Art. 3; Morocco's Commercial Code of 1913, Art. 6).
2. **A condition only on the wife.** A rule allows her to work only insofar as her work is compatible with her duties in marriage and the family, or attaches some other condition to her work that it doesn't attach to his. Example: German Civil Code §1356 from 1957 to 1977. This follows "not required for a man". It settles the probe's disagreement on Germany: the benchmark codes Germany as restricted until 1977, and so does this rule.
3. **Disobedience with a legal consequence.** Her working, or working without his consent, counts as disobedience (nushuz) and has a legal consequence, such as the loss of maintenance. Example: Egypt, Personal Status Law 25/1929, Art. 1 as amended in 1985.

   **Going out and residence (Allen, 2026-12-29).** A rule that penalizes a wife for leaving the home without permission, or for living apart from her husband, counts only where a text or a court applies it to her working. Leaving the home is WBL's separate question. Example: the Maliki rule that a wife who goes out without permission loses maintenance (Senegal, adjudication_ext1.md) doesn't count on its own.
4. **A general bar.** A rule bars women in general from working outside the home, or requires a male guardian's permission or presence for any employment. Bans on particular occupations, hours or industries are not coded. They are a separate WBL question.

**Not restricted** otherwise, including:
- **A rule that treats both spouses the same.** For example, either spouse may object to the other's work on serious grounds. This follows "in the same way as a man". It settles the probe's disagreement on the Philippines: Family Code Art. 73 (1987) is not a restriction.
- **An obedience or headship clause with no legal consequence for work.** For example, "the husband is the head of the family" with nothing tying it to her employment. It is recorded as a note and belongs to the head-of-household strand.

**What counts as law:**

5. **Written law only.** Codified, written law counts: constitutions, codes, statutes, decrees, and published regulations or official guidelines issued by the authority that governs the main business city. Uncodified religious jurisprudence and customary law don't count, however widely they are followed. This settles the probe's disagreement on Afghanistan. Hanafi jurisprudence that was never written into a code is not coded, and the 1977 Civil Code and later statutes are read for what they say. The Taliban's written guidelines of December 2021 do count, under rule 4 or rule 1, according to their text.
   **Statutory referral (Allen, 2026-12-22).** A statute that directs courts to apply a named body of religious or customary law where the statutes are silent makes that body's rule on this question written law, from the statute's entry into force. The claim cites the referring statute and a source for the doctrine's rule. This follows rule 6: in both cases a written instrument makes courts apply a body of law. It decides Egypt before 1979 (Decree-Law 78/1931, Art. 280, refers to the dominant Hanafi opinion) and replaces the reading of Afghanistan above: the 1977 Civil Code's referral to Hanafi jurisprudence brings that jurisprudence's rule in, where a source establishes what the rule was. Doctrine applied with no referring statute still doesn't count.
   **The statute must name the doctrine (Allen, 2026-12-23).** A statute that only gives religious courts jurisdiction over a group's family disputes is not a referral, nor is an administrative circular naming the texts those courts should use. The referring text must be a statute (or constitution) that directs courts to apply a named body of law. This decides Indonesia before 1974: colonial statutes gave religious courts jurisdiction, and a 1958 ministry circular named Shafi'i texts, but no statute referred the courts to that doctrine.
   **A referral lapses with its instrument (Allen, 2026-12-23).** When the constitution or statute containing a referral lapses (abrogated, suspended or replaced, as after a coup), the referral ends with it, unless a decree or statute keeps the existing law in force. If no such text is found, the status for the gap is unknown, not restricted. Afghanistan 1974–77 is the case: the 1964 Constitution lapsed after the coup of July 1973, and no text carrying its referral forward has been found before the 1977 Civil Code.
6. **Received general law.** A colonial code that courts went on applying after independence, or a received common law such as Roman-Dutch marital power, counts as written law. That holds only when a source establishes that courts applied it in the jurisdiction at that date, and the claim cites that source. The panel treats this law the same way: it codes Senegal before 1974 and Botswana before 2006 as restricted, under "No applicable provisions could be located". Customary law still doesn't count under this rule.
   **No written law (Allen, 2026-12-23).** If no statute refers courts to a named body of law (rule 5) and no received code or common law applies to the woman (rule 6), the status is "no written law". It is scored as unknown for coverage, never as "not restricted", and charted separately. The agent works through the three questions in that order and records each answer. This recodes Indonesia before 1974 (rule 5 above) from "not restricted" to "no written law".
7. **The majority's law.** Where personal law differs by community, the law coded is the one that applies to the largest group (in India, Hindu law; in the Philippines, the Family Code, not the Code of Muslim Personal Laws). Minority systems are recorded as notes.
8. **The main business city.** In a federal country, the code is the one in force in the main business city. For Mexico, the panel cites the Federal District (Mexico City) code.
   **Before 1970 (phase 4, 2026-12-23; [`phase4_design.md`](phase4_design.md)).** On each date, the law coded is the one applied in the city by the authority with effective control of it then: a colonial power, a protectorate, an occupying army, or a state since dissolved. Other claimants are notes. A change of government or an occupation leaves the existing codes in force unless a text changes them, so the referral lapse in rule 5 applies only when the instrument containing the referral is itself repealed or suspended. A text declaring earlier law void changes the status from its own entry into force, where it applied. Before independence the woman is a local woman of the majority population: where colonial law put Europeans or citizens under one code and the local population under another regime, the regime that applied to her by default is coded, and the code for Europeans is a note unless a source shows it applied to local women by default.
9. **Supranational law** (OHADA, EU directives) doesn't override a domestic rule that restricts her.

**Dates:**

10. **Record every date that applies, with its precision:** passage, promulgation and entry into force. Where a referendum is required, record its date too.
11. **The status changes on the date of entry into force.** To compare with the benchmark, a change in force on date d maps to report year year(d)+1 if d is on or before 1 October, and to year(d)+2 otherwise. This conversion fits every change checked so far except Switzerland's:

    | Country | In force | Expected report year | Panel |
    |---|---|---|---|
    | Germany | 1 July 1977 | 1978 | 1978 |
    | Spain | May 1975 | 1976 | 1976 |
    | Philippines | 3 August 1988 | 1989 | 1989 |
    | Senegal | 1 January 1973 | 1974 | 1974 |

    The dates in this table are from memory, for the dev run to confirm. Agreement is reported for the exact report year after conversion and within one report year.
    **Checking against another source (Allen, 2026-12-23).** Entry into force is the date this rule codes, because it is the date that matters in practice. When a benchmark or other source dates a change by passage, promulgation, publication or a court's decision instead, that is a different definition, not an error by either side. In a comparison it is classed as definitional, and the change counts as found.
12. **Implied repeal (Allen, 2026-12-22).** A restriction ends when a general provision in force makes it inapplicable, even if no text expressly repeals it. Example: Spain's Law 14/1975 (in force 25 May 1975) declared that marriage restricts neither spouse's capacity to act; that ended the labour-law requirement of the husband's authorization, though Law 16/1976 repealed it expressly only in April 1976. The claim cites the general provision and a source (a court decision or a legal scholar) that reads it as ending the restriction. **A source is required (Allen, 2026-12-23):** without one, the restriction continues until it is expressly repealed. A broad equality clause in a constitution doesn't end a specific restriction on the agent's own reading (Brazil, held-out run 1).

**Status:** each country-date is present (restricted), absent (not restricted), unknown or disputed, as in the Status and absence gate. An `absent` status needs a source that covers the period, such as a dated legal history or a code's full text, not merely the failure to find a restriction.

## Anticipated disagreements with the benchmark

Listed before the run so that they can't be explained away after it. In the comparison, each one is classed as "definitional" or "benchmark wrong" only if the primary text bears out the reason given here. The agents don't see this list.

| Country | Panel | This rule would give | Why |
|---|---|---|---|
| Switzerland (held out) | Yes from report year 1986, citing "Federal Law of October 16, 1984, Art. 1" | Yes from 1989, if the reform took effect on 1 January 1988 | The Swiss Parliament's history says the new marriage law came into force in 1988. The panel's date fits the law's passage, not its entry into force, which departs from WBL's stated rule. The citation's date (16 October) doesn't match the marriage law as remembered (adopted 5 October 1984, referendum 22 September 1985). These dates are to confirm |
| Afghanistan (held out) | Yes for report years 1997–2002, citing the Commercial Law | Possibly restricted, if the Taliban's 1996–2001 edicts were written and barred women's employment | The panel codes the 2021 guidelines but not the earlier edicts. Under rule 5 both count if written. To settle from the text of the edicts |
| Senegal (dev) | Yes from 1974, citing Family Code Art. 371 | Restricted until 1989, if Art. 154 let a husband object to his wife's separate profession until it was amended | From the probe (Opus) and memory; to check against the code's text in the dev run. If confirmed, it is a benchmark error under WBL's own rule |
| Germany (dev) | No to 1977, citing Civil Code Art. 1365 | The same values, citing §1356 | Art. 1365 concerns disposing of property as a whole. "1365" is probably a transposition of "1356". The value agrees; only the citation is wrong |

Senegal and Germany are dev countries, so they help test the rule but don't count toward the thresholds.

## What the probe got wrong under this rule

- **Germany:** both models said the restriction ended in 1953 or 1958. Under rule 2 it lasted until 1977, as the benchmark says.
- **Philippines:** Opus noted that Art. 73 would count as restricted if an objection open to either spouse counted. Under the rule above it doesn't.
- **Afghanistan:** Opus coded uncodified Hanafi law as a restriction and left out the 2021 guidelines as occupational bans. Rule 5 as first written excluded the first; under the statutory-referral addition it counts from the 1977 Civil Code, if a source shows the Hanafi rule. Rule 4 or rule 1 includes the second.
- **Switzerland:** the models gave the entry into force (1988), which is what WBL's stated rule calls for. The difference is listed above as a probable benchmark date error.

The probe's scores are left as they were, against the benchmark's values; they were not rescored under this rule.
