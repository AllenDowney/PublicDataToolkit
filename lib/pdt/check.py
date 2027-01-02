"""`pdt check`: check a dataset repository against the standard (STANDARD.md §9).

Implemented: C1-C14. C3-C5 and C12 read the common-format files in
data/processed/ (written by the repo's `make data`) and are skipped, with a
notice, when they're absent or were built from other records. C8 compares each
generated view's manifest with the current records.

A check, or part of one, that doesn't run says so and why, rather than being silently
absent (planning/daaf.md, from DAAF's data-ingest agent): `Result.skip`, or a report that
says "skipped". `Result.not_run` lists them, and `pdt check` prints them as "not run".
"""

import collections
import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .schemas import errors, validators

README_SECTIONS = ["terms", "get the data", "metadata", "cite", "rebuild"]


SKIPPED = re.compile(r"(^|: |, )skipped\b")


@dataclass
class Result:
    failures: list = field(default_factory=list)
    reports: list = field(default_factory=list)
    not_run: list = field(default_factory=list)     # reports of checks, or parts, that didn't run

    def fail(self, check, message):
        self.failures.append(f"{check}: {message}")

    def report(self, check, message):
        """A finding that isn't a failure. One that says "skipped" also goes in not_run."""
        self.reports.append(f"{check}: {message}")
        if SKIPPED.search(message):
            self.not_run.append(f"{check}: {message}")

    def skip(self, check, message):
        """A check, or part of one, that didn't run, and why: "<what>: not run, because <why>"."""
        self.reports.append(f"{check}: {message}")
        self.not_run.append(f"{check}: {message}")

    @property
    def ok(self):
        return not self.failures


@dataclass
class Repo:
    """The records of one dataset repository, loaded from disk."""
    root: Path
    dataset: dict
    sources: dict
    variables: dict      # release id -> list of records (all tables)
    tables: dict         # release id -> {table id or None: list of records}
    groups: list
    links: list
    corrections: list
    histories: list
    annotations: list
    derived: list
    code_lists: list = field(default_factory=list)
    stored: dict = field(default_factory=dict)   # tables as on disk, before code lists are expanded
    _by_name: tuple = field(default=None, repr=False, compare=False)   # (shape of tables, name index)

    @classmethod
    def load(cls, root):
        root = Path(root)
        meta = root / "metadata"
        dataset = yaml.safe_load((root / "dataset.yaml").read_text())
        stored = {}
        for r in dataset.get("releases", []):
            base = meta / "releases" / r["id"]
            # derived_variables.jsonl (STANDARD.md §5.7) beside each variables.jsonl: the repository's
            # own variables, records like any other, each with a `derived` block
            if r.get("tables"):
                stored[r["id"]] = {t["id"]: read_jsonl(base / t["id"] / "variables.jsonl")
                                   + read_jsonl(base / t["id"] / "derived_variables.jsonl") for t in r["tables"]}
            else:
                stored[r["id"]] = {None: read_jsonl(base / "variables.jsonl") + read_jsonl(base / "derived_variables.jsonl")}
        code_lists = read_jsonl(meta / "code_lists.jsonl")
        tables = expand_code_lists(stored, code_lists)
        return cls(
            root=root,
            dataset=dataset,
            sources=yaml.safe_load((root / "sources.yaml").read_text()),
            variables={rel: [rec for recs in ts.values() for rec in recs] for rel, ts in tables.items()},
            tables=tables,
            groups=read_jsonl(meta / "groups.jsonl"),
            links=read_jsonl(meta / "links.jsonl"),
            corrections=read_jsonl(meta / "corrections.jsonl"),
            histories=read_jsonl(meta / "histories.jsonl"),
            annotations=[a for p in sorted((meta / "annotations").glob("*.jsonl")) for a in read_jsonl(p)],
            derived=[d for p in sorted((meta / "derived").glob("*.jsonl")) for d in read_jsonl(p)],
            code_lists=code_lists,
            stored=stored,
        )

    def resolve(self, name, release=None, table=None):
        """Records matching a reference: [(release, table, record)]."""
        return [(rel, tab, r) for rel, tab, r in self.name_index().get(name, [])
                if (release is None or rel == release) and (table is None or tab == table)]

    def name_index(self):
        """{name: [(release, table, record)]}, in the order of self.tables, built once and rebuilt
        if the tables change shape. resolve() runs once per group member, link end and correction,
        so a scan of every record each time is quadratic (GSS: 26,000 references, 14,000 records)."""
        shape = (id(self.tables), tuple((rel, tab, id(recs), len(recs))
                                        for rel, ts in self.tables.items() for tab, recs in ts.items()))
        if self._by_name is None or self._by_name[0] != shape:
            index = {}
            for rel, ts in self.tables.items():
                for tab, recs in ts.items():
                    for r in recs:
                        index.setdefault(r["name"], []).append((rel, tab, r))
            self._by_name = (shape, index)
        return self._by_name[1]

    @property
    def records(self):
        return [r for recs in self.variables.values() for r in recs]


def expand_code_lists(stored, code_lists):
    """Tables with each record's shared code list (STANDARD.md §4.5) expanded: the list's codes,
    then the record's own values. A record whose list doesn't exist is left as it is (C2 fails it)."""
    lists = {cl["id"]: cl for cl in code_lists}
    out = {}
    for rel, ts in stored.items():
        out[rel] = {}
        for tab, recs in ts.items():
            expanded = []
            for r in recs:
                cl = lists.get(r.get("code_list"))
                if cl is not None:
                    r = {**r, "values": [dict(c) for c in cl["codes"]] + list(r.get("values") or [])}
                expanded.append(r)
            out[rel][tab] = expanded
    return out


