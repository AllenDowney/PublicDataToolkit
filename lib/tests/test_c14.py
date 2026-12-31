"""C14 (alpha round 2, §2.7): links checked against the data, warnings only."""

import pandas as pd

from pdt.check import run
from test_load import PUB, link, make, rec


def reports(root):
    result = run(root, views=False)
    assert not [f for f in result.failures if f.startswith("C14")]
    return "\n".join(r for r in result.reports if r.startswith("C14"))


def test_a_same_item_link_with_no_common_value_warns(tmp_path):
    rels = [("r1", "current", None, {}, {}), ("r2", "current", None, {}, {})]
    root = make(tmp_path / "t", rels,
                {("r1", None): [rec("r1", None, "X"), rec("r1", None, "ST", role="design")],
                 ("r2", None): [rec("r2", None, "X"), rec("r2", None, "ST", role="design")]},
                {("r1", None): pd.DataFrame({"X": [1, 2], "ST": [1, 2]}, dtype=object),
                 ("r2", None): pd.DataFrame({"X": [10, 20], "ST": [30, 40]}, dtype=object)},
                [link(("r1", "X"), ("r2", "X"), ["same_item"], tab=None),
                 {**link(("r1", "ST"), ("r2", "ST"), ["same_item"], tab=None), "note": "Renumbered each year."}])
    text = reports(root)
    assert "1 links compared in the data; 1 with no value in common" in text
    assert "r1 X -> r2 X (same_item)" in text and "ST" not in text        # a design variable with a note: skipped


def test_a_cumulative_release_compared_in_shared_waves(tmp_path):
    rels = [("c1", "superseded", None, {}, {}), ("c2", "current", None, {}, {})]
    dims = {"wave": {"label": "year", "column": "YEAR"}}
    recs = lambda rel: [rec(rel, None, "YEAR"), rec(rel, None, "A"), rec(rel, None, "B")]
    root = make(tmp_path / "c", rels, {("c1", None): recs("c1"), ("c2", None): recs("c2")},
                {("c1", None): pd.DataFrame({"YEAR": [1, 1, 2], "A": [5, 6, 7], "B": [1, 1, 1]}, dtype=object),
                 ("c2", None): pd.DataFrame({"YEAR": [1, 1, 2, 3], "A": [5, 6, 7, 8], "B": [1, 2, 1, 1]}, dtype=object)},
                [link(("c1", n), ("c2", n), ["same_item"], tab=None) for n in ("YEAR", "A", "B")], dims=dims)
    import yaml
    ds = yaml.safe_load((root / "dataset.yaml").read_text())
    ds["releases"][1]["supersedes"] = "c1"
    (root / "dataset.yaml").write_text(yaml.safe_dump(ds))
    text = reports(root)
    assert "c1 -> c2: in the 2 shared YEAR values, 1 linked variables have the same values" in text
    assert "warning: c1 -> c2: values differ in the shared YEAR values for B -> B" in text


def test_labels_blanked_in_a_new_release(tmp_path):
    coded = lambda rel, label: rec(rel, None, "Q", values=[{"code": 1, "label": label, "kind": "valid", "origin": PUB}])
    rels = [("r1", "current", None, {}, {}), ("r2", "current", None, {}, {})]
    root = make(tmp_path / "b", rels, {("r1", None): [coded("r1", "Yes")], ("r2", None): [coded("r2", "")]},
                {("r1", None): pd.DataFrame({"Q": [1]}, dtype=object), ("r2", None): pd.DataFrame({"Q": [1]}, dtype=object)})
    assert "1 variables have the same codes as the release before but no value labels" in reports(root)


def test_a_same_item_link_with_few_values_in_common_warns(tmp_path):
    """BRFSS _STSTR 2012 -> 2013: strata redefined under a same_item link, a few codes in common by chance.
    Free text ("other, specify") with many values isn't compared."""
    rels = [("r1", "current", None, {}, {}), ("r2", "current", None, {}, {})]
    st = lambda rel: rec(rel, None, "ST", role="design", measure="categorical")
    os_ = lambda rel: rec(rel, None, "OTHER_OS", storage_type="string")
    root = make(tmp_path / "f", rels, {("r1", None): [st("r1"), os_("r1")], ("r2", None): [st("r2"), os_("r2")]},
                {("r1", None): pd.DataFrame({"ST": list(range(100)), "OTHER_OS": [f"a{i}" for i in range(100)]}, dtype=object),
                 ("r2", None): pd.DataFrame({"ST": list(range(95, 295, 2)), "OTHER_OS": [f"b{i}" for i in range(100)]}, dtype=object)},
                [link(("r1", n), ("r2", n), ["same_item"], tab=None) for n in ("ST", "OTHER_OS")])
    text = reports(root)
    assert "same_item links whose two variables have less than half their values in common" in text
    assert "r1 ST -> r2 ST (3 values in common, of 100 and 100)" in text and "OTHER_OS" not in text


