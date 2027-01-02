"""Lineage names: a variable's public name across releases (STANDARD.md §5.5).

A lineage (pdt.chains) is one variable over its whole history: the records in each release
joined by links, including links that say the meaning changed. Its name is what `load` and
the site use for it: FMARITAL, whatever each release calls it. Because client code depends
on that name, it is kept in `metadata/lineages.jsonl` rather than recomputed at every build:

    {"name": "FMARITAL", "table": "female", "members": [{"release": "1982", "table": "female",
     "name": "FMARITAL"}, ...], "origin": {"origin": "rule", "rule": "lineage_names", "rule_version": "0.1"}}
    {"name": "FMAR", "table": "female", "status": "retired", "successors": ["FMARITAL", "FMARITAL@1982"], ...}

Names are unique within a table (the table of the lineage's latest record), ignoring case.

`update` reconciles the file with the lineages the records and links give now:

- A lineage that shares records with exactly one stored lineage, which shares records with
  no other, keeps its name; its members are brought up to date (a new release joins it).
- A new lineage is named by rule: the name of its latest record, or name@release (the
  release it ends in) when another lineage in the table has that name or the name was used
  before; lineages ending in the latest release are named first. This is how the site has
  named variable pages since v0.2, so the first file gives every page its current name.
- Two or more stored lineages now one (a link joined them): the merge keeps the name of
  the one with the most members (then the oldest); the others' names become its aliases.
- A stored lineage now in two or more (a link was removed or split): its name is retired,
  with the successors' names, and never given to a new lineage, so code asking for it fails
  with the successors named instead of silently getting one of them.
- A rename (a better name, by hand) moves the old name to `aliases`; edit the file's
  `name`, keep the old one in `aliases`, and `update` keeps both.

Every change is returned as a list of lines, for the build's report.
"""

import json
from pathlib import Path

from . import chains as chains_mod

RULE = {"origin": "rule", "rule": "lineage_names", "rule_version": "0.2"}
FILE = Path("metadata") / "lineages.jsonl"
DECLARED = Path("metadata") / "lineage_names.jsonl"


def member(m):
    rel, tab, name = m
    return {"release": rel, **({"table": tab} if tab is not None else {}), "name": name}


def key(d):
    return (d["release"], d.get("table"), d["name"])


def read(root):
    path = Path(root) / FILE
    if not path.exists():
        return None
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def read_declared(root):
    """The names a repository declares for its lineages (metadata/lineage_names.jsonl, hand input its build
    may write): [{"member": {release, table, name}, "name": ..., "origin": {...}}]. A lineage that holds the
    member takes the name. For a publisher that numbers its questions by position (YRBS), so no release's
    name can name the variable across releases (planning/renumbered_names.md)."""
    path = Path(root) / DECLARED
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def write(root, entries):
    path = Path(root) / FILE
    path.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in entries))


def current(repo):
    """The lineages the records and links give now, oldest first: [(members, latest member)]."""
    chains, order = chains_mod.build(repo)
    out = []
    for lin in chains_mod.lineages(chains, order):
        out.append((lin.members, lin.latest.last))
    return out, order