def read_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def walk(obj):
    """Yield every dict nested anywhere in obj."""
    if isinstance(obj, dict):
        yield obj
        for value in obj.values():
            yield from walk(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from walk(value)


def origins(obj):
    """Yield every origin object (a dict with an 'origin' key naming its kind)."""
    for d in walk(obj):
        if isinstance(d.get("origin"), str):
            yield d


def resolve_pointer(record, pointer):
    node = record
    for part in pointer.strip("/").split("/"):
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


# ------------------------------------------------------------------ checks


def check_schemas(repo, result):
    """C1: every file validates against its schema."""
    v = validators()
    files = [("dataset.yaml", "dataset.schema.json", [repo.dataset]),
             ("sources.yaml", "sources.schema.json", [repo.sources]),
             ("groups.jsonl", "group.schema.json", repo.groups),
             ("links.jsonl", "link.schema.json", repo.links),
             ("corrections.jsonl", "correction.schema.json", repo.corrections),
             ("histories.jsonl", "history.schema.json", repo.histories),
             ("code_lists.jsonl", "code_list.schema.json", repo.code_lists),
             ("annotations", "annotation.schema.json", repo.annotations),
             ("derived", "derived.schema.json", repo.derived)]
    from .lineages import read as read_lineages, read_declared
    files.append(("lineages.jsonl", "lineage.schema.json", read_lineages(repo.root) or []))
    files.append(("lineage_names.jsonl", "lineage_name.schema.json", read_declared(repo.root)))
    files += [(f"releases/{rel}" + (f"/{tab}" if tab else ""), "variable.schema.json", recs)
              for rel, ts in (repo.stored or repo.tables).items() for tab, recs in ts.items()]
    for label, schema, records in files:
        for i, record in enumerate(records):
            for e in errors(v[schema], record):
                where = "/".join(map(str, e.absolute_path)) or "(record)"
                name = record.get("name") or record.get("id") or i
                result.fail("C1", f"{label} {name}: {where}: {e.message[:200]}")
    # Rules for histories the schema can't express: unique ids, one code per period.
    ids = [h.get("id") for h in repo.histories]
    for dupe in sorted({i for i in ids if ids.count(i) > 1}):
        result.fail("C1", f"histories.jsonl: duplicate id {dupe}")
    for h in repo.histories:
        n = len(h.get("periods", []))
        for a in h.get("attributes", []):
            if len(a.get("codes", [])) != n:
                result.fail("C1", f"histories.jsonl {h.get('id')}: attribute {a.get('label')!r} has "
                                  f"{len(a.get('codes', []))} codes for {n} periods")
    # A rule the schema can't express: every missing or unresolved code has an origin,
    # its own or the record's provenance.codes default.
    for rel, ts in repo.tables.items():
        for tab, recs in ts.items():
            for r in recs:
                default = r.get("provenance", {}).get("codes")
                for v in r.get("values", []):
                    if v.get("kind") in ("missing", "unresolved") and "origin" not in v and default is None:
                        where = rel + (f"/{tab}" if tab else "")
                        result.fail("C1", f"{where} {r['name']}: code {v['code']} is {v['kind']} but has no origin "
                                          "and the record has no provenance.codes default")


def check_ref(repo, result, what, name, release=None, table=None):
    """Fail if a reference matches no record, or matches records in several tables without naming one."""
    hits = repo.resolve(name, release, table)
    if not hits:
        where = "/".join(x for x in (release, table) if x)
        result.fail("C2", f"{what}: no variable {name}" + (f" in {where}" if where else ""))
    elif table is None and len({(rel, tab) for rel, tab, _ in hits if rel == hits[0][0]}) > 1:
        result.fail("C2", f"{what}: {name} is in several tables of release {hits[0][0]}; name the table")


def check_standard_names(repo, result, where, recs):
    """C2: with naming.standard_case, every name is in that case and a published_name differs
    from it only in case (STANDARD.md §3, rule 2); without it, no record has a published_name."""
    from .names import standard_case, standard_name
    case = standard_case(repo.dataset)
    for r in recs:
        pub = r.get("published_name")
        if case is None:
            if pub is not None:
                result.fail("C2", f"{where} {r['name']}: has a published_name, but dataset.yaml declares "
                                  "no naming.standard_case")
            continue
        if standard_name(r["name"], repo.dataset) != r["name"]:
            result.fail("C2", f"{where} {r['name']}: not in the standard case ({case}); write it as "
                              f"{standard_name(r['name'], repo.dataset)} with published_name: {r['name']}")
        if pub is not None and (pub == r["name"] or standard_name(pub, repo.dataset) != r["name"]):
            result.fail("C2", f"{where} {r['name']}: published_name {pub!r} must differ from the name "
                              "in case only")
    if case is not None:
        spellings = collections.Counter((r.get("published_name") or r["name"]).casefold() for r in recs)
        clash = sorted(n for n, k in spellings.items() if k > 1)
        if clash:
            result.fail("C2", f"{where}: publisher's names that differ only in case would share a standard "
                              f"name: {clash}")


def check_derived(repo, result):
    """C2: each derived variable's recipe is well formed, reads variables of its own release and
    table, has no cycle, and its name ends with the declared suffix (STANDARD.md §5.7)."""
    from . import derive
    suffix = (repo.dataset.get("naming") or {}).get("derived_suffix")
    for rel, ts in repo.tables.items():
        for tab, recs in ts.items():
            where = rel + (f"/{tab}" if tab else "")
            names = {r["name"] for r in recs}
            derived = [r for r in recs if r.get("derived")]
            if derived and not suffix:
                result.fail("C2", f"{where}: derived variables, but dataset.yaml declares no naming.derived_suffix")
            for r in derived:
                recipe = r["derived"]["recipe"]
                for p in derive.problems(recipe):
                    result.fail("C2", f"{where} {r['name']}: recipe: {p}")
                for n in derive.inputs(recipe):
                    if n not in names:
                        result.fail("C2", f"{where} {r['name']}: recipe reads {n}, which isn't in this release")
                if suffix and not r["name"].endswith(suffix):
                    result.fail("C2", f"{where} {r['name']}: a derived variable's name must end with {suffix}")
            try:
                derive.order(derived)
            except derive.RecipeError as e:
                result.fail("C2", f"{where}: {e}")


def check_derived_data(name, frame, records, result):
    """C3: each derived column equals its recipe recomputed from the stored inputs."""
    from . import data, derive
    by_name = {r["name"]: r for r in records}
    for r in [r for r in records if r.get("derived")]:
        cols = [r["name"]] + [n for n in derive.inputs(r["derived"]["recipe"]) if n in frame]
        parts = [c for n in cols for c in (n, n + data.CODE_SUFFIX) if c in frame]
        tokens = data.identity_of(frame.path).get("tokens", {}) if hasattr(frame, "path") \
            else getattr(frame, "attrs", {}).get("pdt_tokens", {})
        raw = data.rebuild(frame[parts], {n: by_name[n] for n in cols if n in by_name}, tokens)
        try:
            again = derive.compute(r["derived"]["recipe"], {n: raw[n].tolist() for n in cols[1:]}, by_name)
        except (derive.RecipeError, KeyError) as e:
            result.fail("C3", f"{name} {r['name']}: can't recompute: {e}")
            continue
        import pandas as pd
        stored = raw[[r["name"]]]
        if not data.same_cells(stored.reset_index(drop=True),
                               pd.DataFrame({r["name"]: pd.Series(again, dtype=object)})):
            result.fail("C3", f"{name} {r['name']}: the stored values differ from the recipe recomputed "
                              "from the stored inputs; rebuild the data (make data)")


def check_concepts(repo, result):
    """C2: each declared concept's members are records, one per release, and its id names no variable
    in its table (STANDARD.md §5.6)."""
    from . import lineages
    if not repo.dataset.get("concepts"):
        return
    entries = lineages.read(repo.root) or lineages.update(repo)[0]
    seen = set()
    for c in repo.dataset.get("concepts") or []:
        tab = c.get("table")
        key = (tab, c["id"])
        if key in seen:
            result.fail("C2", f"concept {c['id']}: declared twice" + (f" in table {tab}" if tab else ""))
        seen.add(key)
        clash = next((n for e in entries if e.get("table") == tab and e.get("status", "active") == "active"
                      for n in [e["name"], *e.get("aliases", [])] if n.lower() == c["id"].lower()), None)
        if clash:
            result.fail("C2", f"concept {c['id']}: the variable {clash}" + (f" in table {tab}" if tab else "")
                        + " has the same name, ignoring case; a concept's id and a variable's name share one "
                          "namespace per table (STANDARD.md §5.6), so rename the concept")
        releases = [m["release"] for m in c["members"]]
        for rel in sorted({r for r in releases if releases.count(r) > 1}):
            result.fail("C2", f"concept {c['id']}: more than one variable in release {rel}")
        for m in c["members"]:
            mtab = m.get("table", tab)         # a member may be in another table (§5.6: NHIS samadult, then adult)
            recs = repo.tables.get(m["release"], {}).get(mtab, [])
            if not any(r["name"] == m["name"] for r in recs):
                result.fail("C2", f"concept {c['id']}: no variable {m['name']} in release {m['release']}"
                                  + (f", table {mtab}" if mtab else ""))


def check_lineages(repo, result):
    """C2: metadata/lineages.jsonl, where it exists, matches the lineages the records and links give
    (STANDARD.md §5.5); `pdt views` or `pdt lineages` brings it up to date."""
    from . import lineages
    stored = lineages.read(repo.root)
    if stored is None:
        result.report("C2", "metadata/lineages.jsonl: not created yet; `pdt views` creates it, giving each "
                            "variable its name across releases")
        return
    entries, changes = lineages.update(repo, stored)
    if entries != stored:
        result.fail("C2", "metadata/lineages.jsonl is out of date with the records and links ("
                          + "; ".join(changes[:3]) + ("; ..." if len(changes) > 3 else "")
                          + "); run `pdt views` and commit it")
    seen = {}
    for e in stored:
        k = (e.get("table"), e["name"].lower())
        if k in seen:
            result.fail("C2", f"metadata/lineages.jsonl: {e['name']} is used twice in table {e.get('table')}")
        seen[k] = e
    # declared names (metadata/lineage_names.jsonl): each names a record that exists, and isn't the name of a record
    # of another variable that shares a release with it (that would make the name mean two items)
    held = {(rel, tab, r["name"]) for rel, ts in repo.tables.items() for tab, rs in ts.items() for r in rs}
    active = [e for e in stored if e.get("status", "active") == "active"]
    for d in lineages.read_declared(repo.root):
        m = d["member"]
        k = (m["release"], m.get("table"), m["name"])
        if k not in held:
            result.fail("C2", f"metadata/lineage_names.jsonl: {d['name']} names {m['release']} {m['name']}, which has "
                              "no record")
            continue
        mine = next((e for e in active if k in {lineages.key(x) for x in e["members"]}), None)
        if not mine:
            continue
        rels = {x["release"] for x in mine["members"]}
        for e in active:
            if e is mine or e.get("table") != mine.get("table"):
                continue
            if any(x["name"].lower() == d["name"].lower() and rels & {y["release"] for y in e["members"]}
                   for x in e["members"]):
                result.fail("C2", f"metadata/lineage_names.jsonl: {d['name']} is also the name of {e['name']}'s "
                                  "record in a release both cover; choose a name no release uses for another item")
                break


def check_references(repo, result):
    """C2: unique ids and references that resolve."""
    dataset_id = repo.dataset.get("id")
    ids = {r["id"] for r in repo.dataset.get("releases", [])}
    for r in repo.dataset.get("releases", []):
        if r.get("supplements") and (r["supplements"] not in ids or r["supplements"] == r["id"]):
            result.fail("C2", f"release {r['id']}: supplements {r['supplements']}, which isn't another release")
    for release, ts in repo.tables.items():
        declared = any(tab is not None for tab in ts)
        for tab, recs in ts.items():
            where = f"release {release}" + (f", table {tab}" if tab else "")
            seen = [r["name"] for r in recs]
            dupes = sorted(n for n, k in collections.Counter(seen).items() if k > 1)
            if dupes:
                result.fail("C2", f"duplicate names in {where}: {dupes}")
            reserved = sorted(n for n in seen if n.endswith("__code") or n == "_row")
            if reserved:
                result.fail("C2", f"names reserved by the common data format in {where}: {reserved}")
            check_standard_names(repo, result, where, recs)
            for r in recs:
                if r.get("release") != release or r.get("dataset") != dataset_id:
                    result.fail("C2", f"{r['name']}: dataset or release doesn't match its file")
                if declared and r.get("table") != tab:
                    result.fail("C2", f"{r['name']}: table {r.get('table')!r} doesn't match its file ({tab})")
                if not declared and "table" in r:
                    result.fail("C2", f"{r['name']}: has a table, but release {release} declares none")

    for kind, items in [("group", repo.groups), ("correction", repo.corrections)]:
        ids = [x["id"] for x in items]
        dupes = sorted(i for i, k in collections.Counter(ids).items() if k > 1)
        if dupes:
            result.fail("C2", f"duplicate {kind} ids: {dupes}")

    group_ids = {g["id"] for g in repo.groups}
    for g in repo.groups:
        for m in g["members"]:
            check_ref(repo, result, f"group {g['id']} member", m["name"], m.get("release"), m.get("table"))
        if "parent" in g and g["parent"] not in group_ids:
            result.fail("C2", f"group {g['id']}: parent {g['parent']} doesn't exist")
    for link in repo.links:
        for end in ("from", "to"):
            ref = link[end]
            if ref.get("dataset", dataset_id) == dataset_id:
                check_ref(repo, result, f"link {end}", ref["name"], ref["release"], ref.get("table"))
        for name in link.get("see_also") or []:              # in the file of one end or the other
            ends = [link[e] for e in ("from", "to") if link[e].get("dataset", dataset_id) == dataset_id]
            if ends and not any(name in {x["name"] for x in repo.tables.get(e["release"], {}).get(e.get("table"), [])}
                                for e in ends):
                result.fail("C2", f"link {link['from']['name']} -> {link['to']['name']}: see_also {name} has no "
                                  "record in either end's file")
    for c in repo.corrections:
        if "code_list" in c["target"]:
            if c["target"]["code_list"] not in {cl["id"] for cl in repo.code_lists}:
                result.fail("C2", f"correction {c['id']}: unknown code list {c['target']['code_list']}")
        else:
            check_ref(repo, result, f"correction {c['id']}", c["target"]["name"], None, c["target"].get("table"))
        for rel in c["target"].get("releases", []):
            if rel not in repo.variables:
                result.fail("C2", f"correction {c['id']}: unknown release {rel}")
    for item in repo.annotations + repo.derived:
        t = item["target"]
        if "variable" in t:
            check_ref(repo, result, "annotation or derived property", t["variable"], t.get("release"), t.get("table"))
        if "group" in t and t["group"] not in group_ids:
            result.fail("C2", f"annotation or derived property targets unknown group {t['group']}")

    source_ids = {s["id"] for s in repo.sources.get("sources", [])}
    for r in repo.dataset.get("releases", []):
        for s in r.get("sources", []):
            if s not in source_ids:
                result.fail("C2", f"release {r['id']}: unknown source {s}")
        for a in r.get("absent") or []:
            if a["source"] not in source_ids:
                result.fail("C2", f"release {r['id']}: absent {a['name']}: unknown source {a['source']}")
            held = {rec["name"].lower() for rec in repo.tables.get(r["id"], {}).get(a.get("table"), [])}
            if a["name"].lower() in held:
                result.report("C2", f"warning: release {r['id']} declares {a['name']} absent, but has a record "
                                    f"of it; remove one or the other")
        if r.get("key") and not r.get("tables"):
            names_here = {rec["name"] for rec in repo.tables[r["id"]].get(None, [])}
            for col in r["key"]:
                if names_here and col not in names_here:
                    result.fail("C2", f"release {r['id']}: key column {col} has no record")
        table_ids = {t["id"] for t in r.get("tables", [])}
        for t in r.get("tables", []):
            for s in t.get("sources", []):
                if s not in source_ids:
                    result.fail("C2", f"table {r['id']}/{t['id']}: unknown source {s}")
            names_here = {rec["name"] for rec in repo.tables[r["id"]].get(t["id"], [])}
            for col in t.get("key", []):
                if names_here and col not in names_here:
                    result.fail("C2", f"table {r['id']}/{t['id']}: key column {col} has no record")
            for ref in t.get("references", []):
                when = ref.get("when", {}).get("column")
                if when and names_here and when not in names_here:
                    result.fail("C2", f"table {r['id']}/{t['id']}: reference condition column {when} has no record")
                same = ref.get("dataset", repo.dataset.get("id")) == repo.dataset.get("id") and \
                    ref.get("release", r["id"]) == r["id"]
                if same and ref["table"] not in table_ids:
                    result.fail("C2", f"table {r['id']}/{t['id']}: references unknown table {ref['table']}")
                for col in ref["columns"]:
                    if names_here and col not in names_here:
                        result.fail("C2", f"table {r['id']}/{t['id']}: reference column {col} has no record")
                if "target_columns" in ref and len(ref["target_columns"]) != len(ref["columns"]):
                    result.fail("C2", f"table {r['id']}/{t['id']}: reference to {ref['table']} has "
                                      f"{len(ref['columns'])} columns but {len(ref['target_columns'])} target_columns")
                target_names = {rec["name"] for rec in repo.tables[r["id"]].get(ref["table"], [])} if same else set()
                for col in ref.get("target_columns", []):
                    if target_names and col not in target_names:
                        result.fail("C2", f"table {r['id']}/{t['id']}: target column {col} has no record "
                                          f"in table {ref['table']}")
    check_name_reuse(repo, result)
    check_lineages(repo, result)
    check_concepts(repo, result)
    check_derived(repo, result)
    used = {d["source"] for d in walk([repo.records, repo.groups, repo.links, repo.annotations])
            if isinstance(d.get("source"), str)}
    for s in sorted(used - source_ids):
        result.fail("C2", f"provenance names unknown source {s}")
    pooling = repo.dataset.get("pooling")
    if pooling and pooling["source"] not in source_ids:
        result.fail("C2", f"pooling: unknown source {pooling['source']}")


def check_name_reuse(repo, result):
    """C2 (warns), by lineage (STANDARD.md §5.5): a name that records of more than one lineage carry.

    - Lineages that share a release: the name means different items (the YRBSS combined datasets renumber
      their questions, so q26 is "Considered suicide" in sadc-2021 and "Sad or hopeless" in sadc-2023).
      `load` refuses the plain name. Found whether or not a link touches the two records (q57).
    - Lineages that follow one another: one variable split by a missing link (BRFSS INCOME3). `load` reads the
      latest part with a caution; the fix is the link.
    """
    from . import lineages
    entries = lineages.read(repo.root)
    if entries is None:
        entries, _ = lineages.update(repo)
    by_name = {}
    for e in entries:
        if e.get("status", "active") != "active":
            continue
        for m in e["members"]:
            by_name.setdefault((e.get("table"), m["name"].lower()), {})[id(e)] = e
    different, split = [], []
    for (tab, _), found in sorted(by_name.items(), key=lambda kv: (str(kv[0][0]), kv[0][1])):
        if len(found) < 2:
            continue
        es = list(found.values())
        rels = [{m["release"] for m in e["members"]} for e in es]
        name = next(m["name"] for m in es[0]["members"] if m["name"].lower() == _)
        label = f"{tab}/{name}" if tab else name
        names = ", ".join(e["name"] for e in es)
        if any(rels[i] & rels[j] for i in range(len(es)) for j in range(i + 1, len(es))):
            different.append(f"{label} ({names})")
        else:
            split.append(f"{label} ({names})")
    if different:
        result.report("C2", f"warning: {len(different)} names mean different items in different releases, so load "
                            "refuses them and asks for release:name: " + "; ".join(different[:LINT_SHOWN])
                            + (f"; and {len(different) - LINT_SHOWN} more" if len(different) > LINT_SHOWN else ""))
    if split:
        result.report("C2", f"warning: {len(split)} names are one variable split by a missing link (load reads the "
                            "latest part, with a caution): " + "; ".join(split[:LINT_SHOWN])
                            + (f"; and {len(split) - LINT_SHOWN} more" if len(split) > LINT_SHOWN else ""))


LINT_SHOWN = 10   # suspicious labels listed in the report; the count covers all


def check_provenance(repo, result):
    """C6: sources are pinned; report gaps in the records."""
    used = {s for r in repo.dataset.get("releases", []) for s in r.get("sources", [])}
    for s in repo.sources.get("sources", []):
        if s["id"] in used and not (s.get("sha256") and s.get("fetched_on")):
            result.fail("C6", f"source {s['id']} has no sha256 or fetched_on")
        if s["kind"] == "upstream_package" and not s.get("version"):
            result.report("C6", f"upstream package {s['id']} has no pinned version")
    recs = repo.records
    # Question text is expected only of surveys (STANDARD.md §2.1, `kind`); other data has a
    # description instead. No kind means a survey, as before kind existed.
    survey = repo.dataset.get("kind", "survey") == "survey"
    for name in ["label", "questions" if survey else "description", "values"]:
        missing = sum(name not in r for r in recs)
        if missing:
            result.report("C6", f"{missing} of {len(recs)} records have no {name}")
    unresolved = sum(v["kind"] == "unresolved" for r in recs for v in r.get("values", []))
    result.report("C6", f"{unresolved} unresolved codes")
    from .lint import label_problems
    suspect = label_problems(recs)
    result.report("C6", f"{len(suspect)} labels look like a parser's leftovers"
                  + "".join(f"\n    {where}: {label[:60]!r} ({why})" for where, label, why in suspect[:LINT_SHOWN])
                  + (f"\n    ... and {len(suspect) - LINT_SHOWN} more" if len(suspect) > LINT_SHOWN else ""))
    everything = [recs, repo.groups, repo.links, repo.annotations]
    unreviewed = sum(1 for o in origins(everything) if o["origin"] == "model" and not o.get("reviewed"))
    result.report("C6", f"{unreviewed} unreviewed model-made facts")
    # a code whose label says it's missing, typed valid (yellow: BRFSS's "." labeled missing): its values are
    # then counted as answers
    MISSING_LABEL = re.compile(r"\b(missing|not ascertained|inapplicable|not applicable|refused|don.?t know|"
                               r"no answer|unknown)\b", re.I)
    mistyped = [f"{rel}/{tab + '/' if tab else ''}{r['name']} {v['code']!r} ({v['label']!r})"
                for rel, ts in repo.tables.items() for tab, rs in ts.items() for r in rs
                for v in r.get("values") or [] if v.get("kind") == "valid" and v.get("label")
                and MISSING_LABEL.search(v["label"]) and (v["code"] == "." or not str(v["code"]).strip()
                                                          or MISSING_LABEL.fullmatch(v["label"].strip(" ."))) ]
    if mistyped:
        result.report("C6", f"warning: {len(mistyped)} codes are labeled as missing but typed valid, so they count as "
                            "answers: " + "; ".join(mistyped[:LINT_SHOWN])
                            + (f"; and {len(mistyped) - LINT_SHOWN} more" if len(mistyped) > LINT_SHOWN else ""))
    # U+FFFD, the replacement character, where a codebook's apostrophes, dashes or quotes didn't decode (yellow 5)
    replaced = []
    for rel, ts in repo.tables.items():
        for tab, rs in ts.items():
            for r in rs:
                # not provenance: its notes may quote the source as printed (pdt-brfss 2024)
                if "\ufffd" in json.dumps({k: v for k, v in r.items() if k != "provenance"}, ensure_ascii=False):
                    replaced.append(f"{rel}/{tab + '/' if tab else ''}{r['name']}")
    if replaced:
        result.report("C6", f"warning: {len(replaced)} records have U+FFFD (a character that didn't decode) in their "
                            "text: " + ", ".join(replaced[:LINT_SHOWN])
                            + (f", and {len(replaced) - LINT_SHOWN} more" if len(replaced) > LINT_SHOWN else ""))
    # implied decimals on a variable whose valid values are labeled codes: dividing them breaks the codes
    # (pdt-brfss #1, _BMI5CAT's categories 1-4 read as 0.01-0.04)
    for rel, ts in repo.tables.items():
        for tab, rs in ts.items():
            for r in rs:
                labeled = [v for v in r.get("values") or [] if v.get("kind") == "valid" and v.get("label")]
                if (r.get("implied_decimals") and labeled and not r.get("valid_range")
                        and not _labels_state_scaled_values(labeled, r["implied_decimals"])):
                    result.report("C6", f"warning: {rel}/{tab + '/' if tab else ''}{r['name']} has implied_decimals "
                                        f"{r['implied_decimals']} but its valid values are labeled codes "
                                        f"({labeled[0]['code']} = {labeled[0]['label']!r}); dividing them breaks the codes")


_NUMBER_WORDS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve".split())}


def _numbers_in(label):
    """The numbers a label states, in digits (".5", "2.5") or words ("Two and one half", "One half", "No")."""
    text = label.lower()
    found = {float(x) for x in re.findall(r"\d*\.\d+|\d+", text)}
    words = re.findall(r"[a-z]+", text)
    for i, w in enumerate(words):
        if w == "half" and i and words[i - 1] in ("one", "a") and (i < 2 or words[i - 2] != "and"):
            found.add(0.5)
        elif w in _NUMBER_WORDS or w == "no":
            v = _NUMBER_WORDS.get(w, 0)
            if words[i + 1:i + 4] in (["and", "one", "half"], ["and", "a", "half"]):
                v += 0.5
            found.add(float(v))
    return found


def _labels_state_scaled_values(labeled, decimals):
    """True when the labels that state a number state each code divided by 10**decimals, and at least one of
    them differs from its code: the labels describe the scaled value, so the implied decimals are right (NSFG
    ADDEXP 1982-1995: code 15 is "1.5 additional births")."""
    stating = [(v["code"], _numbers_in(v["label"])) for v in labeled if isinstance(v["code"], (int, float))]
    stating = [(c, ns) for c, ns in stating if ns]
    if not stating:
        return False
    scaled = lambda c: round(c / 10 ** decimals, 6)
    return (all(scaled(c) in ns for c, ns in stating)
            and any(scaled(c) != c for c, _ in stating))


def check_code_lists(repo, result):
    """C2 for shared code lists (STANDARD.md §4.5): unique ids, codes unique within a list, every
    record's list exists, and no code both in a record's list and in its own values."""
    from .common_format import code_text
    ids = [cl["id"] for cl in repo.code_lists]
    for dupe in sorted({i for i in ids if ids.count(i) > 1}):
        result.fail("C2", f"duplicate code list id {dupe}")
    lists = {cl["id"]: cl for cl in repo.code_lists}
    for cl in repo.code_lists:
        codes = [code_text(c["code"]) for c in cl.get("codes", [])]
        if dupes := sorted({c for c in codes if codes.count(c) > 1}):
            result.fail("C2", f"code list {cl['id']}: duplicate codes {listed(dupes)}")
    for rel, ts in repo.stored.items():
        for tab, recs in ts.items():
            for r in recs:
                if "code_list" not in r:
                    continue
                where = f"{rel}/" + (f"{tab}/" if tab else "") + r["name"]
                cl = lists.get(r["code_list"])
                if cl is None:
                    result.fail("C2", f"{where}: unknown code list {r['code_list']}")
                    continue
                in_list = {code_text(c["code"]) for c in cl["codes"]}
                if both := sorted(in_list & {code_text(v["code"]) for v in r.get("values") or []}):
                    result.fail("C2", f"{where}: codes both in list {cl['id']} and in values: {listed(both)}")


def check_code_of(repo, result):
    """C2 for code_of (STANDARD.md §4.1): the record's code list exists and has the code."""
    from .common_format import code_text
    lists = {cl["id"]: {code_text(c["code"]) for c in cl.get("codes", [])} for cl in repo.code_lists}
    for rel, ts in repo.stored.items():
        for tab, recs in ts.items():
            for r in recs:
                if "code_of" not in r:
                    continue
                where = f"{rel}/" + (f"{tab}/" if tab else "") + r["name"]
                ref = r["code_of"]
                if ref["code_list"] not in lists:
                    result.fail("C2", f"{where}: code_of names unknown code list {ref['code_list']}")
                elif code_text(ref["code"]) not in lists[ref["code_list"]]:
                    result.fail("C2", f"{where}: code_of code {ref['code']} isn't in code list {ref['code_list']}")


def data_columns(repo, release, table):
    """The column names of a table's common-format file, read from its parquet schema, or None."""
    path = repo.root / "data" / "processed" / processed_name(repo.dataset.get("id"), release, table)
    if not path.exists():
        return None
    try:
        import pyarrow.parquet as pq
    except ImportError:
        return None
    return list(pq.read_schema(path).names)


def check_replicate_tables(repo, result):
    """C2 for design.replicates (STANDARD.md §2.1): for each table whose design has replicates,
    the table that holds them exists, its key has records in both tables, and the replicate
    columns are found there: among its records, or, when they have no records, in its data file."""
    from .design import effective_design, replicate_columns, replicate_key, replicate_sets
    for r in repo.dataset.get("releases", []):
        tables = [t["id"] for t in r.get("tables") or []] or [None]
        for tab, (weight, design) in [(tab, s) for tab in tables
                                      for s in replicate_sets(effective_design(repo.dataset, r["id"], tab))]:
            rep = design["replicates"]
            where = f"{r['id']}" + (f"/{tab}" if tab else "") + (f" ({weight}'s replicates)" if weight else "")
            target = rep.get("table") or tab
            if target not in repo.tables.get(r["id"], {}):
                result.fail("C2", f"{where}: design.replicates.table {target} isn't a table of release {r['id']}")
                continue
            names = {x["name"] for x in repo.tables[r["id"]][target]}
            if target != tab:
                key = replicate_key(design)
                if not key:
                    result.fail("C2", f"{where}: design.replicates.table {target} needs a key to join on")
                own = {x["name"] for x in repo.tables[r["id"]].get(tab, [])}
                for col in key:
                    for t, have in ((tab, own), (target, names)):
                        if col not in have:
                            result.fail("C2", f"{where}: replicate key column {col} has no record in table {t}")
            want = rep.get("n") or len(rep.get("variables") or [])
            _, found = replicate_columns(design, sorted(names))
            found = [c for c in found if c in names]
            if len(found) < want:
                columns = data_columns(repo, r["id"], target)
                if columns is not None:
                    _, found = replicate_columns(design, columns)
                    found = [c for c in found if c in columns]
            if len(found) < want:
                result.fail("C2", f"{where}: design.replicates names {want} columns; found {len(found)} in table "
                                  f"{target} (records, or its data file when there is one)")


def check_declared(repo, result):
    """C13 (STANDARD.md §9): the values inferred because the field that declares them is absent
    (releases' kind and supersedes, tables' shape, design.table_holds, records' role), each counted
    with up to five examples. A warning: the pages still build from the inference."""
    from . import declared
    waves = {rel: sorted({str(a["wave"]) for recs in tabs.values() for rec in recs
                          for a in rec.get("availability") or [] if a.get("wave") is not None})
             for rel, tabs in repo.tables.items()}
    found = declared.inferred(repo, waves)
    if not found:
        result.report("C13", "0 inferred")
    for field, items in found.items():
        more = f", and {len(items) - 5:,} more" if len(items) > 5 else ""
        result.report("C13", f"warning: {field} inferred for {len(items):,}: {', '.join(items[:5])}{more}")


def check_design_tables(repo, result):
    """C2 for design.table (STANDARD.md §2.1): the table that holds design variables exists, its
    key has records in both tables, and each weight, stratum and PSU has a record in this table
    or in that one. A design set for the release or the dataset (not the table) applies to every
    table, so there each name needs a record in some table of the release. A weight given with
    `waves` ({name: HWEIGHT, waves: [...]}) is checked only in releases whose records cover one of
    those waves: a release before HWEIGHT begins needn't have it."""
    from .design import effective_design
    for r in repo.dataset.get("releases", []):
        tables = [t["id"] for t in r.get("tables") or []] or [None]
        release_waves = {str(a["wave"]) for recs in repo.tables.get(r["id"], {}).values() for x in recs
                         for a in x.get("availability", [])}
        for tab in tables:
            design = effective_design(repo.dataset, r["id"], tab)
            if not design:
                continue
            where = f"{r['id']}" + (f"/{tab}" if tab else "")
            own = tab is None or any(t.get("id") == tab and t.get("design") is not None for t in r.get("tables") or [])
            have = ({x["name"] for x in repo.tables.get(r["id"], {}).get(tab, [])} if own
                    else {x["name"] for recs in repo.tables.get(r["id"], {}).values() for x in recs})
            other = design.get("table")
            if other:
                if other not in repo.tables.get(r["id"], {}):
                    result.fail("C2", f"{where}: design.table {other} isn't a table of release {r['id']}")
                    continue
                theirs = {x["name"] for x in repo.tables[r["id"]][other]}
                if not design.get("key"):
                    result.fail("C2", f"{where}: design.table {other} needs a key to join on")
                for col in design.get("key") or []:
                    for t, names in ((tab, have), (other, theirs)):
                        if col not in names:
                            result.fail("C2", f"{where}: design key column {col} has no record in table {t}")
                have = have | theirs
            for name in design_weights(design, release_waves) + [design.get("strata"), design.get("psu")]:
                if name and name not in have:
                    result.fail("C2", f"{where}: design names {name}, which has no record in "
                                      + (f"{tab} or {other}" if other else (f"{tab}" if own and tab else "the release")))


def design_weights(design, waves):
    """The design's weights that apply to a release covering `waves` (wave texts): every plain
    name, and each {name, waves} whose waves overlap them. With no waves known, every weight."""
    out = []
    for w in (design or {}).get("weights", []):
        if isinstance(w, str):
            out.append(w)
        elif not waves or {str(x) for x in w.get("waves", [])} & waves:
            out.append(w["name"])
    return out


def check_design_joins(repo, frames, result):
    """C12 for design.table and design.replicates.table: every key in this table's data finds its
    row in the table that holds the design variables."""
    from .design import effective_design, replicate_sets
    for r in repo.dataset.get("releases", []):
        for t in r.get("tables") or []:
            design = effective_design(repo.dataset, r["id"], t["id"])
            reps = list({json.dumps(d["replicates"].get("table")) + json.dumps(d["replicates"].get("key")):
                         d["replicates"] for _, d in replicate_sets(design)}.values())
            for part in (design or {}, *reps):
                other, key = part.get("table"), part.get("key")
                if not other or not key or other == t["id"]:
                    continue
                name = f"{r['id']}/{t['id']} -> {other} (design)"
                if (r["id"], t["id"]) not in frames or (r["id"], other) not in frames:
                    result.report("C12", f"{name}: skipped, no data file for one of the tables")
                    continue
                mine, theirs = frames[(r["id"], t["id"])][0], frames[(r["id"], other)][0]
                if absent := [c for c in key if c not in mine or c not in theirs]:
                    result.report("C12", f"{name}: skipped, key columns not in the data: {listed(absent)}")
                    continue
                have = set(map(tuple, theirs[key].dropna().astype(object).itertuples(index=False)))
                unmatched = sum(tuple(k) not in have for k in mine[key].astype(object).itertuples(index=False))
                if unmatched:
                    result.fail("C12", f"{name} ({', '.join(key)}): {unmatched:,} of {len(mine):,} rows without a match")


def check_panel(repo, result):
    """C2 for panel and reference periods (STANDARD.md §2.1, §4.1): each variable `panel` names has
    a record in every release, and a wording with reference_period past_months says how many."""
    panel = repo.dataset.get("panel") or {}
    names = [panel.get("id"), panel.get("age_at_interview"), panel.get("noninterview"),
             *(panel.get("interview_date") or [])]
    for r in repo.dataset.get("releases", []):
        have = {x["name"] for recs in repo.tables.get(r["id"], {}).values() for x in recs}
        for name in names:
            if name and name not in have:
                result.fail("C2", f"{r['id']}: panel names {name}, which has no record in the release")
    for rel, ts in repo.stored.items():
        for tab, recs in ts.items():
            for rec in recs:
                for i, q in enumerate(rec.get("questions") or []):
                    if q.get("reference_period") == "past_months" and not q.get("months"):
                        where = f"{rel}/" + (f"{tab}/" if tab else "") + rec["name"]
                        result.fail("C2", f"{where}: questions[{i}] has reference_period past_months but no months")


def check_corrections(repo, result):
    """C7: each correction's original value still appears in its target."""
    if not repo.corrections:
        result.skip("C7", "not run, because there are no corrections")
        return
    lists = {cl["id"]: cl for cl in repo.code_lists}
    for c in repo.corrections:
        t = c["target"]
        if "code_list" in t:
            cl = lists.get(t["code_list"])
            if cl is None:
                continue  # C2 reports it
            try:
                current = resolve_pointer(cl, t["field"])
            except (KeyError, IndexError, ValueError, TypeError):
                result.fail("C7", f"{c['id']}: field {t['field']} not found in code list {cl['id']}")
                continue
            if current != c["original"]:
                result.fail("C7", f"{c['id']}: original no longer matches in code list {cl['id']} (fixed upstream?)")
            continue
        releases = t.get("releases") or list(repo.tables)
        for rel, tab, record in repo.resolve(t["name"], None, t.get("table")):
            if rel not in releases:
                continue
            where = rel + (f"/{tab}" if tab else "")
            try:
                current = resolve_pointer(record, t["field"])
            except (KeyError, IndexError, ValueError, TypeError):
                result.fail("C7", f"{c['id']}: field {t['field']} not found in {where}")
                continue
            if current != c["original"]:
                result.fail("C7", f"{c['id']}: original no longer matches in {where} (fixed upstream?)")


def tracked_files(root):
    proc = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True)
    return proc.stdout.split() if proc.returncode == 0 else None


