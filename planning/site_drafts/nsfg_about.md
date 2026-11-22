<!-- The pdt-nsfg About page (Task 80, page 2): the brief, then the page as generated from docs/about.html.
Generic text will go into lib/pdt/site.py about(); NSFG-specific text into pdt-nsfg's dataset.yaml or README. -->

# Brief: the About page

1. **The reader.** A researcher who has seen the home page and is considering pdt-nsfg for real work, or a colleague or reviewer of their paper who asks "where did this come from?". They know the NSFG, not the toolkit.
2. **Their problem.** "Can I rely on this, and what do I owe if I use it?" They need to know who made it and how, what's copied from NCHS and what isn't, how it's checked, and the terms and citation.
3. **After reading, they can** decide whether to trust pdt-nsfg for their work, cite it and the NSFG correctly, and report an error to the right place.
4. **Order.** How it was made and why → where each fact comes from → how it's checked → how it relates to NCHS → corrections → the NSFG's cycles and releases → terms → how to cite → reporting errors → the toolkit and other datasets.
5. **Facts the draft may use:**
   - Part of PublicDataToolkit, an open-source project; contributions welcome. No personal names.
   - Generated with AI assistance, without naming specific tools; AI is what makes the work feasible.
   - The four sources of facts (publisher, data file, rule, judgment), without counts.
   - Question text depends on what NCHS published for each release.
   - `pdt check`: schema; coverage (C3); missing codes against the data (C4); availability (C5); conversion round trips checked cell by cell.
   - 48 corrections on 22 variables; verified vs inferred.
   - Terms from dataset.yaml; MIT and CC BY 4.0.
   - NCHS's naming of cycles and releases (data collection history page).
6. **Leave out or move.** "Three forms of the same records" moves to Using. Internal terms decisions (`data: ship`, `llm_processing`) are replaced by plain statements. "What it isn't" is replaced by the reasons, not repeated claims.
7. **Words to avoid.** Metadata → documentation or records; provenance/origin → where it came from; `hand` → a judgment by a named person or model; JSON pointers; standard section numbers.
8. **Guidelines.** 1, 2, 3, 6, 8.

**Decided with Allen (2026-11-22):** no personal names, since it's an open project meant to attract contributors; say it was generated with AI assistance, without naming tools, and that AI is what makes the work feasible; leave out facts that are hard to keep current (counts, review status, numbers of repositories); the citation for pdt-nsfg gives the year and version.

---

# About pdt-nsfg

# About pdt-nsfg

This page is for anyone deciding whether to rely on pdt-nsfg: how it was made, where its information comes from, how it's checked, and what you need to do to use and cite it.

## How it was made, and why

