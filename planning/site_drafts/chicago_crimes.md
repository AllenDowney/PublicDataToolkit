<!-- Brief for pdt-chicago-crimes's site (Task 81, administrative and event records), written on 2026-11-29 from
pdt-chicago-crimes's records, dataset.yaml, sources.yaml, build/slice.yaml, the portal's metadata (Socrata view JSON,
fetched 2026-11-19), the City's Data Terms of Use page (read 2026-11-29) and the converted 2024 rows, without reading
the current pages. FARS (site_drafts/fars.md) is the other site in this group. -->

# The Chicago crimes reader

A criminologist, urban-policy researcher, data journalist, civic-tech developer or student, usually in Python or R,
who has used the portal's export or SODA API. Their questions:

- Which rows are crimes, and which are victims (homicides have a row per victim)?
- What does an IUCR code mean, and which codes are retired? How do IUCR, primary_type and fbi_code relate?
- Why are some coordinates missing, and how precise is a location (block level only)?
- Can I compare years? (The Police Department says the data "should not be used for comparison purposes over time".)
- What exactly is in this snapshot, and how does it differ from the live portal, which changes daily?
- What does the City require if I publish something built from the data?

How it differs from the sites done so far, and from FARS:

| | FARS | Chicago crimes |
|---|---|---|
| Publisher | a federal agency | a city (the Police Department's CLEAR system, on the City's Socrata portal) |
| What a row is | a crash, vehicle, person or parked vehicle | a reported incident, except homicides: one row per victim |
| A release | a data year | a dated snapshot of a table that changes daily (minus the most recent 7 days); the publisher has no versions |
| Files | 4 linked files | the crimes table and the IUCR code list (a separate dataset, c7ck-438e), linked by iucr |
| Data in the snapshot | all of each year | the 2024 rows only (`data_waves`); the records describe 2001 on |
| Missing values | coded ("Not Reported", "Unknown") | nulls: no codes at all |
| Weights | none (a census) | none (every reported incident) |
| Terms | federal work | the City's Terms of Use: a required disclaimer for derivative applications, the City may require stopping use, indemnity; the Police Department adds: no deriving specific addresses, no unauthorized use of its name or logo, and not for comparisons over time |

Facts checked in the converted 2024 rows (2026-11-29): 259,696 rows, year 2024 in every row; 597 homicide rows; the
54 rows that share a case_number are all homicides; 2,172 rows have no coordinates (latitude, longitude, x and y);
1,182 have no location_description; 7 no community_area; arrest true in 35,904. The IUCR list has 434 codes, 10 of them
inactive; every iucr in the 2024 rows is in it.

Words for this reader: *incident* (a reported crime), *row*, *case number*, *IUCR code*, *primary type*, *the
portal*, *snapshot*, *block level*. Never *asked*, *answer*, *respondent*, *question*, *wave* (say *year*), *release*
(say *snapshot* where the generator allows).

---

# Home page