def has_remote(root):
    """Whether the git repository at root has any remote (`git remote` lists one)."""
    proc = subprocess.run(["git", "remote"], cwd=root, capture_output=True, text=True)
    return proc.returncode == 0 and bool(proc.stdout.strip())


def check_terms(repo, result):
    """C9: nothing restricted is published; no model output when LLM processing isn't allowed.

    Publishing means pushing to a git remote or putting files in a data release
    (STANDARD.md §9). A repo with no remote may commit restricted files locally:
    they're reported, and fail once a remote is added. Model output without
    permission for LLM processing fails either way.
    """
    terms = repo.dataset.get("terms", {})
    everything = [repo.records, repo.groups, repo.links, repo.annotations]
    if terms.get("llm_processing") != "allowed" and any(o["origin"] == "model" for o in origins(everything)):
        result.fail("C9", "records have origin model, but llm_processing isn't allowed")
    for kind in ("data", "documentation", "metadata"):
        if terms.get(kind) != "ship":
            result.report("C9", f"terms.{kind} is {terms.get(kind)}")
    ai = terms.get("ai_data_processing")
    if ai in (None, "unknown"):
        result.report("C9", "terms.ai_data_processing isn't reviewed: may an AI system process the data files? "
                            "(STANDARD.md §8)")
    elif ai in ("local_only", "not_allowed") and not terms.get("ai_data_note"):
        result.report("C9", f"terms.ai_data_processing is {ai} with no ai_data_note saying what the terms require")
    tracked = tracked_files(repo.root)
    if tracked is None:
        result.skip("C9", "tracked files: not run, because this isn't a git repository")
        return
    problems = []
    for s in repo.sources.get("sources", []):
        path = s.get("path")
        if path and s["redistribution"] != "ship" and any(t == path or t.startswith(path.rstrip("/") + "/")
                                                          for t in tracked):
            problems.append(f"{path} is {s['redistribution']} but tracked in git")
    if terms.get("metadata") != "ship" and any(t.startswith("metadata/") for t in tracked):
        problems.append(f"metadata is tracked in git, but terms.metadata is {terms.get('metadata')}")
    if has_remote(repo.root):
        for p in problems:
            result.fail("C9", p)
    else:
        for p in problems:
            result.report("C9", f"{p} (no git remote, so not published; this fails once a remote is added)")


