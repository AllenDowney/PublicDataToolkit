"""Load variables across releases, by their names across releases.

`extract` reads one release's file, under that release's names. `load` is the researcher's
view of the same records and files: name the variables (lineage names, STANDARD.md §5.5),
and get one frame for every release asked for, one column per variable, with a structured
report of where each column came from and what was done to it.

    result = load("../pdt-nsfg", ["CASEID", "FMARITAL", "AGEBABY1"], table="female")
    result.data        # pandas DataFrame: release, the table's key, then the variables
    result.report      # LoadReport; str() for people, .to_dict() for code

v1 reads a local clone's `data/processed/` files (`make data`); reading a published data
release by `version=` comes next (Task 85, step 5). What `load` does, refuses and reports is
in the contract; in short:

- A release being loaded must be fully built: records, a data file whose variables split as their
  records say now (pdt.release.split_sha256), and lineages.jsonl up to date. Otherwise `load` refuses, naming the
  release and the command to run; `allow_stale=True` reads what is there, with a warning.
- `releases="current"` (default) is every release with status current. Releases whose waves
  overlap (two revisions of a cumulative file; a cumulative file and its yearly files) are
  refused, since stacking them would repeat respondents, unless only one of them holds any of
  the variables asked for: then that one is read and the other is skipped, with the reason.
- A name resolves, in its table, to one lineage: its name or alias, any member's name or its
  publisher's spelling, ignoring case; `release:name` is one release's record. A name that means
  different items in different releases, a retired name, a name that resolves to nothing, and a
  lineage with two records in one release are refused (STANDARD.md §5.5).
- Values are as `extract` gives them: missing values typed (null unless `missing=`), implied
  decimals applied, padding stripped.
- The frame always has `release`, the table's key and the wave column (when the dataset has
  one), under their lineage names when they have them (pdt-yrbss's YEAR is `year`). Releases are
  independent files, so a stacked frame's key is (release, key).
- `design=True` adds `design_weight`, `design_strata` and `design_psu` from each release's
  declared design. It doesn't build a pooled design: strata and PSU codes can repeat across
  releases. A release with several weights needs `weight=`; one with no design is refused.

Nothing else: no recodes, partial dates, joins across tables or pooled designs.
"""

import difflib
import re
import warnings
from dataclasses import asdict, dataclass, field
from pathlib import Path

import pandas as pd

from . import __version__, lineages
from .check import Repo
from .declared import declared_absent, nearest_name
from .design import (METHODS, effective_design, replicate_columns, replicate_sets, variance_formula,
                     weight_names, weights_by_wave)
from .design import replicate_info as _replicates
from .extract import corrected, extract
from .views import release_order

DESIGN_COLUMNS = ("design_weight", "design_strata", "design_psu")
SAME_MEANING = {"same_item", "renamed"}


class LoadError(Exception):
    """A request `load` won't guess at; the message says what to do instead."""


def span(rels, order):
    """Releases as short text, in `order`: a run of three or more consecutive ones as "first–last"
    ("2011–2023"), others listed ("r1, r3"). "all" for one name that isn't a release."""
    pos = {r: i for i, r in enumerate(order)}
    known = sorted((r for r in set(rels) if r in pos), key=pos.get)
    runs = []
    for r in known:
        if runs and pos[r] == pos[runs[-1][-1]] + 1:
            runs[-1].append(r)
        else:
            runs.append([r])
    parts = [f"{run[0]}–{run[-1]}" if len(run) > 2 else ", ".join(run) for run in runs]
    return ", ".join(parts + [r for r in dict.fromkeys(rels) if r not in pos])


def first_sentence(text):
    """(first sentence, whether there's more). A sentence ends at . ! or ? before a space and a capital or
    digit, but not after a one- or two-letter abbreviation (e.g., U.S., St.)."""
    m = re.search(r"(?<!\b[A-Za-z])(?<!\b[A-Za-z]{2})[.!?](?=\s+[A-Z0-9(“\"])", text)
    if not m:
        return text, False
    return text[:m.end()], bool(text[m.end():].strip())


def _grouped(items, fields):
    """[(values of fields, [releases])]: items that differ only in their release, once, in first-seen order."""
    out = {}
    for it in items:
        out.setdefault(tuple(it[f] for f in fields), []).append(it["release"])
    return list(out.items())


@dataclass
class LoadReport:
    dataset: str
    toolkit_version: str
    data_version: str
    table: str = None
    releases: dict = field(default_factory=dict)        # {"asked": ..., "used": [...], "skipped": {id: why}}
    key: dict = field(default_factory=dict)             # {"columns": [...], "why": "..."}
    columns: dict = field(default_factory=dict)         # {name: {"lineage": ..., "by_release": {rel: {...}}}}
    availability: dict = field(default_factory=dict)    # {name: {rel: status}}
    availability_by_wave: dict = field(default_factory=dict)   # {name: {wave: {"n", "forms"}}}, wave-column datasets
    transforms: list = field(default_factory=list)      # [{"column", "release", "kind", "detail"}]
    corrections: list = field(default_factory=list)     # [{"id", "column", "release", "field", "confidence"}]
    cautions: list = field(default_factory=list)        # [{"column", "kind", "text"}]
    design: dict = field(default_factory=dict)          # {rel: {"weight", "weight_columns", "by_wave", "strata",
                                                        #        "psu", "note", "replicates": [...]}}
    references: list = field(default_factory=list)      # the table's references: how to join another table
    warnings: list = field(default_factory=list)
    extract_notes: dict = field(default_factory=dict)   # {rel: [extract's report lines]}
    release_order: list = field(default_factory=list)   # every release, oldest first: spans count releases not read
    descriptions: dict = field(default_factory=dict)    # {the table's description: [releases]}, not printed

    def to_dict(self):
        return asdict(self)

    def __str__(self):
        lines = [f"{self.dataset}" + ((f", tables {self.table}" if "(" in self.table else f"/{self.table}")
                                     if self.table else "")
                 + f": {span(self.releases.get('used', []), self.release_order or self.releases.get('used', []))} (toolkit {self.toolkit_version}, "
                 f"data {self.data_version})"]
        for rel, why in self.releases.get("skipped", {}).items():
            lines.append(f"  skipped {rel}: {why}")
        if self.key.get("by_table"):
            lines.append(f"key: {self.key['why']}")
        elif self.key.get("columns"):
            lines.append(f"key: ({', '.join(self.key['columns'])}): {self.key['why']}")
        elif self.key:
            lines.append(f"key: {self.key['why']}")
        used_ = self.releases.get("used", [])
        order = self.release_order or used_          # spans over every release: r1, r3 isn't "r1–r3" (review 4)
        for name, col in self.columns.items():
            by = {}
            for rel, b in col["by_release"].items():
                by.setdefault(b["source"] if b.get("source") else f"-- {b['status']}", []).append(rel)
            lines.append(f"{name}: " + "; ".join(f"{span(rels, order)} {what}" for what, rels in by.items()))
        absent = [{"release": rel, "column": name, "text": (b["absent"]["note"] or "") + f" ({b['absent']['source']})"}
                  for name, col in self.columns.items() for rel, b in col["by_release"].items() if b.get("absent")]
        for (column, text), rels in _grouped(absent, ("column", "text")):
            lines.append(f"  {column} ({span(rels, order)}): not in the publisher's release: {text.strip()}")
        for (column, kind, detail), rels in _grouped(self.transforms, ("column", "kind", "detail")):
            lines.append(f"  {column} ({span(rels, order)}): {kind}: {detail}")
        for (column, cid, conf, fld), rels in _grouped(self.corrections, ("column", "id", "confidence", "field")):
            lines.append(f"  {column} ({span(rels, order)}): correction {cid} ({conf}) to {fld}")
        for c in self.cautions:
            if c["kind"] == "repo_note":     # a paragraph on every load is noise: its first sentence, and where the rest is
                head, rest = first_sentence(c["note"])
                lines.append(f"note, {c['releases'][0]} (this repository's): {head}"
                             + (" (the rest: report.cautions, or the release page)" if rest else ""))
                continue
            lines.append(f"caution, {c['column']}: {c['text']}")
        for ref in self.references:
            target = ", ".join(ref.get("target_columns") or ref["columns"])
            rels = ref.get("releases") or used_
            lines.append(f"join: ({', '.join(ref['columns'])}) -> table {ref['table']} ({target}), within each release"
                         + (f" of {span(rels, order)}" if set(rels) != set(used_) else "")
                         + (" (only some rows)" if ref.get("when") else ""))
        designs = [{"release": rel, "weight": d["weight"], "strata": d["strata"] or "none", "psu": d["psu"] or "none"}
                   for rel, d in self.design.items()]
        for (w, st, psu), rels in _grouped(designs, ("weight", "strata", "psu")):
            lines.append(f"design {span(rels, order)}: weight {w}, strata {st}, psu {psu}")
        reps = [{"release": rel, "text": r["text"]} for rel, d in self.design.items() for r in d.get("replicates") or []]
        for (text,), rels in _grouped(reps, ("text",)):
            lines.append(f"replicates {span(rels, order)}: {text}")
        if self.design:
            lines.append("design: the design columns are each release's own; they don't make a pooled design, and "
                         "strata and PSU codes can repeat across releases, so combine them with release to pool.")
        lines += [f"warning: {w}" for w in self.warnings]
        return "\n".join(lines)


