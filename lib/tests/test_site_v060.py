"""Site changes for PublicDataToolkit v0.6.0 (alpha round 2, §2.6)."""

import json

from pdt import site
from test_site_v028 import link, read, three_release_repo, var


def test_a_fact_the_newest_record_lacks_comes_from_the_latest_that_has_it(tmp_path):
    """Orange's finding 4: CDC's 2025 guide has no description of the weight, so the page lost it. The page
    shows the latest release's that has one, naming that release; the table shard names it too."""
    recs = [var("r1", "wt", description="The final weight, old."),
            var("r2", "wt", description="The final weight.", notes=["Scaled to the sample size."]), var("r3", "wt")]
    root = three_release_repo(tmp_path, recs, [link("r1", "wt", "r2", "wt", "same_item"),
                                               link("r2", "wt", "r3", "wt", "same_item")])
    site.build(root)
    page = read(root, "variables/wt.html")
    assert "r2 documentation; its r3 documentation gives none." in page
    section = page.split("<h2>Description</h2>")[1].split("<h2>")[0]
    assert "The final weight." in section and "old" not in section
    assert "r2 documentation; its r3 documentation has none." in page and "Scaled to the sample size." in page


def test_repo_note_and_absent_on_a_variable_page(tmp_path):
    """Green on §2.4 and §2.5: the repository's note reaches the variable page and USING with any number of
    releases; releases declared absent with the same note are one sentence."""
    import yaml
    from pdt.check import Repo
    from pdt.using import render_using
    recs = [var("r1", "q1"), var("r2", "q2")]
    root = three_release_repo(tmp_path, recs, [])
    ds = yaml.safe_load((root / "dataset.yaml").read_text())
    ds["releases"][0]["repo_note"] = "Collection paused in October."
    for r in ds["releases"][1:]:
        r["absent"] = [{"name": "q1", "source": "cb", "note": "Not asked."}]
    (root / "dataset.yaml").write_text(yaml.safe_dump(ds))
    site.build(root)
    page = read(root, "variables/q1.html")
    assert "notes on its releases</h2><p><b>r1</b>: Collection paused in October.</p>" in page
    assert page.count("Not asked") == 1 and "r2–r3 files don’t have it: Not asked" in page
    using = render_using(Repo.load(root), {"pdt_version": "t", "inputs_sha256": "0" * 64})
    assert "note on its release** (also in the report):\n\n- r1: Collection paused in October." in using


def test_a_derived_variable_is_paired_on_the_changes_page(tmp_path):
    """Green on pdt-nhis OBESE_H: a derived name in a table is one variable across releases (STANDARD §5.7),
    so the changes page pairs its records, not "the same name, not connected"."""
    from test_check import write_jsonl
    recipe = {"op": "copy", "input": "q1"}
    recs = [var("r1", "q1"), var("r2", "q1", label="Question one, revised")]
    root = three_release_repo(tmp_path, recs, [link("r1", "q1", "r2", "q1", "labels_changed")])
    for rel in ("r1", "r2"):
        write_jsonl(root / "metadata" / "releases" / rel / "derived_variables.jsonl",
                    [var(rel, "q1_H", label="Q1, copied", derived={"recipe": recipe, "origin": {
                        "origin": "hand", "author": "t", "date": "2026-12-08"}})])
    site.build(root)
    changes = read(root, "changes/r1--r2.html")
    i = changes.find("under the same name, but not connected")
    assert i < 0, changes[i - 300:i + 300]
    assert "The same derived variable" in changes


def test_a_stub_for_a_later_name_says_later(tmp_path):
    """Orange 10: YRBS 2025's q15 is the newest name of a lineage whose page is q16; its stub says "a later name"."""
    recs = [var("r1", "q16"), var("r2", "q16"), var("r3", "q15")]
    root = three_release_repo(tmp_path, recs, [link("r1", "q16", "r2", "q16", "same_item"),
                                               link("r2", "q16", "r3", "q15", "same_item", "renamed")])
    from pdt import lineages
    from pdt.check import Repo
    entries, _ = lineages.update(Repo.load(root))
    for e in entries:
        e["name"] = "q16"                       # the stored lineage name, as pdt-yrbss's file has it
    lineages.write(root, entries)
    site.build(root)
    assert "q15 is a later name of this variable" in read(root, "variables/q15.html")
    page = read(root, "variables/q16.html")
    assert "<title>q16" in page and "q15 in r3; each release’s name is under Across releases." in page


