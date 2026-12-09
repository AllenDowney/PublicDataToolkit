"""The fields a dataset repo declares instead of leaving the generator to infer them (Task 82 phase 2,
planning/v03_refactor.md, "Phase 2 specification"; STANDARD §2.1 and §4.1).

Each function returns the declared value when the field is present, and otherwise today's inference.
`inferred(repo)` lists what was inferred, for check C13. Where a field is absent, the pages are exactly
what they were before the field existed.

    release_kind(dataset, release_id, waves)  -> ("wave" | "cumulative" | "compiled", inferred)
    table_shape(declared, records)            -> ("as_published" | "long_from_wide", inferred)
    held_elsewhere(design, table, names_here) -> ({names in design.table}, inferred)
    is_role(rec, role, fallback)              -> the declared role is `role`; without one, `fallback`
    weight_for(design, rec, groups)           -> the weight declared for the variable, or None
"""

ROLES = ("identifier", "weight", "design", "flag", "derived", "recode", "answer", "observed", "administrative")


def release_def(dataset, release_id):
    return next((r for r in dataset.get("releases") or [] if r.get("id") == release_id), {})


def release_kind(dataset, release_id, waves):
    """A release's kind: declared, or `cumulative` when the dataset has a wave column and the release
    holds more than one wave (`waves`: those found in its records), else `wave`."""
    r = release_def(dataset, release_id)
    if r.get("kind"):
        return r["kind"], False
    column = ((dataset.get("dimensions") or {}).get("wave") or {}).get("column")
    several = len([w for w in waves or [] if w is not None]) > 1
    return ("cumulative" if column and several else "wave"), True


def supersedes(dataset):
    """{release: the release it supersedes}, declared; and the superseded releases no release names."""
    rels = dataset.get("releases") or []
    declared = {r["id"]: r["supersedes"] for r in rels if r.get("supersedes")}
    named = set(declared.values())
    unnamed = [r["id"] for r in rels if r.get("status") == "superseded" and r["id"] not in named]
    return declared, unnamed


def table_shape(declared, records):
    """A table's shape: declared (on the table, or on a release without tables), or `long_from_wide`
    when a record was built from several source columns, else `as_published`. Only the second
    inference is reported, since `as_published` is the default."""
    if declared:
        return declared, False
    if any(len(rec.get("source_columns") or []) > 1 for rec in records):
        return "long_from_wide", True
    return "as_published", False


def design_names(design):
    """The weights', strata's and PSU's names, in that order."""
    out = []
    for w in (design or {}).get("weights") or []:
        out.append(w if isinstance(w, str) else w.get("name"))
    for k in ("strata", "psu"):
        v = (design or {}).get(k)
        out += [v] if isinstance(v, str) else list(v or [])
    return [n for n in out if n]


def held_elsewhere(design, table, names_here):
    """The design variables held in design.table rather than in `table`: declared by
    design.table_holds, or inferred as those `table` has no record of."""
    other = (design or {}).get("table")
    if not other or other == table:
        return set(), False
    if design.get("table_holds"):
        return set(design["table_holds"]), False
    return {n for n in design_names(design) if n not in names_here}, True


def is_role(rec, role, fallback):
    """Whether a record has `role`: its declared role when it has one, else `fallback` (the inference
    each page used before roles were declared)."""
    declared = rec.get("role")
    return declared == role if declared else bool(fallback)


def weight_for(design, rec, groups=()):
    """The weight whose applies_to names this variable or one of its groups (ids), or None when no
    weight declares applies_to for it."""
    mine = {rec.get("name"), *groups}
    for w in (design or {}).get("weights") or []:
        if isinstance(w, dict) and mine & set(w.get("applies_to") or []):
            return w["name"]
    return None


def inferred(repo, waves_by_release):
    """What was inferred because its field is absent: {field: [examples]}, for C13.
    `waves_by_release`: {release: [waves found in its records]}."""
    from .design import effective_design
    ds = repo.dataset
    out = {}
    for r in ds.get("releases") or []:
        if not r.get("kind"):
            out.setdefault("releases[].kind", []).append(r["id"])
    _, unnamed = supersedes(ds)
    for rid in unnamed:
        out.setdefault("releases[].supersedes", []).append(f"nothing names {rid}, which is superseded")
    for rel, tabs in repo.tables.items():
        rdef = release_def(ds, rel)
        for tab, recs in tabs.items():
            tdef = next((t for t in rdef.get("tables") or [] if t.get("id") == tab), rdef)
            where = f"{rel}/{tab}" if tab else rel
            if table_shape(tdef.get("shape"), recs)[1]:
                out.setdefault("tables[].shape", []).append(where)
            design = effective_design(ds, rel, tab) or {}
            if held_elsewhere(design, tab, {x["name"] for x in recs})[1]:
                out.setdefault("design.table_holds", []).append(where)
            for rec in recs:
                if not rec.get("role"):
                    out.setdefault("role", []).append(f"{where}/{rec['name']}")
    return out


def declared_absent(ds, rel, tab, names, any_table=False):
    """The release's declaration (dataset.yaml `absent`, STANDARD.md §2.1) that the publisher's release
    lacks one of these names (q43, dropped from the 2025 YRBS file), or None."""
    release = next((r for r in ds.get("releases", []) if r["id"] == rel), {})
    lower = {n.lower() for n in names}
    return next((a for a in release.get("absent") or [] if (any_table or a.get("table") == tab)
                 and a["name"].lower() in lower), None)


def nearest_name(members, rel, order):
    """The name a variable has in the release nearest `rel` that has it, before it if any (review B: an `absent`
    entry means the variable by the name it had just before, not any name it ever had, so a renumbered q43 can't
    mark another variable absent). members: (release, name) pairs."""
    pos = {r: i for i, r in enumerate(order)}
    here = pos.get(rel, -1)
    known = [(pos[r], n) for r, n in members if r in pos]
    before = [x for x in known if x[0] < here]
    if before:
        return max(before)[1]
    after = [x for x in known if x[0] > here]
    return min(after)[1] if after else None