pdt-nsfg is part of [PublicDataToolkit](https://github.com/AllenDowney/PublicDataToolkit), an open-source project that turns public datasets into well-documented repositories with the same structure, so code written for one works with the others. Contributions are welcome: more NSFG variables, corrections, and other datasets.

pdt-nsfg was generated with AI assistance, following the toolkit's instructions and checks. That is what makes the project possible. Reading every release's documentation, recording every code and tracing every fact to its source is more work than most researchers could take on for one dataset. AI lowers that cost enough to do it once, carefully, and share the result.

## Where each piece of information comes from

Every fact in pdt-nsfg is labeled with where it came from, and each variable's page shows the label next to the fact:

| Source               | What it means                                                                                                      |
|----------------------|--------------------------------------------------------------------------------------------------------------------|
| NCHS's documentation | Copied from the publisher's codebooks, questionnaires or other documentation, word for word                        |
| The data files       | Counted or read from the publisher's data files, such as which releases have a variable                            |
| A rule               | Decided by a written rule, applied the same way everywhere, such as treating a code labeled “REFUSED” as a refusal |
| A judgment           | Decided case by case, with the name of whoever made the judgment                                                   |

How much is documented depends on what NCHS published for each release. Where it published questionnaires or codebooks with question text, pdt-nsfg has the question text; where it didn't, it has variable and value labels only.

## How it's checked

Before changes are published, `pdt check` and the data build confirm that:

- every variable in the data has a record, and every record matches a variable in the data;
- every missing-value code in the data is documented, and the releases each variable is listed in match the data;
- the records follow the same structure as every other PublicDataToolkit repository;
- the converted data reproduce the publisher's files exactly, cell by cell, so the conversion loses nothing.

These checks show that pdt-nsfg is consistent with the publisher's files. They don't show that every judgment is right, which is why judgments are labeled and corrections carry their evidence.

## Relationship to NCHS

pdt-nsfg is not a product of NCHS, and NCHS has not reviewed or endorsed it. Where the two disagree, NCHS's documentation is the source: pdt-nsfg keeps the original text and records any correction separately, with its evidence. The publisher's own page for the dataset is <https://www.cdc.gov/nchs/nsfg/>.

## Corrections

The variables with corrections to NCHS's documentation, by problem. *Verified*: a source confirms the correction. *Inferred*: it is pdt-nsfg's best reading. Each variable's page shows the correction and its evidence.

| Problem                                                                                                                                                      | Variables                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | Confidence |
|--------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------|
| A blank field in the data, which the setup program doesn't label. NCHS labels '.' (a blank) INAPPLICABLE in 2002's value labels and the 2017-2019 codebooks. | [AGEBABY1](file:///home/downey/pdt-nsfg/docs/variables/female/AGEBABY1@2015-2017.html), [F18_1](file:///home/downey/pdt-nsfg/docs/variables/female/F18_1.html), [F21_1CM](file:///home/downey/pdt-nsfg/docs/variables/female/F21_1CM.html), [F22_1CM](file:///home/downey/pdt-nsfg/docs/variables/female/F22_1CM.html), [FMAR1MO](file:///home/downey/pdt-nsfg/docs/variables/female/FMAR1MO.html), [FMARNO](file:///home/downey/pdt-nsfg/docs/variables/female/FMARNO@1988.html), [MAR2P](file:///home/downey/pdt-nsfg/docs/variables/female/MAR2P.html), [F23M1](file:///home/downey/pdt-nsfg/docs/variables/female/F23M1.html), [DIVDATH1](file:///home/downey/pdt-nsfg/docs/variables/female/DIVDATH1.html), [MARDAT01](file:///home/downey/pdt-nsfg/docs/variables/female/MARDAT01@2015-2017.html), [MAREND01](file:///home/downey/pdt-nsfg/docs/variables/female/MAREND01@2015-2017.html), [TIMESMAR](file:///home/downey/pdt-nsfg/docs/variables/female/TIMESMAR.html), [WNSTPH1](file:///home/downey/pdt-nsfg/docs/variables/female/WNSTPH1.html), [HAVEDEG](file:///home/downey/pdt-nsfg/docs/variables/female/HAVEDEG.html), [DEGREES](file:///home/downey/pdt-nsfg/docs/variables/female/DEGREES.html), [EVRCHIL](file:///home/downey/pdt-nsfg/docs/variables/male/EVRCHIL.html), [CMDIVORCX](file:///home/downey/pdt-nsfg/docs/variables/female/CMDIVORCX.html), [CMMARRHX](file:///home/downey/pdt-nsfg/docs/variables/female/CMMARRHX.html), [MAR1DISS](file:///home/downey/pdt-nsfg/docs/variables/female/MAR1DISS.html), [MARDIS01](file:///home/downey/pdt-nsfg/docs/variables/female/MARDIS01@2015-2017.html), [CMDIVW](file:///home/downey/pdt-nsfg/docs/variables/male/CMDIVW.html) | inferred   |
| The label gives the question number as BB-6a, but in the 2022-2023 questionnaires BABYSEX is BC-6a.                                                          | [BABYSEX](file:///home/downey/pdt-nsfg/docs/variables/pregnancy/BABYSEX.html)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | verified   |

## The NSFG's releases

This repository has Cycles 3 to 6 (1982, 1988, 1995 and 2002) and the releases of the continuous survey: 2006-2010, the two-year releases 2011-2013 to 2017-2019, and 2022-2023. NCHS doesn't number the releases after 2002.

## Terms of use

The NCHS Data User Agreement for public-use files (also in the 2022-2023 User's Guide, pp. 4-5) restricts use to statistical reporting and analysis and forbids identifying anyone, linking to identifiable data, and research on re-identification; none of its terms concerns redistribution. NCHS documentation is a US government work in the public domain. The terms: <https://www.cdc.gov/nchs/policy/data-user-agreement.html>.

Under these terms, pdt-nsfg may share its documentation of the variables, and it may share the converted data.

Anything built from the data must carry this notice:

> Source: National Center for Health Statistics, National Survey of Family Growth, public-use data files. Use is subject to the NCHS Data User Agreement (https://www.cdc.gov/nchs/policy/data-user-agreement.html): the data may be used only for statistical reporting and analysis, and users must not attempt to identify any person or link the data to identifiable data.
>
> pdt-nsfg's own code is under the MIT License, and its documentation (this site included) is under CC BY 4.0. The publisher's files keep the publisher's terms.
>
> ## How to cite
>
> - **The data:** National Center for Health Statistics, National Survey of Family Growth, public-use data files. Name each release you use.
> - **This repository:** pdt-nsfg: documentation and data for the National Survey of Family Growth, PublicDataToolkit, *year*, version *commit or data release*, https://github.com/AllenDowney/pdt-nsfg. Give the version you used, so your results can be reproduced.
>
> ## Reporting an error
>
> - **An error in NCHS's documentation** (a wrong label, a missing code): open an issue at <https://github.com/AllenDowney/pdt-nsfg/issues> with where you found it. pdt-nsfg will record a correction with the evidence, and say whether it was reported to NCHS.
> - **An error in pdt-nsfg** (a wrong link between releases, a code classified wrongly, a variable left out): open an issue at the same place.