def check_extensions(repo, result):
    """C10: every extension key is listed in EXTENSIONS.md."""
    path = repo.root / "EXTENSIONS.md"
    doc = path.read_text() if path.exists() else ""
    keys = {f"{ns}.{k}" for r in repo.records for ns, d in r.get("extensions", {}).items() for k in d}
    if not keys:
        result.skip("C10", "not run, because no record has extensions")
    for key in sorted(keys):
        if f"`{key}`" not in doc:
            result.fail("C10", f"extension {key} isn't listed in EXTENSIONS.md")


def normalized(text):
    """Text with blockquote markers and runs of whitespace removed, so a wrapped or quoted
    notice still matches."""
    return " ".join(word for line in text.splitlines() for word in line.lstrip().lstrip(">").split())


def section_text(markdown, word):
    """The text of the first `## ` section whose heading contains word (any case)."""
    out, inside = [], False
    for line in markdown.splitlines():
        if line.startswith("## "):
            if inside:
                break
            inside = word in line.lower()
        elif inside:
            out.append(line)
    return "\n".join(out)


def check_docs(repo, result):
    """C11: README has the required sections; CLAUDE.md exists."""
    readme = repo.root / "README.md"
    if not readme.exists():
        result.fail("C11", "no README.md")
    else:
        text = readme.read_text()
        headings = [line.lower() for line in text.splitlines() if line.startswith("## ")]
        for section in README_SECTIONS:
            if not any(section in h for h in headings):
                result.fail("C11", f"README.md has no section about '{section}'")
        notice = (repo.dataset.get("terms") or {}).get("notice")
        if notice and normalized(notice) not in normalized(section_text(text, "terms")):
            result.fail("C11", "README.md's terms section doesn't include terms.notice verbatim")
    if not (repo.root / "CLAUDE.md").exists():
        result.fail("C11", "no CLAUDE.md")


