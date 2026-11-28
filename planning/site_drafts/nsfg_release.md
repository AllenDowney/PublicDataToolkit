<!-- Draft of a pdt-nsfg release page (Task 80, page 6): the brief, the current page's problems, then the draft for
2022-2023 female, with the parts that differ for a fixed-width release (1982 female) after it. Every fact below is from
pdt-nsfg's dataset.yaml, sources.yaml, records and converted files as of 2026-11-28.
Built into lib/pdt/site.py release_page() on 2026-11-28. Differences from this draft: release IDs keep the dataset's
spelling (2022-2023); the Changes row reads "What changed from 2017-2019" (a link); a table label that already says
"file" isn't followed by another; "In releases" merges every unconnected release with the same name into one span
(Household Pulse SCRAM: week01–week62, cycle01–cycle09); the release's own release notes are listed with each file's
sources; the extract example picks a categorical variable that isn't the ID, a weight or a design variable. -->

# Brief: a release page

1. **The reader.** An NSFG user who has, or is about to download, one of NCHS's files for a release, and arrives from the home page's list of releases or from a variable page's "Release" link. They know the NSFG; they want to know what pdt-nsfg has for this file.
2. **Their problem.** "Which variables does pdt-nsfg have for this file, and how far back does each go? Which of NCHS's files is it built from, and is that the file I have? How does pdt-nsfg's file differ from NCHS's?"
3. **After reading, they can** list the variables pdt-nsfg has for this file, with how many answered each and in which releases it appears; find NCHS's documentation and data for the release and check that their copy of the data file is the same one; say what pdt-nsfg's converted file keeps and changes; find the weight and design variables; go to the changes from the release before.
4. **Order.** What the page is, with the scope → the facts at a glance (release, rows, other files in the release and how they connect, weight and design variables, changes from the release before and to the next) → the variables → NCHS's files → pdt-nsfg's file compared with NCHS's → revisions, if any.
5. **Facts the draft may use** (all generated):
   - dataset.yaml: the release's label and `short_label`, its tables with label, key and references, `design` (weights, strata, PSU, note), `revisions`, the dataset's `scope`;
   - sources.yaml: each source's title, kind, URL, size, SHA-256, date fetched and note;
   - the records: each variable's name, label, answers (`availability` n), `data_location`, corrections; the key variable's n as the number of rows;
   - the lineages: the releases each variable is in, under which names, and the same name in releases it isn't connected to;
   - the converted file's metadata (the `pdt` key in the Parquet file is written by `make data`; the generator can't count on it, so the page says what `make data` does rather than reading the file).
6. **Leave out or move.** The "releases" column (always this release); the "Scale" column (`yes_no` is internal, and it's on the variable page); source IDs (`nsfg-female-codebook`) → titles with links; the checksums of documentation converted to text (they are of pdt-nsfg's text, not of NCHS's PDF, so a reader can't use them).
7. **Words to avoid.** Table → file ("the female respondent file"), except where NCHS says table; key → "identifies each row"; references → "connects to"; sources → NCHS's files; common format → pdt-nsfg's converted file; slice → the variables pdt-nsfg covers.
8. **Guidelines.** 1, 4, 6, 7, 8, 9, 10.

## What's wrong with the current page

