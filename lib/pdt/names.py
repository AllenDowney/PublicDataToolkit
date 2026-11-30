"""Standard names (STANDARD.md §3, rule 2, tier 1 of planning/harmonization.md).

A dataset can declare one spelling for its variable names, `naming.standard_case` in
dataset.yaml (`upper` or `lower`). Its build then writes each record's `name` in that case
and, where the publisher's spelling differs, keeps the publisher's in `published_name`: the
NSFG's 2022-2023 files spell the respondent ID `CaseID`, the records call it `CASEID` with
`published_name: CaseID`. Only case is standardized here; a different name is a rename,
which links record (tier 2).

Everything downstream (links, the site, the search index, the common-format files and the
extract) uses `name`. Only reading the publisher's file uses `published_name`
(`release.write_release`), and the extract gives it back on request (`published_names=True`).
"""

CASES = {"upper": str.upper, "lower": str.lower}


def standard_case(dataset):
    """The declared standard case ('upper' or 'lower'), or None."""
    return (dataset.get("naming") or {}).get("standard_case")


def standard_name(name, dataset):
    """name in the dataset's standard case; name itself when the dataset declares none."""
    fold = CASES.get(standard_case(dataset))
    return fold(name) if fold else name


def published(record):
    """The publisher's spelling of a record's name: its published_name, or its name."""
    return record.get("published_name") or record["name"]