# ------------------------------------------------------------ data checks

PROCESSED = Path("data") / "processed"
MAX_LISTED = 5  # examples listed per message


def processed_name(dataset, release, table=None):
    """The common-format file for a release or table; the same name pdt.release writes."""
    return f"{dataset}-{release}" + (f"-{table}" if table else "") + ".parquet"


def listed(items):
    items = list(items)
    more = f", and {len(items) - MAX_LISTED} more" if len(items) > MAX_LISTED else ""
    return ", ".join(str(i) for i in items[:MAX_LISTED]) + more


def same_value(a, b):
    """A data cell and a metadata value are equal: numbers by value, anything else as text."""
    from .common_format import is_number
    if is_number(a) and is_number(b):
        return float(a) == float(b)
    return str(a) == str(b)


def load_data(repo, result):
    """{(release, table): (frame, records)} for the files that exist and match the current records.

    The records are the corrected ones (corrections.jsonl applied), as pdt.release
    splits the data with them: a code an inferred correction makes valid is in the
    value column, not the code column.
    """
    try:
        from . import data
    except ImportError as e:
        result.report("C3-C5, C12", f"skipped: {e}")
        return {}
    from .search import apply_corrections
    corrections_file = repo.root / "metadata" / "corrections.jsonl"
    corrections_sha = data.metadata_sha256(corrections_file) if corrections_file.exists() else None
    lists_file = repo.root / "metadata" / "code_lists.jsonl"
    lists_sha = data.metadata_sha256(lists_file) if lists_file.exists() else None
    frames, missing = {}, []
    for release, ts in repo.tables.items():
        for table, records in ts.items():
            name = processed_name(repo.dataset.get("id"), release, table)
            path = repo.root / PROCESSED / name
            if not path.exists():
                missing.append((release, table, name))
                continue
            from .release import records_sha256, split_sha256
            ident = data.identity_of(path)
            fixed = [apply_corrections(r, release, table, repo.corrections)[0] for r in records]
            if "split_sha256" in ident:
                # since v0.6.0, judged per variable: a label or note edit doesn't make the file stale (§2.1)
                stale = any(ident["split_sha256"].get(r["name"]) != split_sha256(r) for r in fixed)
            else:
                stale = ident.get("metadata_sha256") != records_sha256(repo.root, release, table) or \
                    ("corrections_sha256" in ident and ident["corrections_sha256"] != corrections_sha) or \
                    ("code_lists_sha256" in ident and ident["code_lists_sha256"] != lists_sha)
            if stale:
                result.report("C3-C5, C12", f"skipped {name}: built from other records, corrections or code lists; "
                                            "rebuild it (make data)")
                continue
            if ident.get("round_trip") != "verified":
                # pdt.release names a file only after its round trip passes (Task 58); without the
                # marker, it's from an older pdt or a run that stopped before the check finished.
                result.report("C3-C5, C12", f"skipped {name}: no record of a verified round trip; "
                                            "rebuild it (make data)")
                continue
            frames[(release, table)] = (LazyFrame(path), fixed)
    # A release without data files is one the repo doesn't build data for (pdt-gss builds only its
    # current release), so its data checks don't run: noted, not warned.
    by_release = {}
    for release, table, name in missing:
        by_release.setdefault(release, []).append(table)
    for release, tables in by_release.items():
        what = release + (f" ({', '.join(t for t in tables if t)})" if any(tables) else "")
        result.skip("C3-C5, C12", f"{what}: not run, because it has no data file in {PROCESSED}/ (make data)")
    return frames