def test_superseding_comparison_skips_ids_and_normalizes_values(tmp_path):
    """Review 5 and 6: a case id renumbered across the cumulative files isn't compared; Int64 1 is Float64 1.0, and
    nulls are alike."""
    import yaml
    rels = [("c1", "superseded", None, {}, {}), ("c2", "current", None, {}, {})]
    dims = {"wave": {"label": "year", "column": "YEAR"}}
    recs = lambda rel: [rec(rel, None, "YEAR"), rec(rel, None, "ID", role="identifier"),
                        rec(rel, None, "A", storage_type="float")]
    root = make(tmp_path / "n", rels, {("c1", None): recs("c1"), ("c2", None): recs("c2")},
                {("c1", None): pd.DataFrame({"YEAR": [1, 1], "ID": [1, 2], "A": [1, None]}, dtype=object),
                 ("c2", None): pd.DataFrame({"YEAR": [1, 1, 2], "ID": [7, 8, 9], "A": [1.0, float("nan"), 3.5]},
                                            dtype=object)},
                [link(("c1", n), ("c2", n), ["same_item"], tab=None) for n in ("YEAR", "ID", "A")], dims=dims)
    ds = yaml.safe_load((root / "dataset.yaml").read_text())
    ds["releases"][1]["supersedes"] = "c1"
    (root / "dataset.yaml").write_text(yaml.safe_dump(ds))
    text = reports(root)
    assert "1 linked variables have the same values" in text and "values differ" not in text


def test_free_text_and_numbers_as_text_and_blank_labels_of_ids(tmp_path):
    """Task 102: free text with few answers isn't compared (HINTS CaOther_OS); '09' as text and 9 are one value
    (Pulse EST_ST); identifiers, weights and plausible values aren't expected to have labels (PISA)."""
    rels = [("r1", "current", None, {}, {}), ("r2", "current", None, {}, {})]
    labeled = [{"code": 9997, "label": "N/A", "kind": "missing", "origin": PUB}]
    blank = [{"code": 9997, "kind": "missing", "origin": PUB}]
    recs = lambda rel, vals: [rec(rel, None, "OTHER_OS", storage_type="string"),
                              rec(rel, None, "ST", storage_type="string" if rel == "r1" else "integer",
                                  measure="categorical"),
                              rec(rel, None, "W", role="weight", values=vals),
                              rec(rel, None, "PV1", measure="continuous", values=vals),
                              rec(rel, None, "PV2", values=vals)]
    root = make(tmp_path / "x", rels, {("r1", None): recs("r1", labeled), ("r2", None): recs("r2", blank)},
                {("r1", None): pd.DataFrame({"OTHER_OS": ["lung", "skin"], "ST": ["09", "10"],
                                             "W": [1, 2], "PV1": [1, 2], "PV2": [1, 2]}, dtype=object),
                 ("r2", None): pd.DataFrame({"OTHER_OS": ["bone", "eye"], "ST": [9, 10],
                                             "W": [1, 2], "PV1": [1, 2], "PV2": [1, 2]}, dtype=object)},
                [link(("r1", n), ("r2", n), ["same_item"], tab=None) for n in ("OTHER_OS", "ST")],
                extra={})
    groups = [{"id": "pv", "kind": "plausible_values", "origin": {"origin": "publisher"},
               "members": [{"release": "r2", "name": "PV2"}]}]
    import json
    (root / "metadata" / "groups.jsonl").write_text("".join(json.dumps(g) + "\n" for g in groups))
    text = reports(root)
    assert "1 links compared in the data; 0 with no value in common, 0 same_item links with few" in text
    assert "no value labels" not in text