@dataclass
class LoadResult:
    data: pd.DataFrame
    report: LoadReport


# ------------------------------------------------------------------ helpers


def _table_def(ds, rel, tab):
    release = next((r for r in ds.get("releases", []) if r["id"] == rel), {})
    if tab is None:
        return release
    return next((t for t in release.get("tables") or [] if t["id"] == tab), None)


def _chosen(ds, repo, releases):
    """The releases asked for, in release order."""
    order = release_order(ds)
    status = {r["id"]: r.get("status") for r in ds.get("releases", [])}
    if releases == "current":
        chosen = [r for r in order if status.get(r) == "current"]
    elif isinstance(releases, str):
        chosen = [releases]
    else:
        chosen = [r for r in order if r in set(map(str, releases))]
        unknown = set(map(str, releases)) - set(order)
        if unknown:
            raise LoadError(f"no release {sorted(unknown)}; releases: {order}")
    for r in chosen:
        if r not in repo.tables:
            raise LoadError(f"no release {r!r}; releases: {order}")
    return chosen


def _concept_tables(ds, repo, chosen, names):
    """{release: table} when every name is a concept and their members say each release's table (NHIS changed
    tables at its 2019 redesign: samadult, then adult); else None. Each release's frame is one file, so the
    concepts must agree on a release's table."""
    concepts = {c["id"].lower(): c for c in ds.get("concepts") or []}
    if not names or not all(n.lower() in concepts for n in names):
        return None
    tables, by = {}, {}
    for n in names:
        c = concepts[n.lower()]
        for m in c["members"]:
            t = m.get("table", c.get("table"))
            if m["release"] in chosen:
                by.setdefault(m["release"], {}).setdefault(t, []).append(c["id"])
    for rel, ts in by.items():
        if len(ts) > 1:
            raise LoadError(f"in release {rel}, " + "; ".join(f"{', '.join(cs)} {'is' if len(cs) == 1 else 'are'} in "
                                                             f"table {t}" for t, cs in ts.items())
                            + ": one load reads one table per release, so load them in separate calls (with "
                              "table=), or join the tables yourself")
        tables[rel] = next(iter(ts))
    return tables


def _tables(ds, repo, releases, table, names):
    """({release: table}, used, skipped, by_concept): the table each release is read from; by_concept is True
    when the concepts' members chose it (the names are all concepts, resolved across tables). table= gives it for every release;
    without it, in a dataset with tables, concepts whose members name their tables give it per release (§5.6)."""
    chosen = _chosen(ds, repo, releases)
    has_tables = {r: any(t is not None for t in repo.tables[r]) for r in chosen}
    if any(has_tables.values()) and table is None:
        per = _concept_tables(ds, repo, chosen, names)
        if per:
            used = [r for r in chosen if r in per and per[r] in repo.tables[r]]
            skipped = {r: "none of these concepts has a member in it" for r in chosen if r not in per}
            skipped.update({r: f"no {per[r]} table" for r in chosen if r in per and per[r] not in repo.tables[r]})
            if not used:
                raise LoadError(f"none of the releases {chosen} has a member of these concepts")
            return per, used, skipped, True
    used, skipped = _releases(chosen, repo, has_tables, table)
    return {r: table for r in used}, used, skipped, False


def _other_table_cautions(ds, names, table, skipped):
    """Cautions for concepts across tables read with table=: the releases whose member is in another table
    are skipped (NHIS obese with table="adult" lost 2016-2018, in samadult)."""
    out = []
    concepts = {c["id"].lower(): c for c in ds.get("concepts") or []}
    for n in names:
        c = concepts.get(n.lower())
        if not c:
            continue
        away = {}
        for m in c["members"]:
            t = m.get("table", c.get("table"))
            if t != table and m["release"] in skipped:
                away.setdefault(t, []).append(m["release"])
        if away:
            where = "; ".join(f"{', '.join(rs)} in {t}" for t, rs in away.items())
            out.append({"column": c["id"], "kind": "table",
                        "text": f"a concept across tables, so table={table!r} skipped the releases whose member is in "
                                f"another table ({where}). To read every release, each from its member's table, "
                                "leave out table= and ask only for concepts."})
    return out


def _tables_text(T, used, repo):
    """The report's table: one id, or each table with its releases ("samadult (2016–2018), adult (2019–2025)")."""
    tabs = list(dict.fromkeys(T[r] for r in used))
    if len(tabs) <= 1:
        return tabs[0] if tabs else None
    order = release_order(repo.dataset)
    return ", ".join(f"{t} ({span([r for r in used if T[r] == t], order)})" for t in tabs)


def _releases(chosen, repo, has_tables, table):
    if any(has_tables.values()) and table is None:
        tables = sorted({t for r in chosen for t in repo.tables[r] if t is not None})
        raise LoadError(f"these releases have tables; name one with table=: {tables} (or ask only for concepts "
                        "whose members say each release's table)")
    used, skipped = [], {}
    for r in chosen:
        if table is not None and table not in repo.tables[r]:
            skipped[r] = f"no {table} table"
        else:
            used.append(r)
    if not used:
        raise LoadError(f"none of the releases {chosen} has a {table} table")
    return used, skipped


def _waves_held(repo, rel, tab, wave_col):
    """The waves a release's file holds, from its records' availability (a wave column's dataset), limited
    to its `data_waves` when it declares them (pdt-yrbss's sadc-2025 keeps only 2025 from the combined file)."""
    from .check import data_waves
    waves = set()
    for rec in repo.tables[rel].get(tab, []):
        for a in rec.get("availability") or []:
            if a.get("wave") is not None:
                waves.add(str(a["wave"]))
    kept = data_waves(repo, rel, tab)
    return waves if kept is None else waves & kept