class LazyFrame:
    """A common-format file that reads a column only when a check asks for it (Task 58: the full
    GSS as one frame is 75,699 rows by about 14,000 columns, more than the memory cap).

    Supports what the data checks use: `columns`, `in`, `len()`, frame[name] (a Series),
    frame[[names]] (a DataFrame), frame[boolean mask] (the same file, those rows) and
    duplicated(names). One open ParquetFile is reused, so its footer is parsed once.
    """

    CACHE = 8

    def __init__(self, path, mask=None, _file=None, _pandas=None):
        import pyarrow.parquet as pq
        self.path = path
        self._file = _file or pq.ParquetFile(path)
        self._names = self._file.schema_arrow.names
        self._mask = mask           # a numpy bool array over the file's rows, or None
        self._cache = {}
        self._pandas = _pandas if _pandas is not None else self._pandas_metadata()

    def _pandas_metadata(self):
        """The file's pandas metadata, parsed once, or None: (the rest, {column: its entry}, the attrs
        stored under PANDAS_ATTRS or None). A read gives to_pandas only the read columns' entries, and
        their token lists in attrs.

        Task 89: pyarrow attaches the whole file's metadata to every column read, and to_pandas parses
        it each time. For the full GSS (13,879 columns, 2 MB of it) that took 165 ms a column and made
        the data checks take 40 minutes; with only the columns read, under 10 ms."""
        import json
        stored = self._file.schema_arrow.metadata or {}
        if b"pandas" not in stored:
            return None
        meta = json.loads(stored[b"pandas"])
        if any(isinstance(i, str) for i in meta.get("index_columns") or []):
            return None             # an index stored as a column: keep the whole metadata
        entries = {c.get("field_name", c.get("name")): c for c in meta.get("columns", [])}
        attrs = json.loads(stored[b"PANDAS_ATTRS"]) if b"PANDAS_ATTRS" in stored else None
        return {k: v for k, v in meta.items() if k != "columns"}, entries, attrs

    @property
    def columns(self):
        import pandas as pd             # data checks only: metadata tools don't need pandas
        return pd.Index(self._names)

    def __contains__(self, name):
        return name in self._names

    def __len__(self):
        return self._file.metadata.num_rows if self._mask is None else int(self._mask.sum())

    @staticmethod
    def _these_tokens(attrs, names):
        """attrs with pdt_tokens cut to the named columns."""
        if not isinstance(attrs, dict) or not isinstance(attrs.get("pdt_tokens"), dict):
            return attrs
        tokens = attrs["pdt_tokens"]
        return dict(attrs, pdt_tokens={n: tokens[n] for n in names if n in tokens})

    def _table(self, names):
        """The arrow table to_pandas converts: the columns, with only their pandas metadata."""
        import json
        table = self._file.read(columns=list(names))
        if self._pandas:
            rest, entries, attrs = self._pandas
            cols = table.column_names
            meta = dict(rest, columns=[entries[n] for n in cols if n in entries])
            if "attributes" in rest:
                meta["attributes"] = self._these_tokens(rest["attributes"], cols)
            new = {**table.schema.metadata, b"pandas": json.dumps(meta).encode()}
            if attrs is not None:
                new[b"PANDAS_ATTRS"] = json.dumps(self._these_tokens(attrs, cols)).encode()
            table = table.replace_schema_metadata(new)
        return table

    def _read(self, names):
        frame = self._table(names).to_pandas()
        if self._mask is not None:
            frame = frame[self._mask].reset_index(drop=True)
        return frame

    def __getitem__(self, key):
        import numpy as np
        import pandas as pd
        if isinstance(key, str):
            if key not in self._cache:
                if len(self._cache) >= self.CACHE:
                    self._cache.pop(next(iter(self._cache)))
                self._cache[key] = self._read([key])[key]
            return self._cache[key]
        if isinstance(key, (list, tuple, pd.Index)):
            return self._read(key)
        if hasattr(key, "fillna"):
            key = key.fillna(False)                 # a nullable comparison: missing isn't selected
        mask = np.asarray(key, dtype=bool)          # a boolean Series over this frame's rows
        if self._mask is not None:
            full = self._mask.copy()
            full[full] = mask
            mask = full
        return LazyFrame(self.path, mask, self._file, self._pandas)

    def duplicated(self, names):
        return self._read(names).duplicated()


def value_columns(frame):
    from .common_format import CODE_SUFFIX, ROW
    return [c for c in frame.columns if c != ROW and not c.endswith(CODE_SUFFIX)]


def check_coverage(name, frame, records, result, replicates=()):
    """C3: every record has a column and every column a record (in the repo's data file, which
    holds the variables it has records for). A column that `design.replicates` names for this
    table needs no record (STANDARD.md §2.1)."""
    names, columns = [r["name"] for r in records], value_columns(frame)
    if missing := [n for n in names if n not in columns]:
        result.fail("C3", f"{name}: records without a column: {listed(missing)}")
    if extra := [c for c in columns if c not in names and c not in set(replicates)]:
        result.fail("C3", f"{name}: columns without a record: {listed(extra)}")


def replicate_names(repo, release, table, columns):
    """The columns of (release, table) that its effective design.replicates names: those of the
    design's replicates when they're in this table (replicates.table is this table, or unset)."""
    from .design import effective_design, replicate_columns, replicate_sets
    out = []
    for _, d in replicate_sets(effective_design(repo.dataset, release, table)):
        rep_table, names = replicate_columns(d, columns)
        out += [n for n in names if rep_table in (None, table) and n not in out]
    return out


def check_codes(name, frame, records, result):
    """C4: every code in a code column is in the record's values. Valid values of a categorical
    variable that aren't listed (and aren't in valid_range) are reported."""
    from .common_format import CODE_SUFFIX, code_text
    for r in records:
        documented = {code_text(v["code"]) for v in r.get("values", [])}
        col = r["name"] + CODE_SUFFIX
        if col in frame:
            counts = frame[col].dropna().value_counts()
            if bad := [f"{c} ({n:,} rows)" for c, n in counts.items() if c not in documented]:
                result.fail("C4", f"{name}/{r['name']}: codes not in values: {listed(bad)}")
        valid = [v["code"] for v in r.get("values", []) if v["kind"] == "valid"]
        if r.get("measure") in ("categorical", "ordinal") and valid and r["name"] in frame:
            from .ranges import in_valid_range
            seen = frame[r["name"]].dropna().unique()
            extra = [x for x in seen if not any(same_value(x, v) for v in valid)
                     and not in_valid_range(r, x)]
            if extra:
                result.report("C4", f"{name}/{r['name']}: valid values not listed in values: "
                                    f"{listed(sorted(code_text(x) for x in extra))}")


def check_availability(name, frame, records, wave_column, result, data_waves=None, data_rows=None):
    """C5 (warns): the waves in each record's availability are the waves with non-missing values.

    With data_waves (the file holds only those waves; STANDARD.md §2.1), availability is
    checked only for them. With data_rows (the file holds only some rows of each wave, such
    as some countries), a wave in availability with no values in the kept rows isn't a
    warning, since the other rows may have them; it's reported as a note.
    """
    def kept(availability):
        waves = {str(a["wave"]) for a in availability}
        return waves if data_waves is None else waves & data_waves
    declared_all = {w for r in records for w in kept(r.get("availability", []))}
    if wave_column in frame:
        from .common_format import code_text
        waves = frame[wave_column].map(lambda w: None if w is None or w != w else code_text(w))
    elif len(declared_all) == 1:
        waves = None  # one wave per file: the release (NSFG cycle, FARS data year)
    else:
        if declared_all:
            result.report("C5", f"{name}: skipped, no wave column ({wave_column}) and several waves declared")
        return
    for r in records:
        if not r.get("availability") or r["name"] not in frame:
            continue
        has = frame[r["name"]].notna()
        in_data = set(waves[has].dropna()) if waves is not None else (declared_all if has.any() else set())
        declared = kept(r["availability"])
        if empty := sorted(declared - in_data):
            if data_rows:
                result.report("C5", f"{name}/{r['name']}: waves in availability with no non-missing values in "
                                    f"the rows kept ({data_rows['column']} in data_rows): {listed(empty)}")
            else:
                result.report("C5", f"warning: {name}/{r['name']}: waves in availability with no non-missing "
                                    f"values: {listed(empty)}")
        if undeclared := sorted(in_data - declared):
            result.report("C5", f"warning: {name}/{r['name']}: waves with non-missing values not in "
                                f"availability: {listed(undeclared)}")


def has_counts(record):
    """Whether a record carries counts to compare with the data: values[].n or availability[].n."""
    return (any("n" in v or "counts" in v for v in record.get("values", []))
            or any("n" in a for a in record.get("availability", [])))


def code_counts(frame, record, waves=None):
    """{code text: rows} for a record's codes in the data: valid codes from the value column,
    the others (missing, unresolved) from the code column, as data.split puts them. With waves
    (a series of wave texts aligned with frame), {(wave, code text): rows}."""
    from .common_format import CODE_SUFFIX, code_text, is_number
    counts = {}
    for col, valid in ((record["name"], True), (record["name"] + CODE_SUFFIX, False)):
        if col not in frame:
            continue
        cells = frame[col].dropna()
        if waves is None:
            groups = cells.value_counts().items()
        else:
            groups = (((w, c), n) for (w, c), n in
                      cells.groupby(waves[cells.index], observed=True).value_counts().items())
        for key, n in groups:
            wave, cell = key if waves is not None else (None, key)
            text = code_text(cell) if valid and is_number(cell) else str(cell)
            k = text if waves is None else (wave, text)
            counts[k] = counts.get(k, 0) + int(n)
    return counts


QUALIFIERS = {"form", "sample", "mode", "phase", "geography"}   # availability entries for part of a wave


def check_counts(name, frame, records, wave_column, result, data_waves=None, data_rows=None):
    """C5 counts (warns): the counts a record carries against the data. values[].n is the
    publisher's count of cases with that code in the release, and values[].counts its count in
    each wave (n is their sum, so it's compared with the rows in those waves only); availability[].n
    is the number of non-missing responses in that wave. Counts by wave need the wave column.

    A file that holds only some rows (data_rows) can't be compared with either. One that holds
    only some waves (data_waves) can't be compared with values[].n, which counts the whole
    release, but its kept waves are compared with values[].counts and availability[].n. An availability entry for
    part of a wave (a form, sample, mode, phase or geography) isn't compared: the file doesn't say
    which rows each covers.
    """
    from .common_format import code_text
    counted = [r for r in records if has_counts(r) and r["name"] in frame]
    if not counted:
        return
    if data_rows:
        result.skip("C5", f"{name}: counts not run, because the file holds only some rows "
                          f"({data_rows['column']} in data_rows)")
        return
    if data_waves is not None:
        result.skip("C5", f"{name}: code totals (values[].n) not run, because the file holds only some waves "
                          f"(data_waves); counts by wave (values[].counts, availability) are compared for those waves")
    waves = None
    if wave_column in frame:
        waves = frame[wave_column].map(lambda w: None if w is None or w != w else code_text(w))
    qualified = 0
    for r in counted:
        values = r.get("values", [])
        has_by_wave = waves is not None and any("counts" in v for v in values)
        by_wave = code_counts(frame, r, waves) if has_by_wave else {}
        if data_waves is None and any("n" in v for v in values):
            got = code_counts(frame, r)

            def total(v):
                """Rows with the code: in the waves its counts list, when it has counts (NLSY97's
                CV_AGE_INT_DATE 29 is a top code only in 2008, an ordinary age in other years)."""
                if "counts" in v and waves is not None:
                    return sum(by_wave.get((str(c["wave"]), code_text(v["code"])), 0) for c in v["counts"])
                return got.get(code_text(v["code"]), 0)
            off = [f"{code_text(v['code'])} ({v.get('label', '')}): codebook {v['n']:,}, data {total(v):,}"
                   for v in values if "n" in v and total(v) != v["n"]]
            if off:
                result.report("C5", f"warning: {name}/{r['name']}: code counts differ from the data: {listed(off)}")
        if has_by_wave:
            got = by_wave
            off = [f"{code_text(v['code'])} ({v.get('label', '')}) in {c['wave']}: codebook {c['n']:,}, data "
                   f"{got.get((str(c['wave']), code_text(v['code'])), 0):,}"
                   for v in values for c in v.get("counts", [])
                   if (data_waves is None or str(c["wave"]) in data_waves)
                   and got.get((str(c["wave"]), code_text(v["code"])), 0) != c["n"]]
            if off:
                result.report("C5", f"warning: {name}/{r['name']}: code counts by wave differ from the data: "
                                    f"{listed(off)}")
        avail = [a for a in r.get("availability", []) if "n" in a and not (QUALIFIERS & set(a))]
        qualified += sum("n" in a and bool(QUALIFIERS & set(a)) for a in r.get("availability", []))
        if not avail:
            continue
        has = frame[r["name"]].notna()
        if waves is not None:
            in_data = waves[has].value_counts()
            got = {str(w): int(n) for w, n in in_data.items()}
        else:
            declared = {str(a["wave"]) for a in r.get("availability", [])}
            if len(declared) != 1:
                continue        # several waves and no wave column: C5 already says it's skipped
            got = {next(iter(declared)): int(has.sum())}
        off = [f"{a['wave']}: availability {a['n']:,}, data {got.get(str(a['wave']), 0):,}" for a in avail
               if (data_waves is None or str(a["wave"]) in data_waves) and got.get(str(a["wave"]), 0) != a["n"]]
        if off:
            result.report("C5", f"warning: {name}/{r['name']}: non-missing counts differ from the data: {listed(off)}")
    if qualified:
        result.skip("C5", f"{name}: {qualified:,} availability counts by {'/'.join(sorted(QUALIFIERS))} not run, "
                          "because the data file doesn't say which rows each qualifier covers")


