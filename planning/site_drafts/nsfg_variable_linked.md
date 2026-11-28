<!-- Draft of the cross-release part of a pdt-nsfg variable page (Task 80, page 5): the brief, the current section's
problems, then the draft for FMARITAL (female), which replaces the "Releases" section. The top of the page is page 4's
(site_drafts/nsfg_variable.md). Every fact below is from pdt-nsfg's records and links as of 2026-11-28.
Built into lib/pdt/site.py across_section() on 2026-11-28. Differences from this draft: renumbered labels are quoted as
the later release writes them (WIDOWED); "How the connection was made" names the rule's ID instead of describing it, and
the details give the rule's own note; consecutive releases with nothing changed share one row (Household Pulse: 72
releases in 21 rows); the Answers column is left out when no release has a count. -->

# Brief: a variable linked across releases

1. **The reader.** The existing NSFG user who combines releases: their code reads each release, recodes each one to a common set of codes, and stacks them. They arrive on the variable's page to check that their recodes are right, or a new user deciding whether a variable can be followed over time.
2. **Their problem.** "How did the name, question, codes and who was asked change from release to release? Where do I have to recode? What is left to me?"
3. **After reading, they can** list, for each pair of consecutive releases, what changed in NCHS's documentation, find every code that was renumbered or relabeled, and tell which connections NCHS states, which a rule made, and which are judgments.
4. **Order.** A summary of the history (generated) → what to check before combining → one row per release: name, answers, what changed from the release before, how the connection was made → the details of each change, side by side → the same name in other releases, if any.
5. **Facts the draft may use:** each release's record (name, label, codes, universe, question, availability); each link (relations, origin, note); a comparison of consecutive records, as `pdt diff` makes it (`compare_pair`), with changes only of case, spacing or type markers set apart; which fields a release's documentation doesn't give.
6. **Leave out or move.** "Spans" and "runs" (the chains are how the generator groups links, not something the reader needs); comparisons with a distant release ("Differs from 2017-2019" for 2002); relation IDs and origin strings; empty "Universe" headings where the documentation has none; link notes' internal wording (task numbers, thread names, tools).
7. **Words to avoid.** Span, run, lineage, chain → the variable across releases; `same_item` → "no change in the documentation"; `codes_changed` etc. → plain change names (the Using page's table); origin → how the connection was made; "the meaning stayed the same" → "the documentation is the same" (guideline 3: identical documentation isn't proof of the same meaning).
8. **Guidelines.** 2, 3, 4, 9, 10.

## What's wrong with the current section

| Question the reader has | The current section |
|---|---|
| What happened over time? | No summary. Three "spans" (1982–1995, 2002–2017-2019, 2022-2023), and each span's table compares every release with the span's *last* release, so the 2002 row says what differs from 2017-2019, not from 1995. |
| Did code numbers change? | Only inside a link's note, as a sentence: "Value labels that differ: 3: 'Widowed' in 1995, 'DIVORCED' in 2002; 4: …". Nothing says the labels moved to other codes, the most important thing for anyone stacking releases. |
| How sure is each connection? | "codes_changed, labels_changed rule:nsfg_same_name@0.1"; "hand:Claude (PublicDataToolkit Task 35)". |
| What changed in who was asked? | A "Universe" heading with nothing under it, for releases whose documentation has no universe. |
| Do I trust "same meaning"? | "Within a span the links say the meaning stayed the same": stronger than the records, which say the documentation is the same. |

Link notes from pdt-nsfg's build also show "(None case(s))" (48 links: a code with no count in that release's documentation) and "Decided in PublicDataToolkit Task 35 by Claude, at the coordinator thread's request" (4 links). Those are fixed in pdt-nsfg, not the generator.

---

## Across releases

