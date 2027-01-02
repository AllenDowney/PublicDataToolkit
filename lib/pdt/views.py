"""Generate the LLM-facing view of a dataset repo, `agent/` (STANDARD.md §7).

    agent/index.md          what the dataset is, how the shards are organized, a table of shards
    agent/SKILL.md          how an agent should use the shards and label its answers
    agent/manifest.json     library version, input hash and every file written, for code
    agent/shards/<kind>/<slug>.jsonl   one record per line, corrections applied
    agent/shards/<kind>/<slug>.txt     one line per variable, for reading

Every shard is the result of a search filter (search.py), so it carries the filter and
the completeness label the search assigns. The first line of each JSONL shard is
{"shard": {...}} with that information; the .txt form has it in `#` header lines.

Shards are split into parts when one would exceed about MAX_TOKENS tokens, estimated
as characters / 4.
"""

import hashlib
import json
import re
import shutil
from pathlib import Path

from . import __version__
from .terms import ai_data_full
from .check import Repo
from .search import Index, search

MAX_TOKENS = 20_000
CHARS_PER_TOKEN = 4
QUESTION_CHARS = 200

KIND_TITLES = {
    "table": "By release and table",
    "group": "By group",
    "scale": "By scale signature",
    "subject": "By publisher subject",
    "topic": "By annotation (approximate)",
}


# The modules whose code shapes the generated views. A change to any of them can change agent/,
# docs/ or export/ while the inputs stay the same, so each manifest records their hash and
# pdt check (C8) compares it (STANDARD.md §7).
GENERATOR_MODULES = ("views.py", "site.py", "sitecommon.py", "sitemodel.py", "site_home.py", "site_about.py", "site_using.py",
                     "site_release.py", "site_variable.py", "site_changes.py", "export.py", "chains.py",
                     "ranges.py", "search.py", "compare.py", "diff.py", "vocab.py", "using.py", "lineages.py",
                     "derive.py", "universe.py", "design.py", "names.py", "declared.py")


def generator_hash():
    """SHA-256 over the source of the modules that generate the views (GENERATOR_MODULES)."""
    here = Path(__file__).resolve().parent
    h = hashlib.sha256()
    for name in GENERATOR_MODULES:
        path = here / name
        if path.exists():
            h.update(name.encode() + b"\0" + path.read_bytes() + b"\0")
    return h.hexdigest()


# A dataset repo's own advice for agents, copied into agent/SKILL.md under "About this dataset":
# how the publisher's data work (NLSY97: answers spread across rounds), not analysis choices.
AGENT_NOTES = "AGENT_NOTES.md"


def inputs_hash(root):
    """SHA-256 over dataset.yaml, AGENT_NOTES.md when there is one, and everything under metadata/."""
    root = Path(root)
    h = hashlib.sha256()
    notes = [root / AGENT_NOTES] if (root / AGENT_NOTES).exists() else []
    paths = [root / "dataset.yaml"] + notes + sorted(p for p in (root / "metadata").rglob("*") if p.is_file())
    for p in paths:
        h.update(str(p.relative_to(root)).encode() + b"\0")
        h.update(p.read_bytes() + b"\0")
    return h.hexdigest()


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-") or "x"


