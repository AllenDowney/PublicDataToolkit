"""Task 81, v0.2.8 (blue's part): same-name variables say why they aren't connected; spans count only
the same name; recodes say what the comparison covers; releases with gaps are named; codes with no
cases are marked; availability by geography is summed and named; design variables split between this
file and design.table; citation_note; the home page's release wording."""

from pdt import site
from test_check import DATASET, GROUPS, PUBLISHER, VARIABLES, make_repo, write_jsonl

RULE = {"origin": "rule", "rule": "same_name", "rule_version": "0.1", "source": "cb"}


def read(root, path):
    return (root / "docs" / path).read_text()


def releases(*ids):
    return [{"id": r, "label": r.upper(), "status": "current", "sources": ["cb"]} for r in ids]


def var(rel, name, label="Question one", **extra):
    return {"dataset": "toy", "release": rel, "name": name, "label": label,
            "provenance": {"record": PUBLISHER}, **extra}


def link(a, an, b, bn, *relations):
    return {"from": {"release": a, "name": an}, "to": {"release": b, "name": bn},
            "relations": list(relations or ["same_item"]), "origin": RULE}


def three_release_repo(tmp_path, recs, links):
    root = make_repo(tmp_path, dataset=dict(DATASET, releases=releases("r1", "r2", "r3")), variables=[],
                     groups=[], corrections=[])
    for rel in ("r1", "r2", "r3"):
        write_jsonl(root / "metadata" / "releases" / rel / "variables.jsonl", [r for r in recs if r["release"] == rel])
    write_jsonl(root / "metadata" / "links.jsonl", links)
    return root


def test_same_name_not_connected_says_why(tmp_path):
    q = [{"text": "How many days?"}]
    recs = [var("r1", "q1", questions=q), var("r2", "q1", questions=[{"text": "How many days a week?"}]),
            var("r3", "q1", questions=[{"text": "How many days a week?"}])]
    root = three_release_repo(tmp_path, recs, [link("r2", "q1", "r3", "q1")])
    site.build(root)
    changes = read(root, "changes/r1--r2.html")
    assert "In both, under the same name, but not connected:" in changes
    assert "(its documentation differs in question wording)" in changes
    assert "its documentation differs in question wording" in read(root, "releases/r1.html")
    latest = read(root, "variables/q1.html")
    assert "its documentation differs in question wording" in latest


def test_a_different_variable_is_named_by_its_counterpart(tmp_path):
    """YRBS: sadc-2021's q26 is sadc-2023's q27; sadc-2023's q26 continues sadc-2021's q25."""
    recs = [var("r2", "q25", "Sad"), var("r2", "q26", "Suicide"),
            var("r3", "q26", "Sad"), var("r3", "q27", "Suicide")]
    root = three_release_repo(tmp_path, recs, [link("r2", "q25", "r3", "q26", "same_item", "renamed"),
                                               link("r2", "q26", "r3", "q27", "same_item", "renamed")])
    site.build(root)
    assert "a different variable: q26 in r2, q27 in r3" in read(root, "variables/q26.html")


def test_same_name_span_counts_only_that_name(tmp_path):
    """ALCDAY5 (r1) renamed ALCDAY4 (r2), and a separate ALCDAY4 in r3: r3's page says the same name is
    in r2, not r1-r2."""
    recs = [var("r1", "ALCDAY5"), var("r2", "ALCDAY4"), var("r3", "ALCDAY4", questions=[{"text": "New?"}])]
    root = three_release_repo(tmp_path, recs, [link("r1", "ALCDAY5", "r2", "ALCDAY4", "same_item", "renamed")])
    site.build(root)
    rel = read(root, "releases/r3.html")
    assert "the same name in r2, not connected" in rel and "the same name in r1–r2" not in rel
    page = read(root, "variables/ALCDAY4.html")
    assert "connects ALCDAY4 here to no other release" in page and "only in r3" not in page


def test_recode_says_what_the_comparison_covers(tmp_path):
    recs = [var("r1", "q1"), var("r2", "q1"), var("r1", "qn1", "Flag", variable_type="recode"),
            var("r2", "qn1", "Flag", variable_type="recode")]
    root = three_release_repo(tmp_path, recs, [link("r1", "q1", "r2", "q1"), link("r1", "qn1", "r2", "qn1"),
                                               link("r2", "qn1", "r2", "q1", "derived_from")])
    site.build(root)
    page = read(root, "variables/qn1.html")
    assert "The comparison covers its own documentation" in page and "(q1)" in page