def check_keys_in_data(release, tables, frames, result):
    """C12: each table's key is unique and non-blank; each reference finds its target, for the
    rows its `when` selects."""
    for t in tables:
        if (release, t["id"]) not in frames:
            continue
        frame, _ = frames[(release, t["id"])]
        name = f"{release}/{t['id']}"
        key = t.get("key", [])
        if key:
            if absent := [c for c in key if c not in frame]:
                result.report("C12", f"{name}: skipped key, columns not in the data file: {listed(absent)}")
            else:
                if blank := int(frame[key].isna().any(axis=1).sum()):
                    result.fail("C12", f"{name}: {blank:,} rows with a blank key ({', '.join(key)})")
                if dupes := int(frame.duplicated(key).sum()):
                    result.fail("C12", f"{name}: {dupes:,} duplicate keys ({', '.join(key)})")
        for ref in t.get("references", []):
            if ref.get("dataset") or ref.get("release", release) != release:
                result.skip("C12", f"{name} -> {ref['table']}: not run, because the target is in another "
                                   + ("dataset" if ref.get("dataset") else "release"))
                continue
            if (release, ref["table"]) not in frames:
                result.report("C12", f"{name} -> {ref['table']}: skipped, no data file for {ref['table']}")
                continue
            target, _ = frames[(release, ref["table"])]
            cols, when = ref["columns"], ref.get("when")
            tcols = ref.get("target_columns", cols)   # the target's names, when they differ (CPS FH_SEQ -> H_SEQ)
            needed = cols + ([when["column"]] if when else [])
            if absent := [c for c in needed if c not in frame] + [c for c in tcols if c not in target]:
                result.report("C12", f"{name} -> {ref['table']}: skipped, columns not in the data: {listed(absent)}")
                continue
            rows = frame
            if when:
                rows = frame[frame[when["column"]].map(lambda x: any(same_value(x, v) for v in when["in"]))]
            have = set(map(tuple, target[tcols].dropna().astype(object).itertuples(index=False)))
            unmatched = sum(tuple(k) not in have for k in rows[cols].astype(object).itertuples(index=False))
            if unmatched:
                cond = f" when {when['column']} in {when['in']}" if when else ""
                result.fail("C12", f"{name} ({', '.join(cols)}) -> {ref['table']}{cond}: "
                                   f"{unmatched:,} of {len(rows):,} rows without a match")


def data_rows(repo, release, table):
    """The rows a release's (or table's) data file keeps, {column, in}, or None for all.

    A table's setting overrides its release's, which overrides the dataset's (STANDARD.md §2.1).
    """
    r = next((r for r in repo.dataset.get("releases", []) if r["id"] == release), {})
    t = next((t for t in r.get("tables") or [] if t["id"] == table), {})
    return t.get("data_rows") or r.get("data_rows") or repo.dataset.get("data_rows")


def check_rows(name, frame, rows, result):
    """C3 with data_rows: the file holds only the rows it says it keeps."""
    from .common_format import code_text
    col = rows["column"]
    if col not in frame:
        result.skip("C3", f"{name}: data_rows names {col}, which isn't in the data file; rows not checked")
        return
    keep = {code_text(v) if not isinstance(v, str) else v for v in rows["in"]}
    cells = frame[col].map(lambda v: None if v is None or v != v else (v if isinstance(v, str) else code_text(v)))
    if outside := int((~cells.isin(keep)).sum()):
        result.fail("C3", f"{name}: {outside:,} rows with {col} outside data_rows {listed(sorted(keep))}")
    if absent := sorted(keep - set(cells.dropna())):
        result.report("C3", f"{name}: data_rows keeps {col} {listed(absent)}, but the file has no such rows")


def data_waves(repo, release, table):
    """The waves a release's (or table's) data file holds, as text, or None for all."""
    r = next((r for r in repo.dataset.get("releases", []) if r["id"] == release), {})
    t = next((t for t in r.get("tables") or [] if t["id"] == table), {})
    waves = t.get("data_waves") or r.get("data_waves")
    return {str(w) for w in waves} if waves else None


def check_data(repo, result):
    """C3, C4, C5 and C12, on the common-format files in data/processed/."""
    if not any(r.get("availability") for r in repo.records):
        result.skip("C5", "not run, because no record has availability")
    if not any(t.get("key") or t.get("references") for r in repo.dataset.get("releases", [])
               for t in r.get("tables") or []):
        result.skip("C12", "not run, because no table declares a key or references")
    frames = load_data(repo, result)
    if frames and not any(has_counts(r) for _, records in frames.values() for r in records):
        result.skip("C5", "counts not run, because there are no codebook counts (values[].n, availability[].n)")
    wave_column = ((repo.dataset.get("dimensions") or {}).get("wave") or {}).get("column")
    for (release, table), (frame, records) in frames.items():
        name = release + (f"/{table}" if table else "")
        check_coverage(name, frame, records, result,
                       replicate_names(repo, release, table, value_columns(frame)))
        check_codes(name, frame, records, result)
        check_derived_data(name, frame, records, result)
        rows = data_rows(repo, release, table)
        if rows:
            check_rows(name, frame, rows, result)
        check_availability(name, frame, records, wave_column, result, data_waves(repo, release, table), rows)
        check_counts(name, frame, records, wave_column, result, data_waves(repo, release, table), rows)
    for r in repo.dataset.get("releases", []):
        check_keys_in_data(r["id"], r.get("tables") or [], frames, result)
    check_design_joins(repo, frames, result)
    check_links_in_data(repo, frames, result)


C14_SAME = {"same_item", "labels_changed", "renamed"}       # links that say the values mean the same
C14_ROLES = ("identifier", "weight", "design")              # renumbered legitimately (NHIS PSTRAT), skipped
C14_SHOWN = 10
C14_DISTINCT = 60          # more distinct values than this: compared only if the records say it's coded
C14_MAX = 5000             # more than this on either side: not compared
C14_SHARE = 0.5            # a same_item link whose values in common are less than this share of either side warns


def _c14_value(x):
    """A value as C14 compares it: every kind of null alike, numbers by value (Int64 1 is Float64 1.0), text as text
    (review 6)."""
    import pandas as pd
    if x is None or (not isinstance(x, str) and pd.isna(x)):
        return (0, None)
    if isinstance(x, str) and re.fullmatch(r"\s*-?\d+\s*", x):
        return (1, float(int(x)))           # '09' in one release, 9 in the next (Pulse week55 EST_ST)
    return (2, x) if isinstance(x, str) else (1, float(x))


def _distinct(frame, name):
    return {_c14_value(x) for x in frame[name].dropna().unique().tolist()}


def _c14_skip(ra, rb, rels, note):
    """Why C14 doesn't compare two linked records, or None: identifiers and weights, continuous variables, and
    design variables unless the link is same_item with no note (the same skips for every C14 comparison)."""
    if "continuous" in (ra.get("measure"), rb.get("measure")):
        return "continuous"
    roles = {ra.get("role"), rb.get("role")}
    if roles & {"identifier", "weight"}:
        return "identifier or weight"
    if _free_text(ra) or _free_text(rb):
        return "free text"
    if "design" in roles and not (set(rels) == {"same_item"} and not note):
        return "design"
    return None


def _free_text(r):
    """Text answers with no labeled valid codes, such as HINTS's "other, specify" (CaOther_OS): a few answers
    each release, which share few values by nature."""
    return (r.get("storage_type") == "string" and r.get("measure") not in ("categorical", "ordinal")
            and not any(v.get("kind") == "valid" and v.get("label") for v in r.get("values") or []))