FMARITAL is in 10 releases, from 1982 to 2022–2023, always under this name. pdt-nsfg connects each release to the next and lists what changed in NCHS's documentation; it doesn't make the releases comparable, and recoding them to one set of codes is yours to do (see [Combine releases](../../using.html#combine)).

**Check before combining:**

- **Codes renumbered in 2002.** The same answers have different codes before and after: Widowed is 3 in 1995 and 2 in 2002; Divorced 4 → 3; Separated 5 → 4; Never married 6 → 5.
- **Code labels changed** in 1988, 1995, 2011–2013 and 2022–2023 (below, for each).
- **Who was asked changed in 2022–2023,** by pdt-nsfg's judgment: the 2022–2023 label counts only opposite-sex spouses. NCHS's universe text is the same in both releases.
- **Not comparable from the documentation:** who was asked isn't in NCHS's documentation before 2017–2019, so changes in it before then can't be seen. FMARITAL is a recode, so there's no question text to compare.

| Release | Name | Answers | What changed from the release before | How the connection was made |
|---|---|---|---|---|
| 1982 | FMARITAL | 7,969 | (first release) | |
| 1988 | FMARITAL | 8,450 | code labels (6) | a rule: same name, every difference listed |
| 1995 | FMARITAL | 10,847 | label; code labels (1) | a rule: same name, every difference listed |
| 2002 | FMARITAL | 7,643 | **codes renumbered** (2–6); label | a rule: same name, every difference listed |
| 2006–2010 | FMARITAL | 12,279 | nothing in the documentation | a rule: identical documentation |
| 2011–2013 | FMARITAL | 5,601 | code labels (1, 3) | a rule: same name, every difference listed |
| 2013–2015 | FMARITAL | 5,699 | nothing in the documentation | a rule: identical documentation |
| 2015–2017 | FMARITAL | 5,554 | nothing in the documentation | a rule: identical documentation |
| 2017–2019 | FMARITAL | 6,141 | who was asked first documented | a rule: identical documentation |
| 2022–2023 | FMARITAL | 5,586 | label; who was asked (a judgment) | a judgment, 2026-11-19 |

"Nothing in the documentation" means NCHS's labels, codes, and (where given) universe and question are the same apart from case, spacing and markers like "(RECODE)"; it doesn't mean the two releases measure the same thing.

### The changes, release by release

<details open><summary>1995 → 2002: codes renumbered; label</summary>

| Code | 1995 | 2002 |
|---|---|---|
| 1 | Married | MARRIED |
| 2 | — | WIDOWED |
| 3 | Widowed | DIVORCED |
| 4 | Divorced | SEPARATED |
| 5 | Separated | NEVER MARRIED |
| 6 | Never Married | — |

Label: "Normal Marital Status" in 1995; "FORMAL (LEGAL) MARITAL STATUS" in 2002.

Connected by a rule because the name is the same; NCHS doesn't say the two are the same variable (`nsfg_same_name` 0.1).
</details>

<details><summary>2017–2019 → 2022–2023: label; who was asked (a judgment)</summary>

Label: "Formal (legal) marital status (RECODE)" in 2017–2019; "Formal (legal) marital status relative to opposite-sex spouses" in 2022–2023.

Who was asked: "Applicable for all respondents" in both. pdt-nsfg judges that who is counted as married changed, because the 2022–2023 label counts only opposite-sex spouses.

Code labels differ only in case.

Connected by a judgment, 2026-11-19.
</details>

(One block per change, as above, for 1982 → 1988, 1988 → 1995, 2006–2010 → 2011–2013 and 2015–2017 → 2017–2019.)

---

## Notes for the generator and for pdt-nsfg

- **Generic (lib/pdt/site.py):** `lineage_section` and `releases_section` are replaced by one section built from consecutive members of the lineage, in release order, each compared with the one before (not with a span's last release). The summary sentence, the "Check before combining" list and the table are generated from the comparisons and links. Each change gets a block; the largest change (renumbered or dropped codes first) is open.
- **Renumbered codes** are found from the records: a code whose label (ignoring case, spacing and punctuation) is another code's label in the release before. That is a fact about the labels, not a claim that the answers mean the same.
- **Trivial differences** (case, spacing, dashes, type markers like "(RECODE)") are set apart as "nothing in the documentation", using the same comparison as the link rules.
- **Fields the documentation doesn't give** are named once in the "Check" list, not as empty rows.
- **How the connection was made** uses the link's origin in plain words: NCHS says so (publisher), a rule (its plain description from the rule's note, ID last), or a judgment with its date. Never an author's name.
- **The same name in other releases** stays as it is.
- **pdt-nsfg:** the build writes "(no count in that release's documentation)" instead of "(None case(s))"; the 5 hand links' notes say why who was asked changed ("the 2022–2023 label counts only opposite-sex spouses; NCHS's universe text is the same") and drop "by Claude, at the coordinator thread's request". The relations stay as Task 35 decided them.
