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
    assert {e["name"]: e["aliases"] for e in entries} == {"sad_or_hopeless": ["Q26@r2"], "considered_suicide": ["Q27"]}
    assert all(e["origin"] == hand for e in entries)                          # review A: old names kept as aliases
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
    assert res.data["INC"].tolist() == [0, 1, 2]                            # review 2: the parts read are stacked
    assert "caution, INC: INC is one variable whose releases no link joins: r1–r2 are INC@r2; r3 is INC. " \
           "They're stacked here under the same name" in str(res.report)
    assert load(root, ["INC"], releases=["r1"]).data["INC"].tolist() == [0]     # not nulls: the part read, as INC
    one = load(root, ["INC"], releases=["r3"])
    assert one.data["INC"].tolist() == [2] and "caution, INC" not in str(one.report)


def test_a_reused_number_is_different_items(tmp_path):
    """Review 3: q16 in r1 is q15 in r2 (linked); r3 has a new q16. No release in common, but the name doesn't
    continue across the gap (r2 calls the first one q15), so it's two items, refused."""
    rels = [(r, "current", None, {}, {}) for r in ("r1", "r2", "r3")]
    root = make(tmp_path / "r", rels,
                {("r1", None): [rec("r1", None, "Q16", label="Fighting")], ("r2", None): [rec("r2", None, "Q15", label="Fighting")],
                 ("r3", None): [rec("r3", None, "Q16", label="Fighting at school")]},
                {(r, None): pd.DataFrame({n: [1]}, dtype=object) for r, n in (("r1", "Q16"), ("r2", "Q15"), ("r3", "Q16"))},
                [link(("r1", "Q16"), ("r2", "Q15"), ["renamed"], tab=None)])
    with pytest.raises(LoadError, match="Q16 means different items"):
        load(root, ["Q16"])
    assert load(root, ["Q16"], releases=["r3"]).data.shape[0] == 1             # review C: one item in r3


def test_ambiguity_is_judged_among_the_releases_read(tmp_path):
    """Review C: read from r2 alone, Q26 is r2's sad item; r1's Q26 (suicide) isn't read."""
    root = yrbs_like(tmp_path)
    res = load(root, ["Q26"], releases=["r2"])
    assert list(res.data.columns) == ["release", "Q26@r2"] and res.data["Q26@r2"].tolist() == [5]


def test_a_merge_takes_the_freed_plain_name(tmp_path):
    rels = [(r, "current", None, {}, {}) for r in ("r1", "r2")]
    data = {(r, None): pd.DataFrame({"A": [1]}, dtype=object) for r in ("r1", "r2")}
    recs = {(r, None): [rec(r, None, "A")] for r in ("r1", "r2")}
    root = make(tmp_path / "m", rels, recs, data)
    first, _ = lineages.update(Repo.load(root))
    stored = [{**e, "name": "A@r1"} if e["members"][0]["release"] == "r1" else {**e, "name": "A@r2"} for e in first]
    (root / "metadata" / "links.jsonl").write_text(json.dumps(link(("r1", "A"), ("r2", "A"), ["same_item"], tab=None)) + "\n")
    entries, changes = lineages.update(Repo.load(root), stored)
    assert [e["name"] for e in entries] == ["A"] and entries[0]["aliases"] == ["A@r2", "A@r1"]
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


def test_absent_matches_the_name_just_before(tmp_path):
    """Review B: r3 declares q43 absent. L is q41 in r1 and q43 in r2; M is q43 in r1 and q44 in r2. Only L, whose
    name just before r3 is q43, is absent from r3; M (q44 then) is only outside the selection."""
    import yaml
    rels = [(r, "current", None, {}, {}) for r in ("r1", "r2", "r3")]
    root = make(tmp_path / "b", rels,
                {("r1", None): [rec("r1", None, "Q41"), rec("r1", None, "Q43")],
                 ("r2", None): [rec("r2", None, "Q43"), rec("r2", None, "Q44")], ("r3", None): [rec("r3", None, "X")]},
                {("r1", None): pd.DataFrame({"Q41": [1], "Q43": [2]}, dtype=object),
                 ("r2", None): pd.DataFrame({"Q43": [3], "Q44": [4]}, dtype=object),
                 ("r3", None): pd.DataFrame({"X": [5]}, dtype=object)},
                [link(("r1", "Q41"), ("r2", "Q43"), ["renamed"], tab=None),
                 link(("r1", "Q43"), ("r2", "Q44"), ["renamed"], tab=None)])
    ds = yaml.safe_load((root / "dataset.yaml").read_text())
    ds["releases"][2]["absent"] = [{"name": "Q43", "source": "dat", "note": "Dropped."}]
    (root / "dataset.yaml").write_text(yaml.safe_dump(ds))
    rep = load(root, ["r2:Q43", "r2:Q44"]).report
    first, second = list(rep.availability)                    # L, then M, under their names across releases
    assert rep.availability[first]["r3"] == "absent_from_release"
    assert rep.availability[second]["r3"] == "not_in_repo"


def test_lineage_name_pattern_accepts_ids_and_brfss_names():
    """Review D: a declared name can be anything common.id accepts, a leading underscore, or name@release."""
    from pdt.schemas import errors, validators
    v = validators()["lineage_name.schema.json"]
    base = {"member": {"release": "r1", "name": "x"}, "origin": {"origin": "hand", "author": "t", "date": "2026-12-08"}}
    for ok in ("2025_q16", "_STATE", "INCOME3@2025", "sad.or-hopeless"):
        assert not errors(v, {**base, "name": ok}), ok
    assert errors(v, {**base, "name": "has space"})
