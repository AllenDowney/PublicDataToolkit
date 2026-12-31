"""Concepts across tables (v0.6.0, group 6): NHIS moved its adult file from samadult to adult in 2019."""

import pandas as pd
import pytest
import yaml

from pdt.check import Repo, Result, check_concepts
from pdt.loader import LoadError, load
from test_load import make, rec

ORIGIN = {"origin": "hand", "author": "t", "date": "2026-12-08"}


@pytest.fixture
def nhis_like(tmp_path):
    """r1 and r2 have samadult (SEX, BMI, WT); r3 and r4 have adult (SEX_A, BMICAT_A, WT_A), and a person table."""
    rels = [("r1", "current", ["samadult"], {"samadult": ["HHX"]}, {"samadult": {"weights": ["WT"]}}),
            ("r2", "current", ["samadult"], {"samadult": ["HHX"]}, {"samadult": {"weights": ["WT"]}}),
            ("r3", "current", ["adult", "person"], {"adult": ["HHX"], "person": ["HHX"]}, {"adult": {"weights": ["WT_A"]}}),
            ("r4", "current", ["adult"], {"adult": ["HHX"]}, {"adult": {"weights": ["WT_A"]}})]
    old = lambda r: [rec(r, "samadult", n, label=l) for n, l in (("HHX", "id"), ("SEX", "Sex"), ("BMI", "BMI"),
                                                                 ("WT", "Weight"))]
    new = lambda r: [rec(r, "adult", n, label=l) for n, l in (("HHX", "id"), ("SEX_A", "Sex of adult"),
                                                              ("BMICAT_A", "BMI category"), ("WT_A", "Weight"))]
    frame = lambda cols, k: pd.DataFrame({c: [k + i for i in range(2)] for c in cols}, dtype=object)
    records = {("r1", "samadult"): old("r1"), ("r2", "samadult"): old("r2"), ("r3", "adult"): new("r3"),
               ("r4", "adult"): new("r4"), ("r3", "person"): [rec("r3", "person", "HHX"), rec("r3", "person", "AGE")]}
    data = {("r1", "samadult"): frame(["HHX", "SEX", "BMI", "WT"], 10), ("r2", "samadult"): frame(["HHX", "SEX", "BMI", "WT"], 20),
            ("r3", "adult"): frame(["HHX", "SEX_A", "BMICAT_A", "WT_A"], 30), ("r4", "adult"): frame(["HHX", "SEX_A", "BMICAT_A", "WT_A"], 40),
            ("r3", "person"): frame(["HHX", "AGE"], 50)}
    concepts = [
        {"id": "sex", "table": "adult", "label": "Sex", "unit": "1 male, 2 female", "origin": ORIGIN,
         "members": [{"release": "r1", "table": "samadult", "name": "SEX"}, {"release": "r2", "table": "samadult", "name": "SEX"},
                     {"release": "r3", "name": "SEX_A"}, {"release": "r4", "name": "SEX_A"}]},
        {"id": "bmi", "table": "adult", "label": "BMI", "unit": "category", "origin": ORIGIN,
         "members": [{"release": "r2", "table": "samadult", "name": "BMI"}, {"release": "r3", "name": "BMICAT_A"},
                     {"release": "r4", "name": "BMICAT_A"}]}]
    return make(tmp_path / "nhis", rels, records, data, extra={"concepts": concepts})


def test_one_call_across_the_redesign(nhis_like):
    res = load(nhis_like, ["sex", "bmi"], design=True)
    df, rep = res.data, res.report
    assert df["release"].tolist() == ["r1", "r1", "r2", "r2", "r3", "r3", "r4", "r4"]
    assert df["sex"].tolist() == [10, 11, 20, 21, 30, 31, 40, 41]
    assert df["bmi"].isna().tolist()[:2] == [True, True] and df["bmi"].tolist()[2:4] == [20, 21]
    assert df["design_weight"].tolist() == [10, 11, 20, 21, 30, 31, 40, 41]
    assert rep.table == "samadult (r1, r2), adult (r3, r4)"
    assert rep.columns["sex"]["by_release"]["r1"]["table"] == "samadult"
    assert rep.columns["sex"]["by_release"]["r4"]["table"] == "adult"
    assert rep.availability["bmi"]["r1"] == "not_declared"
    assert list(df.columns)[:2] == ["release", "HHX"]
    result = Result()
    check_concepts(Repo.load(nhis_like), result)
    assert not result.failures


def test_table_given_marks_other_tables_and_mixing_is_refused(nhis_like):
    res = load(nhis_like, ["sex"], table="adult")
    assert res.report.availability["sex"] == {"r3": "present", "r4": "present"}
    assert res.report.releases["skipped"] == {"r1": "no adult table", "r2": "no adult table"}
    with pytest.raises(LoadError, match="name one with table=.*or ask only for concepts"):
        load(nhis_like, ["sex", "SEX_A"])
    path = nhis_like / "dataset.yaml"
    ds = yaml.safe_load(path.read_text())
    ds["concepts"].append({"id": "age", "table": "person", "label": "Age", "unit": "years", "origin": ORIGIN,
                           "members": [{"release": "r3", "name": "AGE"}]})
    path.write_text(yaml.safe_dump(ds))
    with pytest.raises(LoadError, match="in release r3, sex is in table adult; age is in table person"):
        load(nhis_like, ["sex", "age"])


def test_labels_keys_and_joins_follow_each_table(nhis_like):
    """Green on pdt-nhis: the concept caution's labels for members in the concept's own table, and the key and
    the joins, which hold per table, said per table and its releases."""
    path = nhis_like / "dataset.yaml"
    ds = yaml.safe_load(path.read_text())
    for r in ds["releases"][:2]:
        r["tables"][0]["references"] = [{"columns": ["HHX"], "table": "person"}]
    path.write_text(yaml.safe_dump(ds))
    rep = load(nhis_like, ["sex"]).report
    text = str(rep)
    assert "r3 SEX_A: 'Sex of adult'" in text and "None" not in text
    assert rep.key["by_table"] == [{"table": "samadult", "releases": ["r1", "r2"], "columns": ["release", "HHX"]},
                                   {"table": "adult", "releases": ["r3", "r4"], "columns": ["release", "HHX"]}]
    assert "(release, HHX) in samadult (r1, r2); (release, HHX) in adult (r3, r4)" in text
    assert rep.references == [{"columns": ["HHX"], "table": "person", "releases": ["r1", "r2"]}]
    assert "join: (HHX) -> table person (HHX), within each release of r1, r2" in text


def test_a_concept_load_within_one_table(nhis_like):
    """Review 1: a concept-only load whose releases are all in one table (adult only) still reads the concept."""
    res = load(nhis_like, ["sex"], releases=["r3", "r4"])
    assert res.data["sex"].tolist() == [30, 31, 40, 41] and res.report.table == "adult"


def test_table_given_cautions_about_a_concepts_other_table(nhis_like):
    """Task 102: obese with table="adult" lost 2016-2018, in samadult, without a word."""
    rep = load(nhis_like, ["sex"], table="adult").report
    (c,) = [c for c in rep.cautions if c["kind"] == "table"]
    assert c["column"] == "sex" and "r1, r2 in samadult" in c["text"] and "leave out table=" in c["text"]
    assert "caution, sex: a concept across tables" in str(rep)


def test_index_lists_a_concepts_tables(nhis_like):
    from pdt.views import render_lineage_overview
    text = "\n".join(render_lineage_overview(Repo.load(nhis_like)))
    assert "| `sex` | samadult (r1" in text and "adult (r3" in text
