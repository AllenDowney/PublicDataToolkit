# Rewriting the dataset sites: purpose, motivation and use

A plan to rewrite the pages of the dataset sites so that each one explains itself, starting with the NSFG site (<https://allendowney.github.io/pdt-nsfg/>) and collecting guidelines that we then apply to the other sites. This document is for review: comments on the personas, the per-page questions and the process are welcome.

## Background

[PublicDataToolkit](https://github.com/AllenDowney/PublicDataToolkit) is a set of instructions, agent skills, templates and a small shared library. Together they turn a public dataset into a well-documented repository. It addresses problems that most widely used public datasets share:

- the documentation lives in PDF and HTML codebooks;
- missing-value conventions vary and carry information;
- variables are renamed, reworded and recoded between releases;
- the documentation has errors, and the corrections live in people's notebooks.

As a result, everyone who uses a dataset writes their own loading and cleaning code, and most of that code repeats work someone else has already done.

Each dataset repository (`pdt-<dataset>`) holds:

- **Metadata records** for every variable in every release: label, question text, codes with missing values typed (don't know, refused, not asked, and so on), and availability by cycle. Each fact says where it came from: the publisher's documentation, the data file, a rule, or a person.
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

A reader who arrives from a search result on a variable page sees a label, codes, missing types and an availability table, with no hint that the same variable is linked across ten cycles, that its missing codes are typed so they can be dropped or kept in one step, or that the data can be loaded already harmonized. The home page opens with the publisher, the terms and a citation, not with what the site does for the reader.

## Who we are writing for

| Persona | Where they are now | What they need from the site |
|---|---|---|
| **The existing user** | Uses NSFG data now, with their own scripts: fixed-width readers per cycle, recodes copied from codebooks, harmonization across cycles done by hand, then the analysis. (Example: MarriageNSFG, which reads 10 cycles of female and male respondent files.) | Why to replace their cleaning and loading code with pdt-nsfg; what they keep and what they give up; how to check that pdt-nsfg gives the same numbers their code does; how to switch one variable or one cycle at a time. |
| **The new user** | Has a research question and has heard of the NSFG, but hasn't downloaded it. | Whether the NSFG can answer the question; which variables, in which cycles; how to get a clean extract without learning each cycle's file layout. |
| **The agent user** | Works with an LLM coding assistant that reads the agent views. | What the agent can rely on (verbatim source facts, typed missing codes, complete vs approximate results), and how to point the agent at the site. |

The existing user is the primary persona for the first pass. They have the most to gain and the most reason to be skeptical, and their questions are the hardest to answer.

## What every page must do

Each page should make three things clear in its first screen:

1. **What this page is.** In plain words, not in the site's vocabulary: "everything known about how the question on current marital status was asked and coded in each cycle", not "lineage".
2. **Why it's useful.** What the reader can do with it that they couldn't easily do from the publisher's codebooks.
3. **How to use it.** The next step: a code snippet that loads this variable, a link to the release's data, the related pages.

The facts stay; they move below the explanation, and the explanation points into them.

## Pages to review, in order

| # | Page | Example | Questions to start with |
|---|---|---|---|
| 1 | Home | `index.html` | What does this site do for me? Why not just use the NCHS files? Where do I start? |
| 2 | About | `about.html` | Who made this and why? Can I trust it? How does it relate to NCHS? What are the terms? |
| 3 | Using | `using.html` | How do I get the data? How do I load an extract in Python (or R)? How do I replace my own loading code? |
| 4 | Variable, one release | a male-file variable | What was asked, of whom, and how is it coded? How do I load it? |
| 5 | Variable, linked across cycles | a marital-status variable | How did the question and codes change across cycles? What did pdt-nsfg harmonize, and what is left to me? |
| 6 | Release | `releases/2022-2023-female.html` | What's in this release? How does it differ from my copy of the file? |
| 7 | Changes between releases | `changes/2017-2019--2022-2023.html` | What changed, and does it affect my analysis? |

The variable pages come early because most readers arrive there from search.

## How we'll work

For each page:

1. Start with the page as it is now.
2. Allen reads it as one of the personas and asks questions.
3. Claude answers the questions, with evidence from the repository and the code that generates the page.
4. Together we revise the text so the page answers those questions for the reader.
5. We write down any rule that applies beyond this page as a guideline (below).

The rewritten text goes into the page generator (the toolkit's site builder) or into the dataset repository's own prose, whichever holds it. A paragraph that is true of every dataset belongs in the generator; one that is specific to the NSFG (the cycle structure, the female and male files) belongs in the repository. Generated facts stay generated; we don't hand-edit HTML.

## Guidelines collected so far

To be filled in as we go. Each guideline gets a short rule, the page that prompted it, and an example.

## After the NSFG

When the NSFG pages are done, we apply the guidelines to the other dataset sites. The generator changes carry over automatically; each site's dataset-specific prose (its README, the About page's notes, the home page's introduction) is rewritten by the same guidelines, one site at a time, with GSS and ANES next.

## Out of scope

- New facts or new variables. This is about explaining what is already there.
- Analysis advice. The sites still make no analysis decisions; they can show how to load and select data, not which cases or weights to use.
- The toolkit's own site. It can follow the same guidelines later.
