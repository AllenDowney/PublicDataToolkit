"""Tests for pdt.load (planning/load_contract.md): the layer-1 interface tests of Task 85."""

import json
from pathlib import Path

import pandas as pd
import pytest
import yaml

from pdt.loader import LoadError, load
from pdt.release import write_release

PUB = {"origin": "publisher", "source": "cb"}


def rec(rel, tab, name, **extra):
    return {"dataset": "toy", "release": rel, **({"table": tab} if tab else {}), "name": name,
            "storage_type": "integer", "provenance": {"record": PUB}, **extra}


def dk(code):
    return {"code": code, "label": "DK", "kind": "missing", "missing_types": ["dk"], "origin": PUB}


def make(root, releases, records, data, links=(), design=None, dims=None, extra=None):
    """releases: [(id, status, [tables or None], {table: key}, {table: design})]; records and data by (rel, tab)."""
    ds = {"id": "toy", "standard_version": "0.1", "naming": {"case": "mixed", "standard_case": "upper"},
          "terms": {"data": "ship", "documentation": "ship", "metadata": "ship"}, "releases": [], **(extra or {})}
    if design:
        ds["design"] = design
    if dims:
        ds["dimensions"] = dims
    for rid, status, tabs, keys, designs in releases:
        r = {"id": rid, "status": status, "sources": ["dat"]}
        if tabs:
            r["tables"] = [{"id": t, "sources": ["dat"], **({"key": keys[t]} if t in keys else {}),
                            **({"design": designs[t]} if t in designs else {})} for t in tabs]
        elif None in keys:
            r["key"] = keys[None]
        ds["releases"].append(r)
    (root / "metadata").mkdir(parents=True)
    (root / "dataset.yaml").write_text(yaml.safe_dump(ds))
    (root / "sources.yaml").write_text(yaml.safe_dump({"sources": [
        {"id": "dat", "kind": "data", "redistribution": "ship", "acquisition": "manual"}]}))
    for (rel, tab), recs in records.items():
        d = root / "metadata" / "releases" / rel / (tab or "")
        d.mkdir(parents=True, exist_ok=True)
        (d / "variables.jsonl").write_text("".join(json.dumps(x) + "\n" for x in recs))
    (root / "metadata" / "links.jsonl").write_text("".join(json.dumps(x) + "\n" for x in links))
    write_release(root, lambda rel, tab, names: (data[(rel, tab)][names], "dat"), log=lambda *a: None)
    return root


def link(a, b, rels, tab="f"):
    return {"from": {"release": a[0], "table": tab, "name": a[1]}, "to": {"release": b[0], "table": tab, "name": b[1]},
            "relations": rels, "origin": {"origin": "rule", "rule": "t", "rule_version": "1", "source": "cb"}}


@pytest.fixture
def nsfg_like(tmp_path):
    """Three releases, a female table in each, a male table in the last two. MAR in r1 is MARITAL later
    (renamed); AGE has an implied decimal in r2; WT is each release's weight under its own name; CaseID
    is the publisher's spelling in r3; KID is only in r3."""
    rels = [("r1", "current", ["f"], {"f": ["CASEID"]}, {"f": {"weights": ["W1"]}}),
            ("r2", "current", ["f", "m"], {"f": ["CASEID"], "m": ["CASEID"]},
             {"f": {"weights": ["W2"], "strata": "SEST", "psu": "SECU"}, "m": {"weights": ["W2"]}}),
            ("r3", "current", ["f", "m"], {"f": ["CASEID"], "m": ["CASEID"]},
             {"f": {"weights": ["W3"], "strata": "SEST", "psu": "SECU", "note": "Final weight."},
              "m": {"weights": ["W3"]}})]
    records = {
        ("r1", "f"): [rec("r1", "f", "CASEID"), rec("r1", "f", "MAR", values=[dk(9)]), rec("r1", "f", "AGE"),
                      rec("r1", "f", "W1")],
        ("r2", "f"): [rec("r2", "f", "CASEID"), rec("r2", "f", "MARITAL", values=[dk(9)]),
                      rec("r2", "f", "AGE", implied_decimals=1), rec("r2", "f", "W2"), rec("r2", "f", "SEST"),
                      rec("r2", "f", "SECU")],
        ("r2", "m"): [rec("r2", "m", "CASEID"), rec("r2", "m", "W2")],
        ("r3", "f"): [rec("r3", "f", "CASEID", published_name="CaseID"), rec("r3", "f", "MARITAL", values=[dk(9)]),
                      rec("r3", "f", "AGE"), rec("r3", "f", "KID"), rec("r3", "f", "W3"), rec("r3", "f", "SEST"),
                      rec("r3", "f", "SECU")],
        ("r3", "m"): [rec("r3", "m", "CASEID", published_name="CaseID"), rec("r3", "m", "W3")],
    }
    data = {
        ("r1", "f"): pd.DataFrame({"CASEID": [1, 2], "MAR": [1, 9], "AGE": [20, 30], "W1": [100, 200]}, dtype=object),
        ("r2", "f"): pd.DataFrame({"CASEID": [1, 2, 3], "MARITAL": [2, 1, 9], "AGE": [215, 305, 400],
                                   "W2": [10, 20, 30], "SEST": [1, 1, 2], "SECU": [1, 2, 1]}, dtype=object),
        ("r2", "m"): pd.DataFrame({"CASEID": [7], "W2": [5]}, dtype=object),
        ("r3", "f"): pd.DataFrame({"CaseID": [5, 6], "MARITAL": [1, 2], "AGE": [25, 35], "KID": [0, 2],
                                   "W3": [7, 8], "SEST": [1, 2], "SECU": [1, 1]}, dtype=object),
        ("r3", "m"): pd.DataFrame({"CaseID": [8], "W3": [6]}, dtype=object),
    }
    links = [link(("r1", "MAR"), ("r2", "MARITAL"), ["renamed"]), link(("r2", "MARITAL"), ("r3", "MARITAL"), ["same_item"]),
             link(("r1", "AGE"), ("r2", "AGE"), ["same_item"]), link(("r2", "AGE"), ("r3", "AGE"), ["codes_changed"]),
             link(("r1", "CASEID"), ("r2", "CASEID"), ["same_item"]), link(("r2", "CASEID"), ("r3", "CASEID"), ["same_item"])]
    return make(tmp_path / "toy", rels, records, data, links)


def test_stacks_releases_under_one_name(nsfg_like):
    res = load(nsfg_like, ["MARITAL", "AGE", "KID"], table="f")
    df, rep = res.data, res.report
    assert list(df.columns) == ["release", "CASEID", "MARITAL", "AGE", "KID"]
    assert df["release"].tolist() == ["r1", "r1", "r2", "r2", "r2", "r3", "r3"]
    assert df["CASEID"].tolist() == [1, 2, 1, 2, 3, 5, 6]               # r3's CaseID, under the standard name
    assert pd.isna(df["MARITAL"].tolist()[1]) and pd.isna(df["MARITAL"].tolist()[4])   # dk 9 is null
    assert df["AGE"].tolist()[2:5] == [21.5, 30.5, 40.0]                 # r2's implied decimal applied
    assert rep.key == {"columns": ["release", "CASEID"], "why": rep.key["why"]}
    assert rep.columns["MARITAL"]["by_release"]["r1"]["source"] == "MAR"
    assert rep.availability["KID"] == {"r1": "not_in_repo", "r2": "not_in_repo", "r3": "present"}
    kinds = {(t["column"], t["release"], t["kind"]) for t in rep.transforms}
    assert ("AGE", "r2", "implied_decimals") in kinds and ("CASEID", "r3", "name") in kinds
    assert any(c["column"] == "AGE" and "codes_changed" in c["text"] for c in rep.cautions)
    age = next(c for c in rep.cautions if c["column"] == "AGE")
    assert age["relations"] == ["codes_changed"] and age["from"][0] == "r2" and age["to"][0] == "r3"
    assert "MARITAL" in str(rep) and rep.to_dict()["dataset"] == "toy"
    assert str(df["KID"].dtype) == "Int64" and str(df["AGE"].dtype) == "float64"   # numbers, nulls where absent


