"""Derived variables (pdt.derive, STANDARD.md §5.7): computed at make data, stored, read by load,
checked by recomputation."""

import json

import pandas as pd
import pytest
import yaml

from pdt import derive
from pdt.check import Repo, Result, check_derived, check_derived_data
from pdt.loader import load
from pdt.release import write_release

PUB = {"origin": "publisher", "source": "cb"}
HAND = {"origin": "hand", "author": "t", "date": "2026-12-01"}


def rec(name, values=(), **extra):
    return {"dataset": "toy", "release": "r1", "table": "f", "name": name, "storage_type": "integer",
            "values": list(values), "provenance": {"record": PUB}, **extra}


def code(c, label, kind="valid", types=None):
    v = {"code": c, "label": label, "kind": kind, "origin": PUB}
    if types:
        v["missing_types"] = types
    return v


NA = code(99999, "Not ascertained", "missing", ["no_answer"])
SOURCE = [
    rec("CASEID"),
    rec("QDICMO", [NA]),
    rec("FMARITAL", [code(1, "Married"), code(6, "Never formally married")]),
    rec("FMARNO", [code(".", "Inap", "missing", ["inap"])]),
    rec("F19", [NA]),
    rec("F15", [NA]),
    rec("END", [code(3, "Death"), code(4, "Divorce"), code(5, "Separation"), code(9, "NA", "missing", ["no_answer"])]),
]
RAW = pd.DataFrame({
    "CASEID": [1, 2, 3, 4],
    "QDICMO": [1050, 91055, 99999, 1060],
    "FMARITAL": [1, 6, 1, 1],
    "FMARNO": [1, None, 2, 1],
    "F19": [None, None, 900, None],
    "F15": [950, None, 980, 99999],
    "END": [4, 5, 9, 3],
}, dtype=object)


def derived(name, recipe, values=()):
    return rec(name, values, derived={"recipe": recipe, "origin": HAND, "note": "test"})


DERIVED = [
    derived("QDICMO_H", {"op": "subtract_above", "input": "QDICMO", "threshold": 90000, "offset": 90000}, [NA]),
    derived("QDICMO_MU_H", {"op": "compare", "input": "QDICMO", "test": ">=", "value": 90000}, [NA]),
    derived("EVRMARRY_H", {"op": "compare", "input": "FMARITAL", "test": "!=", "value": 6}),
    derived("FIRST_H", {"op": "coalesce", "inputs": [{"input": "F19"},
                                                     {"input": "F15", "when": {"input": "FMARNO", "test": "==", "value": 1}}]},
            [NA]),
    derived("END_H", {"op": "recode", "input": "END", "map": {"4": 1, "5": 2, "3": 3}},
            [code(1, "Divorced"), code(2, "Separated"), code(3, "Widowed"), code(9, "NA", "missing", ["no_answer"])]),
]


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "toy"
    d = root / "metadata" / "releases" / "r1" / "f"
    d.mkdir(parents=True)
    (root / "dataset.yaml").write_text(yaml.safe_dump({
        "id": "toy", "standard_version": "0.1", "naming": {"case": "upper", "derived_suffix": "_H"},
        "terms": {"data": "ship", "documentation": "ship", "metadata": "ship"},
        "releases": [{"id": "r1", "status": "current", "sources": ["dat"],
                      "tables": [{"id": "f", "sources": ["dat"], "key": ["CASEID"]}]}]}))
    (root / "sources.yaml").write_text(yaml.safe_dump({"sources": [
        {"id": "dat", "kind": "data", "redistribution": "ship", "acquisition": "manual"}]}))
    (d / "variables.jsonl").write_text("".join(json.dumps(r) + "\n" for r in SOURCE))
    (d / "derived_variables.jsonl").write_text("".join(json.dumps(r) + "\n" for r in DERIVED))
    asked = []

    def reader(rel, tab, names):
        asked.extend(names)
        return RAW[names], "dat"
    write_release(root, reader, log=lambda *a: None)
    return root, asked


def test_computed_at_make_data_and_read_by_load(repo):
    repo, asked = repo
    assert not any(n.endswith("_H") for n in asked)               # the reader is asked for inputs only
    d = load(repo, ["QDICMO_H", "QDICMO_MU_H", "EVRMARRY_H", "FIRST_H", "END_H"], table="f").data
    assert d["QDICMO_H"].tolist()[:2] == [1050, 1055] and pd.isna(d["QDICMO_H"][2])
    assert d["QDICMO_MU_H"].tolist()[:2] == [0, 1] and pd.isna(d["QDICMO_MU_H"][2])
    assert d["EVRMARRY_H"].tolist() == [1, 0, 1, 1]
    # FIRST_H: F19 where valid, else F15 when FMARNO == 1; row 3 has FMARNO 2, row 4's F15 is a missing code
    assert d["FIRST_H"][0] == 950 and pd.isna(d["FIRST_H"][1]) and d["FIRST_H"][2] == 900 and pd.isna(d["FIRST_H"][3])
    assert d["END_H"].tolist()[:2] == [1, 2] and pd.isna(d["END_H"][2]) and d["END_H"][3] == 3


