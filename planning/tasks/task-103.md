# Task 103 — pdt-yrbss on CDC's single-year national files

**Status:** `PLANNING (main)`. Rescoped 2027-01-01 (below). Requested by Allen, 2027-01-01. Issue: [pdt-yrbss #9](https://github.com/AllenDowney/pdt-yrbss/issues/9), which has the source URLs, item numbers and checks.

## What's wanted

`pdt.load` should return sexual identity, sex, sadness, considered suicide, a suicide plan, an attempt, and the design variables for the national survey in 2015, 2017 and 2019, in a data release that TeenMentalHealthYRBS can pin.

## What's in place

The files are in `~/pdt-yrbss/data/raw` (untracked), fetched from www.cdc.gov on 2027-01-01. They aren't in `sources.yaml` yet.

| Year | Data | SAS programs | Guide | Identity item |
|---|---|---|---|---|
| 2015 | `yrbs2015.dat` | `YRBS_2015_SAS_Input_Program.sas`, `YRBS_2015_SAS_Format_Program.sas` | `2015_yrbs-data-users_guide_smy_combined.pdf` | Q68 |
| 2017 | `XXH2017_YRBS_Data.dat` | `2017XXH_SAS_Input_Program.sas`, `2017XXH_Formats_Program.sas` | `2017_YRBS_Data_Users_Guide.pdf` | Q67 |
| 2019 | `XXH2019_YRBS_Data.dat` | `2019XXH-SAS-Input-Program.sas`, `2019XXH-Formats-Program.sas` | `2019_National_YRBS_Data_Users_Guide.pdf` | Q66 |

## To decide

- A separate table for the single-year files (suggested in the issue), or another way to add them. These are different source files from the combined one.
- Whether records can be matched to the combined file's. Not checked; the record counts are the same.
- How to link the identity item to `sexid`: the answer options changed in 2021, so the link needs a caution.

## Checks for the finished release

Weighted percentages computed from the raw files on 2027-01-01, among those who answered each item. LGBQ+ is any answer but heterosexual.

| Year | Records | Sad, all | Sad, LGBQ+ | Sad, heterosexual | LGBQ+ share |
|---|---|---|---|---|---|
| 2015 | 15,624 | 29.9 | 56.5 | 26.4 | 11.2 |
| 2017 | 14,765 | 31.5 | 58.3 | 27.5 | 14.6 |
| 2019 | 13,677 | 36.7 | 60.9 | 32.2 | 15.6 |

## Then

Report the new data release's tag on the issue. The analysis and the blog post are updated in TeenMentalHealthYRBS, not here.

## Progress

- 2027-01-01 (Allen, main): rescoped. Rather than add the 2015–2019 single-year files as a patch, rebuild pdt-yrbss on CDC's single-year national files for every survey year (1991–2025), linked across years, with the combined file kept as link evidence and a check. The identity request above becomes the first piece, and its checks stay. Plan: [yrbss_single_year.md](../yrbss_single_year.md), in cold review.
- 2027-01-01: the plan was cold-reviewed, and all 14 findings were accepted. The first step is a toolkit change: `parse_sas_input` can't read the `@` pointers in CDC's single-year programs. Allen decided that everything ships in one data release (identity for 2015–2019 comes with the whole rebuild) and that the sadc releases are retired once the new table covers them.