def update(repo, stored=None, declared=None):
    """(entries, changes): the reconciled file, and a line for each change to it. declared: the names the
    repository declares (read_declared; by default from repo.root)."""
    if declared is None:
        declared = read_declared(repo.root) if getattr(repo, "root", None) else []
    lineages, order = current(repo)
    pos = {r: i for i, r in enumerate(order)}
    stored = [dict(e) for e in (stored or [])]
    active = [e for e in stored if e.get("status", "active") == "active"]
    retired = [e for e in stored if e.get("status") == "retired"]
    owner = {}
    for i, e in enumerate(active):
        for m in e["members"]:
            owner[key(m)] = i

    overlaps = [sorted({owner[m] for m in members if m in owner}) for members, _ in lineages]
    successors = {}                 # stored index -> current lineages that share its records
    for j, ov in enumerate(overlaps):
        for i in ov:
            successors.setdefault(i, []).append(j)
    split = {i for i, js in successors.items() if len(js) > 1}

    def ns(table, name):            # names are unique within a table, ignoring case (page paths)
        return (table, name.lower())
    used = {ns(e.get("table"), n) for e in stored for n in [e["name"], *e.get("aliases", [])]}

    keeps, changes = {}, []
    for j, ov in enumerate(overlaps):
        keep = sorted((i for i in ov if i not in split),
                      key=lambda i: (-len(active[i]["members"]), stored.index(active[i])))
        if keep:
            keeps[j] = keep
            if len(keep) > 1:
                changes.append(f"merged into {active[keep[0]]['name']}: "
                               + ", ".join(active[i]["name"] for i in keep[1:]))

    out = {}
    for j, keep in keeps.items():
        members, latest = lineages[j]
        e = active[keep[0]]
        mem = [member(m) for m in members]
        others = [active[i] for i in keep[1:]]
        aliases = list(dict.fromkeys(e.get("aliases", []) + [o["name"] for o in others]
                                     + [a for o in others for a in o.get("aliases", [])]))
        added = [key(m) for m in mem if key(m) not in {key(x) for x in e["members"]}]
        if added:
            changes.append(f"{e['name']}: joined by " + ", ".join(f"{r} {n}" for r, _, n in added))
        out[j] = {**e, "members": mem, **({"aliases": aliases} if aliases else {})}

    # New lineages, named as the site names pages: those ending in the latest release first, each
    # after its latest record; a name already taken in the table gets @<the release it ends in>.
    taken = {ns(e.get("table"), e["name"]) for e in out.values()} | used
    # rule 0.2: a name is also taken when it's the member name of another lineage that shares a release with this
    # one, a different item under the same name (YRBS: sadc-2021's q65 is sexual identity, so transgender, which
    # is also in sadc-2023 and sadc-2025, isn't "q65"). One variable split by a missing link (BRFSS INCOME3 before
    # and after 2024) has no release in common, so its latest part keeps the plain name, as before.
    member_of = {}
    releases_of = []
    for j, (members, _) in enumerate(lineages):
        releases_of.append({m[0] for m in members})
        for _, tab_, name_ in members:
            member_of.setdefault(ns(tab_, name_), set()).add(j)

    def clashing(j, tab, candidate):
        return {o for o in member_of.get(ns(tab, candidate), set()) - {j} if releases_of[o] & releases_of[j]}

    def free(j, tab, candidate):
        return ns(tab, candidate) not in taken and not clashing(j, tab, candidate)
    fresh = sorted((j for j in range(len(lineages)) if j not in out), key=lambda j: -pos[lineages[j][1][0]])
    for j in fresh:
        members, (rel, tab, name) = lineages[j]
        candidate, n = name, 2
        if not free(j, tab, candidate):
            candidate = f"{name}@{rel}"
        while not free(j, tab, candidate):
            candidate, n = f"{name}@{rel}-{n}", n + 1
        taken.add(ns(tab, candidate))
        out[j] = {"name": candidate, **({"table": tab} if tab is not None else {}),
                  "members": [member(m) for m in members], "origin": RULE}
        if stored:
            changes.append(f"new: {candidate}" + (f" ({tab})" if tab else ""))

    new_retired = []
    for i, e in enumerate(active):
        if i in split or not successors.get(i):
            succ = [out[j]["name"] for j in successors.get(i, [])]
            new_retired.append({"name": e["name"], **({"table": e["table"]} if "table" in e else {}),
                                "status": "retired", "successors": succ,
                                **({"aliases": e["aliases"]} if e.get("aliases") else {}),
                                "origin": e.get("origin", RULE)})
            changes.append(f"{e['name']}: " + (f"split into {', '.join(succ)}" if succ else "no records any more")
                           + "; the name is retired")

    # A name freed by a merge goes back to its plain form (yellow: INCOME3 joined INCOME3@2022, which kept the @
    # name): a lineage named X@release takes X when no other lineage has X as its name, alias or a member's
    # name, and X was never retired.
    retired_names = {ns(e.get("table"), n) for e in retired + new_retired for n in [e["name"], *e.get("aliases", [])]}
    for j, e in out.items():
        base, at, _ = e["name"].rpartition("@")
        tab = e.get("table")
        if not at or not base or ns(tab, base) in retired_names:
            continue
        if any(o is not e and ns(o.get("table"), x) == ns(tab, base) for o in out.values()
               for x in [o["name"], *o.get("aliases", [])]):
            continue
        if not any(m[2].lower() == base.lower() for m in lineages[j][0]) or clashing(j, tab, base):
            continue
        changes.append(f"{e['name']} takes the freed name {base}")
        # the old name stays an alias, so no name is reused (STANDARD.md §5.5) and code that asked for it works
        aliases = [a for a in e.get("aliases", []) if a.lower() != base.lower()] + [e["name"]]
        out[j] = {**{x: y for x, y in e.items() if x != "aliases"}, "name": base, "aliases": list(dict.fromkeys(aliases))}

    # Names the repository declares (metadata/lineage_names.jsonl) come last and replace the rule's. The old name
    # stays an alias, so no name is reused; where it's also another item's record name, load refuses it as ambiguous
    for d in declared:
        k = key(d["member"])
        j = next((j for j, (members, _) in enumerate(lineages) if k in set(members)), None)
        if j is None or j not in out:
            changes.append(f"declared name {d['name']}: no lineage holds {k[0]} {k[2]}")
            continue
        if out[j]["name"] != d["name"]:
            changes.append(f"{out[j]['name']}: named {d['name']}, as declared")
            aliases = [a for a in out[j].get("aliases", []) + [out[j]["name"]] if a.lower() != d["name"].lower()]
            out[j] = {**{x: y for x, y in out[j].items() if x != "aliases"}, "name": d["name"],
                      "origin": d.get("origin") or RULE, **({"aliases": list(dict.fromkeys(aliases))} if aliases else {})}

    def order_key(j):
        m = lineages[j][0][0]
        return (pos[m[0]], str(m[1]), m[2])
    entries = [out[j] for j in sorted(out, key=order_key)] + retired + new_retired
    return entries, changes


