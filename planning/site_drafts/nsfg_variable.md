<!-- Draft of a pdt-nsfg variable page for one release (Task 80, page 4): the brief, the current page's problems, then the
draft for EVBIOKID (2022-2023 male, the only release pdt-nsfg has it in). The Releases section, for a variable in
several releases, is page 5. The extract command below was run on 2026-11-27 and its counts match the codebook's.
Built into lib/pdt/site.py variable_page() on 2026-11-27. Differences from this draft: the facts table's "Kind of answer"
also says how the value is stored ("Kind of value" where nothing was asked); sources are named by their sources.yaml
titles; a "Decided by" column appears only when codes were classified in different ways. -->

# Brief: a variable page, one release

1. **The reader.** A researcher who arrived from a search, the release page or a search engine, usually looking for one variable they already use or are considering. They know the NSFG and its codebooks; they may not have read any other page of pdt-nsfg.
2. **Their problem.** "What was asked, of whom, how are the answers coded, and how do I load it correctly?"
3. **After reading, they can** load the variable with its missing values treated the way they choose, and know which facts came from NCHS and which pdt-nsfg added.
4. **Order.** What it is (label, question) → the facts at a glance (release and file, how many answered, kind of variable, other releases, NCHS's documentation) → question → codes, with what an extract does with each → get the data → corrections, if any → where each fact came from.
5. **Facts the draft may use** (from the record and sources.yaml; all generated):
   - label, universe, question text and number, codes with labels and counts, availability, storage type, measure, variable type, scale signature, `data_location` where present;
   - each fact's origin: publisher (with the source's title and URL), rule (with its note), hand (with date);
   - the dataset's `scope`, when set, to say pdt-nsfg covers selected variables;
   - the release's ID and weight variables (as on the Using page) for the example.
6. **Leave out or move.** The availability table when there's one wave and one column (its number moves into the facts); the "Classified by" column (one sentence under the codes when every missing code has the same origin, the column otherwise); rule IDs and versions move to the last section; `publisher:nsfg-male-codebook` becomes the source's title with a link.
7. **Words to avoid.** Provenance → where each fact came from; origin → source; kind/missing types → what the code means; storage type → stored as; measure → kind of answer; `inap` etc. appear only as the names to use with `--missing`.
8. **Guidelines.** 1, 2, 3, 6, 7, 9, 10.

## What's wrong with the current page

| Question the reader has | The current page |
|---|---|
| What is this page? | No opening; the first facts are "Storage type integer, Measure categorical, Variable type response, Scale signature yes_no rule scale_signature_from_valid_labels 0.2". |
| Where is it in NCHS's documentation? | "Source `nsfg-male-codebook`, anchor EVBIOKID": an internal ID, no link. The questionnaire page is only in the Provenance table. |
| Which codes are missing values? | Two columns ("Kind", "Missing types") plus "Classified by `rule:nsfg_missing_from_labels@0.1`" repeated on every row. |
| How do I load it? | Nothing; the reader has to find the Using page. |
| In which releases? | An availability table with one row and a column headed "all". Nothing says pdt-nsfg covers only selected variables. |
| Can I trust it? | "Provenance" table of internal origins (`hand:Claude (PublicDataToolkit Task 5)`). |

---

# EVBIOKID

**FA-1 Ever fathered a biological child**

What NCHS asked, of whom, and how the answers are coded, in the 2022–2023 male file, with a command to load it. Everything is from NCHS's documentation unless marked; the last section says where each fact came from.

| | |
|---|---|
| **Release** | [2022–2023, male respondents](../../releases/2022-2023-male.html) |
| **Answers** | 3,334 answered; 1,037 have a missing-value code (refused 23, don't know 5, inapplicable 1,009) |
| **Kind of answer** | Categorical, yes or no; a question asked of the respondent, not a recode |
| **Other releases** | pdt-nsfg has EVBIOKID only in 2022–2023. It covers selected variables (mostly about marriage, divorce and childbearing), so NCHS may have it, or something like it, in other releases. |
| **NCHS's documentation** | [2022–2023 male codebook](https://www.cdc.gov/nchs/data/nsfg/codebooks/2022-2023-NSFG-MalePUFCodebook.pdf) (PDF; search for EVBIOKID); [questionnaire](https://www.cdc.gov/nchs/data/nsfg/capilite/2022-2023-NSFG-Capilite-MaleQuestionnaire.pdf), item FA-1, p. 52 |

## Question

FA-1. These next questions ask about children you may have biologically fathered. Have you ever fathered a child?

## Who was asked

As NCHS states it: "Applicable if ever had sexual intercourse with a female (RHADSEX=1)". Men outside this universe have code `.`, inapplicable.

## Codes

| Code | Label | Cases | Means | In an extract |
|---|---|---|---|---|
| `1` | Yes | 1,454 | an answer | 1 |
| `5` | No | 1,880 | an answer | 5 |
| `8` | Refused | 23 | missing: refused | empty, or your text with `--missing refused=...` |
| `9` | Don't know | 5 | missing: don't know | empty, or your text with `--missing dk=...` |
| `.` | Inapplicable | 1,009 | missing: inapplicable | empty, or your text with `--missing inap=...` |

Cases are the counts in NCHS's codebook. The codebook doesn't say which codes are missing values; pdt-nsfg decided from the labels. With `--codes`, an extract keeps each missing code in a column beside the answers, `EVBIOKID__code`.

## Get the data

```
python scripts/extract.py --release 2022-2023 --table male \
    --vars CaseID,EVBIOKID,WGT2022_2023 \
    --missing dk=DK refused=Refused --out evbiokid.csv
```

`WGT2022_2023` is the release's weight. See [Using pdt-nsfg](../../using.html) to set up, get the data, and load it from Python.

## Where each fact came from

| Fact | Source |
|---|---|
| Label, universe, codes, counts, answers | NCHS's [2022–2023 male codebook](https://www.cdc.gov/nchs/data/nsfg/codebooks/2022-2023-NSFG-MalePUFCodebook.pdf) |
| Question text | NCHS's [questionnaire](https://www.cdc.gov/nchs/data/nsfg/capilite/2022-2023-NSFG-Capilite-MaleQuestionnaire.pdf), FA-1, p. 52, matched by name; line breaks removed (rule `nsfg_capilite_text` 0.2) |
| Which codes are missing, and what kind | A rule reading the labels, since the codebook doesn't mark them (`nsfg_missing_from_labels` 0.1) |
| Yes or no | A rule reading the answer labels (`scale_signature_from_valid_labels` 0.2) |
| Not a recode | The codebook's VARIABLE TYPE, "raw" (rule `nsfg_variable_type` 0.1) |
| Stored as whole numbers | The data: every value is whole (rule `storage_type_from_values` 0.1) |
| Categorical | A judgment, 2026-11-19 |

---

## Notes for the generator

- **Generic (lib/pdt/site.py `variable_page`)**: the opening sentence; the facts table; "Who was asked"; the merged codes table with "In an extract" (only when the repo has `scripts/extract.py`; the Python call otherwise); the classification sentence; "Get the data", using the same ID and weight picks as the Using page; the availability table only when there's more than one wave or column; "Where each fact came from" with source titles and URLs from sources.yaml, and rule IDs last.
- **From the dataset's files**: the `scope` text (dataset.yaml); source titles and URLs (sources.yaml); the questionnaire location (the question's provenance `location`).
- The Using page's "Reading a variable page" table changes to match these section names.
- Nothing is paraphrased: who was asked is NCHS's universe, quoted, because a generated paraphrase could be wrong.