def test_terms_checked_for_a_release(tmp_path):
    """Green 7: a release records when its terms were checked again, and where they were read."""
    import yaml
    root = three_release_repo(tmp_path, [var("r1", "q1"), var("r3", "q1")], [link("r1", "q1", "r3", "q1", "same_item")])
    ds = yaml.safe_load((root / "dataset.yaml").read_text())
    ds["releases"][2]["terms_reviewed_on"] = "2026-12-08"
    ds["releases"][2]["terms_note"] = "The Data User Agreement in the 2025 Survey Description."
    (root / "dataset.yaml").write_text(yaml.safe_dump(ds))
    from pdt.check import run
    assert not [f for f in run(root).failures if "C1" in f]
    site.build(root)
    page = read(root, "releases/r3.html")
    assert "Terms checked" in page and "for this release on 2026-12-08: The Data User Agreement" in page


def test_a_records_repo_note_shows_beside_the_description(tmp_path):
    """Yellow: the repository's own note on a variable shows as its own, beside the publisher's description."""
    hand = {"origin": "hand", "author": "yellow", "date": "2026-12-08"}
    recs = [var("r1", "bmi", description="Body mass index.", repo_note="From self-reported height and weight.",
                provenance={"record": {"origin": "publisher", "source": "cb"}, "fields": {"repo_note": hand}})]
    root = three_release_repo(tmp_path, recs, [])
    from pdt.check import run
    assert not [f for f in run(root, views=False).failures if f.startswith("C1")]
    site.build(root)
    page = read(root, "variables/bmi.html")
    assert "Body mass index." in page and "’s note</h2>" in page and "From self-reported height and weight." in page
    assert "yellow, 2026-12-08" in page


def test_absent_in_another_table_shows_on_the_page(tmp_path):
    """Green: LONELY_A isn't in 2016-2018's samadult; the adult lineage's page says so."""
    import yaml
    from pdt.check import run as run_all
    from test_check import DATASET, make_repo, write_jsonl
    ds = dict(DATASET, releases=[{"id": "r1", "label": "R1", "status": "current", "sources": ["cb"],
                                  "tables": [{"id": "samadult", "label": "Sample adult", "sources": ["cb"]}],
                                  "absent": [{"name": "LONELY_A", "table": "samadult", "source": "cb",
                                              "note": "Not asked before 2024"}]},
                                 {"id": "r2", "label": "R2", "status": "current", "sources": ["cb"],
                                  "tables": [{"id": "adult", "label": "Adult", "sources": ["cb"]}]}])
    root = make_repo(tmp_path, dataset=ds, variables=[], groups=[], corrections=[])
    write_jsonl(root / "metadata" / "releases" / "r1" / "samadult" / "variables.jsonl", [dict(var("r1", "SEX"), table="samadult")])
    write_jsonl(root / "metadata" / "releases" / "r2" / "adult" / "variables.jsonl", [dict(var("r2", "LONELY_A"), table="adult")])
    site.build(root)
    assert "r1 file doesn’t have it: Not asked before 2024" in read(root, "variables/adult/LONELY_A.html")


def test_a_stub_for_a_name_of_several_variables_lists_them(tmp_path):
    """Orange: YRBS's q28 is attempted suicide in sadc-2021 and a suicide plan in sadc-2023; its page says so."""
    recs = [var("r1", "q28", "Attempted"), var("r1", "q27", "Plan"), var("r2", "q28", "Plan"), var("r2", "q29", "Attempted")]
    root = three_release_repo(tmp_path, recs, [link("r1", "q27", "r2", "q28", "renamed"),
                                               link("r1", "q28", "r2", "q29", "renamed")])
    from pdt import lineages
    from pdt.check import Repo
    hand = {"origin": "hand", "author": "t", "date": "2026-12-08"}
    (root / lineages.DECLARED).write_text("".join(json.dumps(x) + "\n" for x in [
        {"member": {"release": "r1", "name": "q27"}, "name": "plan", "origin": hand},
        {"member": {"release": "r1", "name": "q28"}, "name": "attempted", "origin": hand}]))
    lineages.refresh(root)
    site.build(root)
    page = read(root, "variables/q28.html")
    assert "q28 is a different variable in different releases" in page
    assert "r1: <a href=\"../variables/attempted.html\">attempted" in page and "r2: <a href=\"../variables/plan.html\">plan" in page
