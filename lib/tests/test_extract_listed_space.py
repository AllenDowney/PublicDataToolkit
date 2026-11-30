"""The extract trims text answers but keeps a listed valid code that is only spaces (HINTS 7
APP_REGION " " is Non-Appalachia): trimmed, it would be an empty cell that CSV readers take as
missing. The report says which values were kept and why."""

import test_extract as te
from pdt.extract import extract


def test_listed_space_code_is_kept_and_reported(tmp_path, monkeypatch):
    rec = {"dataset": "toy", "release": "r1", "name": "region", "storage_type": "string",
           "values": [{"code": " ", "label": "Non-Appalachia", "kind": "valid"},
                      {"code": "A", "label": "Appalachia", "kind": "valid"}],
           "provenance": {"record": te.ORIGIN}}
    monkeypatch.setattr(te, "RECORDS", te.RECORDS + [rec])
    monkeypatch.setattr(te, "RAW", te.RAW.assign(region=[" ", "A", " ", " A ", "A"]))
    root = te.make_repo(tmp_path, corrections=[])
    r = extract(root, "r1", ["region"])
    # The listed code " " stays; the unlisted padded " A " is trimmed as before.
    assert te.cells(r.frame["region"]) == [" ", "A", " ", "A", "A"]
    assert any("region: 2 values kept with their spaces, because they are listed codes (' ')" in line
               for line in r.report)
    assert any("region: leading and trailing spaces removed from 1 text values" in line for line in r.report)


def test_without_a_listed_space_code_nothing_is_kept(tmp_path, monkeypatch):
    rec = {"dataset": "toy", "release": "r1", "name": "region", "storage_type": "string",
           "values": [{"code": "A", "label": "Appalachia", "kind": "valid"}],
           "provenance": {"record": te.ORIGIN}}
    monkeypatch.setattr(te, "RECORDS", te.RECORDS + [rec])
    monkeypatch.setattr(te, "RAW", te.RAW.assign(region=["A", " A", "A", "A", "A"]))
    root = te.make_repo(tmp_path, corrections=[])
    r = extract(root, "r1", ["region"])
    assert te.cells(r.frame["region"]) == ["A", "A", "A", "A", "A"]
    assert not any("kept with their spaces" in line for line in r.report)
