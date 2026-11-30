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

# Changes made

(Filled in after the inputs are fixed.)

# Internal review

(Filled in after each pass.)