def _check_overlap(ds, repo, used, T, resolved, releases, report):
    """Releases whose waves overlap would repeat respondents. With releases="current", a pair where only
    one release holds any of the variables asked for is settled by reading that one (pdt-yrbss: sadc-2025
    holds the 2025 transgender item that CDC's single-year file lacks). Otherwise refused. Returns used."""
    wave_col = ((ds.get("dimensions") or {}).get("wave") or {}).get("column")
    if not wave_col or len(used) < 2:
        return used
    held = {r: _waves_held(repo, r, T[r], wave_col) for r in used}
    def holds_(r):
        """The variables asked for that r holds, not counting the columns every file of the dataset has:
        the wave column, the key and the design (weights, strata, PSU, replicate weights)."""
        d = effective_design(ds, r, T[r]) or {}
        names = [x["name"] for x in repo.tables[r].get(T[r]) or []]
        frame_cols = {wave_col, *((_table_def(ds, r, T[r]) or {}).get("key") or []), *weight_names(d),
                      d.get("strata"), d.get("psu"), *replicate_columns(d, names)[1]}
        for _, rep in replicate_sets(d):
            frame_cols.update(replicate_columns(rep, names)[1])
        mine = [(e["name"], m["name"]) for e in resolved for m in e["members"]
                if m["release"] == r and m.get("table") == T[r]]
        return {e for e, m in mine if m not in frame_cols}
    holds = {r: holds_(r) for r in used}
    dropped = set()
    for i, a in enumerate(used):
        for b in used[i + 1:]:
            if a in dropped or b in dropped:
                continue
            both = held[a] & held[b]
            if not both:
                continue
            if releases == "current" and bool(holds[a]) != bool(holds[b]):
                keep, drop = (a, b) if holds[a] else (b, a)
                dropped.add(drop)
                report.releases.setdefault("skipped", {})[drop] = (
                    f"holds the same {wave_col} values as {keep}, and none of the variables asked for "
                    f"({', '.join(sorted(holds[keep]))} are in {keep})")
                continue
            raise LoadError(
                f"releases {a} and {b} both hold {len(both)} of the same {wave_col} values (e.g. "
                f"{sorted(both)[0]}), so stacking them would repeat respondents"
                + (f"; {a} has {', '.join(sorted(holds[a]))} and {b} has {', '.join(sorted(holds[b]))}, so "
                   "load them separately" if holds[a] and holds[b] else "")
                + f". Pick one release, and use waves= to choose {wave_col} values.")
    return [r for r in used if r not in dropped]


def _lineage_name(entries, rel, tab, name):
    """The name across releases of a release's column: its lineage's name, when the lineage joins it to
    another release; else the column's own (an unlinked key's lineage is HHX@r1, and it stays HHX)."""
    for e in entries:
        if e.get("table") == tab and any(m["release"] == rel and m.get("table") == tab and m["name"] == name
                                         for m in e["members"]):
            return e["name"] if len({m["release"] for m in e["members"]}) > 1 else name
    return name


def _resolve(entries, repo, used, tab, name, by_member_table=False):
    """The lineage entry for a name in a table, or LoadError (planning/renumbered_names.md, §6).

    - `release:name` is that release's record (sadc-2021:q65), whatever lineage holds it.
    - A plain name is matched against lineage names and aliases, then every release's names (and the
      publisher's spellings), ignoring case. When it matches more than one lineage:
      - two of them with records in the same release mean different items (YRBS renumbers its questions by
        position): refused, saying what the name is in each release and how to ask for one;
      - otherwise they're one variable split by a missing link (BRFSS INCOME3, INCOME3@2025): the lineage
        named exactly that, else the latest, with a caution naming the rest (entry["_caution"]).
    - A retired name is refused with its successors; a concept's id gives the concept."""
    if by_member_table:                 # concepts across tables: the names are all concepts (_concept_tables)
        return _concept(repo, tab, name, any_table=True)
    mine = [e for e in entries if e.get("table") == tab]
    active = [e for e in mine if e.get("status", "active") == "active"]
    recs = {(r, t, rec["name"]): rec for r, ts in repo.tables.items() for t, rs in ts.items() if t == tab for rec in rs}

    def spelled(m):
        rec = recs.get((m["release"], m.get("table"), m["name"])) or {}
        return {m["name"].lower(), (rec.get("published_name") or "").lower()} - {""}

    if ":" in name and name.split(":", 1)[0] in repo.tables:
        rel, _, own = name.partition(":")
        hits = [e for e in active for m in e["members"] if m["release"] == rel and own.lower() in spelled(m)]
        if len(hits) == 1:
            return hits[0]
        raise LoadError(f"no variable {own} in release {rel}" + (f" ({tab})" if tab else ""))

    low = name.lower()
    by_name = [e for e in active if low in {e["name"].lower(), *(a.lower() for a in e.get("aliases", []))}]
    by_member = [e for e in active if any(low in spelled(m) for m in e["members"])]
    hits = list({id(e): e for e in by_name + by_member}.values())
    if not hits:
        retired = next((e for e in mine if e.get("status") == "retired"
                        and low in {e["name"].lower(), *(a.lower() for a in e.get("aliases", []))}), None)
        if retired:
            raise LoadError(f"{name} is retired: it was split into {', '.join(retired['successors']) or 'nothing'}")
        concept = _concept(repo, tab, name)
        if concept:
            return concept
        concepts = [c["id"] for c in repo.dataset.get("concepts") or [] if c.get("table") == tab]
        close = difflib.get_close_matches(name, [e["name"] for e in active] + concepts, n=5)
        raise LoadError(f"no variable {name}" + (f" in table {tab}" if tab else "")
                        + (f"; close: {', '.join(close)}" if close else ""))
    order = release_order(repo.dataset)
    pos = {r: i for i, r in enumerate(order)}
    from .chains import span as span_
    read = set(used)
    named = [e for e in by_name]
    # the lineages the name stands for in the releases read: named so, or holding a record of that name there
    # (review C: a name is judged among the releases read, not every release)
    here = list({id(e): e for e in named + [e for e in hits if any(
        m["release"] in read and low in spelled(m) for m in e["members"])]}.values())
    if not here:
        # matched only through releases not read (orange: q16 is 2023's name; 2025's own q16, another item, isn't
        # in the repository's records, so nothing could clash)
        if len(hits) > 1:
            raise LoadError(f"{name} names different variables in releases not read here ("
                            + ", ".join(f"{e['name']}" for e in hits) + "); ask for one by its name across releases")
        e = hits[0]
        own = [m for m in e["members"] if low in spelled(m)]
        there = sorted({f"{m['release']} {m['name']}" for m in e["members"] if m["release"] in read})
        return {**e, "_caution": f"{name} is this variable's name in "
                                 + ", ".join(sorted({m['release'] for m in own}, key=lambda r: pos.get(r, -1)))
                                 + ", not in the releases read" + (f" (there: {', '.join(there)})" if there else "")
                                 + f"; if you meant a release's own {name}, this repository has no record of it"}
    if len(here) == 1:
        return here[0]

    def releases_of(e):
        return {m["release"] for m in e["members"]}

    def means():
        out = []
        for rel in order:
            for e in hits:
                for m in e["members"]:
                    if m["release"] == rel and low in spelled(m):
                        label = (recs.get((rel, m.get("table"), m["name"])) or {}).get("label")
                        out.append(f"in {rel}, {m['name']} is {label!r} (variable {e['name']})" if label
                                   else f"in {rel}, {m['name']} is variable {e['name']}")
        return out
    parts = sorted(here, key=lambda e: min(pos.get(r, -1) for r in releases_of(e)))
    overlap = any(releases_of(a) & releases_of(b) for i, a in enumerate(parts) for b in parts[i + 1:])
    # one variable split by a missing link keeps its name across the gap: the earlier part's last record and the
    # later part's first both have it (BRFSS INCOME3). A number dropped and reused doesn't (review 3: q16 in 2021,
    # q15 in 2023, and another q16 in 2025)
    ordered = lambda e: sorted(e["members"], key=lambda m: pos.get(m["release"], -1))
    continuous = all(low in spelled(ordered(a)[-1]) and low in spelled(ordered(b)[0]) for a, b in zip(parts, parts[1:]))
    if overlap or not continuous:
        example = next((f"{m['release']}:{m['name']}" for e in parts for m in reversed(ordered(e))
                        if low in spelled(m) and m["release"] in read), f"<release>:{name}")
        raise LoadError(f"{name} means different items in different releases (the publisher renumbers them): "
                        + "; ".join(means()) + f". Ask for one by its name across releases ("
                        + ", ".join(e["name"] for e in parts) + f"), or by one release's name, as {example}")
    # one variable split by a missing link: the parts in the releases read are stacked under one name (review 2),
    # the part named exactly that, else the latest; the caution names the parts
    primary = next((e for e in parts if e["name"].lower() == low), parts[-1])
    in_read = [e for e in parts if releases_of(e) & read]
    covers = lambda e: span_(sorted(releases_of(e), key=lambda r: pos.get(r, -1)), order)
    others = [e for e in hits if e is not primary]
    joined = len(in_read) > 1
    caution = (f"{name} is one variable whose releases no link joins: "
               + "; ".join(f"{covers(e)} {'is' if len(releases_of(e)) == 1 else 'are'} {e['name']}"
                           for e in sorted(hits, key=lambda e: min(pos.get(r, -1) for r in releases_of(e))))
               + (". They're stacked here under the same name, as the publisher's name continues"
                  if joined else ". Ask for the other parts too to cover every release"))
    # under the asked-for name's column either way: one part read (INCOME3 from 2024 alone) or several stacked
    return {**primary, "members": [m for e in (in_read or [primary]) for m in e["members"]], "_caution": caution}