def test_releases_with_gaps_are_named(tmp_path):
    recs = [var("r1", "q1"), var("r3", "q1")]
    root = three_release_repo(tmp_path, recs, [link("r1", "q1", "r3", "q1")])
    site.build(root)
    assert "r1, r3 (2)" in read(root, "releases/r3.html")


def test_codes_with_no_cases_are_marked_and_ranked_last(tmp_path):
    vals = [{"code": 1, "label": "Yes", "kind": "valid", "n": 5}]
    recs = [var("r1", "q1", values=vals), var("r2", "q1", values=vals + [{"code": 7, "label": "Seven", "kind": "valid", "n": 0}]),
            var("r1", "q2", values=vals), var("r2", "q2", values=vals + [{"code": 8, "label": "Eight", "kind": "valid", "n": 3}])]
    root = three_release_repo(tmp_path, recs, [link("r1", "q1", "r2", "q1", "codes_changed"), link("r1", "q2", "r2", "q2", "codes_changed")])
    site.build(root)
    changes = read(root, "changes/r1--r2.html")
    assert "added with no cases" in changes
    assert changes.index(">q2<") < changes.index(">q1<")         # codes with cases come first


def test_availability_by_geography_is_named_and_summed(tmp_path):
    ds = dict(DATASET, dimensions={"geography": {"label": "state", "column": "ST"}})
    st = var("r1", "ST", "State", values=[{"code": 1, "label": "Alabama", "kind": "valid"},
                                          {"code": 2, "label": "Alaska", "kind": "valid"}])
    q = var("r1", "q1", questions=[{"text": "Satisfied?"}],
            availability=[{"wave": "r1", "geography": "1", "n": 10}, {"wave": "r1", "geography": "2", "n": 5}])
    root = make_repo(tmp_path, dataset=ds, variables=[st, q], groups=[], corrections=[])
    site.build(root)
    page = read(root, "variables/q1.html")
    assert "2 states, 15 nonmissing values" in page and "Alabama" in page and "geography 1" not in page


def design_repo(tmp_path, here):
    """person_year has `here` of the design's variables; person has the rest."""
    design = {"weights": ["W"], "strata": "S", "psu": "P", "table": "person", "key": ["ID"]}
    tables = [{"id": "person", "label": "Person file", "sources": ["cb"], "key": ["ID"], "design": {k: v for k, v in design.items() if k not in ("table", "key")}},
              {"id": "py", "label": "Person-year file", "sources": ["cb"], "key": ["ID", "Y"], "design": design}]
    root = make_repo(tmp_path, dataset=dict(DATASET, releases=[dict(releases("r1")[0], tables=tables)]),
                     variables=[], groups=[], corrections=[])
    (root / "scripts").mkdir(exist_ok=True)
    (root / "scripts" / "extract.py").write_text("")
    write_jsonl(root / "metadata" / "releases" / "r1" / "person" / "variables.jsonl",
                [dict(var("r1", n), table="person") for n in ("ID", "W", "S", "P")])
    write_jsonl(root / "metadata" / "releases" / "r1" / "py" / "variables.jsonl",
                [dict(var("r1", n), table="py") for n in ["ID", "Y", "q1", *here]])
    return root


def test_design_split_between_files(tmp_path):
    """NLSY97: the weight is in person_year, the strata and PSU in person."""
    root = design_repo(tmp_path, ["W"])
    site.build(root)
    rel = read(root, "releases/r1-py.html")
    assert "(in this file)" in rel and "in the" in rel and "joined on <code>ID</code>" in rel
    page = read(root, "variables/py/q1.html")
    assert "--vars ID,Y,q1,W" in page and "The design variables <code>S</code>, <code>P</code> for this file are" in page


def test_design_all_in_the_other_file(tmp_path):
    """NHANES: none of them in this file, so today's text."""
    root = design_repo(tmp_path, [])
    site.build(root)
    rel = read(root, "releases/r1-py.html")
    assert "(in this file)" not in rel and "In the" in rel
    assert "The weights and design variables for this file are" in read(root, "variables/py/q1.html")


def test_citation_note_heads_a_suggested_citation(tmp_path):
    ds = dict(DATASET, citation="Toy. Data.", citation_note="Toy gives none; this is one way")
    root = make_repo(tmp_path, dataset=ds)
    site.build(root)
    home, about = read(root, "index.html"), read(root, "about.html")
    assert "<b>Suggested citation:</b> Toy gives none; this is one way: Toy. Data." in home
    assert "To cite" not in home.split("Suggested citation")[0][-200:]
    assert "<b>Suggested citation:</b> Toy gives none" in about
