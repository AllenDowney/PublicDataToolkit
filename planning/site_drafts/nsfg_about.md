<!-- Draft of the pdt-nsfg About page (Task 80, page 2). The brief comes first; the draft follows it.
Generic text will go into lib/pdt/site.py about(); NSFG-specific text into pdt-nsfg's dataset.yaml or README. -->

# Brief: the About page

1. **The reader.** A researcher who has seen the home page and is considering pdt-nsfg for real work, or a colleague or reviewer of their paper who asks "where did this come from?". They know the NSFG, not the toolkit.
2. **Their problem.** "Can I rely on this, and what do I owe if I use it?" They need to know who made it and how, what's copied from NCHS and what isn't, how it's checked, and the terms and citation.
3. **After reading, they can** decide whether to trust pdt-nsfg for their work, cite it and the NSFG correctly, and report an error to the right place.
4. **Order.** Who made it and why → where each fact comes from → how it's checked → how it relates to NCHS → corrections → the NSFG's cycles and releases → terms → how to cite → reporting errors → the toolkit and other datasets.
5. **Facts the draft may use:**
   - Author Allen Downey; built with Claude, an AI model from Anthropic (the records name "Claude" as the author of hand judgments).
   - Built for MarriageNSFG (public repository).
   - Fact origins counted in `metadata/`: publisher 1,375; rule 1,098; data_file 499; hand 479 (all by Claude).
   - Question text only for 2017–2019 and 2022–2023; 1982 to 2015–2017 come from NCHS's SAS setup programs (README).
   - `pdt check`: schema; coverage (C3); missing codes against the data (C4); availability (C5); conversion round trips checked cell by cell.
   - 48 corrections on 22 variables; verified vs inferred.
   - Terms from dataset.yaml; MIT and CC BY 4.0.
   - NCHS's naming of cycles and releases (data collection history page).
   - 18 public dataset repositories built with the toolkit.
6. **Leave out or move.** "Three forms of the same records" moves to Using. Internal terms decisions (`data: ship`, `llm_processing`) are replaced by plain statements. "What it isn't" is replaced by the reasons, not repeated claims.
7. **Words to avoid.** Metadata → documentation or records; provenance/origin → where it came from; `hand` → a judgment by a named person or model; JSON pointers; standard section numbers.
8. **Guidelines.** 1, 2, 3, 6, 8.

**Questions for Allen** are marked ⟨?⟩ in the draft.

---

# About pdt-nsfg

This page is for anyone deciding whether to rely on pdt-nsfg: who made it, where its information comes from, how it's checked, and what you need to do to use and cite it.

## Who made it, and why

pdt-nsfg was made by Allen Downey for [MarriageNSFG](https://github.com/AllenDowney/MarriageNSFG), a project that harmonizes NSFG data across releases and analyzes US marriage patterns, and which had its own code for reading ten NSFG releases. It covers the variables that project uses. It was built with Claude, an AI model made by Anthropic, which wrote much of the code and the records under Allen's direction. ⟨? Is this how you want the AI's role described, and should it be this prominent?⟩

It is one of 18 dataset repositories built with [PublicDataToolkit](https://github.com/AllenDowney/PublicDataToolkit), which gives each the same structure, so code written for one works with the others.

## Where each piece of information comes from

Every fact in pdt-nsfg is labeled with where it came from, and each variable's page shows the label next to the fact. There are four sources:

| Source | What it means | How many |
|---|---|---|
| NCHS's documentation | Copied from NCHS's codebooks, questionnaires or setup programs, word for word | 1,375 |
| The data files | Counted or read from NCHS's data files, such as which releases have a variable | 499 |
| A rule | Decided by a written rule, applied the same way everywhere, such as treating a code labeled "REFUSED" as a refusal | 1,098 |
| A judgment | Decided case by case, with the name of whoever decided | 479, all by Claude |

⟨? Have any of Claude's 479 judgments been reviewed by a person? If some have, the page should say which; if none, it should say that.⟩

The documentation differs across releases. For 2017–2019 and 2022–2023, pdt-nsfg read NCHS's codebooks and questionnaires, so it has the question text. For 1982 to 2015–2017 it read NCHS's SAS setup programs, which give variable and value labels but no question text.

## How it's checked

Every change is checked by `pdt check`, which confirms that:

- every variable in the data has a record, and every record matches a variable in the data;
- every missing-value code in the data is documented, and the releases each variable is listed in match the data;
- the records follow the same structure as every other PublicDataToolkit repository;
- the converted data reproduce NCHS's files exactly, cell by cell, so the conversion loses nothing.

These checks show that pdt-nsfg is consistent with NCHS's files. They don't show that every judgment is right, which is why judgments are labeled and corrections carry their evidence.

## Relationship to NCHS

pdt-nsfg is not a product of NCHS, and NCHS has not reviewed or endorsed it. Where the two disagree, NCHS's documentation is the source: pdt-nsfg keeps NCHS's original text and records any correction separately, with its evidence.

## Corrections

*(The list of corrections, as now generated, by problem, with the affected variables and whether each is verified or inferred.)*

## The NSFG's cycles and releases

The first six NSFG surveys (1973–2002) are called cycles. Beginning in 2006, NCHS collected data continuously, and data from 2006 on are identified by the years they cover, not by a cycle number. pdt-nsfg has Cycles 3 to 6 (1982, 1988, 1995 and 2002) and the releases 2006–2010, 2011–2013, 2013–2015, 2015–2017, 2017–2019 and 2022–2023. NCHS's [data collection history](https://www.cdc.gov/nchs/nsfg/documentation/data-collection.html) explains the change.

## Terms of use

NSFG data are subject to the [NCHS Data User Agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html). The data may be used only for statistical reporting and analysis, and users must not attempt to identify anyone or link the data to identifiable information. The agreement places no limits on sharing the public-use files, and NCHS's documentation is a US government work in the public domain, so pdt-nsfg can share both its documentation and the converted data.

Anything built from pdt-nsfg's data must carry this notice:

> Source: National Center for Health Statistics, National Survey of Family Growth, public-use data files. Use is subject to the NCHS Data User Agreement (https://www.cdc.gov/nchs/policy/data-user-agreement.html): the data may be used only for statistical reporting and analysis, and users must not attempt to identify any person or link the data to identifiable data.

pdt-nsfg's own code is under the MIT License, and its documentation (this site included) is under CC BY 4.0.

## How to cite

- **The data:** National Center for Health Statistics, National Survey of Family Growth, *release*, public-use data files. Name each release you use.
- **pdt-nsfg:** Allen Downey, pdt-nsfg: documentation and data for the National Survey of Family Growth, https://github.com/AllenDowney/pdt-nsfg. ⟨? Is this the citation form you want?⟩

## Reporting an error

- **An error in NCHS's documentation** (a wrong label, a missing code): open an issue at https://github.com/AllenDowney/pdt-nsfg/issues with where you found it. pdt-nsfg will record a correction with the evidence, and say whether it was reported to NCHS.
- **An error in pdt-nsfg** (a wrong link between releases, a code classified wrongly, a variable left out): open an issue at the same place.
