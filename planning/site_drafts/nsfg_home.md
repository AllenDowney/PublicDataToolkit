<!-- The pdt-nsfg home page (Task 80, page 1) as generated, converted from docs/index.html.
Agreed 2026-11-22 after two reviews. Generic text is in lib/pdt/site.py home(); NSFG-specific text
(short_title, publisher.short_name, scope, description, short_label) is in pdt-nsfg's dataset.yaml. -->

# National Survey of Family Growth

Working with NSFG data across releases takes a lot of repetitive work: finding the right files, looking up what each code means, telling missing values from real answers, and figuring out how questions changed from one release to the next. Researchers often write their own code for this, or adapt code written for earlier projects, and then maintain it as new releases come out.

**pdt-nsfg does that work once, in the open.** It reads NSFG data from 1982 to 2023 into the same form for every release, and documents each variable's question, response codes and history across releases, with each fact traced to NCHS's documentation or data files. You can look up a variable, see how it changed, and make an extract, as a CSV file for Python, R or anything else, with a single command, instead of reconstructing all of this yourself.

**The current collection is a subset of the NSFG:** between 11 and 39 variables in each file, mostly about marriage, divorce and childbearing, selected for one research project. More variables can be added.

**Research decisions stay with you.** pdt-nsfg keeps NCHS's original response codes, labels the different kinds of missing data (such as “don’t know”, “refused” and “inapplicable”), and records what changed between releases. That helps you judge whether variables from different releases are comparable, but it doesn't assume they are, and it doesn't harmonize them or choose recodes, weights or cases for you.

The documentation is generated from structured records, with each claim traced to its source and corrections kept separate from NCHS's original documentation.

The National Survey of Family Growth (NSFG) is a survey of US women and men about marriage, divorce, pregnancy, contraception and family life, conducted by the National Center for Health Statistics (NCHS).

## Start here

- **Find a variable** by name, label or question text: *\[search box\]*
- **[Get the data](file:///home/downey/pdt-nsfg/docs/using.html#data):** download it from NCHS, convert it, and make an extract with missing values handled the way you choose.
- **[Compare releases](#changes):** see what was added, removed or changed between one release and the next.
- **[Using this site](file:///home/downey/pdt-nsfg/docs/using.html):** how to read the pages, and how to use them from code.

## Releases

Each data file has a page listing the variables documented for it. How the releases are named is explained on the [About](file:///home/downey/pdt-nsfg/docs/about.html#releases) page.

- **2022-2023:** [female respondents](file:///home/downey/pdt-nsfg/docs/releases/2022-2023-female.html), [male respondents](file:///home/downey/pdt-nsfg/docs/releases/2022-2023-male.html), [pregnancies reported by female respondents](file:///home/downey/pdt-nsfg/docs/releases/2022-2023-pregnancy.html)
- **2017-2019:** [female respondents](file:///home/downey/pdt-nsfg/docs/releases/2017-2019-female.html), [male respondents](file:///home/downey/pdt-nsfg/docs/releases/2017-2019-male.html), [pregnancies reported by female respondents](file:///home/downey/pdt-nsfg/docs/releases/2017-2019-pregnancy.html)
- **2015-2017:** [female respondents](file:///home/downey/pdt-nsfg/docs/releases/2015-2017-female.html), [male respondents](file:///home/downey/pdt-nsfg/docs/releases/2015-2017-male.html)
- **2013-2015:** [female respondents](file:///home/downey/pdt-nsfg/docs/releases/2013-2015-female.html), [male respondents](file:///home/downey/pdt-nsfg/docs/releases/2013-2015-male.html)
- **2011-2013:** [female respondents](file:///home/downey/pdt-nsfg/docs/releases/2011-2013-female.html), [male respondents](file:///home/downey/pdt-nsfg/docs/releases/2011-2013-male.html)
- **2006-2010:** [female respondents](file:///home/downey/pdt-nsfg/docs/releases/2006-2010-female.html), [male respondents](file:///home/downey/pdt-nsfg/docs/releases/2006-2010-male.html)
- **2002 (Cycle 6):** [female respondents](file:///home/downey/pdt-nsfg/docs/releases/2002-female.html), [male respondents](file:///home/downey/pdt-nsfg/docs/releases/2002-male.html)
- **1995 (Cycle 5):** [female respondents](file:///home/downey/pdt-nsfg/docs/releases/1995-female.html)
- **1988 (Cycle 4):** [female respondents](file:///home/downey/pdt-nsfg/docs/releases/1988-female.html)
- **1982 (Cycle 3):** [female respondents](file:///home/downey/pdt-nsfg/docs/releases/1982-female.html)

## Changes between releases

Each page lists the variables added, removed or changed between two releases, and describes changes to their labels, questions, response codes or who was eligible to be asked.

[1982 → 1988](file:///home/downey/pdt-nsfg/docs/changes/1982--1988.html) · [1988 → 1995](file:///home/downey/pdt-nsfg/docs/changes/1988--1995.html) · [1995 → 2002](file:///home/downey/pdt-nsfg/docs/changes/1995--2002.html) · [2002 → 2006-2010](file:///home/downey/pdt-nsfg/docs/changes/2002--2006-2010.html) · [2006-2010 → 2011-2013](file:///home/downey/pdt-nsfg/docs/changes/2006-2010--2011-2013.html) · [2011-2013 → 2013-2015](file:///home/downey/pdt-nsfg/docs/changes/2011-2013--2013-2015.html) · [2013-2015 → 2015-2017](file:///home/downey/pdt-nsfg/docs/changes/2013-2015--2015-2017.html) · [2015-2017 → 2017-2019](file:///home/downey/pdt-nsfg/docs/changes/2015-2017--2017-2019.html) · [2017-2019 → 2022-2023](file:///home/downey/pdt-nsfg/docs/changes/2017-2019--2022-2023.html)

## Corrections to NCHS's documentation

Where NCHS's documentation appears wrong or incomplete, pdt-nsfg records a correction while preserving the original. Each affected variable's page shows the correction and its evidence, and says whether it is confirmed by a source or represents pdt-nsfg's best reading. 22 variables have corrections; the [About](file:///home/downey/pdt-nsfg/docs/about.html#corrections) page lists them.

## Source and terms

The data and documentation come from [National Center for Health Statistics (NCHS), CDC](https://www.cdc.gov/nchs/nsfg/). pdt-nsfg is not a product of NCHS, and NCHS has not reviewed or endorsed it. Use of the data is subject to [NCHS's terms](https://www.cdc.gov/nchs/policy/data-user-agreement.html); the [About](file:///home/downey/pdt-nsfg/docs/about.html#terms) page says what they require. Citation: National Center for Health Statistics, National Survey of Family Growth, 2022-2023 and 2017-2019.
