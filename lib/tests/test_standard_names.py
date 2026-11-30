"""Standard names (STANDARD.md §3, rule 2, Task 83): records in the dataset's standard case, the
publisher's spelling in published_name, the file read by that spelling."""

import json

import pandas as pd
import yaml

from pdt.check import Repo, Result, check_references
from pdt.extract import extract
from pdt.names import published, standard_name
from pdt.release import write_release

ORIGIN = {"origin": "publisher", "source": "cb"}


def record(name, **extra):
    return {"dataset": "toy", "release": "r1", "name": name, "storage_type": "integer",
            "provenance": {"record": ORIGIN}, **extra}


RAW = pd.DataFrame({"CaseID": [10, 11, 12], "age_r": [20, 30, 40], "WGT": [1, 2, 3]}, dtype=object)


def make_repo(root, records, standard_case="upper"):
    (root / "metadata" / "releases" / "r1").mkdir(parents=True)
    naming = {"case": "mixed", **({"standard_case": standard_case} if standard_case else {})}
    (root / "dataset.yaml").write_text(yaml.safe_dump({
        "id": "toy", "standard_version": "0.1", "naming": naming,
        "terms": {"data": "ship", "documentation": "ship", "metadata": "ship"},
        "releases": [{"id": "r1", "status": "current", "sources": ["dat"]}]}))
    (root / "sources.yaml").write_text(yaml.safe_dump({"sources": [
        {"id": "dat", "kind": "data", "redistribution": "ship", "acquisition": "manual"}]}))
    (root / "metadata" / "releases" / "r1" / "variables.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in records))
    return root


GOOD = [record("CASEID", published_name="CaseID"), record("AGE_R", published_name="age_r"), record("WGT")]


def test_standard_name():
    assert standard_name("CaseID", {"naming": {"standard_case": "upper"}}) == "CASEID"
    assert standard_name("CaseID", {"naming": {"case": "mixed"}}) == "CaseID"
    assert published({"name": "CASEID", "published_name": "CaseID"}) == "CaseID"
    assert published({"name": "WGT"}) == "WGT"


def test_file_read_by_published_name_and_extract(tmp_path):
    root = make_repo(tmp_path, GOOD)
    asked = []

    def reader(rel, tab, names):
        asked.extend(names)
        return RAW[names], "dat"
    write_release(root, reader, log=lambda *a: None)
    assert set(asked) == {"CaseID", "age_r", "WGT"}
    out = extract(root, "r1", ["CASEID", "age_r", "WGT"])
    assert list(out.frame.columns) == ["CASEID", "AGE_R", "WGT"]
    assert out.frame["CASEID"].tolist() == [10, 11, 12]
    pub = extract(root, "r1", ["CASEID", "AGE_R", "WGT"], published_names=True, codes=True)
    assert [c for c in pub.frame.columns if not c.endswith("__code")] == ["CaseID", "age_r", "WGT"]
    assert any("CASEID as CaseID" in line for line in pub.report)


def failures(root):
    result = Result()
    check_references(Repo.load(root), result)
    return " | ".join(result.failures)


def test_check(tmp_path):
    ok = make_repo(tmp_path / "ok", GOOD)
    assert "standard case" not in failures(ok) and "published_name" not in failures(ok)
    bad = make_repo(tmp_path / "bad", [record("CaseID"), record("AGE_R", published_name="AGE")])
    text = failures(bad)
    assert "not in the standard case" in text
    assert "in case only" in text
    none = make_repo(tmp_path / "none", [record("CASEID", published_name="CaseID")], standard_case=None)
    assert "declares no naming.standard_case" in failures(none)