def _concept(repo, tab, name, any_table=False):
    """A declared concept (STANDARD.md §5.6) as a lineage-like entry: its members are each release's
    variable for it, each in its own table when it names one (NHIS samadult, then adult). The entry carries
    the concept, for the report. any_table: match the concept whatever its table (concepts across tables)."""
    for c in repo.dataset.get("concepts") or []:
        if (any_table or c.get("table") == tab) and c["id"].lower() == name.lower():
            ctab = c.get("table")
            members = []
            for m in c["members"]:
                t = m.get("table", ctab)
                members.append({"release": m["release"], **({"table": t} if t else {}), "name": m["name"]})
            return {"name": c["id"], "table": ctab, "concept": c, "members": members}
    return None


def _check_missing(spec, what):
    """A {missing type: value} mapping: known types, scalar values (pdt-nsfg #4: a nested
    {"inap": {"EVRCHILN": 0}} was taken as the value and filled the column with dicts)."""
    from .vocab import MISSING_TYPES
    types = {t for t, _, _ in MISSING_TYPES}
    for t, v in (spec or {}).items():
        if t not in types:
            raise LoadError(f"{what}: {t!r} isn't a missing type; the types are {', '.join(sorted(types))}"
                            + (". For one variable's replacements, use missing_by={name: {type: value}}"
                               if what == "missing" else ""))
        if isinstance(v, (dict, list, tuple, set)):
            raise LoadError(f"{what}[{t!r}] must be one value (a number, text or None), not {type(v).__name__}"
                            + ("; for one variable's replacements, use missing_by={name: {type: value}}"
                               if what == "missing" else ""))


def _availability(entry, repo, ds, rel, tab):
    """not_declared, not_connected, absent_from_release or not_in_repo, for a release without a member:
    absent_from_release when the release declares the publisher's file lacks it (or the repo holds
    whole files), not_in_repo when it's only outside this repository's selection."""
    if entry.get("concept"):
        return "not_declared"
    names = {m["name"].lower() for m in entry["members"]}
    for rec in repo.tables[rel].get(tab, []):
        if rec["name"].lower() in names:
            return "not_connected"
    near = nearest_name([(m["release"], m["name"]) for m in entry["members"]], rel, release_order(ds))
    if near and declared_absent(ds, rel, tab, [near]):
        return "absent_from_release"
    return "absent_from_release" if ds.get("scope_unit") == "files" else "not_in_repo"


MAX_CODES_NAMED = 20


def _code_key(code):
    """A code as text, so 11 and 11.0 match ("11" stays "11", a different code from 11)."""
    from .data import code_text
    return (isinstance(code, str), code if isinstance(code, str) else code_text(code))


def _codes_text(values):
    shown = [f"{v['code']}" + (f" ({v['label']})" if v.get("label") else "") for v in values[:MAX_CODES_NAMED]]
    more = len(values) - MAX_CODES_NAMED
    return ", ".join(shown) + (f" and {more} more" if more > 0 else "")


def _cautions(repo, entry, column):
    members = {(m["release"], m.get("table"), m["name"]) for m in entry["members"]}
    out = []
    for link in repo.links:
        a = (link["from"].get("release"), link["from"].get("table"), link["from"]["name"])
        b = (link["to"].get("release"), link["to"].get("table"), link["to"]["name"])
        rels = set(link.get("relations", []))
        if a in members and b in members and a[0] != b[0] and not rels <= SAME_MEANING:
            note = " ".join((link.get("note") or (link.get("origin") or {}).get("note") or "").split())
            ra, rb = (next((x for x in repo.tables.get(end[0], {}).get(end[1], []) if x["name"] == end[2]), {})
                      for end in (a, b))
            la, lb = ra.get("label"), rb.get("label")
            labels = (f"label {la!r} -> {lb!r}" if la != lb else f"label unchanged, {la!r}") if (la or lb) else ""
            item = {"column": column, "kind": "link", "from": list(a), "to": list(b),
                    "relations": sorted(rels), "labels": [la, lb], "note": note or None}
            extended = ""
            if "codes_extended" in rels:
                # alpha round 2, §3.1: the same item, its values following the data; say which codes came and went
                ca, cb = ({_code_key(v["code"]): v for v in r.get("values") or []} for r in (ra, rb))
                added = [cb[k] for k in cb if k not in ca]
                removed = [ca[k] for k in ca if k not in cb]
                item["codes_added"] = [v["code"] for v in added]
                item["codes_removed"] = [v["code"] for v in removed]
                extended = "".join(f"; {what} {_codes_text(vs)}" for what, vs in
                                   (("codes added", added), ("codes removed", removed)) if vs)
            item["text"] = (f"{a[0]} {a[2]} -> {b[0]} {b[2]}: {', '.join(sorted(rels))}" + extended
                            + (f"; {labels}" if labels else "") + (f". {note}" if note else ""))
            out.append(item)
    return out


def _identity_problem(root, repo, rel, tab, path):
    """For a file written before v0.6.0 (no per-variable split hash): why it doesn't match what it was
    split with, or None. The whole records, corrections and code lists are compared, so a label edit
    counts too; that's why it's only a warning."""
    from . import data
    from .release import records_sha256
    ident = data.identity_of(path)
    what = []
    if ident.get("metadata_sha256") != records_sha256(root, rel, tab):
        what.append("records")
    for key, name in (("corrections_sha256", "corrections.jsonl"), ("code_lists_sha256", "code_lists.jsonl")):
        if key in ident:                # files from before a key was recorded aren't judged by it
            f = Path(root) / "metadata" / name
            if ident[key] != (data.metadata_sha256(f) if f.exists() else None):
                what.append(name.split(".")[0].replace("_", " "))
    return f"was built from other {', '.join(what)}" if what else None


def _split_check(path, rel, records, names, allow_stale, report):
    """Refuse a file in which a variable being read would come out differently from what its record
    says now (alpha round 2, §2.1): its split hash (pdt.release.split_sha256) differs, or the file has
    none for it. Files without split hashes (before v0.6.0) are judged in _check_built."""
    from . import data
    from .release import split_sha256
    stored = data.identity_of(path).get("split_sha256")
    if stored is None:
        return
    changed = [n for n in names if n in records and stored.get(n) != split_sha256(records[n])]
    if not changed:
        return
    text = (f"release {rel}'s data file {path.name} was built from other records for "
            f"{', '.join(changed[:5])}" + (f" and {len(changed) - 5} more" if len(changed) > 5 else "")
            + " (their codes, storage, implied decimals or corrections changed); run `make data`")
    if not allow_stale:
        raise LoadError(text + ". Pass releases= to leave the release out, or allow_stale=True to read it "
                               "with a warning.")
    report.warnings.append(f"allow_stale: {text}")


