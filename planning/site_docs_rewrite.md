# Rewriting the dataset sites: purpose, motivation and use

A plan to rewrite the pages of the dataset sites so that each one explains itself, starting with the NSFG site (<https://allendowney.github.io/pdt-nsfg/>) and collecting guidelines that we then apply to the other sites. This document is for review: comments on the personas, the per-page questions and the process are welcome. It was revised after a first review; the changes are listed at the end.

## Background

[PublicDataToolkit](https://github.com/AllenDowney/PublicDataToolkit) is a set of instructions, agent skills, templates and a small shared library. Together they turn a public dataset into a well-documented repository. It addresses problems that most widely used public datasets share:

- the documentation lives in PDF and HTML codebooks;
- missing-value conventions vary and carry information;
- variables are renamed, reworded and recoded between releases;
- the documentation has errors, and the corrections live in people's notebooks.

As a result, everyone who uses a dataset writes their own loading and cleaning code, and most of that code repeats work someone else has already done.

Each dataset repository (`pdt-<dataset>`) holds:

- **Metadata records** for every variable in every release: label, question text, codes with missing values typed (don't know, refused, not asked, and so on), and availability by release. Each fact says where it came from: the publisher's documentation, the data file, a rule, or a person.
- **Corrections** to the publisher's documentation, kept as separate records with evidence.
- **Links between releases** that say when a variable was renamed, reworded or recoded. Lineages tie a variable together across releases.
- **The data, or a way to get it.** When the publisher's terms allow it, the data is a release in a common format: Parquet, with each value and its missing code in separate columns, verified to round-trip to the publisher's file. When they don't, the repository has a script that downloads it from the publisher.
- **Three views of the same records:** a website for people, Python access and exported files for code, and compact views an LLM agent can search, with results labeled complete or approximate.

A shared standard ([`STANDARD.md`](../STANDARD.md)) defines what a finished repository contains, and `pdt check` verifies it. So code and agents that work with one dataset repository work with all of them.

Eighteen dataset repositories are public now, including the GSS, ANES, NSFG, NHIS, BRFSS, NHANES, MEPS, NSDUH, ATUS and PISA. The NSFG repository (pdt-nsfg) covers 10 releases, from 1982 to 2022–2023, with every variable that one existing research project, MarriageNSFG, uses. That makes it the natural place to start. Its user already has hand-written loading and harmonizing code, so we can ask directly what would make them switch.

The project's proposal is [`PROPOSAL.md`](../PROPOSAL.md).

## The problem

Each dataset site is generated from the dataset's repository: a home page, About and Using pages, a page per release, a page per pair of adjacent releases, and a page per variable. The pages are accurate, but they are lists of facts. They don't say:

- what the page is for,
- why a reader would want it, or
- what to do with it next.

A reader who arrives from a search result on a variable page sees a label, codes, missing types and an availability table. Nothing tells them that the variable is linked to its counterparts in other releases, that its missing codes are typed so each kind can be kept or dropped in one step, or that every release can be loaded in the same form. The home page opens with the publisher, the terms and a citation, not with what the site does for the reader.

## What pdt-nsfg replaces, and what it doesn't

The pages have to be precise about this boundary. Linking a variable across releases is not the same as harmonizing it into one analysis variable, and pdt-nsfg doesn't do the second.

| | |
|---|---|
| **pdt-nsfg does** | Reads every release's public-use files into one common format, keeping the publisher's codes; classifies each missing code by type; records each variable's question text, universe and codes per release, with sources; links variables across releases and says what changed (name, wording, codes, universe); lists corrections to the documentation; provides extracts and metadata in code. |
| **It helps with** | Deciding whether a variable from one release can be compared with one from another, and finding what has to be harmonized. |
| **It doesn't do** | Make variables from different releases equivalent; choose recodes for an analysis; choose weights; decide which cases belong in an analysis. |

This tells an existing user what they can stop maintaining (file layouts, readers, missing-code lists copied from codebooks, tracking renames) and what stays theirs (the analytical choices their code makes). Their scripts aren't wrong or obsolete; they hold decisions that pdt-nsfg deliberately doesn't make.

## The test: replacing part of a working script

The rewrite is organized around one concrete task, not just a pass through the pages:

> A researcher has a working script that loads several variables from several NSFG releases, recodes missing values and combines the results. Can they use pdt-nsfg to replace the parts of that script that repeat the publisher's documentation and file handling, and check that the results agree with their existing workflow?

We'll run it on MarriageNSFG, whose variables pdt-nsfg already covers, and compare:

- the variables and cases selected;
- the valid values and the treatment of missing values;
- the counts and distributions that result;
- any differences that remain, and why.

The goal is to show exactly which parts pdt-nsfg replaces safely, not that it replaces everything. What we learn becomes the "Switching from your own code" section of the Using page, and the pages are judged by whether they would have led the researcher through it.

## Who we are writing for

| Persona | Where they are now | What they need from the site |
|---|---|---|
| **The existing user** (primary) | Uses NSFG data now, with their own scripts: fixed-width readers per release, recodes copied from codebooks, harmonization across releases done by hand, then the analysis. (Example: MarriageNSFG, which reads 10 releases of female and male respondent files.) | Why to replace their cleaning and loading code with pdt-nsfg; what they keep and what they give up; how to check that pdt-nsfg gives the same numbers their code does; how to switch one variable or one release at a time. |
| **The new user** | Has a research question and has heard of the NSFG, but hasn't downloaded it. | Whether the NSFG can answer the question; which variables, in which releases; how to get a clean extract without learning each release's file layout. |

**The agent user** (someone working with an LLM coding assistant that reads the agent views) is a cross-cutting check, not a third pass. Their needs are met by the structured records, provenance and the complete/approximate labels. The human pages should explain those features without becoming a manual for agents. After each page is rewritten, we ask one question: would anything in the new prose lead an agent to claim more than the records establish?

## What every page must do

Each page should make three things clear in its first screen:

1. **What this page is.** In plain words, not in the site's vocabulary: "everything known about how the question on current marital status was asked and coded in each release", not "lineage".
2. **Why it's useful.** What the reader can do with it that they couldn't easily do from the publisher's codebooks.
3. **How to use it.** The next step: a code snippet that loads this variable, a link to the release's data, the related pages.

The facts stay; they move below the explanation, and the explanation points into them.

**The explanation must never be more certain than the records.** If a link between releases is inferred, a correction is uncertain, or two variables haven't been shown to be equivalent, the prose says so. This matters most where a model helps write the text.

## Pages to review, in order

| # | Page | Example | After reading it, the reader can… | Questions to start with |
|---|---|---|---|---|
| 1 | Home | `index.html` | decide whether pdt-nsfg is useful to them, and find a starting point | What does this site do for me? Why not just use the NCHS files? Where do I start? |
| 2 | About | `about.html` | understand provenance, corrections, authorship, terms and the NSFG's naming of cycles and releases | Who made this and why? Can I trust it? How does it relate to NCHS? |
| 3 | Using | `using.html` | download data, extract variables, and move existing code over | How do I get the data? How do I load an extract? How do I replace my own loading code? |
| 4 | Variable, one release | a male-file variable | understand the variable and load it correctly | What was asked, of whom, and how is it coded? How do I load it? |
| 5 | Variable, linked across releases | a marital-status variable | tell what changed and whether the versions are comparable | How did the question and codes change? What is left to me? |
| 6 | Release | `releases/2022-2023-female.html` | understand which files and variables are included | What's in this release? How does it differ from my copy of the file? |
| 7 | Changes between releases | `changes/2017-2019--2022-2023.html` | find the changes that might affect their work | What changed, and does it affect my analysis? |

The variable pages come early because most readers arrive there from search.

Starting points for three of the pages:

- **Home.** Lead with what the site does for the reader, for example: *"Explore and use NSFG data across releases. Find variables by name, label or question text. See how questions and codes change between releases, tell valid answers from the different kinds of missing values, and download data in a common format. Every fact is linked to its source, and corrections to the publisher's documentation are shown separately."* Then three starting points: find a variable, get the data, compare releases. The wording mustn't suggest that this is an NCHS product or that it makes analytical decisions.
- **Variable pages.** The first screen answers five questions: what the variable measures; who was asked, and in which releases; the question wording and answer codes; what changed between releases; and how to get its data. Add a short summary of the variable's history, *generated from the metadata* and not written separately by a model, for example: "This variable appears in seven releases. Its name stayed the same; its label changed before 2002. The 1982 release used a different missing-value code." The tables below are the evidence for the summary.
- **Using.** A "Switching from your own code" section: what pdt-nsfg takes care of, what remains the researcher's, how to compare pdt-nsfg's output with an existing script, and how to move over one variable or release at a time. It comes from the test above.

## NSFG terminology: cycles and releases

NCHS uses "cycle" only for the six periodic surveys of 1973–2002. Its [data collection history](https://www.cdc.gov/nchs/nsfg/documentation/data-collection.html) says: "NSFG conducted 6 periodic Cycles from 1973 to 2002 and then shifted to a continuous survey design in 2006." After that, NCHS names data by years:

| Period | NCHS's terms |
|---|---|
| 1973–2002 | Cycles 1–6, "periodic" surveys |
| 2006–2010 | "2006–2010 NSFG"; "continuous fieldwork design" |
| 2011–2019 | "four sets of two-year public-use data files": 2011–2013, 2013–2015, 2015–2017 and 2017–2019 NSFG |
| 2022–2029 | a "continuous survey data collection design"; "the first of four planned two-year data releases from this 2022–2029 data collection period" is the 2022–2023 NSFG |

None of the NCHS pages we read numbers anything after Cycle 6. **pdt-nsfg currently does:** its records and pages call 2006–2010 to 2022–2023 cycles 7 to 12 (for example, "NSFG 2022-2023 (cycle 12) public-use files"), and they call the waves "cycles" throughout. That's a fact we made up, and the rewrite fixes it.

The terms for the site:

| Term | Use |
|---|---|
| **Cycle** | Only for Cycles 1–6, as in "NSFG Cycle 6 (2002)" |
| **Release** | A set of public-use files and documentation, as in "the 2011–2013 release" or "the 2022–2023 release"; the unit the repository is organized by |
| **Data collection period** | NCHS's term for the span a continuous design covers, such as 2022–2029; used only where it's needed |

The About page explains this once: *"The first six NSFG surveys (1973–2002) are called cycles. Beginning in 2006, the NSFG collected data continuously, and data from 2006 on are identified by the years they cover and the public-use release, not by a cycle number."*

The rule for the metadata: **no cycle numbers after 2002.** The repository's wave key is now named `cycle`; whether to rename it (to `release`, for example) is a question for the first page session.

## The brief for each page

The first drafts of the NSFG home page failed because they were written from what the repository contains: they described the data and the records, in the toolkit's vocabulary, before saying why anyone should care. The draft that worked came from a brief that said whose problem to lead with, in what order, and what to leave out. The brief matters more than the model that writes. So every page, on this site and the others, starts from a written brief, and the brief goes into the prompt of whoever drafts the page, person or model.

A brief has these parts:

1. **The reader.** Who arrives on this page, from where, and what they already know. Default: a researcher who already uses this dataset with their own loading code.
2. **The reader's problem.** What they are trying to do when they land here, in their words, not ours.
3. **What they should be able to do after reading.** One sentence.
4. **The order.** Usually: the problem, what this page or repository does about it, the scope, what stays with the reader, then where to start. Reference material last.
5. **The facts the draft may use,** each with where it's recorded (dataset.yaml, the records, the generator). The draft claims nothing beyond them; where something is inferred or partial, it says so.
6. **What to leave out or move,** and where it goes instead (About, Using, a variable page).
7. **Words to avoid** until there's a reason to use them, with their plain replacements: metadata → documentation; provenance → where each fact came from; common format → the same form for every release; typed missing codes → the different kinds of missing data, such as "don't know" and "refused"; lineage → the variable across releases.
8. **The guidelines** below, by number.

A draft is checked against its brief before anyone reads it for style: does the first screen answer the reader's problem, in the order given, using only the listed facts?

The NSFG home page's brief, as an example, is the first review's seven points (see [`site_drafts/nsfg_home.md`](site_drafts/nsfg_home.md) for the result): lead with the researcher's problem and the benefit; purpose before implementation; an actionable first screen with four starting points; be precise about what pdt-nsfg does and doesn't do; move reference material out of the way; write for researchers, not toolkit developers; make no unsupported claims.

When the guidelines are applied to the other repositories, this section and the guidelines become an instruction in [`instructions/`](../instructions/), so the agent that builds a dataset repository writes its pages from a brief too.

## How we'll work

For each page:

1. Start with the page as it is now.
2. Write the page's brief (below), including the one thing a reader should be able to do after reading it. The table above has first drafts.
3. Allen reads the page as the existing user and asks questions.
4. Claude answers the questions, with evidence from the repository and the code that generates the page.
5. Together we revise the text so the page answers those questions for the reader.
6. We check the new text against the records (it mustn't be more certain than they are) and against the agent question above.
7. We write down any rule that applies beyond this page as a guideline.

The rewritten text goes into the page generator (the toolkit's site builder) or into the dataset repository's own prose, whichever holds it. A paragraph that is true of every dataset belongs in the generator; one that is specific to the NSFG (its cycles and releases, the female and male files) belongs in the repository. Generated facts stay generated; we don't hand-edit HTML.

## Guidelines collected so far

Each guideline gets a short rule, the page that prompted it, and an example.

1. **Lead with the reader's task.** Every page starts by saying what the reader can learn or do there. Technical terms follow the plain explanation.
2. **Separate documentation from analytical decisions.** The site describes what the publisher recorded, how the repository represents it, and what changed between releases. It doesn't imply that variables are analytically equivalent or say how to use them.
3. **Summaries must be supported by the records.** Generated explanations may summarize the metadata, but they keep its distinctions of provenance, confidence and completeness. They never turn an inferred relationship into an established one.
4. **Use the publisher's names for its own structure.** Don't invent numbering or terms the publisher doesn't use (the NSFG's cycles after 2002). Where the site needs a term of its own, define it once.
5. **Open with the reader's problem, then the benefit.** The home page answers, in order: why would I use this, what can I do here, where do I start. It names the problem the reader already has (home page: the repetitive work of reading each release) before it describes the repository.
6. **One name, and a named audience.** Call the thing by one name (pdt-nsfg), not "this site" and "the repository" as if they were different. Say who it's for before addressing the reader as "you".
7. **State the scope near the top.** If the repository covers part of the dataset, say so in the introduction, so a reader doesn't find out by searching.
8. **Reference material goes last and short.** Release lists, change pages, corrections and terms are links, not tables. Counts appear only where they help a decision.
9. **Prefer facts that stay true.** Leave out what is hard to keep current as the project grows: hand-written counts, review status, the number of repositories. A number appears only if the generator computes it.
10. **No personal names; acknowledge AI plainly.** The sites belong to an open project that invites contributors. Say the repository was generated with AI assistance, following the toolkit's instructions and checks, without naming specific tools, and that AI is what makes this amount of documentation work feasible.

## After the NSFG

When the NSFG pages are done, we apply the guidelines to the other dataset sites. The generator changes carry over automatically; each site's dataset-specific prose (its README, the About page's notes, the home page's introduction) is rewritten by the same guidelines, one site at a time, with GSS and ANES next.

## Out of scope

- New facts or new variables. This is about explaining what is already there, except where the review finds an error, like the cycle numbers.
- Analysis advice. The sites still make no analysis decisions; they can show how to load and select data, not which cases or weights to use.
- The toolkit's own site. It can follow the same guidelines later.

## Changes after the first review

The first review recommended proceeding. It agreed with starting from the existing user and the variable pages, and with splitting general text (generator) from NSFG-specific text (repository). Changes made:

- Added "What pdt-nsfg replaces, and what it doesn't", separating linking from harmonizing, and removed this plan's own claim that data "can be loaded already harmonized".
- Made the existing-user test (replacing part of MarriageNSFG's script and comparing results) the organizing principle.
- Made the agent user a check on each page rather than a persona of its own.
- Added, for each page, what the reader should be able to do after reading it; a home page lead; five questions for variable pages, with a history summary generated from the metadata; and "Switching from your own code" for the Using page.
- Added the rule that the explanation is never more certain than the records, and the first three guidelines.
- Added the NSFG terminology section. The reviewer's account of NCHS's usage was checked against NCHS's pages, quoted above; NCHS's own term is "data collection period", not "survey period". This found an error in pdt-nsfg: it numbers releases after 2002 as cycles 7–12. That led to guideline 4.