**Brief.** Problem: "Is this worth using instead of the portal's export and my own code?" What pdt-chicago-crimes
adds: a dated, checked snapshot with each column's documentation, the IUCR list linked, and counts by year for every
column. What stays with the reader: which incidents to count, and whether to compare years at all (the Police
Department's warning). Leave out: survey wording; "NHTSA-style" releases.

# Release page (the snapshot, crimes table)

Facts: the snapshot date; 2024 rows only, the records describe 2001 on; key id; homicides one row per victim; the
connection to the IUCR list by iucr; no weights; the live table changes daily.

# Variable pages

id (ID), iucr (a code with a code list), primary_type (a category), arrest (a flag), latitude (a number, null where
withheld or missing), year (derived from date).

# Using page

Generic, plus: one snapshot, so nothing to combine; homicides per victim; coordinates null; link crimes to the IUCR
list.

# Inputs to fix

- `publisher.short_name` (the Police Department? the City?), `short_title`, `scope`.
- `description`: per-victim homicides; minus the last 7 days; block-level addresses; the Police Department's warning
  about comparisons over time, quoted.
- `terms.summary` names a person and gives advice ("Users should heed"): split into `summary` (what the City's
  Terms of Use and the dataset's disclaimer say) and `basis` (a dated reading, to main).
- `design.note`: no weights.
- The IUCR table label and description; the reference's description.
- Build notes and rule names, to read.

# Changes made (2026-11-29, pdt-chicago-crimes 2145c6b, 4f3bdd3)

- dataset.yaml: `short_title` Chicago crimes; `publisher.short_name` City of Chicago (the terms and the notice are
  the City's; "CPD's notice" was wrong); `scope` (the 22 named columns; the 2024 rows); `description` (murders per
  victim; the seven-day lag; block-level addresses; the Police Department's warning, quoted); the wave label "year"
  (a multi-word label broke the generator's sentences) and its note (2026 partial; year equals the year of date);
  a design note on the crimes table (no weights); table labels; the IUCR reference's description (the descriptions
  agree in every 2024 row); the crimes description (54 shared case numbers, all IUCR 0110; 2,172 rows without
  coordinates; the portal's change notes); the citation's access date.
- sources.yaml: titles without "SODA API" or "Socrata view". Build notes without portal jargon.
- README: no personal names or task number.
- Terms (Allen, 2026-11-29; pdt-chicago-crimes a105449): `summary` quotes the City's Data Terms of Use (read
  2026-11-29) and the Police Department's disclaimer in the dataset's description; `basis`, dated 2026-11-29, reads
  the site as a derivative application that meets the City's conditions, derives no addresses, and names the
  Department only as the publisher, reading the "unauthorized use" clause as aimed at implying endorsement or
  authority. The City's disclaimer stays as the notice: the terms require it of derivative applications.

# Internal review

## Pass 1 (2026-11-29; Sonnet; 12 pages, no brief): 9 high, 12 medium, 8 low

| Finding | Verified | Done |
|---|---|---|
| 1, 2, 9 "2001–2026" read as converted; extracts imply other years; count tables | yes (generator: data_waves) | batch 3 |
| 3, 4 "every column": the portal also has 9 computed-region columns | yes: 31 in the metadata, 22 in the API's CSV | scope says the 22 named columns |
| 5 case_number repeats only for murders? | the 54 rows that share one are all IUCR 0110 | "murders", with the check |
| 6 iucr "the rest are this variable's own" | yes (no own codes) | generator, batch 4 |
| 7 the IUCR link's descriptions | match in every 2024 row | in the reference's description |
| 8 merge example without the key | yes | generator, batch 4 |
| 10 latitude blanks unexplained | 2,172 in 2024; the change notes | in the crimes description |
| 12 year "from its date" unchecked | equal in every 2024 row | stated with the check |
| 13, 14 no values shown for arrest, primary_type | yes | generator, batch 4 |
| 16, 20, 22 generic survey wording | yes | generator, batches 1 and 4 |
| 17 terms name a person; data "ship" vs "doesn't distribute" | yes | terms wait for main; no data release exists, so the About page is right |
| 18 "anything built … must carry" broader than the terms | yes | generator, batch 4 |
| 21 CSV text columns not named | yes | generator, batch 4 |
| 23 iucr page's design note says "incidents" | yes | moved to the crimes table |
| 28 no access date in the citation | yes | added |
| 29 murders vs homicides | as 5 | "murders" |
| 11, 15, 19, 24–27 | low, or the publisher's wording, or a key C12 checks | declined |

## Pass 2 (2026-11-29; v0.2.7; Sonnet, new reviewer; 13 pages): 6 high, 7 medium, 7 low

| Finding | Verified | Done (pdt-chicago-crimes a1f95f6) |
|---|---|---|
| 1 "every reported incident … not a sample" overclaims | the Department disclaims completeness | reworded: reported and recorded incidents, not all crime |
| 2 year tables without the comparison caution | yes | to main |
| 3 counts drift by query date; the 2,172 and the 2026-09-08 rows | live 2024 count 259,699 vs 259,696 | wave note and description say so |
| 4 retired codes not marked | they are: 10 "(retired)" | declined |
| 5 "PRIMARY: SECONDARY" labels shown as the City's | made by rule iucr_code_list_label; the page shows the list's source, not the rule | to main |
| 6 merge example without id; CSV text codes | yes | v0.2.8 (b4.2, b4.5) |
| 7–13 (medium) | case_number "unique": the publisher's text, with the release page's count; commands without related columns; "may be shared" vs "doesn't distribute"; survey wording in Switching; "divides implied decimals" | generator items to main; the rest declined |
| 14–20 (low) | wording | declined, or to main |