def _check_built(root, repo, used, T, entries, allow_stale, report):
    """Refuse a release that isn't fully built (alpha round 2, §2.1): no records, no data file, a file
    of another release, or lineages.jsonl behind the records. A file whose variables split differently
    from their records now is refused per variable, as each release is read (_split_check); a file from
    before v0.6.0 has no split hashes, so a whole-records mismatch is a printed warning. Only the
    releases being loaded are checked. allow_stale=True turns each into a printed warning: a release with
    no records or no file is skipped, a stale file is read, and stale lineages are reconciled in memory.
    Returns (releases to use, lineage entries)."""
    from .common_format import PROCESSED, file_name
    problems, keep = [], []
    for rel in used:
        tab = T[rel]
        path = Path(root) / PROCESSED / file_name(repo.dataset["id"], rel, tab)
        if not repo.tables[rel].get(tab):
            problems.append((rel, f"release {rel} has no records" + (f" in table {tab}" if tab else "")
                             + "; the repository is being built, or its build didn't finish "
                             "(run its build, then `make data` and `make views`)", True))
        elif not path.exists():
            problems.append((rel, f"release {rel} has no data file ({path.name}); run `make data`", True))
        else:
            keep.append(rel)
            from . import data
            ident = data.identity_of(path)
            if not ident or ident.get("dataset") != repo.dataset.get("id") or ident.get("release") != rel:
                what = (f"is {ident.get('dataset')} release {ident.get('release')}" if ident
                        else "has no PublicDataToolkit identity")
                problems.append((rel, f"release {rel}'s data file {path.name} {what}; run `make data`", False))
            elif "split_sha256" not in ident:
                why = _identity_problem(root, repo, rel, tab, path)
                if why:          # a file from before v0.6.0 can't say which variables changed: warn, printed
                    report.warnings.append(f"release {rel}'s data file {path.name} {why}, and it was written "
                                           "before PublicDataToolkit v0.6.0, so it can't say whether any value "
                                           "changed; run `make data` to be sure")
    # lineages.jsonl against the records of the releases being loaded
    held = {(rel, T[rel], x["name"]) for rel in keep for x in repo.tables[rel].get(T[rel]) or []}
    members = {lineages.key(m) for e in entries if e.get("status", "active") == "active"
               for m in e["members"] if m["release"] in keep and m.get("table") == T[m["release"]]}
    gone, unlisted = sorted(members - held), sorted(held - members)
    stale_lineages = bool(gone or unlisted)
    if stale_lineages:
        shown = ([f"{len(gone)} lineage member(s) not in the records (e.g. {gone[0][0]} {gone[0][2]})"] if gone else []) \
            + ([f"{len(unlisted)} record(s) in no lineage (e.g. {unlisted[0][0]} {unlisted[0][2]})"] if unlisted else [])
        problems.append((None, "metadata/lineages.jsonl is behind the records: " + "; ".join(shown)
                         + "; run `make views`", False))
    if problems and not allow_stale:
        raise LoadError("; ".join(p for _, p, _ in problems)
                        + ". Pass releases= to leave a release out, or allow_stale=True to read what is there "
                          "with a warning.")
    for rel, text, skip in problems:
        report.warnings.append(f"allow_stale: {text}" + (" (skipped)" if skip else ""))
        if skip:
            report.releases.setdefault("skipped", {})[rel] = "not built: " + text
    used = [r for r in used if r in keep]
    if not used:
        raise LoadError("none of the releases asked for is built: " + "; ".join(p for _, p, _ in problems))
    if stale_lineages:
        entries, changes = lineages.update(repo, entries)
        report.warnings.append("allow_stale: lineages reconciled in memory, not in lineages.jsonl: "
                               + ("; ".join(changes) if changes else "no names changed"))
    return used, entries


def _design(ds, rel, tab, weight, wave_col=None, repo=None):
    d = effective_design(ds, rel, tab)
    if not d or not weight_names(d):
        raise LoadError(f"release {rel}" + (f" ({tab})" if tab else "") + " declares no design (weights) in "
                        "dataset.yaml, so design=True can't fill design_weight there; leave it out, or ask the "
                        "dataset repo to declare it (an issue)")
    names = weight_names(d)
    by_wave = None
    if weight is None:
        if len(names) > 1:
            # Weights declared for their own waves, none overlapping (ATUS: TU20FWGT for 2020, TUFNWGTP for the
            # rest; pdt-atus #1): each row takes its wave's weight. Otherwise the choice is the user's.
            by_wave = weights_by_wave(d) if wave_col else None
            if not by_wave:
                raise LoadError(f"release {rel} declares {len(names)} weights: {', '.join(names)}; choose one "
                                "with weight=" + (f". {' '.join(d['note'].split())}" if d.get("note") else ""))
        else:
            weight = names[0]
    elif weight not in names:
        raise LoadError(f"weight {weight} isn't declared for release {rel}; its weights: {', '.join(names)}")
    if by_wave:
        waves = {}
        for wave, name in by_wave.items():
            waves.setdefault(name, []).append(wave)
        shown = "; ".join(f"{name} in {_waves_text(ws)}" for name, ws in waves.items())
    out = {"weight": weight or f"by {wave_col}: {shown}", "weight_columns": [weight] if weight else list(waves),
           "by_wave": by_wave, "strata": d.get("strata"), "psu": d.get("psu"),
           "note": " ".join((d.get("note") or "").split()) or None,
           **({"table": d["table"], "key": list(d.get("key") or []), "table_holds": list(d.get("table_holds") or [])}
              if d.get("table") else {})}
    out["replicates"] = _replicates(d, rel, tab, repo, weight, list(waves) if by_wave else None)
    return out


def _waves_text(waves):
    """Waves as short text: runs of consecutive whole numbers as first–last ("2003–2019, 2021–2025")."""
    nums = sorted(int(w) for w in waves if str(w).lstrip("-").isdigit())
    other = [str(w) for w in waves if not str(w).lstrip("-").isdigit()]
    runs = []
    for n in nums:
        if runs and n == runs[-1][-1] + 1:
            runs[-1].append(n)
        else:
            runs.append([n])
    return ", ".join([f"{r[0]}–{r[-1]}" if len(r) > 2 else ", ".join(map(str, r)) for r in runs] + other)


_WHOLE = __import__("re").compile(r"-?(0|[1-9][0-9]*)")


def _numeric_codes(record, series):
    """True when a text variable is really numeric codes (pdt-yrbss #3: CDC's program reads q26 as text,
    "1" and "2"): its record lists valid codes, every one text of a whole number written plainly (no
    leading zeros, which an identifier or FIPS code would lose), and every value present is such text."""
    valid = [v["code"] for v in record.get("values") or [] if v.get("kind") == "valid"]
    if not valid or not all(isinstance(c, str) and _WHOLE.fullmatch(c) for c in valid):
        return False
    present = [x for x in series.tolist() if x is not None and not pd.isna(x)]
    return bool(present) and all(isinstance(x, str) and _WHOLE.fullmatch(x) for x in present)


def _is_number(x):
    return pd.api.types.is_number(x) and not isinstance(x, bool)


