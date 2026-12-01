# NSFG pregnancy files for the earlier cycles (Task 87)

## The gap

pdt-nsfg has the pregnancy file for only three releases: 2017–2019, 2022–2023 and 2024–2025. For 1982 through 2015–2017 it has the female respondent file, and from 2002 the male file, but no pregnancy file.

Nobody decided against the earlier pregnancy files. It happened because of the order the releases were added:

| When | What was added | Pregnancy file |
|---|---|---|
| Task 12 | 2022–2023, the first release | yes |
| Task 22 | 2017–2019 | yes |
| Tasks 75 and 84 | 1982 through 2015–2017, for MarriageNSFG | no: MarriageNSFG needs only the female and male files (Task 84) |
| Task 86 | 2024–2025 | yes, to match 2022–2023 |

So a researcher who wants pregnancies across cycles finds three releases, and the site doesn't say why the others are missing.

## What NCHS publishes

From the listing of `https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NSFG/` and its `sas/` folder (2026-12-01):

| Cycle | Data file | Setup | Notes |
|---|---|---|---|
| 1982 | `1982NSFGData.dat` | `1982PregSetup.sas` | the same file pdt-nsfg already reads for respondents. The pregnancy setup reads records with `rec_type` (columns 1499–1500) not 0; respondents are `rec_type` 0. |
| 1988 | `1988PregData.dat` | `1988PregSetup.sas` | its own layout and names |
| 1995 | `1995PregData.dat` | `1995FemPregFile.sas` | |
| 2002 | `2002FemPreg.dat` | `2002FemPregInput.sas`, `…ValueLabel.sas`, `…VarLabel.sas` | three setup files, as for 2002's respondent files |
| 2006–2010 | `2006_2010_FemPreg.dat` | `2006_2010_FemPregSetup.sas` | |
| 2011–2013 | `2011_2013_FemPregData.dat` | `2011_2013_FemPregSetup.sas` | |
| 2013–2015 | `2013_2015_FemPregData.dat` | `2013_2015_FemPregSetup.sas` | |
| 2015–2017 | `2015_2017_FemPregData.dat` | `2015_2017_FemPregSetup.sas` | |

There is also a 1976 pregnancy setup (`1976PregSetup.sas`); pdt-nsfg has no 1976 release, so it's out of scope here.

From 2006–2010 on, the setup programs use the names pdt-nsfg's current pregnancy records use (CASEID, PREGORDR, OUTCOME, BIRTHORD, AGEPREG, PMARPREG, RELIGION, SEST, SECU). 1982, 1988 and 1995 use other names and codes, as their respondent files do.

The codebooks are on the NSFG pages for each cycle, as for the respondent files already in `sources.yaml`. The terms are the same as for the files pdt-nsfg already ships.

## Proposal

Add a `pregnancy` table to each release from 1982 through 2015–2017, with the same variables the recent releases have, followed back as far as each one exists:

- **Identity and order:** CASEID, PREGORDR (the table's key, as in the recent releases), and the reference to the female table on CASEID.
- **The pregnancy:** OUTCOME, OUTCOME_I where it exists, BIRTHORD, AGEPREG, PMARPREG, BIRTHWGT and BABYSEX where public.
- **Design:** each cycle's weight and its strata and PSU, as each cycle's respondent file declares them.
- **RELIGION,** as in the recent files.

That gives the table a consistent shape across cycles. Adding more variables later is a separate request.

## Steps

1. **Sources.** Add each cycle's pregnancy data file, setup and codebook to `sources.yaml`, with SHA-256 sums and sizes, from the FTP site. Record 1982's pregnancy records as the `rec_type` ≠ 0 records of the file already listed, not a second download.
2. **Records.** Build `metadata/releases/<cycle>/pregnancy/variables.jsonl` from each setup program and codebook, with the build pdt-nsfg uses for the respondent files. Expect 1982–1995 to need the same handling as their respondent files: partial dates, missing codes, implied decimals.
3. **Tables.** Declare `pregnancy` in each release in `dataset.yaml`: key (CASEID, PREGORDR), the reference to `female`, and the design.
4. **Links and lineages.** Run the NSFG link rules across the new tables. Check the old-cycle names by hand against the codebooks (OUTCOME's codes in 1988 differ: double and triple outcomes).
5. **Concepts.** Consider `pregnancy_outcome`, `age_at_pregnancy_end` and `birth_order` concepts for the pregnancy table, the way the female table has concepts.
6. **Data.** `make data` under the memory cap, `pdt check`, then a new data release, with Allen's OK. The views are made with a tagged toolkit (v0.3.0 or later).
7. **Site.** The release pages list the new files; the home page's description of what the repository covers changes from "selected for one research project" to say which pregnancy variables it has.

## Open questions for Allen

- **Which variables.** Are the recent releases' pregnancy variables enough, or should the earlier cycles get more (dates of pregnancy end, gestation, wantedness)?
- **Old cycles.** Include 1982–1995, whose files differ most, or start from 2002?