def test_checks(repo):
    repo, _ = repo
    r = Repo.load(repo)
    result = Result()
    check_derived(r, result)
    assert not result.failures
    from pdt import data
    frame = data.read(repo / "data" / "processed" / "toy-r1-f.parquet")
    records = r.tables["r1"]["f"]
    result = Result()
    check_derived_data("r1/f", frame, records, result)
    assert not result.failures
    changed = [dict(x, derived={**x["derived"], "recipe": {**x["derived"]["recipe"], "offset": 80000}})
               if x["name"] == "QDICMO_H" else x for x in records]
    result = Result()
    check_derived_data("r1/f", frame, changed, result)
    assert any("QDICMO_H: the stored values differ" in f for f in result.failures)


def test_check_problems(tmp_path):
    from types import SimpleNamespace
    recs = SOURCE + [derived("BAD", {"op": "nope", "input": "X"}),
                     derived("A_H", {"op": "copy", "input": "B_H"}), derived("B_H", {"op": "copy", "input": "A_H"})]
    r = SimpleNamespace(dataset={"naming": {"derived_suffix": "_H"}}, tables={"r1": {"f": recs}})
    result = Result()
    check_derived(r, result)
    text = " | ".join(result.failures)
    assert "unknown op 'nope'" in text and "isn't in this release" in text and "must end with _H" in text
    assert "cycle" in text


def test_recipe_errors():
    with pytest.raises(derive.RecipeError, match="unknown test"):
        derive.compute({"op": "compare", "input": "A", "test": "~", "value": 1}, {"A": [1]}, {})


def test_derived_names_join_across_releases():
    """One derived name in a table is one variable across releases, without a link."""
    from types import SimpleNamespace
    from pdt import chains
    d1 = {"name": "EVRMARRY_H", "derived": {"recipe": {"op": "copy", "input": "A"}}}
    d2 = {"name": "EVRMARRY_H", "derived": {"recipe": {"op": "copy", "input": "B"}}}
    r = SimpleNamespace(dataset={"releases": [{"id": "1"}, {"id": "2"}]}, links=[],
                        tables={"1": {"f": [{"name": "A"}, d1]}, "2": {"f": [{"name": "B"}, d2]}})
    cs, order = chains.build(r)
    joined = [c for c in cs if any(m[2] == "EVRMARRY_H" for m in c.members)]
    assert len(joined) == 1 and [m[0] for m in joined[0].members] == ["1", "2"]


def test_subtract_above_with_an_upper_bound():
    r = {"op": "subtract_above", "input": "D", "threshold": 90000, "offset": 90000, "below": 99000}
    assert derive.compute(r, {"D": [1050, 91055, 99595]}, {}) == [1050, 1055, 99595]
    assert "below 99,000" in derive.describe(r)


def test_text_inputs_match_exactly():
    """CDC's `$` columns hold "1", not 1 (Task 103): text is matched by its exact text."""
    text = {"storage_type": "string", "values": [code(" ", "Missing", "missing", ["no_answer"])]}
    records = {"RACEETH": text, "Q66": text}
    raceeth = ["1", " 1", "1 ", "2", " ", "", None, "9"]
    recode = {"op": "recode", "input": "RACEETH", "map": {"1": 1, " 1": 1, "1 ": 1, "2": 2, "9": None}}
    assert derive.compute(recode, {"RACEETH": raceeth}, records) == [1, 1, 1, 2, " ", "", None, None]
    q66 = ["1", "2", "6", " "]
    compare = {"op": "compare", "input": "Q66", "test": "in", "value": ["2", "3"]}
    assert derive.compute(compare, {"Q66": q66}, records) == [0, 1, 0, " "]
    assert derive.compute({"op": "compare", "input": "Q66", "test": "==", "value": 2}, {"Q66": q66}, records) \
        == [0, 0, 0, " "]                                             # the number 2 isn't the text "2"
    with pytest.raises(derive.RecipeError, match="doesn't apply to text"):
        derive.compute({"op": "compare", "input": "Q66", "test": ">", "value": "1"}, {"Q66": q66}, records)
    coalesce = {"op": "coalesce", "inputs": [{"input": "Q66"}, {"input": "RACEETH"}]}
    assert derive.compute(coalesce, {"Q66": [" ", "2"], "RACEETH": ["1", "1"]}, records) == ["1", "2"]
    assert '"1 "→1' in derive.describe(recode) and "9→missing" in derive.describe(recode)


def test_recode_null_sends_a_numeric_code_to_missing():
    records = {"SEXID": {"values": []}}
    recode = {"op": "recode", "input": "SEXID", "map": {"6": None}}
    assert derive.compute(recode, {"SEXID": [1, 6, 2]}, records) == [1, None, 2]