def refresh(root, repo=None):
    """Bring metadata/lineages.jsonl up to date; return the changes (all of them on first creation)."""
    from .check import Repo
    repo = repo or Repo.load(root)
    stored = read(root)
    entries, changes = update(repo, stored)
    if stored != entries:
        write(root, entries)
    if stored is None:
        changes = [f"created {FILE} with {sum(1 for e in entries if e.get('status', 'active') == 'active')} lineages"]
    return changes


def names_of(entries):
    """{(release, table, name): lineage name} for the active lineages."""
    return {key(m): e["name"] for e in entries or [] if e.get("status", "active") == "active"
            for m in e["members"]}


def resolve(entries, name, table=None):
    """The active lineage a name refers to in a table (its name or an alias), or raise KeyError
    saying why not. A retired name raises with its successors."""
    mine = [e for e in entries if e.get("table") == table]
    for e in mine:
        if e.get("status", "active") == "active" and (e["name"] == name or name in e.get("aliases", [])):
            return e
    for e in mine:
        if e.get("status") == "retired" and (e["name"] == name or name in e.get("aliases", [])):
            raise KeyError(f"{name} is retired: it was split into {', '.join(e['successors']) or 'nothing'}")
    raise KeyError(f"no variable {name}")


def name_across(entries, rel, tab, name):
    """The name across releases of a release's column: its lineage's name, when the lineage joins it to
    another release; else the column's own (an unlinked key's lineage is HHX@r1, and it stays HHX)."""
    for e in entries:
        if e.get("table") == tab and any(m["release"] == rel and m.get("table") == tab and m["name"] == name
                                         for m in e["members"]):
            return e["name"] if len({m["release"] for m in e["members"]}) > 1 else name
    return name