def check_links_in_data(repo, frames, result):
    """C14, warnings only (alpha round 2, §2.7): a link checked against the data.

    - A same_item, labels_changed or renamed link whose two variables have no value in common in the data
      (green 2: a design variable that changed every value passes a documentation-only rule). Identifiers,
      weights and design variables are skipped, since publishers renumber them, unless the link is same_item
      with no note. Only coded variables are compared: at most C14_DISTINCT values on each side, or categorical,
      ordinal or with labeled codes (BRFSS _STSTR); a variable holding one value per release is skipped.
    - A same_item or renamed link whose values in common are less than half of either side's (C14_SHARE): codes
      redefined under the link (BRFSS _STSTR 2012 -> 2013).
    - For a cumulative release that supersedes another, each linked variable's values in the shared waves,
      wave by wave (orange 5 and 9: pdt-yrbss's same_answers, as a check).
    - Labels blanked: the same name and codes in consecutive releases, labeled in the first, blank in the second
      (orange 8). This part reads only the records."""
    recs = {(rel, tab, r["name"]): r for (rel, tab), (_, records) in frames.items() for r in records}
    disjoint, few, compared = [], [], 0
    for link in repo.links:
        a = (link["from"].get("release"), link["from"].get("table"), link["from"]["name"])
        b = (link["to"].get("release"), link["to"].get("table"), link["to"]["name"])
        rels = set(link.get("relations") or [])
        if a[0] == b[0] or not rels or not rels <= C14_SAME or a not in recs or b not in recs:
            continue
        if _c14_skip(recs[a], recs[b], rels, link.get("note")):
            continue        # amounts and dates move (CPS FPOVCUT), ids have no values to share, strata are renumbered
        fa, fb = frames[(a[0], a[1])][0], frames[(b[0], b[1])][0]
        if a[2] not in fa or b[2] not in fb:
            continue
        va, vb = _distinct(fa, a[2]), _distinct(fb, b[2])
        if len(va) == 1 and len(vb) == 1:
            continue        # one value in each release labels the release (NHIS SRVY_YR): a different one is expected
        coded = lambda r: r.get("measure") in ("categorical", "ordinal") or any(
            v.get("kind") == "valid" and v.get("label") for v in r.get("values") or [])
        many = len(va) > C14_DISTINCT or len(vb) > C14_DISTINCT
        if many and not (coded(recs[a]) and coded(recs[b])):
            continue        # amounts, dates, ids and free text (CPS FPOVCUT, HINTS's "other, specify") move each release
        if len(va) > C14_MAX or len(vb) > C14_MAX:
            continue
        compared += 1
        shared = len(va & vb)
        if va and vb and not shared:
            disjoint.append(f"{a[0]} {a[2]} -> {b[0]} {b[2]} ({', '.join(sorted(rels))})")
        elif va and vb and rels <= {"same_item", "renamed"} and min(shared / len(va), shared / len(vb)) < C14_SHARE:
            # a redefinition under a same_item link (BRFSS _STSTR 2012 -> 2013: _STATE x 1000 + 3 digits, then
            # _STATE x 10000 + 4 digits; 24 codes in common of about 1,100 and 1,300)
            few.append(f"{a[0]} {a[2]} -> {b[0]} {b[2]} ({shared:,} values in common, of {len(va):,} and {len(vb):,})")
    if compared:
        result.report("C14", f"{compared} links compared in the data; {len(disjoint)} with no value in common, "
                             f"{len(few)} same_item links with few")
    if few:
        result.report("C14", "warning: same_item links whose two variables have less than half their values in common "
                              "(redefined codes?): " + "; ".join(few[:C14_SHOWN])
                      + (f"; and {len(few) - C14_SHOWN} more" if len(few) > C14_SHOWN else ""))
    if disjoint:
        result.report("C14", "warning: links whose two variables share no value in the data (check the link, or "
                              "whether the values were recoded): " + "; ".join(disjoint[:C14_SHOWN])
                      + (f"; and {len(disjoint) - C14_SHOWN} more" if len(disjoint) > C14_SHOWN else ""))

    wave_column = ((repo.dataset.get("dimensions") or {}).get("wave") or {}).get("column")
    for r in repo.dataset.get("releases", []):
        old = r.get("supersedes")
        if not old or not wave_column:
            continue
        for (rel, tab), (fb, _) in frames.items():
            if rel != r["id"] or (old, tab) not in frames:
                continue
            fa = frames[(old, tab)][0]
            if wave_column not in fa or wave_column not in fb:
                continue
            shared = sorted(set(fa[wave_column].dropna().unique().tolist()) & set(fb[wave_column].dropna().unique().tolist()))
            if not shared:
                continue
            wa, wb = fa[wave_column].isin(shared), fb[wave_column].isin(shared)
            same, differ = 0, []
            for link in repo.links:
                a = (link["from"].get("release"), link["from"].get("table"), link["from"]["name"])
                b = (link["to"].get("release"), link["to"].get("table"), link["to"]["name"])
                if (a[0], b[0]) != (old, rel) or a[1] != tab or b[1] != tab or a[2] not in fa or b[2] not in fb:
                    continue
                if a[2] == wave_column or (a in recs and b in recs and _c14_skip(
                        recs[a], recs[b], link.get("relations") or [], link.get("note"))):
                    continue        # review 5: the same skips as the link check (pdt-yrbss's `record`, an identifier)
                counts = []
                for frame, name, rows in ((fa, a[2], wa), (fb, b[2], wb)):
                    sub = frame[[wave_column, name]][rows.to_numpy()]
                    tally = {}
                    for (w, v), n in sub.value_counts(dropna=False).items():
                        k = (_c14_value(w), _c14_value(v))
                        tally[k] = tally.get(k, 0) + n
                    counts.append(sorted(tally.items(), key=repr))
                if counts[0] == counts[1]:
                    same += 1
                else:
                    differ.append(f"{a[2]} -> {b[2]}")
            if same or differ:
                result.report("C14", f"{old} -> {rel}" + (f" ({tab})" if tab else "") + f": in the {len(shared)} "
                                     f"shared {wave_column} values, {same} linked variables have the same values")
            if differ:
                result.report("C14", f"warning: {old} -> {rel}: values differ in the shared {wave_column} values for "
                                     + ", ".join(differ[:C14_SHOWN])
                                     + (f", and {len(differ) - C14_SHOWN} more" if len(differ) > C14_SHOWN else ""))
    check_blank_labels(repo, result)


def check_blank_labels(repo, result):
    """C14 (records): the same name and codes in consecutive releases, labeled before and blank after."""
    from .views import release_order
    order = release_order(repo.dataset)
    plausible = {(m.get("release"), m.get("table"), m["name"]) for g in repo.groups
                 if g.get("kind") == "plausible_values" for m in g.get("members", [])}
    blank = []
    for x, y in zip(order, order[1:]):
        for tab, rs in repo.tables.get(y, {}).items():
            before = {r["name"].upper(): r for r in repo.tables.get(x, {}).get(tab, [])}
            for r in rs:
                p = before.get(r["name"].upper())
                if not p or not r.get("values") or not p.get("values"):
                    continue
                if any(x.get("role") in ("identifier", "weight") or x.get("measure") == "continuous"
                       for x in (p, r)) or (y, tab, r["name"]) in plausible:
                    continue        # no labels expected (PISA's ids, weights and plausible values)
                if sorted(str(v["code"]) for v in p["values"]) != sorted(str(v["code"]) for v in r["values"]):
                    continue
                if any(v.get("label") for v in p["values"]) and not any(v.get("label") for v in r["values"]):
                    blank.append(f"{y}/{tab + '/' if tab else ''}{r['name']}")
    if blank:
        result.report("C14", f"warning: {len(blank)} variables have the same codes as the release before but no "
                             "value labels (blanked in the new documentation, or not parsed): "
                             + ", ".join(blank[:C14_SHOWN]) + (f", and {len(blank) - C14_SHOWN} more"
                                                               if len(blank) > C14_SHOWN else ""))


VIEWS = [("agent/", "agent/manifest.json"), ("docs/", "docs/manifest.json"),
         ("export/data-dict/", "export/data-dict/manifest.json"),
         ("export/daaf/", "export/daaf/manifest.json")]
# Views made only on request (`pdt export daaf`), checked only where they exist, with the
# command that remakes them and their own generator hash.
ON_REQUEST = {"export/daaf/": "pdt export daaf"}


def view_files(manifest):
    """The files a view's manifest lists, relative to the view's directory."""
    if "files" in manifest:
        return manifest["files"]
    return ([f["path"] for s in manifest.get("shards", []) for f in s["files"]] + ["index.md", "SKILL.md"]
            + [f["path"] for f in manifest.get("across_releases", [])])


def docs_ignored(root):
    """Whether docs/ is git-ignored: by git when the repo is a git checkout, else from .gitignore."""
    root = Path(root)
    try:
        done = subprocess.run(["git", "-C", str(root), "check-ignore", "-q", "docs/"],
                              capture_output=True, timeout=10)
        if done.returncode in (0, 1):
            return done.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        pass
    gitignore = root / ".gitignore"
    if not gitignore.exists():
        return False
    return any(line.strip().strip("/") == "docs" for line in gitignore.read_text().splitlines())


def check_views(repo, result):
    """C8: agent/ and export/, and docs/ wherever it exists, were generated from the current records.

    docs/ may be left out of git and built for GitHub Pages instead (STANDARD.md §2, "Large
    views"), so a missing docs/ isn't a failure; the report says whether it's in .gitignore.

    Each generator writes a manifest with the library version and a SHA-256 of
    dataset.yaml and everything under metadata/ (pdt.views.inputs_hash). A view is
    current when that hash matches the records now and every file it lists exists.
    A different library version is reported, not failed: regenerating after a toolkit
    upgrade is step 2 of STANDARD.md §2.4.
    """
    from . import __version__
    from .views import generator_hash, inputs_hash
    current = inputs_hash(repo.root)
    generator = generator_hash()
    ignored = docs_ignored(repo.root)
    for directory, manifest_path in VIEWS:
        path = repo.root / manifest_path
        rerun, expected = "run `make views`", generator
        if directory in ON_REQUEST:
            if not path.exists():
                result.skip("C8", f"{directory}: not run, because it isn't exported here "
                                  f"(made on request: `{ON_REQUEST[directory]}`)")
                continue
            from .daaf import generator_hash as daaf_generator_hash
            expected = daaf_generator_hash()
            rerun = f"run `{ON_REQUEST[directory]}`"
        if directory == "docs/":
            if ignored:
                (result.report if (repo.root / "docs").exists() else result.skip)(
                    "C8", "docs/ is in .gitignore: built for GitHub Pages, not committed"
                    + ("" if (repo.root / "docs").exists() else "; not built here, so not checked"))
            if not (repo.root / "docs").exists():
                if not ignored:
                    result.skip("C8", "docs/ doesn't exist here, so it isn't checked")
                continue
        if not path.exists():
            result.fail("C8", f"{directory} hasn't been generated; run `make views`")
            continue
        manifest = json.loads(path.read_text())
        if manifest.get("inputs_sha256") != current:
            result.fail("C8", f"{directory} is out of date with the records (dataset.yaml or metadata/ "
                              "changed since it was generated); " + rerun)
        elif manifest.get("generator_sha256") != expected:
            result.fail("C8", f"{directory} was generated by other code than this library's views "
                              "(pdt.views.GENERATOR_MODULES changed since); " + rerun)
        base = path.parent
        gone = [f for f in view_files(manifest) if not (base / f).exists()]
        if gone:
            result.fail("C8", f"{directory} is missing {len(gone)} generated file(s), e.g. {gone[0]}; " + rerun)
        if manifest.get("pdt_version") != __version__:
            result.report("C8", f"{directory} was generated by pdt {manifest.get('pdt_version')}; "
                                f"this is {__version__}")


CHECKS = [check_schemas, check_references, check_code_lists, check_code_of, check_replicate_tables, check_design_tables, check_panel,
          check_provenance, check_corrections, check_declared,
          check_terms, check_extensions, check_docs, check_data, check_views]


def run(root, views=True):
    """Run every check on the repo at root; return a Result.

    views=False skips C8, for tests of the other checks on repos without generated views.
    """
    result = Result()
    repo = Repo.load(root)
    for check in CHECKS:
        if check is check_views and not views:
            result.not_run.append("C8: not run, because the caller asked for no view checks (views=False)")
            continue
        check(repo, result)
    return result