def test_any_member_name_or_spelling_resolves(nsfg_like):
    for name, column in [("MAR", "MARITAL"), ("marital", "MARITAL"), ("CaseID", "CASEID"), ("caseid", "CASEID")]:
        res = load(nsfg_like, [name], table="f", releases=["r3"])
        assert list(res.data.columns) == ["release", "CASEID"] + ([column] if column != "CASEID" else [])


def test_refusals(nsfg_like):
    with pytest.raises(LoadError, match="name one with table="):
        load(nsfg_like, ["AGE"])
    with pytest.raises(LoadError, match="no variable NOPE"):
        load(nsfg_like, ["NOPE"], table="f")
    with pytest.raises(LoadError, match="version="):
        load(nsfg_like, ["AGE"], table="f", version="v1")


def test_a_table_missing_from_a_release_is_skipped(nsfg_like):
    res = load(nsfg_like, ["CASEID"], table="m")
    assert res.report.releases["used"] == ["r2", "r3"]
    assert res.report.releases["skipped"] == {"r1": "no m table"}


def test_design_columns(nsfg_like):
    res = load(nsfg_like, ["AGE"], table="f", design=True)
    df = res.data
    assert df["design_weight"].tolist() == [100, 200, 10, 20, 30, 7, 8]
    assert df["design_strata"].isna().tolist()[:2] == [True, True] and df["design_strata"].tolist()[2:] == [1, 1, 2, 1, 2]
    assert res.report.design["r1"] == {"weight": "W1", "weight_columns": ["W1"], "by_wave": None, "strata": None,
                                       "psu": None, "note": None, "replicates": []}
    assert "pooled design" in str(res.report)


def test_design_refusals(tmp_path):
    rels = [("a", "current", None, {None: ["ID"]}, {})]
    recs = {("a", None): [rec("a", None, "ID"), rec("a", None, "X"), rec("a", None, "WA"), rec("a", None, "WB")]}
    data = {("a", None): pd.DataFrame({"ID": [1], "X": [2], "WA": [3], "WB": [4]}, dtype=object)}
    root = make(tmp_path / "two", rels, recs, data, design={"weights": ["WA", "WB"], "note": "Pick one."})
    with pytest.raises(LoadError, match="declares 2 weights: WA, WB"):
        load(root, ["X"], design=True)
    assert load(root, ["X"], design=True, weight="WB").data["design_weight"].tolist() == [4]
    root2 = make(tmp_path / "none", rels, recs, data)
    with pytest.raises(LoadError, match="declares no design"):
        load(root2, ["X"], design=True)


def test_cumulative_revisions_overlap(tmp_path):
    """A GSS-like dataset: two revisions of one cumulative file, waves in a column."""
    rels = [("v1", "superseded", None, {}, {}), ("v2", "current", None, {}, {})]
    avail = [{"wave": 2020, "n": 1}, {"wave": 2022, "n": 1}]
    recs = {(v, None): [rec(v, None, "YEAR", availability=avail), rec(v, None, "X", availability=avail)]
            for v in ("v1", "v2")}
    data = {(v, None): pd.DataFrame({"YEAR": [2020, 2022], "X": [1, 2]}, dtype=object) for v in ("v1", "v2")}
    root = make(tmp_path / "cum", rels, recs, data, dims={"wave": {"label": "year", "column": "YEAR"}})
    res = load(root, ["X"])                                    # current: v2 alone
    assert res.report.releases["used"] == ["v2"] and list(res.data.columns) == ["release", "YEAR", "X"]
    assert load(root, ["X"], waves=[2022]).data["X"].tolist() == [2]
    with pytest.raises(LoadError, match="would repeat respondents"):
        load(root, ["X"], releases=["v1", "v2"])
    assert "no key is declared" in " ".join(res.report.warnings)
    ds = yaml.safe_load((root / "dataset.yaml").read_text())
    ds["releases"][0]["data_waves"], ds["releases"][1]["data_waves"] = [2020], [2022]   # each file keeps one wave
    (root / "dataset.yaml").write_text(yaml.safe_dump(ds))
    assert load(root, ["X"], releases=["v1", "v2"], allow_stale=True).report.releases["used"] == ["v1", "v2"]


def test_two_records_in_one_release_is_ambiguous(tmp_path):
    rels = [("a", "current", None, {None: ["ID"]}, {}), ("b", "current", None, {None: ["ID"]}, {})]
    recs = {("a", None): [rec("a", None, "ID"), rec("a", None, "X")],
            ("b", None): [rec("b", None, "ID"), rec("b", None, "X1"), rec("b", None, "X2")]}
    data = {("a", None): pd.DataFrame({"ID": [1], "X": [1]}, dtype=object),
            ("b", None): pd.DataFrame({"ID": [1], "X1": [1], "X2": [2]}, dtype=object)}
    links = [{"from": {"release": "a", "name": "X"}, "to": {"release": "b", "name": n}, "relations": ["same_item"],
              "origin": {"origin": "rule", "rule": "t", "rule_version": "1", "source": "cb"}} for n in ("X1", "X2")]
    root = make(tmp_path / "amb", rels, recs, data, links)
    with pytest.raises(LoadError, match="has 2 records in release b"):
        load(root, ["X"])


def test_text_ids_in_one_release_become_numbers(tmp_path):
    rels = [("a", "current", None, {None: ["ID"]}, {}), ("b", "current", None, {None: ["ID"]}, {})]
    recs = {("a", None): [rec("a", None, "ID", storage_type="string"), rec("a", None, "X")],
            ("b", None): [rec("b", None, "ID"), rec("b", None, "X")]}
    data = {("a", None): pd.DataFrame({"ID": ["  12", "  13"], "X": [1, 2]}, dtype=object),
            ("b", None): pd.DataFrame({"ID": [12, 14], "X": [3, 4]}, dtype=object)}
    root = make(tmp_path / "txt", rels, recs, data)
    res = load(root, ["X"])
    assert str(res.data["ID"].dtype) == "Int64" and res.data["ID"].tolist() == [12, 13, 12, 14]
    assert [(t["column"], t["release"]) for t in res.report.transforms if t["kind"] == "text_to_number"] == [("ID", "a")]


def test_import_from_the_package():
    import pdt
    assert pdt.load is load and pdt.LoadError is LoadError


