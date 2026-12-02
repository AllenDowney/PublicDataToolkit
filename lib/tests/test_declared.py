"""Declared fields override the inference (Task 82 phase 2, planning/v03_refactor.md, "Phase 2
specification"): pdt.declared, the site model that reads it, and check C13."""

import shutil
from pathlib import Path

import pytest
import yaml

from pdt import declared
from pdt.check import Repo, Result, check_declared
from pdt.sitemodel import SiteModel

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "sites"


def test_release_kind():
    ds = {"dimensions": {"wave": {"column": "year"}}, "releases": [{"id": "a"}, {"id": "b", "kind": "compiled"}]}
    assert declared.release_kind(ds, "a", [2020, 2022]) == ("cumulative", True)
    assert declared.release_kind(ds, "a", [2020]) == ("wave", True)
    assert declared.release_kind(ds, "b", [2020]) == ("compiled", False)
    assert declared.release_kind({"releases": [{"id": "a"}]}, "a", [1, 2]) == ("wave", True)  # no wave column


def test_table_shape():
    wide = [{"name": "X", "source_columns": ["X_1", "X_2"]}]
    assert declared.table_shape(None, wide) == ("long_from_wide", True)
    assert declared.table_shape("as_published", wide) == ("as_published", False)
    assert declared.table_shape(None, [{"name": "X"}]) == ("as_published", False)


def test_held_elsewhere():
    d = {"weights": ["W"], "strata": "S", "psu": "P", "table": "person", "key": ["ID"]}
    assert declared.held_elsewhere(d, "year", {"W"}) == ({"S", "P"}, True)
    assert declared.held_elsewhere({**d, "table_holds": ["S"]}, "year", {"W"}) == ({"S"}, False)
    assert declared.held_elsewhere(d, "person", set()) == (set(), False)


def test_is_role_and_weight_for():
    assert declared.is_role({"role": "observed"}, "answer", True) is False
    assert declared.is_role({}, "answer", True) is True
    assert declared.is_role({"role": "answer"}, "answer", False) is True
    d = {"weights": ["PERWT", {"name": "SAQWT", "applies_to": ["saq"]}]}
    assert declared.weight_for(d, {"name": "ADNERV"}, ["saq"]) == "SAQWT"
    assert declared.weight_for(d, {"name": "AGE"}) is None


@pytest.fixture
def nlsy(tmp_path):
    root = tmp_path / "pdt-nlsy97"
    shutil.copytree(FIXTURES / "pdt-nlsy97", root)
    return root


def edit_dataset(root, fn):
    p = root / "dataset.yaml"
    ds = yaml.safe_load(p.read_text())
    fn(ds)
    p.write_text(yaml.safe_dump(ds, sort_keys=False, allow_unicode=True))


def test_declared_overrides_in_the_model(nlsy):
    """NLSY97's person_year: reshaped and with strata and PSU in person, by inference; declaring
    as_published and table_holds changes both facts."""
    m = SiteModel(nlsy)
    recs = [m.records[k] for k in m.records if k[1] == "person_year"]
    assert m.reshaped("1997-2023", "person_year", recs)
    assert m.design_of("1997-2023", "person_year")["strata"][0]["elsewhere"]

    def declare(ds):
        rel = ds["releases"][0]
        t = next(t for t in rel["tables"] if t["id"] == "person_year")
        t["shape"] = "as_published"
        d = t.get("design") or rel.get("design") or ds["design"]
        d["table_holds"] = [d["psu"]]
    edit_dataset(nlsy, declare)
    m = SiteModel(nlsy)
    assert not m.reshaped("1997-2023", "person_year", recs)
    d = m.design_of("1997-2023", "person_year")
    assert not d["strata"][0]["elsewhere"] and d["psu"][0]["elsewhere"]


def test_c13(nlsy):
    res = Result()
    check_declared(Repo.load(nlsy), res)
    found = " ".join(res.reports)
    assert "releases[].kind inferred for 1" in found and "tables[].shape inferred for 1" in found
    assert "role inferred" in found

    def declare(ds):
        rel = ds["releases"][0]
        rel["kind"] = "cumulative"
        t = next(t for t in rel["tables"] if t["id"] == "person_year")
        t["shape"] = "long_from_wide"
        d = t.get("design") or rel.get("design") or ds["design"]
        d["table_holds"] = [d["strata"], d["psu"]]
    edit_dataset(nlsy, declare)
    res = Result()
    check_declared(Repo.load(nlsy), res)
    assert [r for r in res.reports if "kind" in r or "shape" in r or "table_holds" in r] == []


def test_role_provenance_validates():
    """A build records where a role came from in provenance.fields (Task 82 phase 2; green's NSDUH)."""
    import json
    root = Path(__file__).resolve().parents[2] / "schema"
    schema = json.loads((root / "variable.schema.json").read_text())
    fields = schema["properties"]["provenance"]["properties"]["fields"]["propertyNames"]["enum"]
    assert "role" in fields


def test_no_design_no_declared_file_weight():
    """With no design, a record measured as a weight is still taken as the file's weight where roles aren't
    declared (the old guess), but a declared weight isn't (NCVS: V2116 isn't BJS's analysis weight)."""
    m = SiteModel(FIXTURES / "pdt-fars")
    rec = next(x for r, t, x in m.index.entries if r == "2024" and t == "person" and x["name"] == "AGE")
    rec["measure"] = "weight"
    assert m.file_examples("2024", "person")[1] == ["AGE"]
    rec["role"] = "weight"
    assert m.file_examples("2024", "person")[1] == []
