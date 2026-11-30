"""Lineage names (pdt.lineages, STANDARD.md §5.5): kept across builds, merged, split, retired."""

from types import SimpleNamespace

import pytest

from pdt import lineages


def repo(releases, records, links):
    """A minimal repo: releases oldest first, records {(release, table): [names]}, links [(a, b, relations)]."""
    tables = {}
    for (rel, tab), names in records.items():
        tables.setdefault(rel, {})[tab] = [{"name": n} for n in names]
    dataset = {"id": "toy", "releases": [{"id": r} for r in releases]}
    return SimpleNamespace(dataset=dataset, tables=tables, root=None, links=[
        {"from": {"release": a[0], "table": a[1], "name": a[2]},
         "to": {"release": b[0], "table": b[1], "name": b[2]}, "relations": rels} for a, b, rels in links])


def names(entries, status="active"):
    return sorted((e.get("table"), e["name"]) for e in entries if e.get("status", "active") == status)


def test_first_names_follow_the_latest_release_per_table():
    r = repo(["1", "2"], {("1", "f"): ["MAR", "X"], ("2", "f"): ["MARITAL", "X"], ("2", "m"): ["MARITAL"]},
             [(("1", "f", "MAR"), ("2", "f", "MARITAL"), ["renamed"])])
    entries, _ = lineages.update(r)
    # X in release 1 isn't linked to X in release 2: the one ending in the latest release gets the name
    assert names(entries) == [("f", "MARITAL"), ("f", "X"), ("f", "X@1"), ("m", "MARITAL")]


def test_a_name_is_kept_when_a_release_joins_and_when_the_latest_name_changes():
    r1 = repo(["1"], {("1", "f"): ["MAR"]}, [])
    first, _ = lineages.update(r1)
    r2 = repo(["1", "2"], {("1", "f"): ["MAR"], ("2", "f"): ["MARITAL"]},
              [(("1", "f", "MAR"), ("2", "f", "MARITAL"), ["renamed"])])
    entries, changes = lineages.update(r2, first)
    assert names(entries) == [("f", "MAR")]           # not renamed to MARITAL: client code keeps working
    assert any("joined by 2 MARITAL" in c for c in changes)
    assert lineages.resolve(entries, "MAR", "f")["members"][-1]["name"] == "MARITAL"


def test_merge_keeps_the_larger_and_aliases_the_other():
    r1 = repo(["1", "2"], {("1", "f"): ["A"], ("2", "f"): ["A", "B"]}, [(("1", "f", "A"), ("2", "f", "A"), ["same_item"])])
    first, _ = lineages.update(r1)
    assert names(first) == [("f", "A"), ("f", "B")]
    r2 = repo(["1", "2", "3"], {("1", "f"): ["A"], ("2", "f"): ["A", "B"], ("3", "f"): ["A"]},
              [(("1", "f", "A"), ("2", "f", "A"), ["same_item"]), (("2", "f", "A"), ("3", "f", "A"), ["same_item"]),
               (("2", "f", "B"), ("3", "f", "A"), ["codes_changed"])])
    entries, changes = lineages.update(r2, first)
    assert names(entries) == [("f", "A")]
    assert lineages.resolve(entries, "B", "f")["name"] == "A"
    assert any(c.startswith("merged into A") for c in changes)


def test_split_retires_the_name_and_never_reuses_it():
    r1 = repo(["1", "2"], {("1", "f"): ["A"], ("2", "f"): ["A"]}, [(("1", "f", "A"), ("2", "f", "A"), ["same_item"])])
    first, _ = lineages.update(r1)
    r2 = repo(["1", "2"], {("1", "f"): ["A"], ("2", "f"): ["A"]}, [])     # the link was wrong and is removed
    entries, changes = lineages.update(r2, first)
    assert names(entries, "retired") == [("f", "A")]
    assert "A" not in [n for _, n in names(entries)]
    with pytest.raises(KeyError, match="retired"):
        lineages.resolve(entries, "A", "f")
    again, more = lineages.update(r2, entries)
    assert again == entries and not more                 # stable once reconciled


def test_update_is_stable():
    r = repo(["1", "2"], {("1", "f"): ["A", "B"], ("2", "f"): ["A"]}, [(("1", "f", "A"), ("2", "f", "A"), ["same_item"])])
    first, _ = lineages.update(r)
    second, changes = lineages.update(r, first)
    assert second == first and changes == []
