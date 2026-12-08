"""Names when the publisher renumbers (planning/renumbered_names.md §6; v0.6.0, group 5)."""

import json

import pandas as pd
import pytest

from pdt import lineages
from pdt.check import Repo
from pdt.loader import LoadError, load
from test_load import link, make, rec


def yrbs_like(tmp_path, links_extra=()):
    """r1's q25 is r2's q26 (sad), r1's q26 is r2's q27 (suicide): CDC renumbers by position."""
    rels = [("r1", "current", None, {}, {}), ("r2", "current", None, {}, {})]
    return make(tmp_path / "y", rels,
                {("r1", None): [rec("r1", None, "Q25", label="Sad"), rec("r1", None, "Q26", label="Suicide")],
                 ("r2", None): [rec("r2", None, "Q26", label="Sad"), rec("r2", None, "Q27", label="Suicide")]},
                {("r1", None): pd.DataFrame({"Q25": [1, 2], "Q26": [3, 4]}, dtype=object),
                 ("r2", None): pd.DataFrame({"Q26": [5], "Q27": [6]}, dtype=object)},
                [link(("r1", "Q25"), ("r2", "Q26"), ["renamed"], tab=None),
                 link(("r1", "Q26"), ("r2", "Q27"), ["renamed"], tab=None), *links_extra])


def test_rule_02_new_lineages_avoid_another_items_member_name(tmp_path):
    entries, _ = lineages.update(Repo.load(yrbs_like(tmp_path)))
    names = {e["name"]: [m["name"] for m in e["members"]] for e in entries}
    assert names == {"Q26@r2": ["Q25", "Q26"], "Q27": ["Q26", "Q27"]}       # Q26 is also r1's suicide item
    assert all(e["origin"]["rule_version"] == "0.2" for e in entries)


def test_a_name_meaning_different_items_is_refused_and_release_name_resolves(tmp_path):
    root = yrbs_like(tmp_path)
    with pytest.raises(LoadError, match=r"Q26 means different items in different releases .*in r1, Q26 is "
                                        r"'Suicide' \(variable Q27\); in r2, Q26 is 'Sad' \(variable Q26@r2\).* as r2:Q26"):
        load(root, ["Q26"])
    res = load(root, ["r1:Q26"])
    assert list(res.data.columns) == ["release", "Q27"] and res.data["Q27"].tolist() == [3, 4, 6]
    assert any(t["detail"] == "asked for as r1:Q26" for t in res.report.transforms)
    with pytest.raises(LoadError, match="no variable Q99 in release r1"):
        load(root, ["r1:Q99"])


def test_declared_names_replace_the_rules(tmp_path):
    root = yrbs_like(tmp_path)
    hand = {"origin": "hand", "author": "orange", "date": "2026-12-08"}
    (root / lineages.DECLARED).write_text("".join(json.dumps(x) + "\n" for x in [
        {"member": {"release": "r1", "name": "Q25"}, "name": "sad_or_hopeless", "origin": hand},
        {"member": {"release": "r2", "name": "Q27"}, "name": "considered_suicide", "origin": hand}]))
    changes = lineages.refresh(root)
    entries = lineages.read(root)
    assert sorted(e["name"] for e in entries) == ["considered_suicide", "sad_or_hopeless"]
    assert all("aliases" not in e and e["origin"] == hand for e in entries)
    assert load(root, ["sad_or_hopeless"]).data["sad_or_hopeless"].tolist() == [1, 2, 5]
    entries2, changes2 = lineages.update(Repo.load(root), entries)
    assert entries2 == entries and not changes2                              # stable once declared


def test_a_name_split_by_a_missing_link_loads_with_a_caution(tmp_path):
    rels = [(r, "current", None, {}, {}) for r in ("r1", "r2", "r3")]
    root = make(tmp_path / "s", rels,
                {(r, None): [rec(r, None, "INC", label="Income")] for r in ("r1", "r2", "r3")},
                {(r, None): pd.DataFrame({"INC": [i]}, dtype=object) for i, r in enumerate(("r1", "r2", "r3"))},
                [link(("r1", "INC"), ("r2", "INC"), ["same_item"], tab=None)])
    entries, _ = lineages.update(Repo.load(root))
    assert sorted(e["name"] for e in entries) == ["INC", "INC@r2"]            # the latest part keeps the name
    res = load(root, ["INC"])
    assert res.data["INC"].notna().tolist() == [False, False, True]
    assert "caution, INC: INC covers r3; no link joins it to the same name's other parts: r1–r2 are INC@r2" \
        in str(res.report)


def test_a_merge_takes_the_freed_plain_name(tmp_path):
    rels = [(r, "current", None, {}, {}) for r in ("r1", "r2")]
    data = {(r, None): pd.DataFrame({"A": [1]}, dtype=object) for r in ("r1", "r2")}
    recs = {(r, None): [rec(r, None, "A")] for r in ("r1", "r2")}
    root = make(tmp_path / "m", rels, recs, data)
    first, _ = lineages.update(Repo.load(root))
    stored = [{**e, "name": "A@r1"} if e["members"][0]["release"] == "r1" else {**e, "name": "A@r2"} for e in first]
    (root / "metadata" / "links.jsonl").write_text(json.dumps(link(("r1", "A"), ("r2", "A"), ["same_item"], tab=None)) + "\n")
    entries, changes = lineages.update(Repo.load(root), stored)
    assert [e["name"] for e in entries] == ["A"] and "aliases" not in entries[0] or entries[0]["aliases"] == ["A@r2"]
    assert any("takes the freed name A" in c for c in changes)


def test_declared_names_are_checked(tmp_path):
    from pdt.check import run
    root = yrbs_like(tmp_path)
    hand = {"origin": "hand", "author": "orange", "date": "2026-12-08"}
    (root / lineages.DECLARED).write_text("".join(json.dumps(x) + "\n" for x in [
        {"member": {"release": "r1", "name": "Q25"}, "name": "Q26", "origin": hand},       # r1's Q26 is suicide
        {"member": {"release": "r1", "name": "Q99"}, "name": "nothing", "origin": hand}]))
    lineages.refresh(root)
    failures = " | ".join(run(root, views=False).failures)
    assert "Q26 is also the name of Q27's record in a release both cover" in failures
    assert "nothing names r1 Q99, which has no record" in failures


def test_a_name_from_a_release_not_read_is_cautioned(tmp_path):
    """Orange: q16 is 2023's name for physical fighting; read from 2025 alone, the report says whose name it is."""
    root = yrbs_like(tmp_path)
    res = load(root, ["Q25"], releases=["r2"])
    assert "caution, Q26@r2: Q25 is this variable's name in r1, not in the releases read (there: r2 Q26)" in str(res.report)
    assert "_caution" not in str(load(root, ["Q25"]).report) and "not in the releases read" not in str(load(root, ["Q25"]).report)