def test_load_from_a_data_release(nsfg_like, tmp_path, monkeypatch):
    """`owner/name`: the repo at the tag, the manifest and only the files needed, cached and checked."""
    import io
    import tarfile

    from pdt import remote
    from pdt.check import Repo
    from pdt.release import write_manifest

    tag = "data-2026-11-30"
    assets = tmp_path / "assets"
    assets.mkdir()
    for f in (nsfg_like / "data" / "processed").glob("*.parquet"):
        (assets / f.name).write_bytes(f.read_bytes())
    write_manifest(assets, Repo.load(nsfg_like), processed=[nsfg_like / "data" / "processed" / f.name
                                                            for f in assets.glob("*.parquet")])
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for f in nsfg_like.rglob("*"):
            if f.is_file() and "data" not in f.relative_to(nsfg_like).parts:
                tar.add(f, arcname=f"pdt-toy-{tag}/{f.relative_to(nsfg_like)}")
    served = []

    def fake_get(url):
        served.append(url.rsplit("/", 1)[-1])
        if url.startswith("https://api.github.com/"):
            return json.dumps([{"tag_name": "data-2026-01-01"}, {"tag_name": tag}, {"tag_name": "v1"}]).encode()
        if "codeload" in url:
            return buf.getvalue()
        return (assets / url.rsplit("/", 1)[-1]).read_bytes()
    monkeypatch.setattr(remote, "_get", fake_get)
    monkeypatch.setenv("PDT_CACHE", str(tmp_path / "cache"))

    res = load("someone/pdt-toy", ["MARITAL", "AGE"], table="f", version=tag)
    local = load(nsfg_like, ["MARITAL", "AGE"], table="f")
    pd.testing.assert_frame_equal(res.data, local.data)
    assert res.report.data_version == f"someone/pdt-toy {tag}" and not res.report.warnings
    assert sorted(n for n in served if n.endswith(".parquet")) == [
        "toy-r1-f.parquet", "toy-r2-f.parquet", "toy-r3-f.parquet"]      # not the male files
    served.clear()
    load("someone/pdt-toy", ["MARITAL"], table="f", version=tag)
    assert served == []                                                     # all from the cache
    latest = load("someone/pdt-toy", ["MARITAL"], table="f")
    assert "latest data release, data-2026-11-30" in latest.report.warnings[0]
    cached = tmp_path / "cache" / "someone" / "pdt-toy" / tag / "repo" / "data" / "processed" / "toy-r1-f.parquet"
    cached.write_bytes(b"not parquet")                                     # a damaged cache is fetched again
    assert load("someone/pdt-toy", ["MARITAL"], table="f", version=tag).data.shape[0] == 7
    (assets / "toy-r1-f.parquet").write_bytes(b"tampered")
    cached.write_bytes(b"not parquet")
    with pytest.raises(LoadError, match="doesn't match its manifest"):
        load("someone/pdt-toy", ["MARITAL"], table="f", version=tag)
    with pytest.raises(LoadError, match="owner/name"):
        load(nsfg_like, ["MARITAL"], table="f", version=tag)


def test_a_declared_concept(nsfg_like):
    """A concept (STANDARD §5.6): each release's own variable, in one column, labeled as a judgment."""
    from pdt.check import Repo, Result, check_concepts
    ds = yaml.safe_load((nsfg_like / "dataset.yaml").read_text())
    ds["concepts"] = [{"id": "first_number", "table": "f", "label": "A number", "unit": "years",
                       "members": [{"release": "r1", "name": "AGE"}, {"release": "r3", "name": "KID", "note": "a count"}],
                       "note": "r2 is left out.", "origin": {"origin": "hand", "author": "t", "date": "2026-11-30"}}]
    (nsfg_like / "dataset.yaml").write_text(yaml.safe_dump(ds))
    res = load(nsfg_like, ["first_number"], table="f")
    assert res.data["first_number"].tolist()[:2] == [20, 30] and res.data["first_number"].tolist()[5:] == [0, 2]
    assert res.data["first_number"][2:5].isna().all()
    assert res.report.availability["first_number"] == {"r1": "present", "r2": "not_declared", "r3": "present"}
    caution = next(c["text"] for c in res.report.cautions if c["kind"] == "concept")
    assert "not one variable" in caution and "r3 KID" in caution and "r2 is left out." in caution
    result = Result()
    check_concepts(Repo.load(nsfg_like), result)
    assert not result.failures
    ds["concepts"][0]["members"].append({"release": "r2", "name": "NOPE"})
    ds["concepts"].append({**ds["concepts"][0], "id": "marital"})          # names a variable
    (nsfg_like / "dataset.yaml").write_text(yaml.safe_dump(ds))
    result = Result()
    check_concepts(Repo.load(nsfg_like), result)
    text = " | ".join(result.failures)
    assert "no variable NOPE in release r2" in text
    assert "concept marital: the variable MARITAL in table f has the same name, ignoring case" in text


def test_waves_forms_and_null_weights(tmp_path):
    """A cumulative file with ballots: availability by wave and form, and a weight that doesn't cover a wave."""
    rels = [("v", "current", None, {None: ["YEAR", "ID"]}, {})]
    avail = [{"wave": 2020, "form": "A"}, {"wave": 2022, "form": "A"}, {"wave": 2022, "form": "B"}]
    recs = {("v", None): [rec("v", None, "YEAR", availability=[{"wave": 2020, "n": 2}, {"wave": 2022, "n": 2}]),
                          rec("v", None, "ID"), rec("v", None, "X", availability=avail),
                          rec("v", None, "W1"), rec("v", None, "W2")]}
    data = {("v", None): pd.DataFrame({"YEAR": [2020, 2020, 2022, 2022], "ID": [1, 2, 1, 2], "X": [1, None, 2, 3],
                                       "W1": [1.0, 1.0, None, None], "W2": [2.0, 2.0, 2.0, 2.0]}, dtype=object)}
    root = make(tmp_path / "cum", rels, recs, data, design={"weights": ["W1", "W2"]},
                dims={"wave": {"label": "year", "column": "YEAR"}})
    res = load(root, ["X"], design=True, weight="W1")
    assert res.report.availability_by_wave["X"] == {"2020": {"forms": ["A"]}, "2022": {"forms": ["A", "B"]}}
    assert any("design_weight is null in 2 rows (2022: 2)" in w for w in res.report.warnings)
    assert res.report.key["columns"] == ["YEAR", "ID"]


def test_a_concept_and_its_variable_together(nsfg_like):
    """pdt-nsfg #2: asking for a variable and a concept that resolves to it fills both columns."""
    ds = yaml.safe_load((nsfg_like / "dataset.yaml").read_text())
    ds["concepts"] = [{"id": "age_years", "table": "f", "label": "Age", "unit": "years",
                       "members": [{"release": "r1", "name": "AGE"}],
                       "origin": {"origin": "hand", "author": "t", "date": "2026-11-30"}}]
    (nsfg_like / "dataset.yaml").write_text(yaml.safe_dump(ds))
    d = load(nsfg_like, ["AGE", "age_years"], table="f", releases=["r1"]).data
    assert d["AGE"].tolist() == [20, 30] and d["age_years"].tolist() == [20, 30]


def test_missing_by_a_concept_stays_off_its_member(nsfg_like):
    """pdt-nsfg #8: missing_by keyed by a concept applies to the concept's column only. The member asked for
    by its own name, which reads the same source column, keeps its own missing codes; missing= applies to both."""
    ds = yaml.safe_load((nsfg_like / "dataset.yaml").read_text())
    ds["concepts"] = [{"id": "marital_c", "table": "f", "label": "Marital", "unit": "categories",
                       "members": [{"release": "r2", "name": "MARITAL"}],
                       "origin": {"origin": "hand", "author": "t", "date": "2026-12-02"}}]
    (nsfg_like / "dataset.yaml").write_text(yaml.safe_dump(ds))
    asked = ["MARITAL", "marital_c"]
    res = load(nsfg_like, asked, table="f", releases=["r2"], missing_by={"marital_c": {"dk": -1}})
    d = res.data
    assert d["marital_c"].tolist() == [2, 1, -1]
    assert d["MARITAL"].tolist()[:2] == [2, 1] and pd.isna(d["MARITAL"].tolist()[2])
    assert [t["column"] for t in res.report.transforms if t["kind"] == "missing_by"] == ["marital_c"]
    d = load(nsfg_like, asked, table="f", releases=["r2"], missing_by={"MARITAL": {"dk": -1}}).data
    assert d["MARITAL"].tolist() == [2, 1, -1] and pd.isna(d["marital_c"].tolist()[2])
    d = load(nsfg_like, asked, table="f", releases=["r2"], missing={"dk": -2},
             missing_by={"marital_c": {"dk": -1}}).data
    assert d["MARITAL"].tolist() == [2, 1, -2] and d["marital_c"].tolist() == [2, 1, -1]


