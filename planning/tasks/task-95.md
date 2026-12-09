# Task 95 — Attitudes toward homosexuality in the World Values Survey

The plan: [`../wvs_homosexuality.md`](../wvs_homosexuality.md).

## Description

Investigate changes in attitudes toward homosexuality across countries, time periods and birth cohorts with the World Values Survey (WVS), possibly with the European Values Study (EVS), to distinguish cohort replacement from within-cohort change. The first phase establishes data availability, explores the data and writes a modeling plan; it doesn't fit the full model. It's also an alpha test of PublicDataToolkit on a cross-national, integrated file.

## Progress

- 2026-12-09 (Allen): start the task, from a brief written with GPT; use the time and time/cohort models from ~/CultureWar. Plan written by main. CultureWar has an ordinal model after all (Task 170, period-only; its period-cohort version retired 2026-10-25), noted in the plan.
- 2026-12-09 (Allen): the analysis repo is ~/HomophobiaWVS, possibly a series of blog posts. Allen downloads the files (list given 2026-12-09) into ~/pdt-wvs/data/raw/.
- 2026-12-09: plan reviewed cold ([review_5.md](../review_5.md)), every finding accepted: OWID's exact definition and versions (F118 1-4, DK in the denominator, S017, wave end year, WVS v4.0.0 + EVS v3.0.0); terms read, not assumed (the WVS page says no registration); a defined descriptive accounting; models pooled across countries with age bands, in phase 2; separate pdt-wvs and pdt-evs, with the IVS merge in HomophobiaWVS.

## Files for Allen to download (2026-12-09)

Into `~/pdt-wvs/data/raw/`, from https://www.worldvaluessurvey.org/WVSEVStrend.jsp (Data Download > WVS/EVS Trend 1981-2022):
- WVS_Trend_1981_2022_v4.1, Stata version; and v4.0.0 too if it's offered (OWID used it);
- EVS_WVS_MergeSyntax_Stata.zip;
- Common_EVS_WVS_Dictionary_IVS.xlsx;
- EVS_WVS_ParticipatingCountries.xlsx;
- IVS_ConditionsOfUse.pdf, and the WVS Conditions of Use text if the page shows it.

Into `~/pdt-evs/data/raw/`, from GESIS (https://search.gesis.org/research_data/ZA7503):
- EVS Trend File 1981-2017, ZA7503 v3.0.0 (doi:10.4232/1.14021), Stata version;
- its documentation (variable report or codebook) and terms of use.
- 2026-12-09: Allen downloaded the files; main copied them into ~/pdt-wvs/data/raw (WVS Trend v4.1, re-issued 2026-02-14; Dictionary; countries; merge syntax; conditions) and ~/pdt-evs/data/raw (ZA7503 v3.0.0 and its documentation). v4.0.0, which OWID used, wasn't offered. The IVS Conditions of Use: non-profit use only, data files not redistributed, citations required and sent to EVS and WVS. So both repos are local for data, with no data release; each blog post must cite both files and send the citation. Assigned: orange builds pdt-wvs, yellow pdt-evs, sharing a Dictionary parser approach.
- 2026-12-09: main created ~/HomophobiaWVS (a85519e; pdt v0.6.1; README carries both citations; CLAUDE.md: no microdata, issues logged locally since the dataset repos have no remote). Blue prepares the OWID reproduction spec from OWID's code while orange and yellow build the dataset repos.
- 2026-12-09 (blue): OWID reproduction spec ready (HomophobiaWVS e0dbdb5, owid/etl 59cc3b8), reviewed cold. OWID pools duplicate surveys as respondents (plan corrected). Its "v4.0.0" is probably the file we have: the merge syntax calls Trends_VS_1981_2022_stata_v4_1.dta "v4.0.0 (2024-06-24)". Needs from the dataset repos sent to orange and yellow.