def _numeric(series, release):
    """(column, releases read from text): a stacked column as numbers when every value is one, whole
    numbers as Int64 (nullable, as the extract gives them), others as float. Releases without the
    variable give nulls, and stacking numbers with them otherwise leaves an object column. A release
    that stores the same variable as text of numbers (the NSFG's 2002 CASEID, "2298") is read as
    numbers when other releases store numbers; the releases are returned for the report."""
    cells = series.tolist()
    values = [x for x in cells if x is not None and not pd.isna(x)]
    numbers = [x for x in values if _is_number(x)]
    texts = [x for x in values if isinstance(x, str)]
    if not values:
        return series.astype("Float64"), []        # all null (a release without strata): numeric, not object
    if not numbers or len(numbers) + len(texts) != len(values):
        return series, []
    try:
        parsed = [float(x) for x in texts]
    except ValueError:
        return series, []
    out = pd.to_numeric(series.astype(object).where(series.notna(), None), errors="coerce")
    text_releases = sorted({r for x, r in zip(cells, release.tolist()) if isinstance(x, str)}) if texts else []
    if all(float(x).is_integer() for x in numbers + parsed):
        return out.astype("Int64"), text_releases
    return out.astype(float), text_releases


# ------------------------------------------------------------------ load


def load(repo, variables, table=None, releases="current", waves=None, version=None, design=False, weight=None,
         missing=None, unresolved=None, codes=False, not_asked_from_availability=False, missing_by=None,
         allow_stale=False):
    """Variables from every release asked for, stacked, under their names across releases.

    repo: "owner/name" on GitHub (reads its data release), or a local clone's path (reads its
        data/processed files, built with `make data`).
    variables: names across releases (agent/index.md lists them), a concept's id, or any release's
        own name for a variable, in any case; `release:name` is the variable that release calls
        name (sadc-2021:q65), read from every release asked for. A plain name that means different
        items in the releases asked for is refused, with what it is in each; one variable split by a
        missing link is read, its parts stacked, with a caution naming them.
    table: required when the releases have tables, unless every name is a concept whose members say
        each release's table (NHIS: samadult before 2019, adult after); then each release is read
        from its members' table, and the report gives each release's table.
    releases: "current" (every current release; refused if their waves overlap), a list, or one id.
    waves: for a dataset with a wave column (GSS year), the waves to keep.
    version: the data release's tag (data-YYYY-MM-DD); without it, the latest, with a warning.
    design: add design_weight, design_strata and design_psu from each release's declared design.
    weight: which declared weight, where a release declares several.
    missing: {missing type: value} for the types to replace in every variable, e.g. {"dk": "DK",
        "refused": "DK"}; every other missing value is null. The types are refused, dk, inap,
        no_answer, not_asked, unspecified and the others in each record's `missing_types`.
    missing_by: {variable: {missing type: value}} for replacements one variable needs, e.g.
        {"EVRCHILN": {"inap": 0}}: a man not asked how many children he has has none. Keys are
        names you asked for; they add to `missing` for that variable.
    unresolved: a value for codes the documentation doesn't explain (default null).
    codes: also give each variable's code column (<name>__code).
    not_asked_from_availability: in a dataset with a wave column, read a code typed not_asked as
        not asked where the variable's availability says it wasn't, and as its other types elsewhere.
    allow_stale: read a release that isn't fully built, with a warning, instead of refusing. By
        default `load` refuses a release it would read that has no records or no data file, whose
        data file would give a variable being read differently from its record now (its codes,
        storage type, implied decimals or corrections changed since `make data`), or whose records
        lineages.jsonl doesn't match (a clone mid-build: run `make data` and `make views`). A label
        or note edit doesn't count. With allow_stale=True, a release with no records or file is
        skipped, a stale file is read, and stale lineages are reconciled in memory; report.warnings
        says which.

    Returns LoadResult(data, report). data's columns: `release`, the wave column (when the dataset
    has one), the table's key, then the variables in the order asked, under their names across
    releases, then the design columns. report (LoadReport; str() for people, .to_dict() for code)
    says where each column came from in each release (`columns`, `availability`), what was done to
    the values (`transforms`), the corrections used, cautions to read before combining releases, the
    table's description (`descriptions`), how to join other tables (`references`), and warnings.

    Downloaded files are cached under $PDT_CACHE, else $XDG_CACHE_HOME/pdt, else ~/.cache/pdt,
    as <owner>/<repo>/<version>/; each is checked against the release's manifest on every load."""
    from . import remote
    spec = remote.parse_spec(repo)
    if spec:
        owner, name = spec
        try:
            tag = version or remote.latest_tag(owner, name)
            root = remote.fetch_repo(owner, name, tag)
            manifest = remote.fetch_manifest(owner, name, tag)
        except remote.RemoteError as e:
            raise LoadError(str(e)) from None
        data_version = f"{owner}/{name} {tag}"
    else:
        root = Path(repo)
        if version is not None:
            raise LoadError("version= picks a published data release; pass the repo as \"owner/name\" "
                            "(e.g. \"AllenDowney/pdt-nsfg\"), not a local path")
        if not (root / "dataset.yaml").exists():
            raise LoadError(f"{repo} isn't a local dataset repo (no dataset.yaml), nor \"owner/name\" on GitHub")
        data_version = "local"
    names = [variables] if isinstance(variables, str) else list(variables)
    _check_missing(missing, "missing")
    for var, replace in (missing_by or {}).items():
        if not isinstance(replace, dict):
            raise LoadError(f"missing_by[{var!r}] must be {{missing type: value}}, e.g. {{\"inap\": 0}}")
        _check_missing(replace, f"missing_by[{var!r}]")
    r = Repo.load(root)
    ds = r.dataset
    T, used, skipped, by_concept = _tables(ds, r, releases, table, names)
    if spec:
        from .common_format import file_name
        try:
            remote.fetch_files(root, owner, name, tag, manifest,
                               [file_name(ds["id"], rel, T[rel]) for rel in used])
        except remote.RemoteError as e:
            raise LoadError(str(e)) from None
    entries = lineages.read(root)
    if entries is None:
        entries, _ = lineages.update(r)
    wave_col = ((ds.get("dimensions") or {}).get("wave") or {}).get("column")

    report = LoadReport(dataset=ds.get("id"), toolkit_version=__version__, data_version=data_version,
                        release_order=release_order(ds),
                        table=_tables_text(T, used, r), releases={"asked": releases, "used": used, "skipped": skipped})
    if table is not None:
        report.cautions += _other_table_cautions(ds, names, table, skipped)
    used, entries = _check_built(root, r, used, T, entries, allow_stale, report)
    report.releases["used"] = used
    if not spec:
        report.warnings.append("read the local data/processed/ files, not a pinned data release; record the "
                               "repository's commit to reproduce this")
    elif version is None:
        report.warnings.append(f"no version= given, so this read the latest data release, {tag}; pass "
                               f"version=\"{tag}\" to get the same data later")

    resolved = []
    for name in names:
        entry = _resolve(entries, r, used, table, name, by_member_table=by_concept)
        if entry["name"] in [e["name"] for e in resolved]:
            continue
        resolved.append(entry)
        if name != entry["name"]:
            report.transforms.append({"column": entry["name"], "release": "all", "kind": "name",
                                      "detail": f"asked for as {name}"})
    used = _check_overlap(ds, r, used, T, resolved, releases, report)
    report.releases["used"] = used

    by_entry = {}
    for key, replace in (missing_by or {}).items():
        entry = _resolve(entries, r, used, table, key, by_member_table=by_concept)
        if entry["name"] not in [e["name"] for e in resolved]:
            raise LoadError(f"missing_by names {key}, which isn't among the variables asked for")
        by_entry[entry["name"]] = {**(missing or {}), **replace}
    tdefs = {rel: _table_def(ds, rel, T[rel]) or {} for rel in used}
    keys = {rel: list(tdefs[rel].get("key") or []) for rel in used}
    designs = {rel: _design(ds, rel, T[rel], weight,
                            wave_col if wave_col in {x["name"] for x in r.tables[rel].get(T[rel]) or []} else None, r)
               for rel in used} if design else {}
    for d in designs.values():           # the replicate sets' load calls name this repo
        for rep in d["replicates"]:
            for k in ("load", "text"):
                rep[k] = rep[k].replace("load(repo,", f"load({str(repo)!r},")
    report.design = designs

    frames = []
    key_out = {}                       # each release's key columns, under their names across releases
    wave_out = wave_col
    for rel in used:
        tab = T[rel]                   # this release's table: the one asked for, or the concepts' (§5.6)
        records, applied = corrected(r, rel, tab)
        want, source = [], {}          # source: output column -> its record in this release
        for entry in resolved:
            here = [m for m in entry["members"] if m["release"] == rel and m.get("table") == tab]
            col = report.columns.setdefault(entry["name"], {"lineage": entry["name"], "by_release": {}})
            if len(here) > 1:
                raise LoadError(f"{entry['name']} has {len(here)} records in release {rel}: "
                                f"{', '.join(m['name'] for m in here)}; ask for one of them by name")
            if not here:
                status = _availability(entry, r, ds, rel, tab)
                col["by_release"][rel] = {"status": status, "source": None}
                elsewhere_ = [m for m in entry["members"] if m["release"] == rel and m.get("table") != tab]
                if elsewhere_:      # a concept's member in another table, when table= was given
                    status = col["by_release"][rel]["status"] = "other_table"
                    col["by_release"][rel]["table"] = elsewhere_[0].get("table")
                near = nearest_name([(m["release"], m["name"]) for m in entry["members"]], rel, release_order(ds))
                said = declared_absent(ds, rel, tab, [near]) if near else None
                if said:
                    col["by_release"][rel]["absent"] = {"source": said["source"],
                                                        "note": " ".join((said.get("note") or "").split()) or None}
                report.availability.setdefault(entry["name"], {})[rel] = status
                continue
            m = here[0]["name"]
            rec = records[m]
            col["by_release"][rel] = {"status": "present", "source": rec.get("published_name") or m,
                                      "record": m, **({"table": tab} if len(set(T.values())) > 1 else {})}
            report.availability.setdefault(entry["name"], {})[rel] = "present"
            want.append(m)
            source[entry["name"]] = m
            if rec.get("published_name"):
                report.transforms.append({"column": entry["name"], "release": rel, "kind": "name",
                                          "detail": f"the publisher's {rec['published_name']} is {m} "
                                                    "in the dataset's standard case"})
            if rec.get("derived"):
                from .derive import describe
                report.transforms.append({"column": entry["name"], "release": rel, "kind": "derived",
                                          "detail": "derived by this repository, not the publisher's: "
                                                    + describe(rec["derived"]["recipe"])})
            if rec.get("implied_decimals"):
                report.transforms.append({"column": entry["name"], "release": rel, "kind": "implied_decimals",
                                          "detail": f"divided by {10 ** rec['implied_decimals']:,}"})
            for a in applied.get(m, []):
                report.corrections.append({"id": a.get("id"), "column": entry["name"], "release": rel,
                                           "field": a.get("field"), "confidence": a.get("confidence")})
        extra = [k for k in keys[rel] if k in records] + ([wave_col] if wave_col and wave_col in records else [])
        elsewhere = []                 # design columns in the table the design names (NLSY97: VSTRAT, VPSU in person)
        if design:
            d = designs[rel]
            here_ = [c for c in (*d["weight_columns"], d["strata"], d["psu"]) if c]
            # declared by design.table_holds; else those this table has no record of (pdt.declared)
            elsewhere = ([c for c in here_ if c in d["table_holds"]] if d.get("table_holds") and d.get("table") != tab
                         else [c for c in here_ if c not in records])
            if elsewhere:
                other = r.tables.get(rel, {}).get(d.get("table"), [])
                if (not d.get("table") or d["table"] == tab or not d.get("key")
                        or any(c not in {x["name"] for x in other} for c in elsewhere)
                        or any(k not in records for k in d["key"])):
                    raise LoadError(f"release {rel}: {', '.join(elsewhere)} isn't in table {tab}, and its design "
                                    "doesn't name a table and key that hold it (design.table and design.key "
                                    "in dataset.yaml); leave out design=True, or ask the dataset repo (an issue)")
            extra += [c for c in here_ if c not in elsewhere] + (d["key"] if elsewhere else [])
        cols = list(dict.fromkeys(want + [c for c in extra if c not in want]))
        for c in cols:
            if c not in want and records[c].get("published_name"):
                report.transforms.append({"column": c, "release": rel, "kind": "name",
                                          "detail": f"the publisher's {records[c]['published_name']} is {c} "
                                                    "in the dataset's standard case"})
            if c not in want and records[c].get("implied_decimals"):
                report.transforms.append({"column": c, "release": rel, "kind": "implied_decimals",
                                          "detail": f"divided by {10 ** records[c]['implied_decimals']:,}"})
        if wave_col:
            # Availability by wave (and form): a null in a wave or on a form that didn't ask the question is
            # "not asked", not a missing answer (contract: the report's availability).
            for entry in resolved:
                m = next((m["name"] for m in entry["members"] if m["release"] == rel and m.get("table") == tab), None)
                if not m:
                    continue
                by_wave = {}
                for a in records[m].get("availability") or []:
                    w = a.get("wave")
                    if w is None or (waves is not None and w not in waves and str(w) not in map(str, waves)):
                        continue
                    slot = by_wave.setdefault(str(w), {"n": None, "forms": []})
                    if a.get("n") is not None:
                        slot["n"] = (slot["n"] or 0) + a["n"]
                    if a.get("form") is not None:
                        slot["forms"].append(a["form"])
                asked = {w: {**({"n": v["n"]} if v["n"] is not None else {}),
                             **({"forms": sorted(set(map(str, v["forms"])))} if v["forms"] else {})}
                         for w, v in by_wave.items()}
                report.availability_by_wave.setdefault(entry["name"], {}).update(asked)
        from .common_format import PROCESSED, file_name
        _split_check(root / PROCESSED / file_name(ds["id"], rel, tab), rel, records, cols, allow_stale, report)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            ex = extract(root, rel, cols, table=tab, missing=missing, unresolved=unresolved,
                         waves=waves if wave_col else None, codes=codes,
                         not_asked_from_availability=not_asked_from_availability and bool(wave_col))
        report.extract_notes[rel] = ex.report[2:] + [f"{w.category.__name__}: {w.message}" for w in caught]
        frame = ex.frame
        if elsewhere:
            d = designs[rel]
            other, _ = corrected(r, rel, d["table"])
            _split_check(root / PROCESSED / file_name(ds["id"], rel, d["table"]), rel, other, d["key"] + elsewhere,
                         allow_stale, report)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                joined = extract(root, rel, d["key"] + elsewhere, table=d["table"], unresolved=unresolved).frame
            frame = frame.merge(joined[d["key"] + elsewhere], on=d["key"], how="left", validate="many_to_one")
            report.transforms.append({"column": "design", "release": rel, "kind": "design_join",
                                      "detail": f"{', '.join(elsewhere)} from table {d['table']}, joined on "
                                                f"{', '.join(d['key'])}, as the design declares"})
        # One variable's own replacements, kept apart from the source column: another column asked for in the same
        # request (a concept and its member by name, pdt-nsfg #8) can read the same source and keeps its codes.
        own = {}
        for name, replace in by_entry.items():
            m = source.get(name)
            if not m:
                continue
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                one = extract(root, rel, [m], table=tab, missing=replace, unresolved=unresolved,
                              waves=waves if wave_col else None, codes=False,
                              not_asked_from_availability=not_asked_from_availability and bool(wave_col))
            own[name] = pd.Series(one.frame[m].to_numpy(), index=frame.index)
            report.transforms.append({"column": name, "release": rel, "kind": "missing_by",
                                      "detail": "missing types replaced for this variable: "
                                                + ", ".join(f"{k}={v!r}" for k, v in replace.items())})
        out = pd.DataFrame(index=frame.index)
        out["release"] = rel
        # The wave column and the key under their names across releases (pdt-yrbss: YEAR is year, and ROW and
        # sadc-2025's RECORD are record), so releases that spell them differently stack in one column.
        if wave_col and wave_col in frame:
            wave_out = _lineage_name(entries, rel, tab, wave_col)
            out[wave_out] = frame[wave_col]
            if wave_out != wave_col:
                report.transforms.append({"column": wave_out, "release": rel, "kind": "name",
                                          "detail": f"the wave column, {wave_col} in this release"})
        key_out[rel] = []
        for k in keys[rel]:
            if k in frame:
                name_ = _lineage_name(entries, rel, tab, k)
                key_out[rel].append(name_)
                out[name_] = frame[k]
                if name_ != k:
                    report.transforms.append({"column": name_, "release": rel, "kind": "name",
                                              "detail": f"the key, {k} in this release"})
        for entry in resolved:
            src = source.get(entry["name"])
            out[entry["name"]] = (own[entry["name"]] if entry["name"] in own else frame[src] if src
                                  else pd.Series([None] * len(frame), index=frame.index, dtype=object))
            if src and _numeric_codes(records[src], out[entry["name"]]):
                out[entry["name"]] = pd.to_numeric(out[entry["name"]].astype(object)).astype("Int64")
                report.transforms.append({"column": entry["name"], "release": rel, "kind": "text_to_number",
                                          "detail": "stored as text, and every valid code is a whole number, so "
                                                    "read as numbers (the record's codes are text: \"1\" is 1)"})
            if codes and src and src + "__code" in frame:
                out[entry["name"] + "__code"] = frame[src + "__code"]
        if design:
            d = designs[rel]
            if d["by_wave"]:
                # each row's weight is its wave's (pdt-atus #1); a row whose wave no weight covers stays null
                keys_ = frame[wave_col].map(lambda w: None if pd.isna(w) else
                                            str(int(w)) if isinstance(w, float) and w.is_integer() else str(w))
                picked = pd.Series([None] * len(frame), index=frame.index, dtype=object)
                for name in d["weight_columns"]:
                    rows = keys_.map(lambda k, n=name: d["by_wave"].get(k) == n).astype(bool)
                    picked[rows] = frame.loc[rows, name].astype(object)
                out["design_weight"] = picked
                report.transforms.append({"column": "design_weight", "release": rel, "kind": "weight_by_wave",
                                          "detail": d["weight"]})
            else:
                out["design_weight"] = frame[d["weight"]]
            for name, c in zip(DESIGN_COLUMNS[1:], (d["strata"], d["psu"])):
                out[name] = frame[c] if c else None
        frames.append(out.reset_index(drop=True))

    data = pd.concat(frames, ignore_index=True) if len(frames) > 1 else frames[0]
    if design and data["design_weight"].isna().any():
        group = [wave_out] if wave_out and wave_out in data else ["release"]
        nulls = data[data["design_weight"].isna()].groupby(group).size()
        report.warnings.append(f"design_weight is null in {int(nulls.sum()):,} rows ("
                               + ", ".join(f"{k}: {v:,}" for k, v in nulls.items())
                               + "); the weight may not cover those " + (f"{wave_out} values" if wave_col else "releases")
                               + ", or the publisher left it blank")
    for c in data.columns:
        if c != "release":
            data[c], texts = _numeric(data[c], data["release"])
            for rel in texts:
                report.transforms.append({"column": c, "release": rel, "kind": "text_to_number",
                                          "detail": "stored as text in this release, as numbers in others; "
                                                    "read as numbers"})
    table_key = next((key_out[rel] for rel in used if key_out.get(rel)), [])
    eras = {}                           # (table, key columns) -> releases: a load across tables has a key per table
    for rel in used:
        eras.setdefault((T[rel], tuple(key_out.get(rel, []))), []).append(rel)
    if len(eras) > 1:
        order_ = release_order(ds)
        report.key = {"columns": ["release"] + table_key, "why": "each release is its own file, and the key differs by "
                      "table: " + "; ".join(f"({', '.join(['release', *k])}) in {t} ({span(rs, order_)})"
                                            for (t, k), rs in eras.items()),
                      "by_table": [{"table": t, "releases": rs, "columns": ["release", *k]} for (t, k), rs in eras.items()]}
    elif not table_key:
        report.key = {"columns": [], "why": "the dataset declares no key for this table"}
        report.warnings.append("no key is declared, so rows can't be identified or joined reliably")
    elif wave_col:
        report.key = {"columns": table_key, "why": "the table's declared key"}
    else:
        report.key = {"columns": ["release"] + table_key,
                      "why": "each release is its own file, and the same key value in two releases isn't the "
                             "same record"}
    refs = []
    for rel in used:
        for ref in tdefs[rel].get("references") or []:
            item = {"columns": ref["columns"], "table": ref.get("table"),
                    **({"target_columns": ref["target_columns"]} if ref.get("target_columns") else {}),
                    **({"when": ref["when"]} if ref.get("when") else {}),
                    **({"description": " ".join(ref["description"].split())} if ref.get("description") else {})}
            same = next((x for x in refs if {k: v for k, v in x.items() if k != "releases"} == item), None)
            if same:
                same["releases"].append(rel)
            else:
                refs.append({**item, "releases": [rel]})     # the releases it holds in: a table's era (green)
    report.references = refs
    for entry in resolved:
        if entry.get("_caution"):
            report.cautions.append({"column": entry["name"], "kind": "name", "text": entry["_caution"]})
        report.cautions += _cautions(r, entry, entry["name"])
        c = entry.get("concept")
        if c:
            labels = []
            for m in c["members"]:
                rec = next((x for x in r.tables.get(m["release"], {}).get(m.get("table", c.get("table")), [])
                            if x["name"] == m["name"]), {})       # a member in the concept's table names none (green)
                labels.append(f"{m['release']} {m['name']}: {rec.get('label')!r}" + (f" ({m['note']})" if m.get("note") else ""))
            report.cautions.append({"column": entry["name"], "kind": "concept",
                                    "text": f"a concept this repository declares, in {c['unit']}, not one variable: "
                                            "each release's own variable for it, as its label says: "
                                            + "; ".join(labels) + "." + (f" {' '.join(c['note'].split())}"
                                                                          if c.get("note") else "")})
    # What a row is, from the table's declared description: kept for code, one entry per distinct text
    # with its releases, but not printed as a caution (alpha round 2, §2.2: a long description read as a
    # warning). A release's caveats go in its repo_note.
    for rel in used:
        text = " ".join((tdefs[rel].get("description") or "").split())
        if text:
            report.descriptions.setdefault(text, []).append(rel)
    for rel in used:            # the repository's own note on each release (STANDARD.md §2.1)
        own = " ".join((next((x for x in ds.get("releases", []) if x["id"] == rel), {}).get("repo_note") or "").split())
        if own:
            report.cautions.append({"column": "release", "kind": "repo_note", "releases": [rel], "note": own,
                                    "text": f"{rel}, this repository's note: {own}"})
    wave = (ds.get("dimensions") or {}).get("wave") or {}
    if wave.get("caution") and len(used) > 1:
        report.cautions.append({"column": "all", "kind": "waves", "text": " ".join(wave["caution"].split())})
    notes = {}
    for rel, d in designs.items():
        if d["note"]:
            notes.setdefault(d["note"], []).append(rel)
    for note, rels in notes.items():
        report.cautions.append({"column": "design", "kind": "design", "releases": rels,
                                "text": f"{span(rels, release_order(ds))}: {note}"})
    return LoadResult(data, report)