def test_cache_location_and_retry(monkeypatch, tmp_path):
    from pdt import remote
    monkeypatch.delenv("PDT_CACHE", raising=False)
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "xdg"))
    assert remote.cache_root() == tmp_path / "xdg" / "pdt"
    monkeypatch.setenv("PDT_CACHE", str(tmp_path / "mine"))
    assert remote.cache_root() == tmp_path / "mine"
    calls = []

    class Resp:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b"ok"

    def urlopen(req, timeout):
        calls.append(1)
        if len(calls) == 1:
            raise OSError("HTTP Error 618: jwt:expired")
        return Resp()
    monkeypatch.setattr(remote.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr("time.sleep", lambda s: None)
    assert remote._get("https://example.org/x") == b"ok" and len(calls) == 2


def test_missing_by_and_checks(nsfg_like):
    """missing_by: one variable's own replacements (pdt-nsfg #4); bad forms are refused."""
    res = load(nsfg_like, ["MARITAL", "AGE"], table="f", releases=["r1"], missing_by={"MARITAL": {"dk": -1}})
    assert res.data["MARITAL"].tolist() == [1, -1] and res.data["AGE"].tolist() == [20, 30]
    assert any(t["kind"] == "missing_by" for t in res.report.transforms)
    with pytest.raises(LoadError, match="must be one value"):
        load(nsfg_like, ["MARITAL"], table="f", missing={"dk": {"MARITAL": 0}})
    with pytest.raises(LoadError, match="isn't a missing type"):
        load(nsfg_like, ["MARITAL"], table="f", missing={"MARITAL": 0})
    with pytest.raises(LoadError, match="isn't among the variables"):
        load(nsfg_like, ["MARITAL"], table="f", missing_by={"AGE": {"dk": 0}})


def test_a_spec_is_local_only_when_it_holds_a_repo(tmp_path, monkeypatch):
    from pdt import remote
    monkeypatch.chdir(tmp_path)
    (tmp_path / "someone" / "pdt-toy" / "data-2026-01-01").mkdir(parents=True)     # a cache in the working dir
    assert remote.parse_spec("someone/pdt-toy") == ("someone", "pdt-toy")
    (tmp_path / "someone" / "pdt-toy" / "dataset.yaml").write_text("id: toy\n")
    assert remote.parse_spec("someone/pdt-toy") is None


def test_table_description_kept_not_cautioned(nsfg_like):
    """The table's declared description is in the report, one entry per distinct text with its releases,
    but not printed as a caution (alpha round 2, §2.2: pdt-yrbss's long description read as a warning)."""
    path = nsfg_like / "dataset.yaml"
    ds = yaml.safe_load(path.read_text())
    for r in ds["releases"]:
        for t in r.get("tables") or []:
            if t["id"] == "m":
                t["description"] = "One row per sample household,\n  interviewed or not."
            elif r["id"] == "r3":
                t["description"] = "One row per respondent."
    path.write_text(yaml.safe_dump(ds))
    rep = load(nsfg_like, ["CASEID"], table="m").report
    assert rep.descriptions == {"One row per sample household, interviewed or not.": ["r2", "r3"]}
    assert not [c for c in rep.cautions if c["kind"] == "rows"] and "One row per" not in str(rep)
    assert load(nsfg_like, ["CASEID"], table="f").report.descriptions == {"One row per respondent.": ["r3"]}


def test_design_in_another_table(tmp_path):
    """NLSY97: person_year's weight is its own, and its strata and PSU are in the person table, as its
    design declares (table and key); load joins them on the key. Without a table to join, it refuses."""
    design = {"weights": ["W"], "strata": "ST", "psu": "PSU", "table": "p", "key": ["ID"]}
    root = make(tmp_path / "panel", [("v", "current", ["p", "py"], {"p": ["ID"], "py": ["ID", "ROUND"]},
                                      {"py": design})],
                {("v", "p"): [rec("v", "p", "ID"), rec("v", "p", "ST"), rec("v", "p", "PSU")],
                 ("v", "py"): [rec("v", "py", "ID"), rec("v", "py", "ROUND"), rec("v", "py", "X"),
                               rec("v", "py", "W")]},
                {("v", "p"): pd.DataFrame({"ID": [2, 1], "ST": [20, 10], "PSU": [2, 1]}, dtype=object),
                 ("v", "py"): pd.DataFrame({"ID": [1, 1, 2], "ROUND": [1, 2, 1], "X": [5, 6, 7],
                                            "W": [100, 0, 300]}, dtype=object)})
    res = load(root, ["X"], table="py", design=True)
    assert res.data["ID"].tolist() == [1, 1, 2] and res.data["X"].tolist() == [5, 6, 7]
    assert res.data["design_weight"].tolist() == [100, 0, 300]
    assert res.data["design_strata"].tolist() == [10, 10, 20] and res.data["design_psu"].tolist() == [1, 1, 2]
    assert any(t["kind"] == "design_join" for t in res.report.transforms)
    ds = yaml.safe_load((root / "dataset.yaml").read_text())
    del ds["releases"][0]["tables"][1]["design"]["table"]
    (root / "dataset.yaml").write_text(yaml.safe_dump(ds))
    with pytest.raises(LoadError, match="design.table"):
        load(root, ["X"], table="py", design=True)


def test_a_stale_file_refuses(nsfg_like):
    """Alpha round 2, §2.1: a file in which a variable being read would split differently from its
    record now refuses, naming the release and `make data`; allow_stale=True reads it with a printed
    warning. A label, note, implied-decimals or missing-type edit passes silently (applied as it reads);
    a storage type, a code becoming valid, or a correction that does, refuses, for that variable only."""
    path = nsfg_like / "metadata" / "releases" / "r2" / "f" / "variables.jsonl"
    original = path.read_text()

    def edit(old, new):
        assert old in original
        path.write_text(original.replace(old, new, 1))

    edit('"name": "AGE"', '"name": "AGE", "label": "Age", "note": "In years."')
    res = load(nsfg_like, ["AGE", "MARITAL"], table="f")
    assert not res.report.warnings[1:] and res.data["AGE"].notna().all()

    edit('"implied_decimals": 1', '"implied_decimals": 2')                       # applied as it reads
    assert load(nsfg_like, ["AGE"], table="f").data["AGE"].tolist()[2:5] == [2.15, 3.05, 4.0]
    edit('"kind": "missing", "missing_types": ["dk"]', '"kind": "unresolved", "missing_types": []')
    assert load(nsfg_like, ["MARITAL"], table="f").data.shape[0] == 7           # still a code: not baked in

    edit('"name": "AGE", "storage_type": "integer"', '"name": "AGE", "storage_type": "float"')
    with pytest.raises(LoadError, match=r"release r2's data file toy-r2-f.parquet was built from other records "
                                        r"for AGE .*; run `make data`"):
        load(nsfg_like, ["AGE"], table="f")
    assert load(nsfg_like, ["MARITAL"], table="f").data.shape[0] == 7          # other variables read as before
    assert load(nsfg_like, ["AGE"], table="f", releases=["r1", "r3"]).data.shape[0] == 4
    res = load(nsfg_like, ["AGE"], table="f", allow_stale=True)
    assert "warning: allow_stale: release r2's data file toy-r2-f.parquet was built from other records for AGE" \
        in str(res.report)

    edit('"kind": "missing", "missing_types": ["dk"]', '"kind": "valid"')        # MARITAL's 9 becomes a value
    with pytest.raises(LoadError, match="for MARITAL"):
        load(nsfg_like, ["MARITAL"], table="f")
    path.write_text(original)

    correction = {"id": "marital-9", "target": {"name": "MARITAL", "table": "f", "field": "/values/0"},
                  "original": dk(9), "corrected": {"code": 9, "label": "Nine", "kind": "valid"},
                  "problem": "9 is a value.", "evidence": [{"citation": "x"}], "confidence": "documented",
                  "upstream": {"status": "not_filed"}, "author": "t", "date": "2026-12-08"}
    (nsfg_like / "metadata" / "corrections.jsonl").write_text(json.dumps(correction) + "\n")
    with pytest.raises(LoadError, match="for MARITAL"):
        load(nsfg_like, ["MARITAL"], table="f")
    assert load(nsfg_like, ["AGE"], table="f").data.shape[0] == 7
    (nsfg_like / "metadata" / "corrections.jsonl").unlink()


def test_a_file_from_before_v060_warns(nsfg_like):
    """A file without split hashes (written before v0.6.0) can't say which variables changed: a
    whole-records mismatch is a printed warning, never a refusal."""
    import pyarrow.parquet as pq
    f = nsfg_like / "data" / "processed" / "toy-r2-f.parquet"
    table = pq.read_table(f)
    meta = dict(table.schema.metadata)
    ident = json.loads(meta[b"pdt"])
    del ident["split_sha256"]
    meta[b"pdt"] = json.dumps(ident).encode()
    pq.write_table(table.replace_schema_metadata(meta), f)
    assert not [w for w in load(nsfg_like, ["AGE"], table="f").report.warnings if "v0.6.0" in w]
    path = nsfg_like / "metadata" / "releases" / "r2" / "f" / "variables.jsonl"
    path.write_text(path.read_text().replace('"name": "AGE"', '"name": "AGE", "label": "Age"'))
    res = load(nsfg_like, ["AGE"], table="f")
    assert "warning: release r2's data file toy-r2-f.parquet was built from other records, and it was written " \
           "before PublicDataToolkit v0.6.0" in str(res.report)


def test_a_release_not_built_refuses(nsfg_like):
    """A release declared but without records (red's pdt-brfss 2024), or without its data file, refuses
    before the design is read; allow_stale=True skips it. Other releases load as before."""
    (nsfg_like / "data" / "processed" / "toy-r3-f.parquet").unlink()
    with pytest.raises(LoadError, match=r"release r3 has no data file \(toy-r3-f.parquet\); run `make data`"):
        load(nsfg_like, ["AGE"], table="f", design=True)
    res = load(nsfg_like, ["AGE"], table="f", allow_stale=True)
    assert res.report.releases["used"] == ["r1", "r2"] and "r3" in res.report.releases["skipped"]
    assert load(nsfg_like, ["AGE"], table="f", releases=["r1", "r2"]).data.shape[0] == 5
    (nsfg_like / "metadata" / "releases" / "r2" / "f" / "variables.jsonl").write_text("")
    with pytest.raises(LoadError, match="release r2 has no records in table f; the repository is being built"):
        load(nsfg_like, ["AGE"], table="f", releases=["r1", "r2"], design=True)
    with pytest.raises(LoadError, match="none of the releases asked for is built"):
        load(nsfg_like, ["AGE"], table="f", releases=["r2", "r3"], allow_stale=True)


def test_stale_lineages_refuse(nsfg_like):
    """lineages.jsonl behind the records (records written, `make views` not run) gave a new release's
    columns as all null with no warning. Now it refuses; allow_stale=True reconciles in memory and says
    which lineages changed."""
    from pdt import lineages
    lineages.refresh(nsfg_like)
    path = nsfg_like / lineages.FILE
    stored = lineages.read(nsfg_like)
    assert load(nsfg_like, ["MARITAL"], table="f").data["MARITAL"].notna().sum() == 5     # healthy: no refusal
    for e in stored:
        if e["name"] == "MARITAL":
            e["members"] = [m for m in e["members"] if m["release"] != "r3"]
    lineages.write(nsfg_like, stored)
    with pytest.raises(LoadError, match=r"lineages.jsonl is behind the records: 1 record\(s\) in no lineage "
                                        r"\(e.g. r3 MARITAL\); run `make views`"):
        load(nsfg_like, ["MARITAL"], table="f")
    res = load(nsfg_like, ["MARITAL"], table="f", allow_stale=True)
    assert res.data.loc[res.data["release"] == "r3", "MARITAL"].tolist() == [1, 2]
    assert any("MARITAL: joined by r3 MARITAL" in w for w in res.report.warnings)
    stored[0]["members"].append({"release": "r3", "table": "f", "name": "GONE"})
    lineages.write(nsfg_like, stored)
    with pytest.raises(LoadError, match=r"1 lineage member\(s\) not in the records \(e.g. r3 GONE\)"):
        load(nsfg_like, ["MARITAL"], table="f")
    assert load(nsfg_like, ["MARITAL"], table="f", releases=["r1", "r2"]).data.shape[0] == 5
    path.unlink()


def test_a_link_caution_says_what_changed(nsfg_like):
    """pdt-nhis #2: a caution names the two labels and the link's note, so a reader can judge it."""
    path = nsfg_like / "metadata" / "releases" / "r2" / "f" / "variables.jsonl"
    path.write_text(path.read_text().replace('"name": "AGE"', '"name": "AGE", "label": "Age, social/emotional"'))
    path = nsfg_like / "metadata" / "releases" / "r3" / "f" / "variables.jsonl"
    path.write_text(path.read_text().replace('"name": "AGE"', '"name": "AGE", "label": "Age, social or emotional"'))
    links = nsfg_like / "metadata" / "links.jsonl"
    rows = [json.loads(x) for x in links.read_text().splitlines()]
    for x in rows:
        if x["from"]["name"] == "AGE" and x["from"]["release"] == "r2":
            x["relations"], x["note"] = ["labels_changed"], "Same item;\n  the label's wording changed."
    links.write_text("".join(json.dumps(x) + "\n" for x in rows))
    rep = load(nsfg_like, ["AGE"], table="f").report
    assert ("caution, AGE: r2 AGE -> r3 AGE: labels_changed; label 'Age, social/emotional' -> 'Age, social or "
            "emotional'. Same item; the label's wording changed.") in str(rep)


def test_repeated_lines_print_once(nsfg_like):
    """pdt-brfss #4, pdt-nhis #3: a design note shared by releases is one caution naming them; transforms,
    sources and designs that differ only by release print once with a span of releases."""
    from pdt.loader import span
    assert span(["r1", "r2", "r3"], ["r1", "r2", "r3"]) == "r1–r3"
    assert span(["r1", "r3"], ["r1", "r2", "r3"]) == "r1, r3" and span(["all"], ["r1"]) == "all"
    path = nsfg_like / "dataset.yaml"
    ds = yaml.safe_load(path.read_text())
    for r in ds["releases"]:
        for t in r.get("tables") or []:
            if t["id"] == "f" and "design" in t:
                t["design"]["note"] = "Final weight;\n  use it."
    path.write_text(yaml.safe_dump(ds))
    rep = load(nsfg_like, ["MARITAL", "AGE"], table="f", design=True).report
    design = [c for c in rep.cautions if c["kind"] == "design"]
    assert design == [{"column": "design", "kind": "design", "releases": ["r1", "r2", "r3"],
                       "text": "r1–r3: Final weight; use it."}]
    text = str(rep)
    assert text.count("Final weight") == 1
    assert "MARITAL: r1 MAR; r2–r3 MARITAL" in text or "MARITAL: r1 MAR; r2, r3 MARITAL" in text


def test_numeric_codes_stored_as_text_load_as_numbers(tmp_path):
    """pdt-yrbss #3: a text variable whose valid codes are all whole numbers ("1", "2") loads as numbers,
    and the report says so. An identifier with leading zeros, or free text, stays text."""
    def coded(rel, name, codes):
        return rec(rel, None, name, storage_type="string",
                   values=[{"code": c, "label": f"L{c}", "kind": "valid", "origin": PUB} for c in codes]
                   + [{"code": " ", "label": "Missing", "kind": "missing", "missing_types": ["no_answer"],
                       "origin": PUB}])
    root = make(tmp_path / "y", [("s", "current", None, {None: ["ID"]}, {})],
                {("s", None): [rec("s", None, "ID"), coded("s", "Q26", ["1", "2"]),
                               coded("s", "FIPS", ["01", "02"]), rec("s", None, "NOTE", storage_type="string")]},
                {("s", None): pd.DataFrame({"ID": [1, 2, 3], "Q26": ["1", "2", " "], "FIPS": ["01", "02", "01"],
                                            "NOTE": ["a", "b", "c"]}, dtype=object)})
    res = load(root, ["Q26", "FIPS", "NOTE"])
    assert str(res.data["Q26"].dtype) == "Int64" and res.data["Q26"].tolist()[:2] == [1, 2]
    assert pd.isna(res.data["Q26"].tolist()[2])
    assert res.data["FIPS"].tolist() == ["01", "02", "01"] and res.data["NOTE"].tolist() == ["a", "b", "c"]
    assert [t["column"] for t in res.report.transforms if t["kind"] == "text_to_number"] == ["Q26"]
    assert "Q26 (s): text_to_number" in str(res.report)


def test_table_shard_gives_codes_for_codes_changed(nsfg_like, tmp_path):
    """pdt-brfss #5: the table shard across releases shows the codes on each side of a codes_changed
    link (capped), and only there."""
    from pdt import views
    from pdt.check import Repo
    for rel, codes in [("r2", [(1, "Young"), (2, "Old")]), ("r3", [(1, "Young"), (2, "Middle"), (3, "Old")])]:
        path = nsfg_like / "metadata" / "releases" / rel / "f" / "variables.jsonl"
        values = [{"code": c, "label": l, "kind": "valid", "origin": PUB} for c, l in codes]
        path.write_text(path.read_text().replace('"name": "AGE"', '"name": "AGE", "values": ' + json.dumps(values)))
    views.lineage_shards(Repo.load(nsfg_like), tmp_path, {"pdt_version": "t", "inputs_sha256": "0" * 64})
    lines = [json.loads(x) for x in (tmp_path / "shards" / "table" / "f.jsonl").read_text().splitlines()[1:]]
    age = next(e for e in lines if e["name"] == "AGE")
    change = next(c for c in age["changes"] if "codes_changed" in c["relations"])
    assert change["codes"] == {"from": ["1=Young", "2=Old"], "to": ["1=Young", "2=Middle", "3=Old"]}
    assert all("codes" not in c for e in lines for c in e["changes"] if "codes_changed" not in c["relations"])
    assert "metadata/releases/<release>/variables.jsonl" in Path(views.__file__).read_text()


def test_variable_label_alone_is_not_a_caution(tmp_path):
    """pdt-yrbss issue #4: a same_item link that lists labels_changed because the publisher reworded its short
    variable label, codes and value labels unchanged, goes to report.label_changes, not the printed cautions.
    A change to a value label is still a caution, and so is labels_changed without same_item (the next test)."""
    def sad(rel, label, yes="Yes"):
        return rec(rel, None, "SAD", label=label, values=[{"code": 1, "label": yes, "kind": "valid", "origin": PUB},
                                                          {"code": 2, "label": "No", "kind": "valid", "origin": PUB}])
    rels = [(r, "current", None, {}, {}) for r in ("y1", "y2", "y3")]
    root = make(tmp_path / "b", rels,
                {("y1", None): [sad("y1", "EVER FELT SAD")], ("y2", None): [sad("y2", "Sad or hopeless")],
                 ("y3", None): [sad("y3", "Sad or hopeless", yes="Yes, sad")]},
                {(r, None): pd.DataFrame({"SAD": [1, 2]}, dtype=object) for r in ("y1", "y2", "y3")},
                [link(("y1", "SAD"), ("y2", "SAD"), ["labels_changed", "same_item"], tab=None),
                 link(("y2", "SAD"), ("y3", "SAD"), ["labels_changed", "same_item"], tab=None)])
    rep = load(root, ["SAD"]).report
    assert [c["from"][0] for c in rep.cautions if c["kind"] == "link"] == ["y2"]
    assert [c["text"] for c in rep.label_changes] == ["y1 SAD -> y2 SAD: label 'EVER FELT SAD' -> 'Sad or hopeless'"]
    assert "EVER FELT SAD" not in str(rep) and "caution, SAD: y2 SAD -> y3 SAD" in str(rep)

def test_codes_extended_chains_and_cautions(tmp_path):
    """Alpha round 2, §3.1: codes added or removed, every code keeping its meaning (a state absent from
    BRFSS _STATE one year). The link joins the lineage, so the plain name loads every release, and load
    cautions with the codes added and removed. The schema refuses it beside codes_changed or same_item."""
    from pdt import chains
    from pdt.schemas import errors, validators

    def state(rel, codes):
        return rec(rel, None, "STATE", label="State", values=[{"code": c, "label": l, "kind": "valid", "origin": PUB}
                                                                for c, l in codes])
    rels = [(r, "current", None, {}, {}) for r in ("y1", "y2", "y3")]
    root = make(tmp_path / "b", rels,
                {("y1", None): [state("y1", [(1, "Alabama"), (2, "Alaska")])],
                 ("y2", None): [state("y2", [(1, "Alabama")])],
                 ("y3", None): [state("y3", [(1, "Alabama"), (2, "Alaska"), (66, "Guam")])]},
                {("y1", None): pd.DataFrame({"STATE": [1, 2]}, dtype=object),
                 ("y2", None): pd.DataFrame({"STATE": [1]}, dtype=object),
                 ("y3", None): pd.DataFrame({"STATE": [2, 66]}, dtype=object)},
                [link(("y1", "STATE"), ("y2", "STATE"), ["codes_extended"], tab=None),
                 link(("y2", "STATE"), ("y3", "STATE"), ["codes_extended"], tab=None)])
    assert "codes_extended" in chains.SAME_MEANING
    res = load(root, ["STATE"])
    assert res.data["STATE"].tolist() == [1, 2, 1, 2, 66]
    assert res.report.availability["STATE"] == {"y1": "present", "y2": "present", "y3": "present"}
    text = str(res.report)
    assert "caution, STATE: y1 STATE -> y2 STATE: codes_extended; codes removed 2 (Alaska)" in text
    assert "caution, STATE: y2 STATE -> y3 STATE: codes_extended; codes added 2 (Alaska), 66 (Guam)" in text
    c = next(c for c in res.report.cautions if c["from"][0] == "y2")
    assert c["codes_added"] == [2, 66] and c["codes_removed"] == []
    v = validators()["link.schema.json"]
    ok = link(("y1", "STATE"), ("y2", "STATE"), ["codes_extended", "renamed"], tab=None)
    ok = {**ok, "from": {"release": "y1", "name": "STATE"}, "to": {"release": "y2", "name": "STATE"}}
    assert not errors(v, ok)
    for bad in (["codes_extended", "codes_changed"], ["codes_extended", "same_item"]):
        assert errors(v, {**ok, "relations": bad})


def test_weights_by_wave_and_replicates(tmp_path):
    """pdt-atus #1 and #2: weights declared for their own waves (TU20FWGT for 2020, TUFNWGTP otherwise)
    give each row its wave's weight with no weight=; overlapping waves still need weight=. The report names
    the replicate set, the weight it belongs to (not 2020's), how to load it and the variance formula."""
    design = {"weights": [{"name": "FW", "waves": [2019, 2021]}, {"name": "F20", "waves": [2020]}],
              "replicates": {"table": "rep", "key": ["ID"], "prefix": "FW", "n": 4, "method": "fay",
                             "fay_factor": 0.5}}
    dims = {"wave": {"label": "year", "column": "YEAR"}}
    recs = [rec("a", "resp", n) for n in ("ID", "YEAR", "X", "FW", "F20")]
    for r in recs:
        if r["name"] == "YEAR":
            r["availability"] = [{"wave": y} for y in (2019, 2020, 2021)]
    root = make(tmp_path / "atus", [("a", "current", ["resp", "rep"], {"resp": ["ID"], "rep": ["ID"]},
                                     {"resp": design})],
                {("a", "resp"): recs,
                 ("a", "rep"): [rec("a", "rep", n) for n in ("ID", "FW001", "FW002", "FW003", "FW004")]},
                {("a", "resp"): pd.DataFrame({"ID": [1, 2, 3], "YEAR": [2019, 2020, 2021], "X": [5, 6, 7],
                                              "FW": [10, -1, 30], "F20": [11, 22, 33]}, dtype=object),
                 ("a", "rep"): pd.DataFrame({"ID": [1, 2, 3], **{f"FW00{i}": [i, i, i] for i in range(1, 5)}},
                                            dtype=object)},
                dims=dims)
    res = load(root, ["X"], table="resp", design=True)
    assert res.data["design_weight"].tolist() == [10, 22, 30]
    rep = res.report
    assert rep.design["a"]["weight"] == "by YEAR: FW in 2019, 2021; F20 in 2020"
    (r,) = rep.design["a"]["replicates"]
    assert r["weight"] == "FW" and r["columns"] == ["FW001", "FW004"] and r["n"] == 4
    assert r["formula"] == "Var(θ) = 4/4 · Σ (θr − θ)², over the replicates"
    assert r["load"] == f"load({str(root)!r}, [f\"FW{{i:03d}}\" for i in range(1, 5)], table='rep', releases='a')"
    text = str(rep)
    assert "replicates a: FW001 to FW004 (4), the replicates of FW only, not F20, in table rep, joined on ID; " \
           "Fay's method, factor 0.5: Var(θ) = 4/4" in text
    assert any(t["kind"] == "weight_by_wave" for t in rep.transforms)
    assert load(root, ["X"], table="resp", design=True, weight="FW").data["design_weight"].tolist() == [10, -1, 30]
    ds = yaml.safe_load((root / "dataset.yaml").read_text())
    ds["releases"][0]["tables"][0]["design"]["weights"][1]["waves"] = [2020, 2021]      # overlap
    (root / "dataset.yaml").write_text(yaml.safe_dump(ds))
    with pytest.raises(LoadError, match="declares 2 weights"):
        load(root, ["X"], table="resp", design=True)
    ds["releases"][0]["tables"][0]["design"]["weights"][1]["waves"] = [2020]
    (root / "dataset.yaml").write_text(yaml.safe_dump(ds))
    from pdt.check import Repo
    from pdt.using import render_using
    using = render_using(Repo.load(root), {"pdt_version": "t", "inputs_sha256": "0" * 64})
    assert "each row gets its year's weight (FW, F20)" in using
    assert "Replicate weights for standard errors: FW001 to FW004 (4), the replicates of FW only, not F20" in using
    assert "Var(θ) = 4/4" in using and 'for i in range(1, 5)], table=\'rep\'' in using


def test_absent_from_release_declared(nsfg_like):
    """Alpha round 2, §2.4: a release declares a variable its publisher's file lacks (CDC dropped q43 from
    the 2025 YRBS file; NCHS didn't ask LONELY_A before 2024). load reports absent_from_release with the
    note, not not_in_repo; the check warns when the release also has a record of it."""
    from pdt.check import Repo, Result, check_references
    path = nsfg_like / "dataset.yaml"
    ds = yaml.safe_load(path.read_text())
    ds["releases"][0]["absent"] = [{"name": "kid", "table": "f", "source": "dat", "note": "Not asked in r1."}]
    path.write_text(yaml.safe_dump(ds))
    rep = load(nsfg_like, ["KID"], table="f").report
    assert rep.availability["KID"] == {"r1": "absent_from_release", "r2": "not_in_repo", "r3": "present"}
    assert rep.columns["KID"]["by_release"]["r1"]["absent"] == {"source": "dat", "note": "Not asked in r1."}
    assert "  KID (r1): not in the publisher's release: Not asked in r1. (dat)" in str(rep)
    ds["releases"][2]["absent"] = [{"name": "KID", "table": "f", "source": "dat"}]
    path.write_text(yaml.safe_dump(ds))
    result = Result()
    check_references(Repo.load(nsfg_like), result)
    assert any("r3 declares KID absent, but has a record of it" in m for m in result.reports)


def test_repo_note_in_the_report(nsfg_like):
    """Alpha round 2, §2.5: a release's repo_note, the repository's own observation, prints once per
    release in load's report, labeled as the repository's."""
    path = nsfg_like / "dataset.yaml"
    ds = yaml.safe_load(path.read_text())
    ds["releases"][1]["repo_note"] = "No October\n  diaries. The shutdown, e.g. in 2025, stopped collection."
    path.write_text(yaml.safe_dump(ds))
    rep = load(nsfg_like, ["AGE", "MARITAL"], table="f").report
    notes = [c for c in rep.cautions if c["kind"] == "repo_note"]
    full = "No October diaries. The shutdown, e.g. in 2025, stopped collection."
    assert notes == [{"column": "release", "kind": "repo_note", "releases": ["r2"], "note": full,
                      "text": f"r2, this repository's note: {full}"}]
    text = str(rep)
    assert "note, r2 (this repository's): No October diaries. (the rest: report.cautions, or the release page)" \
        in text and "shutdown" not in text


def test_spans_count_releases_not_read(nsfg_like):
    """Review 4: r1 and r3 read, r2 not: the report says "r1, r3", not "r1–r3"."""
    path = nsfg_like / "dataset.yaml"
    ds = yaml.safe_load(path.read_text())
    for r in ds["releases"]:
        for t in r.get("tables") or []:
            if t["id"] == "f" and "design" in t:
                t["design"]["note"] = "Final weight."
    path.write_text(yaml.safe_dump(ds))
    rep = load(nsfg_like, ["CASEID"], table="f", releases=["r1", "r3"], design=True).report
    text = str(rep)
    assert text.startswith("toy/f: r1, r3 ") and "r1–r3" not in text
    assert [c["text"] for c in rep.cautions if c["kind"] == "design"] == ["r1, r3: Final weight."]


def test_overlap_settled_by_which_release_holds_the_variables(tmp_path):
    """pdt-yrbss: CDC's 2025 single-year file lacks an item the combined file has. Both releases are
    current; a variable only one of them holds is read from it, and the other is skipped."""
    rels = [("y23", "current", None, {None: ["ROW"]}, {}), ("y25", "current", None, {None: ["ROW"]}, {}),
            ("c25", "current", None, {None: ["RECORD"]}, {})]
    a23, a25 = [{"wave": 2023, "n": 2}], [{"wave": 2025, "n": 2}]
    recs = {("y23", None): [rec("y23", None, "YEAR", availability=a23), rec("y23", None, "ROW"),
                            rec("y23", None, "SAD", availability=a23), rec("y23", None, "TRANS", availability=a23)],
            ("y25", None): [rec("y25", None, "YEAR", availability=a25), rec("y25", None, "ROW"),
                            rec("y25", None, "SAD", availability=a25)],
            ("c25", None): [rec("c25", None, "YEAR", availability=a25), rec("c25", None, "RECORD"),
                            rec("c25", None, "TRANS", availability=a25)]}
    data = {("y23", None): pd.DataFrame({"YEAR": [2023] * 2, "ROW": [1, 2], "SAD": [1, 2], "TRANS": [1, 1]}, dtype=object),
            ("y25", None): pd.DataFrame({"YEAR": [2025] * 2, "ROW": [1, 2], "SAD": [2, 2]}, dtype=object),
            ("c25", None): pd.DataFrame({"YEAR": [2025] * 2, "RECORD": [7, 9], "TRANS": [2, 1]}, dtype=object)}
    links = [link(("y23", "SAD"), ("y25", "SAD"), ["same_item"], None), link(("y23", "TRANS"), ("c25", "TRANS"), ["same_item"], None),
             link(("y23", "YEAR"), ("y25", "YEAR"), ["same_item"], None), link(("y25", "YEAR"), ("c25", "YEAR"), ["same_item"], None),
             link(("y23", "ROW"), ("y25", "ROW"), ["same_item"], None), link(("y25", "ROW"), ("c25", "RECORD"), ["same_item"], None)]
    for x in links:
        x["from"].pop("table"), x["to"].pop("table")
    root = make(tmp_path / "yrbs", rels, recs, data, links, dims={"wave": {"label": "year", "column": "YEAR"}})
    res = load(root, ["TRANS"])
    assert set(res.report.releases["used"]) == {"y23", "c25"} and "y25" in res.report.releases["skipped"]
    assert sorted(zip(res.data["release"], res.data["TRANS"])) == [("c25", 1), ("c25", 2), ("y23", 1), ("y23", 1)]
    assert set(load(root, ["SAD", "YEAR"]).report.releases["used"]) == {"y23", "y25"}     # the wave column doesn't count
    with pytest.raises(LoadError, match="load them separately"):
        load(root, ["TRANS", "SAD"])
    with pytest.raises(LoadError, match="would repeat respondents"):
        load(root, ["YEAR"])                          # both hold nothing asked for, and neither supplements
    ds = yaml.safe_load((root / "dataset.yaml").read_text())
    ds["releases"][2]["supplements"] = "y25"
    (root / "dataset.yaml").write_text(yaml.safe_dump(ds))
    assert set(load(root, ["YEAR"]).report.releases["used"]) == {"y23", "y25"}    # a tie goes to y25
    ds = yaml.safe_load((root / "dataset.yaml").read_text())
    ds["design"] = {"weights": ["ROW"]}         # a design column in both files doesn't count as held
    (root / "dataset.yaml").write_text(yaml.safe_dump(ds))
    assert set(load(root, ["SAD", "ROW"]).report.releases["used"]) == {"y23", "y25"}
    with pytest.raises(LoadError, match="would repeat respondents"):
        load(root, ["SAD"], releases=["y25", "c25"])                # asked by name: refused as before


def test_wave_and_key_columns_take_their_names_across_releases(tmp_path):
    """YEAR and ROW in one release and RECORD in another come back as one year and one record column,
    named by their lineages; a key no link joins keeps its own name."""
    rels = [("a", "current", None, {None: ["ROW"]}, {}), ("b", "current", None, {None: ["RECORD"]}, {})]
    recs = {("a", None): [rec("a", None, "YEAR", availability=[{"wave": 1}]), rec("a", None, "ROW"), rec("a", None, "X")],
            ("b", None): [rec("b", None, "YEAR", availability=[{"wave": 2}]), rec("b", None, "RECORD"), rec("b", None, "X")]}
    data = {("a", None): pd.DataFrame({"YEAR": [1], "ROW": [5], "X": [1]}, dtype=object),
            ("b", None): pd.DataFrame({"YEAR": [2], "RECORD": [8], "X": [2]}, dtype=object)}
    links = [link(("a", n), ("b", m), ["same_item"], None) for n, m in (("X", "X"), ("YEAR", "YEAR"), ("ROW", "RECORD"))]
    for x in links:
        x["from"].pop("table"), x["to"].pop("table")
    root = make(tmp_path / "k", rels, recs, data, links, dims={"wave": {"label": "year", "column": "YEAR"}})
    from pdt import lineages
    entries = lineages.read(root) or lineages.update(__import__("pdt.check", fromlist=["Repo"]).Repo.load(root))[0]
    names = {e["name"] for e in entries}
    res = load(root, ["X"])
    wave, key = [n for n in names if n.upper() == "YEAR"][0], [n for n in names if n.upper() in ("ROW", "RECORD")][0]
    assert list(res.data.columns) == ["release", wave, key, "X"]
    assert res.data[key].tolist() == [5, 8] and res.data[wave].tolist() == [1, 2]


def test_a_supplement_with_demographics(tmp_path):
    """pdt-yrbss after Task 103: sadc-2025 holds TRANS and SEX, yrbs-2025 holds SAD and SEX. SEX alone comes
    from yrbs-2025 (sadc-2025 supplements it); TRANS with SEX from sadc-2025; TRANS with SAD is refused."""
    rels = [("y25", "current", None, {None: ["ROW"]}, {}), ("c25", "current", None, {None: ["RECORD"]}, {})]
    a25 = [{"wave": 2025, "n": 2}]
    recs = {("y25", None): [rec("y25", None, "YEAR", availability=a25), rec("y25", None, "ROW"),
                            rec("y25", None, "SAD", availability=a25), rec("y25", None, "SEX", availability=a25)],
            ("c25", None): [rec("c25", None, "YEAR", availability=a25), rec("c25", None, "RECORD"),
                            rec("c25", None, "TRANS", availability=a25), rec("c25", None, "SEX", availability=a25)]}
    data = {("y25", None): pd.DataFrame({"YEAR": [2025] * 2, "ROW": [1, 2], "SAD": [1, 2], "SEX": [1, 2]}, dtype=object),
            ("c25", None): pd.DataFrame({"YEAR": [2025] * 2, "RECORD": [7, 9], "TRANS": [2, 1], "SEX": [2, 2]}, dtype=object)}
    links = [link(("y25", n), ("c25", m), ["same_item"], None) for n, m in (("YEAR", "YEAR"), ("SEX", "SEX"), ("ROW", "RECORD"))]
    for x in links:
        x["from"].pop("table"), x["to"].pop("table")
    root = make(tmp_path / "s", rels, recs, data, links, dims={"wave": {"label": "year", "column": "YEAR"}},
                extra={})
    ds = yaml.safe_load((root / "dataset.yaml").read_text())
    ds["releases"][1]["supplements"] = "y25"
    (root / "dataset.yaml").write_text(yaml.safe_dump(ds))
    res = load(root, ["SEX"])
    assert res.report.releases["used"] == ["y25"] and "supplements y25" in res.report.releases["skipped"]["c25"]
    res = load(root, ["TRANS", "SEX"])
    assert res.report.releases["used"] == ["c25"] and res.data["SEX"].tolist() == [2, 2]
    with pytest.raises(LoadError, match="load them separately"):
        load(root, ["TRANS", "SAD"])
