"""Task 82 phase 3: replicate sets per weight, name patterns in extracts and commands, and the
comparison rules for listed values and missing codes labeled in one release only."""

import pytest

from pdt.design import replicate_columns, replicate_sets
from pdt.diff import code_changes
from pdt.extract import _names
from pdt.site import Site

DESIGN = {"weights": ["WGTHHCY", {"name": "V2116", "replicates": {"prefix": "HHREPWGT", "n": 3}}],
          "strata": "V2117", "psu": "V2118",
          "replicates": {"prefix": "HHREPWGTCY", "n": 3, "method": "fay", "fay_factor": 0.5}}


def test_replicate_sets_one_per_weight():
    sets = replicate_sets(DESIGN)
    assert [w for w, _ in sets] == ["WGTHHCY", "V2116"]
    second = sets[1][1]["replicates"]
    assert second["method"] == "fay" and second["fay_factor"] == 0.5        # inherited
    assert replicate_columns(sets[1][1])[1] == ["HHREPWGT1", "HHREPWGT2", "HHREPWGT3"]
    assert replicate_sets({"weights": ["W"]}) == []


def test_names_pattern():
    records = {n: {} for n in ["ID", "TUFNWGTP", "TUFNWGTP001", "TUFNWGTP002", "AGE"]}
    report = []
    assert _names(records, "TUFNWGTP[0-9]*", report) == ["TUFNWGTP001", "TUFNWGTP002"]
    assert report == ["TUFNWGTP[0-9]*: 2 variables, TUFNWGTP001 to TUFNWGTP002"]
    assert _names(records, "age", []) == ["AGE"]
    with pytest.raises(KeyError):
        _names(records, "X*", [])


def test_name_pattern_in_commands():
    cols = [f"R{i}" for i in range(1, 6)]
    assert Site.name_pattern(cols, cols + ["R", "ID"]) == ["R[0-9]*"]
    assert Site.name_pattern(cols, cols + ["R9"]) == cols                   # the pattern would take R9 too
    assert Site.name_pattern(cols[:3], cols[:3]) == cols[:3]                # too short to bother


def test_listed_fractional_values_are_not_codes():
    a = {"values": [{"code": 0, "label": "0", "kind": "valid"}, {"code": 0.5, "label": "0.5", "kind": "valid"}]}
    b = {"values": [{"code": 0, "label": "0", "kind": "valid"}, {"code": 0.75, "label": "0.75", "kind": "valid"}]}
    assert "added" not in code_changes(a, b) and "dropped" not in code_changes(a, b)
    a = {"values": [{"code": 1, "label": "1", "kind": "valid"}]}           # a count's new value is still listed
    b = {"values": [{"code": 1, "label": "1", "kind": "valid"}, {"code": 3, "label": "3", "kind": "valid"}]}
    assert code_changes(a, b)["added"][0]["code"] == 3


def test_missing_code_labeled_in_one_release_only():
    a = {"values": [{"code": ".", "kind": "missing"}]}
    b = {"values": [{"code": ".", "label": "Missing", "kind": "missing"}]}
    out = code_changes(a, b)
    assert "relabeled" not in out and out["relabeled_text_only"][0]["code"] == "."
