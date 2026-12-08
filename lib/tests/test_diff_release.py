"""Tests for `pdt diff-release` (alpha round 2, §2.7)."""

import json

from pdt.cli import main
from pdt.diff_release import diff_release
from test_check import VARIABLES, make_repo


def rec(name, label="L", values=None, q="Q?"):
    return {"name": name, "label": label, "questions": [{"text": q}] if q else [],
            **({"values": values} if values is not None else {"values": [{"code": 1, "label": "Yes", "kind": "valid"}]})}


def test_slice_absent_changed_new_and_parse():
    old = [rec("A"), rec("B"), rec("C")]
    new = [rec("a"), rec("B", label="L2"), rec("D"), rec("E", label=None, q=None, values=[])]
    r = diff_release(old, new, old_whole=True, new_whole=True)
    assert r["absent"] == ["C"] and r["same"] == 1 and r["new"] == ["D", "E"]
    assert r["changed"] == [{"name": "B", "relations": ["labels_changed"], "what": ["label"]}]
    assert any("no label" in f for f in r["parse"]["flags"])      # 1 of 4 against 0 of 3
    short = diff_release([rec(f"V{i}") for i in range(10)], [rec("V1")], old_whole=True, new_whole=True)
    assert any("1 entries, against 10" in f for f in short["parse"]["flags"])


def test_cli_with_a_release_and_a_file(tmp_path, capsys):
    root = make_repo(tmp_path)
    parsed = tmp_path / "new.jsonl"
    parsed.write_text("".join(json.dumps(r) + "\n" for r in [dict(VARIABLES[0], label="Changed label")]))
    assert main(["diff-release", str(root), "r1", str(parsed)]) == 0
    out = capsys.readouterr().out
    assert "changed: 1" in out and "labels_changed" in out and "old is this repository's slice" in out