| Question the reader has | The current page |
|---|---|
| What is this page? | Title "2022-2023 / female", then "NSFG 2022-2023 public-use files". No opening sentence; no scope, so 40 variables could look like the whole file. |
| Is this my file? | "Sources: nsfg-female-codebook, nsfg-female-sas, …" — nine IDs (all three files' sources), no links, no sizes or checksums. |
| How do the files connect? | "Key CaseID", "Referred to by pregnancy: CaseID": terms from databases, no sentence. |
| Which weight do I use? | Not on the page; the release's `design` isn't shown. |
| How far back does a variable go? | A "releases" column that always says "2022-2023". |
| What's different in pdt-nsfg's file? | Nothing; the reader has to find the Using page. |
| What changed from the release before? | No link to the changes page. |

---

# 2022–2023: female respondents

**NSFG 2022–2023 public-use files**

The variables pdt-nsfg has for NCHS's 2022–2023 female respondent file, the NCHS files they come from, and how pdt-nsfg's converted file compares with NCHS's. pdt-nsfg covers selected variables, mostly about marriage, divorce and childbearing, so NCHS's file has many more than are listed here.

| | |
|---|---|
| **Release** | 2022–2023, one of three files: female respondents (this page), [male respondents](2022-2023-male.html), [pregnancies reported by female respondents](2022-2023-pregnancy.html) |
| **Rows** | 5,586 respondents, one row each, identified by `CaseID` |
| **Connects to** | The [pregnancy file](2022-2023-pregnancy.html), one row per pregnancy, has `CaseID` too: each pregnancy belongs to the woman with the same `CaseID` here. |
| **Weight and design** | Weight [`WGT2022_2023`](../variables/female/WGT2022_2023.html); variance strata [`VEST`](../variables/female/VEST.html) and clusters [`VECL`](../variables/female/VECL.html). The same names in all three files. NCHS's [variance estimation examples](https://www.cdc.gov/nchs/data/nsfg/varest/2022-2023-NSFG-VarEst-all.pdf). |
| **Changes** | [From 2017–2019 to 2022–2023](../changes/2017-2019--2022-2023.html). 2022–2023 is the latest release in pdt-nsfg. |
| **Corrections** | None to the documentation of this file. |

## Variables

| Name | Label | Answers | In releases |
|---|---|---|---|
| [CaseID](../variables/female/CaseID.html) | Respondent ID number | 5,586 | 1982 to 2022–2023 (10) |
| [WGT2022_2023](../variables/female/WGT2022_2023.html) | Final weight for the 2022-2023 NSFG | 5,586 | only this one |
| [VEST](../variables/female/VEST.html) | Randomized version of Variance Estimation Stratum | 5,586 | only this one |
| … | | | |
| [HIEDUC](../variables/female/HIEDUC.html) | Highest completed year of school or highest degree received (bottom-coded) | 5,586 | 1995 to 2022–2023 (8) |
| [MARSTAT](../variables/female/MARSTAT.html) | AD-7b R's marital or cohabiting status | 5,577 | 2017–2019 to 2022–2023 (2); the same name in 1995, not connected |
| [LMARSTAT](../variables/female/LMARSTAT.html) | AD-7c R's legal marital status relative to opposite-sex spouses | 3,468 | only this one |
| [FMARITAL](../variables/female/FMARITAL.html) | Formal (legal) marital status relative to opposite-sex spouses | 5,586 | 1982 to 2022–2023 (10) |
| … | | | |
| [agebaby1](../variables/female/agebaby1.html) | R's age at first live birth | 2,752 | 1982 to 2022–2023 (10), as AGEBABY1 before |
| … | | | |

(40 rows, in NCHS's order.) Answers are NCHS's counts of valid answers, from the codebook; the rest of the 5,586 have a missing-value code. "In releases" counts the releases in pdt-nsfg, so "only this one" can mean NCHS has the variable, or one like it, in releases pdt-nsfg doesn't cover it in.

## NCHS's files

| File | From NCHS | Size | SHA-256 | Fetched |
|---|---|---|---|---|
| Data | [NSFG-2022-2023-FemRespPUFData.sas7bdat](https://ftp.cdc.gov/pub/Health_Statistics/NCHS/NSFG/NSFG-2022-2023-FemRespPUFData.sas7bdat) (SAS) | 86,384,640 bytes | `a4666d3e…a343315` | 2024-12-11 |
| Codebook | [2022–2023 Female Respondent codebook](https://www.cdc.gov/nchs/data/nsfg/codebooks/2022-2023-NSFG-FemRespPUFCodebook.pdf) (PDF) | | | 2026-09-20 |
| Questionnaire | [2022–2023 Female Questionnaire, CAPI-lite](https://www.cdc.gov/nchs/data/nsfg/capilite/2022-2023-NSFG-Capilite-FemaleQuestionnaire.pdf) (PDF) | | | 2026-11-19 |
| Release notes | [Summary of questionnaire changes since 2017–2019](https://www.cdc.gov/nchs/data/nsfg/quexnotes/2022-2023-NSFG-QuexChangeSummary-Since2017-2019.pdf) (PDF) | | | 2026-11-19 |

If your copy of the data file has the same size and SHA-256 (`sha256sum` on Linux, `shasum -a 256` on macOS; the full value is in `sources.yaml`), it's the file pdt-nsfg was built from. `make download` checks each file it fetches against this checksum and says so if NCHS's file has changed.

## pdt-nsfg's file and NCHS's

`make data` writes `data/processed/nsfg-2022-2023-female.parquet` from NCHS's data file (see [Using pdt-nsfg](../using.html#get-the-data)). Compared with NCHS's file:

- **The same rows,** in the same order.
- **Only the 40 variables above,** under NCHS's names, spelled as the data file spells them (`CaseID`, `agebaby1`).
- **The same values.** Each value is checked against NCHS's file, cell by cell, when the file is written.
- **Missing-value codes in their own column.** Where a variable has missing-value codes, the codes are in a column beside it (`LMARSTAT__code`) and the variable's column is empty there, so a code is never read as an answer.

To get one or more of these variables as a CSV file:

```
python scripts/extract.py --release 2022-2023 --table female \
    --vars CaseID,FMARITAL,WGT2022_2023 --out extract.csv
```

---

## The same page for a fixed-width release (1982, female)

Only what differs:

- **Title:** "1982 (Cycle 3): female respondents", from `short_label`.
- **Release:** "1982, one file: female respondents (this page)".
- **Weight and design:** "Weight [`FINALWT`](…). pdt-nsfg doesn't have this release's variance strata and clusters." (The note in dataset.yaml says "the weight MarriageNSFG reads" and "this slice"; see the notes below.)
- **Changes:** "To [1988](../changes/1982--1988.html). 1982 is the earliest release in pdt-nsfg."
- **Corrections:** "7 variables have corrections to NCHS's documentation (marked *corrected* below), all of the same kind: a blank field in the data, which NCHS's setup program doesn't label, is read as inapplicable. These are pdt-nsfg's reading, not confirmed by NCHS; an extract lists them when it uses them."
- **Variables** gain a Columns column: "Columns are where each variable sits in NCHS's fixed-width data file, counting from 1, as NCHS's setup program gives them."
- **NCHS's files:** the data file `1982NSFGData.dat` (fixed-width text, 32,648,974 bytes) and the SAS setup program `1982FemRespSetup.sas`, which says where each variable is and what its codes mean. The data file's note: "Holds several record types; respondents are rec_type 0 (columns 1499-1500), as the setup program reads it."
- **pdt-nsfg's file:** "The respondents' rows (record type 0), in the same order", instead of "the same rows".

---

## Notes for the generator and for pdt-nsfg

- **Generic (lib/pdt/site.py `release_page`):**
  - The opening sentence, with `scope` when set; the title uses `short_label` when set.
  - The facts table: the release's other tables (links); rows from the key variable's `availability` n, when there is one; "Connects to" and "Connected from" as sentences, from `references`; "Weight and design" from `design`, linking each variable that has a page, with the note's URL as a link; the changes pages before and after; corrections in this table, counted, with their confidence.
  - The variables table: Name (with *corrected*), Label, Answers (when any record has n), Columns (when any record has `data_location`), "In releases" from the variable's lineage (first to last, the count, and earlier names when renamed). The "releases" and "Scale" columns go.
  - "NCHS's files": the release's sources for this table, in the order data, codebook, questionnaire, release notes; size, checksum and date only for data files, and only when the source isn't converted (`convert`); the source's `note` below the table when it bears on reading the file.
  - "pdt-nsfg's file and NCHS's": generated from what `make data` does in the toolkit (one row per data row, NCHS's names, round-trip checked, `__code` columns), not from the Parquet file, which the site build may not have.
  - For a dataset without tables (GSS), the same page with "release" for "file".
- **pdt-nsfg:** the `design` notes name MarriageNSFG and "this slice" (1982 and other early releases): say what's there ("FINALWT is the final weight; pdt-nsfg doesn't have this release's variance strata and clusters"). The codebook sources' notes name "MarriageNSFG's scripts/fetch_codebooks.py"; fine in sources.yaml, but the page doesn't show notes of documentation sources.
