<!-- Brief for pdt-fars's site (Task 81, pilot for administrative and event records), written on 2026-11-29 from
pdt-fars's records, dataset.yaml, sources.yaml, build/slice.yaml, NHTSA's 1975-2024 analytical user's manual (local
text) and the converted 2017 and 2024 files, without reading the current pages. The NSFG, GSS and CPS ASEC briefs set
the generic structure; this file records what a FARS reader needs that differs. -->

# The FARS reader

A traffic-safety researcher, epidemiologist, transportation engineer, state highway-safety analyst or journalist,
usually in R, Stata, SAS or Python, often stacking many data years. Many have used NHTSA's FARS Query System or
FIRST, or the CSV/SAS files directly. Their questions:

- How many people died, and how do I count them (persons with fatal injuries, or the crash's FATALS)?
- How do I connect a person to their vehicle and crash? What about pedestrians, and occupants of parked vehicles?
- What do 98, 99, 998, 999, 9998 and 9999 mean? Which are "not reported" and which "reported as unknown"?
- Can I compare 2017 with 2024? (Codes added or dropped, labels changed in 2018, elements renumbered.)
- Is this NHTSA's final file for the year, or the Annual Report File?
- Is Puerto Rico in it?
- Where are the weights? (There are none: FARS is a census of fatal crashes.)

How FARS differs from the NSFG, GSS and CPS ASEC, for the site:

| | NSFG | GSS | CPS ASEC | FARS |
|---|---|---|---|---|
| What a row is | a respondent | a respondent | a household, family or person | a crash, a vehicle, a person, or a parked or working vehicle |
| Where the values come from | interviews | interviews | interviews | state FARS analysts coding police crash reports, death certificates, vehicle registration, driver licensing and other state records |
| A release | a survey cycle | a revision of one cumulative file | one ASEC year | one data year (the crashes of a calendar year); NHTSA publishes an Annual Report File, replaced about a year later by a final file |
| Files per release | female, male, pregnancy | one | household, family, person | accident, vehicle, person, parkwork (4 of NHTSA's 30) |
| How files connect | pregnancy → respondent | (none) | person → household and family | vehicle, person, parkwork → accident by ST_CASE; person → vehicle by (ST_CASE, VEH_NO) when PER_TYP is 1, 2 or 9; → parkwork when PER_TYP is 3; non-motorists have VEH_NO 0 |
| Key across years | CASEID per cycle | id per year | H_SEQ per year | ST_CASE is unique only within a year: stacked years need YEAR too |
| Variables | selected | all | selected | selected: 40 elements, the same in both years |
| Missing values | numeric codes | Stata extended missing | "not in universe" codes | "Not Reported" (98, 998, 9998) and "Unknown" / "Reported as Unknown" (9, 99, 999, 9999), by element; the manual doesn't define them |
| Weights | yes | yes | yes, implied decimals | none: a census, not a sample |
| Special | | ballots | allocation flags | derived elements (FATALS counts INJ_SEV 4; DR_DRINK, SPEEDREL); 2018 relabeled many "Unknown" codes "Reported as Unknown"; Puerto Rico is in separate files |

Facts checked in the converted files (2026-11-29):

| | 2017 | 2024 |
|---|---|---|
| accident rows (crashes) | 34,560 | 36,297 |
| vehicle rows | 53,128 | 56,011 |
| person rows | 85,840 | 88,326 |
| parkwork rows | 1,383 | 1,526 |
| sum of FATALS = persons with INJ_SEV 4 | 37,473 | 39,254 |
| persons with VEH_NO 0 = non-motorists (PER_TYP 4–8, 10) | 7,608 | 9,020 |
| STATE values | 51 (50 States and DC) | 51 |

The national files hold no Puerto Rico crashes (STATE 43). The manual says FARS covers Puerto Rico, and NHTSA's
release notes put Puerto Rico in its own folder, so the description must say the national files leave it out.

Not checked (nhtsa.gov and transportation.gov refuse scripts and headless browsers, 2026-11-29): whether the 2024
files are the Annual Report File or the final file; NHTSA's website terms; a suggested citation for the data files
(the manual's citation is for the manual).

Words for this reader: *crash* (not case or respondent; NHTSA's *case number* for ST_CASE), *data year*, *data element*
(NHTSA's word for a variable), *person*, *non-motorist*, *vehicle in transport*, *parked or working vehicle*,
*Not Reported*, *Reported as Unknown*, *Annual Report File*, *final file*. Never *asked*, *answer*, *respondent*,
*question*, *universe*.

---

# Home page

**Brief.** Reader: as above. Problem: "Is this worth using instead of NHTSA's files and my own code?" Order: the work →
what pdt-fars does (codes and the unknown codes typed, the links between the four files, what changed between 2017 and
2024, a checked conversion) → the scope (4 of 30 files, 40 elements, 2 years) → what stays with you (no weights to
choose; which crashes and people to count) → what FARS is (a census; inclusion criteria; coded from state records) →
start here → releases → changes → source and terms. Leave out: anything about questions or respondents.

# Release page (2024 person file)

**Brief.** Reader: has NHTSA's person.csv. Problem: "Is this my file, how does it connect, and how do I count deaths?"
Facts: rows; key (ST_CASE, VEH_NO, PER_NO); connects to accident by ST_CASE, and to vehicle or parkwork by (ST_CASE,
VEH_NO), by PER_TYP; no weight (a census); one row per person, killed or not, and some States don't always record
uninjured occupants (the manual's INJ_SEV note).

# Variable pages

ST_CASE (ID; unique within a year), INJ_SEV (a coded classification with "Unknown/Not Reported"), AGE (a number with
labeled codes 0 "Less than One Year", 998, 999 beside a range 1–120), FATALS (derived: a count), DR_DRINK (derived
from other elements), MOD_YEAR (9998, 9999). Each should say "who is included" or nothing, never "who was asked";
"values", not "answers".

# Using page

Generic, plus: count deaths from the person file (INJ_SEV 4) or the accident file (FATALS), not both; stack years with
YEAR and ST_CASE; no weights. Link the files: the person → vehicle/parkwork connection by PER_TYP.

# Inputs to fix

- `publisher.short_name: NHTSA`; `short_title: FARS`; `scope`.
- `description`: the national files leave out Puerto Rico; the inclusion criteria; coded from state records.
- `terms.summary` names a person and records the decision: split into `summary` (what the manual says) and `basis`.
- `citation`: keep the manual's suggested citation; say it's the manual's.
- `design.note`: a census, no weights.
- wave note: Annual Report File and final file.
- Table descriptions: Puerto Rico; FATALS = persons with INJ_SEV 4; uninjured occupants; ST_CASE within a year.
- sources.yaml `manual_steps` name a person.
- Build script: the missing-code rule's note ("coded from police reports, so 'Unknown' means the report didn't say"
  isn't what the manual says); link notes repeat raw code differences, and the link rule's note names a file path.

# Changes made (2026-11-29, pdt-fars 05431c9)

- dataset.yaml: `short_title` FARS; `publisher.short_name` NHTSA; `scope` (four of 30 files; starts "chosen for",
  as the generator's sentences expect); `description` (inclusion criteria; coded by state FARS analysts from state
  records; no weights; the national files leave out Puerto Rico); `terms.summary` (what the manual says; NHTSA's
  site unread) and `terms.basis` (17 U.S.C. 105; state employees code the records under cooperative agreements; a
  dated judgment, 2026-11-29, as main asked); `design.note` (a census); wave note (Annual Report File, final file,
  later revisions); table descriptions (ST_CASE within a year; FATALS = people with INJ_SEV 4; uninjured people
  not always recorded; file names, not table ids); citation kept, commented as the manual's.
- sources.yaml: `manual_steps` no longer name a person.
- Build: missing-code rule 0.4 types only labels that say the whole value is unknown or not reported. 0.3 and
  earlier typed every label starting with "Unknown" as missing, including 15 categories ("Unknown Bus Type",
  "Unknown Fixed Object", PER_TYP 9, which dataset.yaml's person → vehicle reference uses). Its note no longer says
  "coded from police reports, so 'Unknown' means the report didn't say" (the manual defines neither code). Link
  rule 0.2: no raw diffs in notes, and no notes for the manual's "(Since YEAR)" labels, which the changes page
  showed as "notes beyond NHTSA's documentation"; a note only for a code renumbered for the same row of the
  manual (none in 2017 → 2024). The origin note no longer names a file path.
- README, CLAUDE.md: no personal names; status and description updated.
- Rebuilt: records, data (8 files, round trip exact), views; `pdt check` 0 failures.

Allen, 2026-11-29: the 2024 files are stated as the Annual Report File, sourced to the manual (its table title,
p. C-16: "2001-2023 Final Files and 2024 Annual Report File"), with Appendix G's point on unknown rates (p. G-2):
the 2024 release label and the wave note (pdt-fars 113b678). The basis stands as written (NHTSA's publication; the
states' coding as a caveat; dated 2026-11-29). No notice: NHTSA requires none.

Generator gaps sent to main (batch 1, 2026-11-29): the "Data years and releases" section treats each release as
holding every data year (high); "for 2024" on the home page; survey wording for kind administrative; the citation
is the manual's; "The FARS's releases"; "fetches the rest"; the code history's raw source ("publisher:…, p. 296").

# Internal review

## Pass 1 (2026-11-29; Sonnet; 12 pages, no brief): 9 high, 13 medium, 6 low

Each finding checked against the manual (local text), the data, or the generator before changing anything.

| Finding | Verified | Done |
|---|---|---|
| H1 Using: "each release holds every data year" | yes (generator) | sent to main, batch 1 |
| H2 releases presented as NHTSA's revisions | yes (generator) | sent to main, batch 1 |
| H3 2024 is the ARF, 2017 final; never stated | the manual's table title says "2024 Annual Report File" (April 2026); the CSVs are dated 2025-11-20 | evidence sent to main; held until Allen answers |
| H4 DR_DRINK: 0 isn't "sober" | the derivation (Appendix B, p. B-5): "otherwise 0" | quoted in the record's notes |
| H5 REST_USE helmet codes moved in 2019 | p. 303 | quoted in the link note, so the changes page lists it |
| H6 ROLLOVER derived from 2022 | p. 167 | quoted in the link note. BODY_TYP's GVWR revision: in the 2016 Amended Final and the 2017 Final, so not a 2017 → 2024 change; declined |
| H7 INJ_SEV 9 has two missing types; extract shows one | yes | generator, batch 2 |
| H8 INJ_SEV ordinal with codes 5 and 6 | yes | measure categorical (a judgment). The asterisk on 6 is NHTSA's CSV label: kept |
| H9 "Everyone involved has a row" | Appendix G: bus occupants only drivers and injured | person description rewritten |
| M1 "every qualifying crash is in the files" | the ARF lacks cases | "a census, meant to include…" |
| M2 Puerto Rico separate: not in the manual | the 2017 release note says it; no STATE 43 in either year's data | source added to the description |
| M3 the manual's citation offered for the data | yes | generator, batch 1 |
| M4 "summarizes NHTSA's terms" vs unread | yes | generator, batch 2 |
| M5 "without changing their values" | partly (codes move to a column) | generator, batch 2 |
| M6 missing-values table omits 998/999 | yes | generator, batch 2 |
| M7 AGE valid range excludes 0 | the codes table lists 0 as a value | declined |
| M8 ST_CASE range with a comma; unique within a year | comma yes; uniqueness is in its notes and the table description | comma: generator, batch 2 |
| M9 "2024 only" vs history from 1975 | the history is the manual's; the page is about 2024 | declined |
| M10 link example omits VEH_NO, PER_TYP | the example joins person to accident only | generator (noted with batch 1, item 1) |
| M11 nonmissing count when nothing is missing; 2017 source | yes | generator, batch 2 |
| M12 both releases "(current)" | yes | generator, batch 2 |
| M13 FATALS not tied to INJ_SEV | its notes say so (the manual) | declined |
| L1 element IDs in labels | NHTSA's titles, verbatim | declined |
| L2 "In- Transport" | NHTSA's CSV label | declined |
| L3–L6 rule names, judgments without reasons | rule names say what they do; the generator shows them | declined |

## Pass 2 (2026-11-29; Sonnet, new reviewer; 13 pages): 7 high, 10 medium, 3 low

| Finding | Verified | Done |
|---|---|---|
| 1 2024 is the ARF, unlabeled | yes (as pass 1) | waits for Allen (main) |
| 2 DR_DRINK "No"; 2017 → 2024 share 18.0% → 16.5% | the labels are NHTSA's CSV labels; the share checked | labels kept; the derivation is quoted (pass 1); the ARF caveat waits for 1 |
| 3 ROLLOVER: 8 is motored cycles; 1, 2, 9 → 3 | 2024: all 6,202 coded 8 are BODY_TYP 80-89 (of 6,365); 2017: 5,360 of 5,381 coded 0 | dated data note on the link (7f1ffdd) |
| 4 REST_USE 20 includes motorcyclists; HELM_USE not named | 2024: of 23,865 coded 20, HELM_USE 5 for 2,301, 17 for 2,797; 2017 helmet codes 6,314 | dated data note on the link |
| 5 Using: a release holds every data year | generator | batch 1 |
| 6 "Notes beyond NHTSA's documentation" for quotes from the manual | generator | batch 2 |
| 7 terms "summarized"; citation | generator | batches 1, 2 |
| 8–17 (medium) | mostly generator (missing-values table, two-kind codes, ranges of IDs, examples, "nothing lost") or declined as in pass 1 (AGE 0, FATALS's 30 days, which the description gives) | — |
| 18–20 (low) | internal names, judgments without reasons, both "(current)" | generator, or declined |

Not passed yet: the high items left (1, 5, 6, 7) wait for Allen's answer on the ARF and main's generator batches.
Regenerate and run pass 3 when they're in.

## Pass 3 (2026-11-29; v0.2.7; Sonnet, new reviewer; 14 pages): 3 high, 10 medium, 9 low

| Finding | Verified | Done (pdt-fars 34ede89) |
|---|---|---|
| H1 ARF caveat not on DR_DRINK, changes | Appendix G lists Alcohol Test; DR_DRINK derives from it | note on DR_DRINK's link; 2024 release quotes the manual's table title |
| H2 DR_DRINK "No" read as not drinking | labels are NHTSA's CSV labels; the derivation and "otherwise 0" are quoted | labels kept; "Answer scale" wording to main |
| H3 "from 2017 to 2024" reads as a series | yes | scope names the two data years; the sentence is generator's (to main) |
| M1 commands omit HELM_USE, BODY_TYP | HELM_USE isn't in pdt-fars; the notes say so | declined (generator picks example columns) |
| M2 2017's 2020-12-18 revision not cross-referenced | it's on the 2017 release pages | declined |
| M3 INJ_SEV example contradicts its rule | yes | to main |
| M4 no "not applicable" kind | ROLLOVER 8, REST_USE 96, SEAT_POS 0 | rule 0.5 types them inap |
| M5 terms heading; crashstats URL; 17 U.S.C. 105 | heading is generator's; URL in the distribution statement; the basis is Allen's (2026-11-29) | URL added; heading to main; basis kept |
| M6 how the 2024 files were identified | zip dates 2025-11-20 | stated in the wave note |
| M7 "nothing is lost or changed" | yes | to main |
| M8 WEATHER derivation 2020; RUR_URB renamed 2023 | pp. 79, 55 | quoted on the links |
| M9 non-motorists in Link the files; example key | yes | to main (v0.2.8 has the key) |
| M10 DRINKING not reported rises | drivers 11.9% → 24.1% | dated data note |
| L1–L9 | low | L7 and L8 to main; the rest declined (L3, AGE 0: in the codes table; L9: the 995 quote is the manual's) |

## Pass 4 (2026-11-30; v0.2.8; Sonnet, new reviewer; 14 pages): 2 high, 10 medium, 8 low

| Finding | Verified | Done (pdt-fars 3cda032) |
|---|---|---|
| 1 DRINKING note names the ARF beside a change the manual doesn't attribute to it | Appendix G's list doesn't include Police Reported Alcohol Involvement; drivers' code 8 rose in six States (under 10% to 63-87%), the median State by under 1 point | note rewritten with the States, no ARF attribution |
| 2 DR_DRINK code 0 read as "not drinking" | the derivation's "otherwise 0" | note says what 0 covers; labels stay NHTSA's |
| 3 DR_DRINK "nothing in the documentation" in the changes table | the table's wording is the generator's; the note is on the page | declined |
| 4 ST_CASE's first two characters aren't the State for States 1-9 | ST_CASE // 10000 equals STATE in every row of both years | crash file description says so |
| 5, 7 examples omit BODY_TYP, PER_TYP | the generator chooses example columns | to main |
| 6 ROLLOVER 2022 break understated | the manual's quote and the dated data note are on the page | declined |
| 8 INJ_SEV codes 5 and 6 | FATALS = INJ_SEV 4 is in the crash and person descriptions | declined |
| 10 AGE 0 outside "1-120" | the codes table lists 0 | to main (a valid range beside labeled codes below it) |
| 12 terms "may be shared" | Allen's basis, 2026-11-29 | declined |
| 13 ARF is inferred; no 2024 release note | the zip has none | the wave note says so |
| 14 "each row finds the row it points to" | conditional references cover only rows meeting their condition | to main |
| 18 DRINKING nonmissing falls while rows grow | as 1 | as 1 |
| 9, 11, 15-17, 19, 20 (low) | wording, internal names | declined, or to main |

The two high findings are applied. Pass 5 runs when the review limit resets (Sonnet hit its 5-hour limit on
Chicago's pass 3).