def tokens(text):
    return -(-len(text) // CHARS_PER_TOKEN)


# ---------------------------------------------------------------- shard specs

STATUS_ORDER = {"withdrawn": 0, "superseded": 1, "current": 2}


def natural(text):
    """A sort key that orders digit runs as numbers: 2017 < 2024, 7224r3 < 7224r3a, r2 < r10."""
    return [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in re.split(r"(\d+)", str(text)) if p]


def release_order(dataset):
    """Release ids oldest first: withdrawn and superseded before current, then by id in natural order.

    When every release is a wave listed in `dimensions.wave.values`, that list gives the order
    (Household Pulse: week01-week63, then cycle01-cycle09, which natural order would put first)."""
    releases = dataset.get("releases", [])
    waves = [str(w) for w in ((dataset.get("dimensions") or {}).get("wave") or {}).get("values") or []]
    pos = {w: i for i, w in enumerate(waves)}
    if releases and all(r["id"] in pos for r in releases):
        ranked = sorted(releases, key=lambda r: (STATUS_ORDER.get(r.get("status"), 3), pos[r["id"]]))
    else:
        ranked = sorted(releases, key=lambda r: (STATUS_ORDER.get(r.get("status"), 3), natural(r["id"])))
    return [r["id"] for r in ranked]


def default_scope(dataset):
    """The releases that cross-cutting shards cover: the current ones, when a repo has several."""
    releases = dataset.get("releases", [])
    if len(releases) < 2:
        return None
    current = [r["id"] for r in releases if r.get("status") == "current"]
    return current or None


RELEASE_SHARDS = 12   # more releases than this: table shards across releases (`pdt views --release-shards`)


def shard_specs(repo, index, per_release=True):
    """Every shard to write: [(kind, slug, title, basis, filter)].

    Release and table shards cover each release (unless per_release is False: then the table
    shards across releases replace them; `lineage_shards`). Group, subject, scale and topic
    shards cover the current release(s) when the repo has several, so a variable appears once.
    """
    specs = []
    scope = default_scope(repo.dataset)
    scoped = (lambda f: {"release": scope if len(scope) > 1 else scope[0], **f}) if scope else (lambda f: f)
    note = f" in the current release ({', '.join(scope)})" if scope else ""
    for r in repo.dataset.get("releases", []) if per_release else []:
        tables = [t["id"] for t in r.get("tables") or []]
        if tables:
            for t in tables:
                specs.append(("table", slug(f"{r['id']}-{t}"), f"Release {r['id']}, table {t}",
                              "every variable in the table", {"release": r["id"], "table": t}))
        else:
            specs.append(("table", slug(r["id"]), f"Release {r['id']}",
                          "every variable in the release", {"release": r["id"]}))

    for g in repo.groups:
        # a group with no member in the scoped (current) releases would be an empty shard: a superseded
        # release's sections (pdt-yrbss #6); its members are in that release's table shard
        if scope and not any(m.get("release") in scope or m.get("release") is None for m in g["members"]) \
                and not any(r in scope for r in g.get("releases") or []):
            continue
        origin = g["origin"].get("source") or g["origin"]["origin"]
        title = g.get("label") or g["id"]
        if g["kind"] == "subject":
            specs.append(("subject", slug(title), f"Subject: {title}",
                          f"the publisher's subject list, from {origin}{note}", scoped({"subject": title})))
        else:
            specs.append(("group", slug(g["id"]), f"{g['kind']}: {title}",
                          f"members of group {g['id']} (origin {g['origin']['origin']}){note}",
                          scoped({"group": g["id"]})))

    signatures = sorted({d["value"] for d in repo.derived if d["property"] == "scale_signature"},
                        key=str)
    for s in signatures:
        specs.append(("scale", slug(s), f"Scale signature: {s}",
                      f"variables with this scale signature{note}",
                      scoped({"derived": {"scale_signature": s}})))

    by_value = {}
    for a in index.topics:
        by_value.setdefault(a["value"].lower(), []).append(a)
    for _, tags in sorted(by_value.items()):
        value = tags[0]["value"]
        sources = sorted({a["origin"].get("source") or a["origin"]["origin"] for a in tags})
        specs.append(("topic", slug(value), f"Topic: {value}",
                      f"topic annotations from {', '.join(sources)}{note}", scoped({"topic": value})))
    return specs


# ---------------------------------------------------------------- rendering

def runs(waves, all_waves):
    """Waves as runs over the release's ordered waves: 1972-1985,1987-2024."""
    order = [w for w in all_waves if w in waves]
    if not order:
        return "-"
    pos = {w: i for i, w in enumerate(all_waves)}
    out, start, prev = [], order[0], order[0]
    for w in order[1:]:
        if pos[w] == pos[prev] + 1:
            prev = w
            continue
        out.append((start, prev))
        start = prev = w
    out.append((start, prev))
    def joined(a, b):
        if a == b:
            return str(a)
        # waves that are ranges themselves (NSFG's "2017-2019") read badly as "2017-2019-2022-2023"
        sep = " to " if "-" in str(a) or "-" in str(b) else "-"
        return f"{a}{sep}{b}"
    return ",".join(joined(a, b) for a, b in out)


MAX_GAPS_NAMED = 3
MAX_CODES_SHOWN = 30       # codes per side of a codes_changed link in a table shard across releases


def wave_summary(record, all_waves):
    """A record's waves for the line form: runs by form, and the waves missing in its span.

    "1972-1985,1987-2024 (not 1986)" when every entry has only a wave;
    "all 1972-1987; form A,C 1988-2024 (not 1986)" when forms differ by wave.
    """
    avail = record.get("availability") or []
    waves = {a["wave"] for a in avail if "wave" in a}
    if not waves:
        return "-"
    compact = compact_availability(avail, all_waves)
    if list(compact) == ["all"]:
        text = compact["all"]
        if len(waves) == len(all_waves) and len(all_waves) > 1:
            return text + " (all)"
    else:
        by_runs = {}
        for key, r in compact.items():
            by_runs.setdefault(r, []).append(key)
        pieces = []
        for r, keys in by_runs.items():
            forms = [k[len("form "):] for k in keys if k.startswith("form ") and "," not in k]
            others = [k for k in keys if k not in {f"form {f}" for f in forms}]
            labels = others + ([f"form {','.join(forms)}"] if forms else [])
            pieces.append(f"{'; '.join(labels)} {r}" if len(labels) == 1
                          else f"{' / '.join(labels)} {r}")
        text = "; ".join(pieces)
    order = [w for w in all_waves if w in waves]
    lo, hi = all_waves.index(order[0]), all_waves.index(order[-1])
    gaps = [w for w in all_waves[lo:hi + 1] if w not in waves]
    if gaps:
        named = ",".join(map(str, gaps)) if len(gaps) <= MAX_GAPS_NAMED else f"{len(gaps)} waves"
        text += f" (not {named})"
    return text


AVAIL_DIMS = ("form", "sample", "mode", "phase", "geography")


def compact_availability(availability, all_waves):
    """Availability as runs of waves, keyed by the other dimensions.

    {"all": "1972-1987"} for entries with only a wave; {"form A": "1988-2024", ...} for the
    rest. Counts (`n`) are dropped; the full records keep them.
    """
    groups = {}
    for a in availability or []:
        key = ", ".join(f"{d} {a[d]}" for d in AVAIL_DIMS if d in a) or "all"
        groups.setdefault(key, set())
        if "wave" in a:
            groups[key].add(a["wave"])
    return {k: runs(v, all_waves) if v else "-" for k, v in groups.items()}


def origin_text(origin):
    """One origin as a short string: upstream_package:gssrdoc-json, rule:gssrdoc_text@0.1."""
    kind = origin.get("origin", "?")
    if kind == "rule":
        return f"rule:{origin.get('rule')}@{origin.get('rule_version')}"
    if kind in ("hand", "model"):
        who = origin.get("author") or origin.get("model")
        text = f"{kind}:{who}" if who else kind
        if kind == "model" and not origin.get("reviewed"):
            text += " (unreviewed)"
        return text
    return f"{kind}:{origin['source']}" if origin.get("source") else kind


def compact_values(values, default):
    """Codes with their origins resolved: one shared origin, or one per code.

    A missing or unresolved code without its own origin takes the record's
    provenance.codes. Returns (values, shared origin text or None).
    """
    resolved = []
    for v in values:
        origin = v.get("origin") or (default if v.get("kind") != "valid" else None)
        resolved.append((v, origin))
    texts = {origin_text(o) for _, o in resolved if o}
    shared = texts.pop() if len(texts) == 1 else None
    out = []
    for v, o in resolved:
        c = {k: val for k, val in v.items() if k != "origin"}
        if o and shared is None:
            c["origin"] = origin_text(o)
            if o.get("note"):
                c["origin_note"] = o["note"]
        out.append(c)
    return out, shared


def wave_list(waves):
    """All of a release's waves as runs of consecutive integers, e.g. 1972-1978,1980."""
    if not waves:
        return "none recorded"
    runs, start, prev = [], waves[0], waves[0]
    for w in waves[1:]:
        if isinstance(w, int) and isinstance(prev, int) and w == prev + 1:
            prev = w
            continue
        runs.append((start, prev))
        start = prev = w
    runs.append((start, prev))
    return ",".join(str(a) if a == b else f"{a}-{b}" for a, b in runs)


def when_text(when):
    """A reference's condition: "PER_TYP is 1, 2 or 9"."""
    if not when:
        return ""
    raw = list(when.get("in", []))
    values = []
    if raw and all(isinstance(v, int) and not isinstance(v, bool) for v in raw):
        runs, ordered = [], sorted(set(raw))
        for v in ordered:                               # 1, 2, ..., 16 -> "1–16"
            if runs and v == runs[-1][1] + 1:
                runs[-1][1] = v
            else:
                runs.append([v, v])
        for a, b in runs:
            values += [f"{a}–{b}"] if b - a >= 2 else [str(x) for x in range(a, b + 1)]
    else:
        values = [str(v) for v in raw]
    listed = values[0] if len(values) == 1 else ", ".join(values[:-1]) + " or " + values[-1]
    return f"{when.get('column')} is {listed}"


def reference_text(ref):
    """A table reference in words: "ST_CASE, VEH_NO -> vehicle when PER_TYP is 3"."""
    target = ref.get("table", "?")
    if ref.get("dataset"):
        target = f"{ref['dataset']}:{target}"
    text = f"{', '.join(ref.get('columns', []))} -> {target}"
    if ref.get("when"):
        text += f" when {when_text(ref['when'])}"
    return text


def sort_key(value):
    return (isinstance(value, str), value)


STEM_CHARS = 60


def line_question(record):
    """The first wording, with a battery's shared stem shortened so the item text shows."""
    questions = record.get("questions") or []
    if not questions:
        for key in ("description", "notes"):
            text = record.get(key)
            if isinstance(text, list):
                text = " ".join(map(str, text))
            if text:
                return f"[{key}] {text}"
        return ""
    q = questions[0]
    if q.get("stem") and q.get("item"):
        stem = re.sub(r"\s+", " ", q["stem"]).strip()
        if len(stem) > STEM_CHARS:
            stem = stem[:STEM_CHARS - 3].rstrip() + "..."
        text = f"{stem} {q['item']}"
    else:
        text = q.get("text", "")
    if len(questions) > 1:
        text += f" [+{len(questions) - 1} other wording(s)]"
    return text


def one_line(release, table, record, ctx):
    name = record["name"]
    if table is not None:
        name = f"{table}.{name}"
    if ctx["multi_release"]:
        name = f"{release}/{name}"
    if (release, table, record["name"]) in ctx["index"].corrected:
        name += "*"
    waves = wave_summary(record, ctx["waves"][release])
    sig = ctx["signature"].get((release, table, record["name"]), "-")
    q = re.sub(r"\s+", " ", line_question(record)).strip()
    if len(q) > QUESTION_CHARS:
        q = q[:QUESTION_CHARS - 3].rstrip() + "..."
    return " | ".join([name, waves, str(sig), record.get("label") or "-", q or "-"])


def view_record(release, table, record, ctx):
    """The record as it appears in a JSONL shard: corrected, compact, with a `view` block.

    Compact (STANDARD.md §7): availability as runs by form, origins as short strings,
    and one origin for the codes when they share one. Notes on origins and the
    per-wave counts are left out; the full record in metadata/ is canonical.
    """
    key = (release, table, record["name"])
    out = {k: v for k, v in record.items() if k not in ("dataset", "release", "provenance")}
    if record.get("availability"):
        out["availability"] = compact_availability(record["availability"], ctx["waves"][release])
    prov = record.get("provenance") or {}
    origins = {"record": origin_text(prov["record"])} if prov.get("record") else {}
    origins.update({f: origin_text(o) for f, o in (prov.get("fields") or {}).items()})
    if record.get("values"):
        out["values"], shared = compact_values(record["values"], prov.get("codes"))
        if shared:
            origins["codes"] = shared
    out["origins"] = origins
    view = {"release": release}
    if table is not None:
        view["table"] = table
    applied = ctx["index"].corrected.get(key)
    if applied:
        view["corrected"] = applied
    derived = {d["property"]: d["value"] for d in ctx["repo"].derived
               if d["target"].get("variable") == record["name"]
               and d["target"].get("release") in (None, release)
               and d["target"].get("table") in (None, table)}
    if derived:
        view["derived"] = derived
    groups = [g["id"] for g in ctx["repo"].groups
              if any(m.get("name") == record["name"] and m.get("table") in (None, table)
                     and m.get("release") in (None, release) for m in g["members"])]
    if groups:
        view["groups"] = groups
    topics = sorted({a["value"] for a in ctx["index"].topics
                     if a["target"].get("variable") == record["name"]
                     and a["target"].get("release") in (None, release)
                     and a["target"].get("table") in (None, table)})
    if topics:
        view["topics"] = topics
    return {**out, "view": view}


def split(items, render, budget_tokens):
    """Split rendered items into parts of at most budget_tokens (at least one item each)."""
    parts, current, size = [], [], 0
    for item in items:
        text = render(item)
        t = tokens(text) + 1
        if current and size + t > budget_tokens:
            parts.append(current)
            current, size = [], 0
        current.append(text)
        size += t
    parts.append(current)
    return parts


# ---------------------------------------------------------------- build

def build(root, out=None, release_shards=RELEASE_SHARDS):
    """Write agent/ for the dataset repo at root. Returns the manifest.

    release_shards: with more releases than this, the table shards cover every release, one line
    per variable lineage (`lineage_shards`), instead of one shard per release and table."""
    root = Path(root)
    out = Path(out) if out else root / "agent"
    repo = Repo.load(root)
    index = Index.from_repo(repo)
    digest = inputs_hash(root)

    waves = {}
    for rel, ts in repo.tables.items():
        found = {a["wave"] for recs in ts.values() for rec in recs
                 for a in rec.get("availability") or [] if "wave" in a}
        waves[rel] = sorted(found, key=sort_key)
    ctx = {
        "repo": repo,
        "index": index,
        "waves": waves,
        "multi_release": len(repo.tables) > 1,
        "signature": {},
    }
    for d in repo.derived:
        if d["property"] == "scale_signature":
            t = d["target"]
            for rel, tab, rec in index.entries:
                if (rec["name"] == t.get("variable") and t.get("release") in (None, rel)
                        and t.get("table") in (None, tab)):
                    ctx["signature"][(rel, tab, rec["name"])] = d["value"]

    if out.exists():
        if any(out.iterdir()) and not (out / "manifest.json").exists():
            raise FileExistsError(f"{out} exists and wasn't generated by pdt; not overwriting")
        shutil.rmtree(out)
    (out / "shards").mkdir(parents=True)

    header = {"pdt_version": __version__, "inputs_sha256": digest}
    shards = []
    per_release = len(repo.tables) <= release_shards
    for kind, name, title, basis, filt in shard_specs(repo, index, per_release):
        result = search(index, filt)
        meta = {
            "kind": kind,
            "title": title,
            "basis": basis,
            "full_records": full_records(repo, result),
            "completeness": result.label,
            "filter": filt,
            "releases": result.releases,
            "n_in_scope": result.n_in_scope,
            "rule_versions": result.rule_versions,
            "notes": result.notes,
            "count": len(result.matches),
        }
        directory = out / "shards" / kind
        directory.mkdir(exist_ok=True)
        files = []
        for form, render in [
            ("jsonl", lambda m: json.dumps(view_record(*m, ctx), ensure_ascii=False)),
            ("txt", lambda m: one_line(*m, ctx)),
        ]:
            parts = split(result.matches, render, MAX_TOKENS - 500)
            for i, lines in enumerate(parts, 1):
                part = {"part": i, "of": len(parts)} if len(parts) > 1 else {}
                stem = name if len(parts) == 1 else f"{name}.part{i}"
                path = directory / f"{stem}.{form}"
                if form == "jsonl":
                    first = json.dumps({"shard": {**meta, **part, **header}}, ensure_ascii=False)
                    text = "\n".join([first] + lines) + "\n"
                else:
                    text = txt_header(meta, part, header) + "\n".join(lines) + "\n"
                path.write_text(text)
                files.append({"path": str(path.relative_to(out)), "form": form,
                              "variables": len(lines), "tokens": tokens(text)})
        shards.append({**meta, "files": files})

    if not per_release:
        shards = lineage_shards(repo, out, header) + shards
    manifest = {**header, "generator_sha256": generator_hash(), "dataset": repo.dataset.get("id"),
                "max_tokens": MAX_TOKENS,
                "shards": shards, "release_shards": release_shards}
    across = write_across_releases(repo, out, header) if len(repo.tables) > 1 else []
    if across:
        manifest["across_releases"] = across
    index_text = render_index(repo, index, shards, header, ctx["waves"],
                              None if per_release else release_shards)
    if across:
        index_text += render_across(across)
    (out / "index.md").write_text(index_text)
    signatures = sorted({d["value"] for d in index.derived if d["property"] == "scale_signature"})
    (out / "SKILL.md").write_text(render_skill(repo, header, tokens(index_text), signatures))
    if Path(out).resolve() == (Path(root) / "agent").resolve():
        # The client's contract, at the repo's root (Task 85 step 6): USING.md and the issue forms.
        from .using import render_using, write_issue_forms
        (Path(root) / "USING.md").write_text(render_using(repo, header))
        manifest["using"] = ["USING.md"] + [f".github/ISSUE_TEMPLATE/{n}" for n in write_issue_forms(root, header)]
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n")
    return manifest


def lineage_shards(repo, out, header):
    """Table shards across releases: one per table, one line (and one JSONL entry) per variable
    lineage (pdt.chains): its runs of releases with the same meaning, and the change between runs.

    `ANXIOUS | week01–week33: ANXIOUS → [wording_changed, labels_changed] week34–cycle09: ANXIOUS |
    Frequency of anxiety over previous 2 weeks | Over the last 2 weeks, how often ...`"""
    from . import chains as chains_mod
    chains, order = chains_mod.build(repo)
    lineages = chains_mod.lineages(chains, order)
    by_table = {}
    for lineage in lineages:
        by_table.setdefault(lineage.latest.table, []).append(lineage)
    records = {(r, t, rec["name"]): rec for r, ts in repo.tables.items() for t, recs in ts.items() for rec in recs}

    def codes_of(rec):
        values = rec.get("values") or []
        shown = [f"{v['code']}={v.get('label') or ''}" + ("" if v.get("kind") == "valid" else f" ({v.get('kind')})")
                 for v in values[:MAX_CODES_SHOWN]]
        return shown + ([f"... {len(values) - MAX_CODES_SHOWN} more in the records"]
                        if len(values) > MAX_CODES_SHOWN else [])

    def entry(lineage):
        runs, changes = [], []
        for chain in lineage.chains:
            into = lineage.changes(chain)
            for link, earlier in into:
                change = {"at": chain.members[0][0], "from": earlier.last[2], "to": chain.members[0][2],
                          "relations": link["relations"]}
                if "codes_changed" in link["relations"]:
                    # What changed, on each side (pdt-brfss #5): the codes, capped so a long list doesn't
                    # crowd the shard; the records have them all.
                    change["codes"] = {"from": codes_of(records[earlier.last]),
                                       "to": codes_of(records[chain.members[0]])}
                changes.append(change)
            rec = records[chain.last]
            # a label or question the run's newest record lacks comes from the newest that has it, named (§2.6)
            newest_first = sorted(chain.members, key=lambda m: -order.index(m[0]) if m[0] in order else 0)
            label_from = next((m for m in newest_first if records[m].get("label")), chain.last)
            q_from = next((m for m in newest_first if (records[m].get("questions") or [{}])[0].get("text")), chain.last)
            q = " ".join((records[q_from].get("questions") or [{}])[0].get("text", "").split())
            carried = {k: m[0] for k, m in (("label", label_from), ("question", q_from)) if m != chain.last and
                       (k != "question" or q)}
            runs.append({"releases": chains_mod.span([m[0] for m in chain.members], order),
                         "names": chains_mod.names_text(chain, order), "label": records[label_from].get("label"),
                         **({"carried_from": carried} if carried else {}),
                         "changed_by": sorted({r for link, _ in into for r in link["relations"]}),
                         "question": q[:200] + ("..." if len(q) > 200 else "")})
        return {"name": lineage.latest.last[2], "table": lineage.latest.table, "runs": runs, "changes": changes}

    def line(e):
        parts = []
        for i, run in enumerate(e["runs"]):
            if i:
                parts.append(f"→ [{', '.join(run['changed_by']) or 'related'}] ")
            parts.append(f"{run['releases']}: {run['names'].split(' ')[0]} ")
        last = e["runs"][-1]
        q = last["question"][:120] + ("..." if len(last["question"]) > 120 else "")
        return f"{e['name']} | {''.join(parts).strip()} | {last['label'] or ''} | {q}"

    shards = []
    for table, group in sorted(by_table.items(), key=lambda kv: str(kv[0])):
        entries = [entry(l) for l in group]
        name = slug(table or "all")
        meta = {"kind": "table", "title": f"Table {table}, every release" if table else "Every release",
                "basis": "every variable in the table across every release, one line per variable: its runs of "
                         "releases with the same meaning and the links that change it (pdt.chains)",
                "full_records": sorted({f"metadata/releases/{r}/{t}/variables.jsonl" if t else
                                        f"metadata/releases/{r}/variables.jsonl"
                                        for l in group for r, t, _ in l.members}),
                "completeness": "complete", "filter": {"table": table, "release": "all"},
                "releases": order, "n_in_scope": sum(len(l.members) for l in group), "rule_versions": {},
                "notes": [], "count": len(entries)}
        directory = out / "shards" / "table"
        directory.mkdir(parents=True, exist_ok=True)
        files = []
        head = tokens(json.dumps({"shard": {**meta, **header}}, ensure_ascii=False))   # the header counts too
        for form, render in [("jsonl", lambda e: json.dumps(e, ensure_ascii=False)), ("txt", line)]:
            parts = split(entries, render, MAX_TOKENS - 500 - head)
            for i, lines in enumerate(parts, 1):
                part = {"part": i, "of": len(parts)} if len(parts) > 1 else {}
                stem = name if len(parts) == 1 else f"{name}.part{i}"
                path = directory / f"{stem}.{form}"
                if form == "jsonl":
                    text = "\n".join([json.dumps({"shard": {**meta, **part, **header}}, ensure_ascii=False)]
                                     + lines) + "\n"
                else:
                    text = txt_header(meta, part, header) + "\n".join(lines) + "\n"
                path.write_text(text)
                files.append({"path": str(path.relative_to(out)), "form": form, "variables": len(lines),
                              "tokens": tokens(text)})
        shards.append({**meta, "files": files})
    return shards


def full_records(repo, result):
    """The metadata files that hold the full records of a result's variables."""
    paths = set()
    for rel, tab, _ in result.matches:
        base = f"metadata/releases/{rel}"
        paths.add(f"{base}/{tab}/variables.jsonl" if tab else f"{base}/variables.jsonl")
    return sorted(paths)


def write_across_releases(repo, out, header):
    """agent/variables.txt: one line per variable across every release, by its links (pdt.chains)."""
    from .catalog import entries, line            # catalog imports this module
    rows = list(entries(repo, all_releases=True))
    parts = split(rows, line, MAX_TOKENS - 500)
    files = []
    for i, lines in enumerate(parts, 1):
        name = "variables.txt" if len(parts) == 1 else f"variables.part{i}.txt"
        text = "\n".join([
            "# One line per variable across releases" + (f" (part {i} of {len(parts)})" if len(parts) > 1 else ""),
            "# columns: [table.]names and releases | waves | label (latest release) | question text, truncated",
            "# a variable's records in several releases, joined by links that keep its meaning (same item, "
            "renamed, relabeled), are one line; \u21b3 marks a later variable whose meaning changed "
            "(codes, wording or universe), under the one it continues",
            f"# generated by pdt {header['pdt_version']} from inputs sha256:{header['inputs_sha256'][:16]}; "
            "do not edit", ""]) + "\n".join(lines) + "\n"
        (out / name).write_text(text)
        files.append({"path": name, "variables": len(lines), "tokens": tokens(text)})
    return files


def render_across(files):
    rows = "\n".join(f"| [{f['path']}]({f['path']}) | {f['variables']:,} | {f['tokens']:,} |" for f in files)
    return ("\n## Across releases\n\nOne line per variable across all releases, joined by the links between "
            "releases: names and the releases each had (\"ADDEPEV2 2011\u20132018 \u2192 ADDEPEV3 "
            "2019\u20132023\"). A change of meaning (codes, wording or universe) gives a second line, marked "
            "\u21b3, under the first. Search by subject, group or release in the shards above; use this to see "
            "how a variable runs across releases.\n\n| File | Variables | Tokens |\n|---|---|---|\n" + rows + "\n")


def is_current(root):
    """True if agent/ was generated by this library version from the current inputs."""
    path = Path(root) / "agent" / "manifest.json"
    if not path.exists():
        return False
    m = json.loads(path.read_text())
    return (m.get("pdt_version") == __version__ and m.get("inputs_sha256") == inputs_hash(root)
            and m.get("generator_sha256") == generator_hash())


def txt_header(meta, part, header):
    lines = [
        f"# {meta['title']}" + (f" (part {part['part']} of {part['of']})" if part else ""),
        f"# completeness: {meta['completeness']}  ({meta['basis']})",
        f"# filter: {json.dumps(meta['filter'], ensure_ascii=False)}",
        f"# {meta['count']} of {meta['n_in_scope']} variables in releases {', '.join(meta['releases'])}",
    ]
    if meta["rule_versions"]:
        lines.append("# rules: " + ", ".join(f"{k} {v}" for k, v in meta["rule_versions"].items()))
    for note in meta["notes"]:
        lines.append(f"# note: {note}")
    lines += [
        "# columns: name | waves by form (\"not\" = release waves it skipped) | scale signature | label | question text (else [description], else [notes]), truncated",
        "# name* = a field was corrected; the JSONL form says which, with the original",
        f"# generated by pdt {header['pdt_version']} from inputs sha256:{header['inputs_sha256'][:16]}; "
        "do not edit",
        "",
    ]
    return "\n".join(lines)


GENERATED = ("<!-- Generated by pdt {pdt_version} from inputs sha256:{inputs_sha256}. "
             "Do not edit; run `make views`. -->\n\n")


def render_index(repo, index, shards, header, waves, release_shards=None):
    ds = repo.dataset
    terms = ds.get("terms", {})
    dims = ds.get("dimensions", {})
    out = [GENERATED.format(**header), f"# {ds.get('title', ds.get('id'))}: agent index\n"]
    if ds.get("description"):
        out.append(" ".join(ds["description"].split()) + "\n")
    out.append(f"Publisher: {ds.get('publisher', {}).get('name', '-')}. "
               f"Dataset id: `{ds.get('id')}`. Records follow PublicDataToolkit "
               f"standard {ds.get('standard_version', '?')}.\n")
    if terms:
        out.append(f"Terms: {terms.get('url', '-')}. LLM processing of the documentation: "
                   f"`{terms.get('llm_processing', 'not recorded')}`.\n")
        out.append(ai_data_full(terms) + "\n")
    if dims:
        out.append("Dimensions: " + "; ".join(
            f"`{k}` is the {v.get('label', k)}" for k, v in dims.items()) + ".\n")

    out += render_lineage_overview(repo)
    out.append("## Releases\n")
    out.append("| Release | Table | Variables | Label |\n|---|---|---|---|")
    for r in ds.get("releases", []):
        for tab, recs in repo.tables.get(r["id"], {}).items():
            out.append(f"| `{r['id']}` | {tab or '-'} | {len(recs)} | {r.get('label', '')} |")
    out.append("")
    for r in ds.get("releases", []):
        if not r.get("tables"):
            continue
        out.append(f"Tables in `{r['id']}`: the key identifies a row; a reference says which "
                   "columns join to another table, and when.\n")
        for t in r["tables"]:
            line = f"- `{t['id']}`: {t.get('label', '')}"
            if t.get("key"):
                line += f". Key: {', '.join(t['key'])}"
            refs = [reference_text(ref) for ref in t.get("references") or []]
            if refs:
                line += ". References: " + "; ".join(refs)
            out.append(line)
        out.append("")

    if index.corrected:
        out.append("## Corrections applied\n")
        out.append("These records had an error in the source documentation. The shards show the "
                   "corrected value; the JSONL `view.corrected` block gives the original, the "
                   "problem and the confidence.\n")
        for (rel, tab, name), applied in sorted(index.corrected.items(), key=lambda kv: str(kv[0])):
            for a in applied:
                out.append(f"- `{name}` {a['field']} ({a['confidence']}): {a['problem']}")
        out.append("")

    out.append("## How the shards are organized\n")
    out.append(
        "Every shard is the result of a filter over the records, and its header says which "
        "filter and what completeness label it supports. Each shard comes in two forms with the "
        "same variables: `.txt`, one line per variable, for scanning; and `.jsonl`, the "
        "records with corrections applied, for details. The first JSONL line is the shard's "
        "header (`{\"shard\": ...}`); every later line is a variable. A shard too big to read "
        f"at once (about {MAX_TOKENS:,} tokens) is split into parts.\n")
    out.append("The JSONL records are compact: `availability` maps each form (or `all`) to runs "
               "of waves, `origins` gives where each field came from as `kind:source` or "
               "`rule:name@version`, and `origins.codes` is the origin the codes share (a code "
               "lists its own when they differ). Per-wave counts and the notes on origins are "
               "left out. The full records in `metadata/` are canonical; each shard header's "
               "`full_records` names the files.\n")
    out.append("Line form: `name | waves by form | scale signature | label | question text`. "
               "A run like `1972-1978` means every wave of the release in that span. "
               "`1972-1985,1987-2024 (not 1986)` means the release has a 1986 wave and the "
               "variable wasn't in it. `all 1972-1987; form A,C 1988-2024` means everyone was "
               "asked through 1987 and only forms A and C from 1988. The release's waves "
               "are: " + "; ".join(f"`{rel}`: {wave_list(ws)}" for rel, ws in waves.items()) + ". "
               "A trailing `*` on a name means a field "
               "was corrected.\n")
    if release_shards is not None:
        out.append(f"This dataset has {len(repo.tables)} releases, more than {release_shards} (the views option "
                   "`--release-shards`), so its table shards cover every release: one line per variable, giving "
                   "its runs of releases with the same meaning and, between runs, the link that changed it "
                   "(`week01–week33: ANXIOUS → [wording_changed] week34–cycle09: ANXIOUS`). To read one "
                   "release, filter the full records (`metadata/releases/<release>/`), or regenerate the views "
                   "with a larger `--release-shards`.\n")
    out.append("`SKILL.md` says how to label an answer drawn from these files.\n")

    for kind, title in KIND_TITLES.items():
        rows = [s for s in shards if s["kind"] == kind]
        if not rows:
            continue
        out.append(f"## {title}\n")
        out.append("| Shard | Variables | Completeness | Tokens (txt / jsonl) | Basis |")
        out.append("|---|---|---|---|---|")
        for s in rows:
            txt = [f for f in s["files"] if f["form"] == "txt"]
            js = [f for f in s["files"] if f["form"] == "jsonl"]
            link = txt[0]["path"]
            tok = f"{sum(f['tokens'] for f in txt):,} / {sum(f['tokens'] for f in js):,}"
            if len(js) > 1 or len(txt) > 1:
                tok += f" ({len(txt)} / {len(js)} parts)"
            out.append(f"| [{s['title']}]({link}) | {s['count']} | `{s['completeness']}` | "
                       f"{tok} | {s['basis']} |")
        out.append("")
    return "\n".join(out)


SKILL = """{generated}# Using {title}: data and metadata

These files describe the variables of {title} (`{id}`). Use them to find variables, read their
question text, codes and missing codes, and see which waves and forms asked them.
{using}
## Steps

1. If you can run `pdt search` (below), search first: a subject, a scale signature or an
   `available` filter gives an exact, labeled list without reading any shard. Add `--names`
   when a result may be long.
2. Read `index.md` for the shards, their sizes and the labels they support.{index_note}
3. Pick the shard that matches the question: a publisher subject, a group (battery, section),
   a scale signature, or the release/table shard for everything. Read its `.txt` form first.
   A release shard of a large dataset is far bigger than any one answer needs.
4. For codes, missing codes, full question text and per-wave availability, read the same
   variables in the shard's `.jsonl` form. The table shards across every release give codes
   only where a link says they changed (`changes`, with `codes_changed`). For one variable's
   codes in every release, read its records in `metadata/releases/<release>/variables.jsonl`
   (`metadata/releases/<release>/<table>/variables.jsonl` in a dataset with tables).
5. Answer with the completeness label (below), and cite the shard and filter you used.

## Completeness labels

Every list of variables you report must say how it was produced, with one of these labels.
The label describes the method, not your confidence. Don't upgrade it.

| Label | When to use it |
|---|---|
| `complete` | You report exactly the variables of one shard whose header says `complete`, or a filter `pdt search` labeled `complete`. |
| `complete_by_rule` | The same, for a shard or search labeled `complete_by_rule`. Name the rules and versions from its header. |
| `approximate` | Anything else: you searched text, used `topic` (annotation) shards, combined or pruned shards by judgment, or picked variables by reading them. |

Combining shards keeps the worst label among them only if the combination is itself a filter
(an AND or OR of the shards' filters); state that filter. If you drop or add any variable by
judgment, the result is `approximate`.

With every result, give what's needed to rerun it: the release(s) in scope, the number of
variables in scope, the filter (from the shard header), and the rule versions.

A `complete` result is complete with respect to the records in scope: if the repo covers
part of a release, say so, using the scope in the shard header. Subject shards are complete
with respect to the publisher's own subject list, which may miss items a reader would
consider on-topic; say so when it matters. If a subject shard and a group shard give the
same variables, report the stronger label (`complete`, then `complete_by_rule`, then
`approximate`) and cite that shard.

## Searching with code

If the shared library is installed, `pdt search PATH --filter '<json>'` runs a filter and
prints a labeled result, e.g. `--filter '{{"subject": "Abortion"}}'`. Filter keys: `release`,
`table`, `name`, `group`, `subject`, `topic`, `derived`, `available`, `waves`, `field`, `text`,
`similar`. Several keys in one filter must all match. `waves` (a wave, a list, or
`{{"from": A, "to": B}}`) keeps variables asked in any of those waves.

`similar` (experimental) ranks variables by how close their text is in meaning to a phrase,
using a text-embedding model: `{{"similar": "feeling sad or hopeless"}}` gives the 50 closest,
`{{"similar": {{"query": "...", "top": 200}}}}` more, and the filter's other keys limit what it
ranks. Use it to find variables that a subject or a `text` search might miss. For a broad
topic, try several specific queries (particular symptoms, beliefs or practices) rather than one
general one. Then check the candidates by reading them, and use `group` and `subject` to find
the batteries, versions and modules they belong to. A `similar` result is always
`approximate`: a ranking has no point at which everything has been found. `--order-similar
PHRASE` sorts any result, most similar first, without changing its label. Both need the
`embed` extra; without it, `pdt search` says so. The first such search on a dataset builds its
vectors, which takes a few minutes for a large one (`pdt embed PATH` does it ahead of time).

A filter without `release` searches the current release{releases_note}; `--release all`
searches every release, so a variable kept across releases appears once per release.
`--names` prints only the names (one line, after the header); `--limit N --offset M` prints
one page. The header always gives the total `count`, the scope and the label, so a short
page of a `complete` result is still `complete`, provided you read every page.

Scale signatures name a response format by rule{signatures_note}. Searching by one gives a
`complete_by_rule` list, and combining it with `available` or `waves` keeps that label:

{sig_example}
Finding the same variables by text search or by reading gives the same list but is
`approximate`.

For a question about when or to whom a variable was asked ("every item asked in {wave_eg}"),
use `available`, not your own reading of the shards:

{avail_examples}
`available` matches a variable with an availability entry for that wave on that form, or with
no form (everyone in that wave was asked); leave out `form` for "asked at all in that wave".
`sample`, `mode`, `phase` and `geography` work the same way, when the dataset's
`dimensions` define them: `{{"wave": 2022, "geography": "25"}}` is "asked there in 2022".
It is `complete` when availability comes from the publisher or the data file. Picking the
same variables by reading a shard gives the same list but is `approximate`, because you made
the selection; if you can't run `pdt search`, say so and label it `approximate`.

## Rules

- {names_note}
- Fields marked corrected (`*` in the line form, `view.corrected` in JSONL) differ from the
  source; mention the correction when you quote the text.
- Never treat an `approximate` source as complete: `topic` shards are annotations.
- These files are generated; don't edit them.
"""


def skill_examples(repo, signatures):
    """SKILL.md's "Using the data" section and search examples, from this dataset's own variables,
    waves and forms (not another dataset's)."""
    import json as _json
    from .using import examples, load_example, repo_spec, data_tag
    ex = examples(repo)
    spec, _ = repo_spec(repo.root, repo.dataset)
    tag = data_tag(repo.root)
    ships = (repo.dataset.get("terms") or {}).get("data") == "ship"
    call = load_example(spec, ex, tag if ships else None, local=not (ships and tag))
    using = (
        "\n## Using the data\n\n"
        "Start with `USING.md` at the repository's root: how to install the library, get data, and report a "
        "problem. In short:\n\n"
        "| You want to | Use |\n|---|---|\n"
        "| Get data for variables you know, across releases | `load` (below) |\n"
        "| Find variables, or read their questions, codes and history | these files, as the steps below say |\n"
        "| See the publisher's values exactly, one file at a time | `scripts/extract.py`, or "
        "`pdt.extract.extract(..., original=True)` |\n\n"
        "    from pdt import load\n    " + call.replace("\n", "\n    ") + "\n\n"
        "Variables have one name across releases (`metadata/lineages.jsonl`; `index.md` lists them first). "
        "`load` stacks the releases, types missing values, and returns a report saying where each column "
        "came from; read its cautions before combining releases. Don't write your own loop over releases "
        "or your own name map: `load` does that, from the records.\n\n"
        + ai_data_full(repo.dataset.get("terms")) + "\n")
    waves = ex["waves"] or [ex["latest"]]
    wave = waves[-1]
    wave_js = _json.dumps(wave)
    sig_example = ""
    if signatures:
        sig_example = (f"    pdt search PATH --filter '{{\"derived\": {{\"scale_signature\": \"{signatures[0]}\"}}, "
                       f"\"available\": {{\"wave\": {wave_js}}}}}'\n")
    forms = ((repo.dataset.get("dimensions") or {}).get("form") or {}).get("codes") or {}
    lines = [f"    pdt search PATH --filter '{{\"available\": {{\"wave\": {wave_js}}}}}'"]
    if forms:
        form = next(iter(forms.values()))
        lines.append(f"    pdt search PATH --filter '{{\"available\": {{\"wave\": {wave_js}, \"form\": "
                     f"{_json.dumps(form)}}}}}'")
    return using, sig_example, str(wave), "\n".join(lines) + "\n"


def render_lineage_overview(repo, limit=300):
    """index.md's first sections: where to get data, and the variables across releases by their one name."""
    from . import lineages as lineages_mod
    entries = lineages_mod.read(repo.root) or lineages_mod.update(repo)[0]
    active = [e for e in entries if e.get("status", "active") == "active"]
    order = release_order(repo.dataset)
    records = {(r, t, rec["name"]): rec for r, ts in repo.tables.items() for t, recs in ts.items() for rec in recs}
    out = ["## Getting the data\n",
           "`USING.md`, at the repository's root, says how: `from pdt import load`, then `load(...)` with the "
           "names below gives every release stacked, one column per variable, with a report.\n",
           "## Variables across releases\n"]
    concepts = repo.dataset.get("concepts") or []
    if concepts:
        block = ["## Concepts\n",
                 "Things a client needs from every release whose variable has a different name in each, declared by "
                 "this repository from the publisher's labels (`concepts` in `dataset.yaml`). `load` takes the "
                 "concept's name and gives each release's variable in one column; its report names each one.\n",
                 "| Concept | Table | Unit | Each release's variable | Left out |", "|---|---|---|---|---|"]
        from .chains import span
        for c in concepts:
            members = ", ".join(f"{m['release']} {m['name']}" for m in c["members"])
            by_table = {}
            for m in c["members"]:
                by_table.setdefault(m.get("table", c.get("table")), []).append(m["release"])
            # a concept across tables names each table with its releases (NHIS: samadult, then adult)
            tabs = (", ".join(f"{t} ({span(rs, order)})" for t, rs in by_table.items())
                    if len(by_table) > 1 else c.get("table") or next(iter(by_table), None) or "-")
            block.append(f"| `{c['id']}` | {tabs} | {c['unit']} | {members} | "
                         f"{' '.join((c.get('note') or '-').split())} |")
        out = out[:2] + block + [""] + out[2:]
    if len(active) > limit:
        out.append(f"{len(active):,} variables; one line each in `variables.txt` (below), and each one's members "
                   "in `metadata/lineages.jsonl`.\n")
        return out
    out.append("Each variable's one name, the name `load` and the site use, whatever each release called it, "
               "and the releases it's in (records in `metadata/lineages.jsonl`).\n")
    from .chains import span
    tables = list(dict.fromkeys(e.get("table") for e in active))
    for tab in tables:
        rows = [e for e in active if e.get("table") == tab]
        if tab:
            out.append(f"### {tab}\n")
        out.append("| Name | Releases | Names in releases | Label |\n|---|---|---|---|")
        for e in rows:
            rels = [m["release"] for m in e["members"]]
            last = e["members"][-1]
            rec = records.get((last["release"], last.get("table"), last["name"]), {})
            others = list(dict.fromkeys(m["name"] for m in e["members"] if m["name"] != e["name"]))
            out.append(f"| `{e['name']}` | {span(rels, order)} | {', '.join(others) or '-'} | "
                       f"{(rec.get('label') or '').replace('|', '/')} |")
        out.append("")
    return out


# index.md is "large" above this many tokens: SKILL.md then says to search before reading it.
LARGE_INDEX = 5000


def render_skill(repo, header, index_tokens=None, signatures=()):
    ds = repo.dataset
    naming = ds.get("naming", {})
    if naming.get("standard_case"):
        names_note = (f"Names are written in {naming['standard_case']}case, so a variable has one spelling in "
                      "every release; where the publisher spells one otherwise, its record's `published_name` "
                      "has the publisher's spelling.")
    else:
        names_note = "Names are as the publisher spells them" + (
            f" ({naming['case']}case in this dataset)." if naming.get("case") else ".")
    index_note = ""
    if index_tokens and index_tokens > LARGE_INDEX:
        index_note = (f"\n   **It is about {index_tokens:,} tokens here,** so read it in parts (its first lines\n"
                      "   list the shards by kind), or search first and read only what you need.")
    from .search import default_releases
    current = default_releases(ds)
    releases_note = f" ({', '.join(f'`{r}`' for r in current)})" if current else ""
    signatures_note = (f"; this dataset has {', '.join(f'`{v}`' for v in signatures)}" if signatures else "")
    using, sig_example, wave_eg, avail_examples = skill_examples(repo, signatures)
    text = SKILL.format(generated=GENERATED.format(**header), title=ds.get("title", ds.get("id")),
                        using=using, sig_example=sig_example, wave_eg=wave_eg, avail_examples=avail_examples,
                        id=ds.get("id"), names_note=names_note, index_note=index_note,
                        releases_note=releases_note, signatures_note=signatures_note)
    notes = Path(repo.root) / AGENT_NOTES
    if notes.exists():
        body = notes.read_text().strip()
        body = re.sub(r"^#\s.*\n+", "", body)  # the file's own title; SKILL.md gives the heading
        text += f"\n## About this dataset\n\nFrom the repo's `{AGENT_NOTES}`.\n\n{body}\n"
    return text
