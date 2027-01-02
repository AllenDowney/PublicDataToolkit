"""USING.md and the issue forms: the contract a client reads (Task 85, step 6; planning/client_access.md §5).

A client agent should need nothing outside the dataset repo to use it: not the toolkit's planning
notes, not the library's source. `pdt views` writes, at the repo's root:

- USING.md: how to get data (`load`), find variables (search, the agent files) and see the
  publisher's data (`extract`); what the repo does for a client and what it leaves to them; how to
  report a problem. Its examples are this dataset's own variables.
- .github/ISSUE_TEMPLATE/: forms for reporting a problem or asking for something, structured
  enough to reproduce a problem without another round of questions.

`examples(repo)` picks the variables both USING.md and agent/SKILL.md show.
"""

import re
import subprocess
from pathlib import Path

from . import __version__, lineages
from .design import effective_design, weight_names, weights_by_wave
from .views import release_order

TOOLKIT = "https://github.com/AllenDowney/PublicDataToolkit"
INSTALL = f'pip install "publicdatatoolkit[data] @ git+{TOOLKIT}@v{{version}}"'


def repo_spec(root, dataset):
    """("owner/name", url) from the git remote, or a placeholder."""
    from .daaf import git_remote
    url = git_remote(root)
    m = re.match(r"https://github\.com/([^/]+/[^/]+?)/?$", url or "")
    if m:
        return m.group(1), url
    return f"OWNER/pdt-{dataset.get('id')}", None


def data_tag(root):
    """The newest data-YYYY-MM-DD tag in the repo, or None."""
    try:
        done = subprocess.run(["git", "-C", str(root), "tag", "-l", "data-*"], capture_output=True, text=True,
                              timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    tags = sorted(t for t in done.stdout.split() if re.match(r"^data-\d{4}-\d{2}-\d{2}", t))
    return tags[-1] if tags else None


def examples(repo):
    """What the examples use: table, key, two variables (one with missing codes), the weights, the
    wave column and the latest waves, and whether the current releases stack (no overlap)."""
    ds = repo.dataset
    order = release_order(ds)
    status = {r["id"]: r.get("status") for r in ds.get("releases", [])}
    current = [r for r in order if status.get(r) == "current"] or order          # oldest first
    wave = (ds.get("dimensions") or {}).get("wave") or {}
    # the latest release: of those holding the latest wave, the one with the most variables (pdt-yrbss:
    # yrbs-2025, not sadc-2025, which holds one item for 2025)
    from .check import data_waves as declared_waves

    def newest(r):
        held = {a.get("wave") for ts in repo.tables.get(r, {}).values() for rec in ts
                for a in rec.get("availability") or []}
        kept = declared_waves(repo, r, None)
        held = {w for w in held if isinstance(w, (int, float)) and (kept is None or str(w) in kept)}
        top = max(held, default=None)
        # without numeric waves (NSFG's cycles), release order alone decides
        return ((top, sum(len(v) for v in repo.tables.get(r, {}).values()), order.index(r)) if top is not None
                else (float("-inf"), 0, order.index(r)))
    latest = max(current, key=newest) if current else None
    tables = [t for t in repo.tables.get(latest, {})] if latest else []
    has_wave = {t: any(rec["name"] == wave.get("column") for rec in repo.tables[latest][t]) for t in tables}
    # a table with the wave column, when the dataset has one (NLSY97: person_year, not person, whose
    # waves= would fail); then the table in the most current releases (NSFG: female); ties go to the
    # table with the most variables (CPS ASEC: person, not household)
    table = max(tables, key=lambda t: (has_wave[t], sum(t in repo.tables.get(r, {}) for r in current),
                                       len(repo.tables[latest][t]))) if tables else None
    entries = lineages.read(repo.root) or lineages.update(repo)[0]
    rel_def = next((r for r in ds.get("releases", []) if r["id"] == latest), {})
    tdef = next((t for t in rel_def.get("tables") or [] if t["id"] == table), rel_def) if table else rel_def
    key = list(tdef.get("key") or [])
    design = effective_design(ds, latest, table) or {}
    weights = weight_names(design)
    skip = set(key) | set(weights) | {design.get("strata"), design.get("psu"), wave.get("column")}
    records = {(r, t, rec["name"]): rec for r, ts in repo.tables.items() for t, recs in ts.items() for rec in recs}

    def score(e):           # the publisher's variables before the repository's derived ones
        members = [m for m in e["members"] if m["release"] in current]
        last = records.get((e["members"][-1]["release"], e["members"][-1].get("table"), e["members"][-1]["name"]), {})
        missing = any(v.get("kind") == "missing" for v in last.get("values") or [])
        labeled = sum(v.get("kind") == "valid" for v in last.get("values") or [])
        asked = bool(last.get("questions"))
        # in a cumulative file every variable is in the one release; count its waves instead (GSS: age in 78
        # years, not dk, "Don't know response to pay items", in 3)
        waves = len({a.get("wave") for a in last.get("availability") or []})
        return (not last.get("derived"), len(members), waves, asked, missing, 0 < labeled <= 12, -len(e["name"]))
    # skip names the latest release's columns; a lineage is skipped when its member there is one (record is ROW)
    mine = [e for e in entries if e.get("status", "active") == "active" and e.get("table") == table
            and e["name"] not in skip and "@" not in e["name"]
            and any(m["release"] == latest and m["name"] not in skip for m in e["members"])]
    mine.sort(key=score, reverse=True)
    variables = [e["name"] for e in mine[:2]]
    wave_col = wave.get("column") if has_wave.get(table) else None
    waves = []
    if wave_col and latest:
        seen = {a.get("wave") for rec in repo.tables[latest].get(table, []) for a in rec.get("availability") or []}
        # waves can mix numbers and text (NLSY97's years and its cross-round XRND): the latest numeric
        # waves when there are any, else the last in text order
        numeric = sorted(w for w in seen if isinstance(w, (int, float)) and not isinstance(w, bool))
        waves = numeric[-2:] or sorted(str(w) for w in seen if w is not None)[-2:]
    stack = not wave_col or len(current) == 1
    if not stack:
        # whether load stacks the current releases for these variables, by its own rule: overlapping waves
        # are refused unless only one release of a pair holds the variables (pdt-yrbss: 18 one-year releases)
        from .overlap import Overlap, settle
        report = type("R", (), {"releases": {}})()
        with_table = [r for r in current if table in repo.tables.get(r, {})]   # load skips the others
        try:
            current = settle(ds, repo, with_table, {r: table for r in with_table}, mine[:2], "current", report)
            stack = True
        except Overlap:
            pass
    by_wave = weights_by_wave(design) if wave_col and len(weights) > 1 else None
    from .design import replicate_info
    replicates = (replicate_info(design, latest, table, repo, None if by_wave else (weights or [None])[0],
                              sorted(set(by_wave.values()), key=weights.index) if by_wave else None)
                  if weights else [])
    last = {e["name"]: records.get((e["members"][-1]["release"], e["members"][-1].get("table"),
                                    e["members"][-1]["name"]), {}) for e in mine[:2]}
    return {"missing_by": missing_by_example(variables, last),
            "table": table, "key": key, "key_names": [lineages.name_across(entries, latest, table, k) for k in key],
            "variables": variables, "weights": weights, "wave_col": wave_col,
            "wave_name": lineages.name_across(entries, latest, table, wave_col) if wave_col else None,
            "waves": waves, "current": current, "latest": latest, "stack": stack, "wave_label": wave.get("label"),
            "by_wave": by_wave, "replicates": replicates}


# the missing types a missing_by example prefers. The value it shows: 0 for inap on a count, the case
# missing_by exists for (a man not asked how many children he has has none); otherwise the type's name in
# capitals, like missing='s {"dk": "DK"}, since 0 could be a real answer
MISSING_BY_TYPES = ["inap", "not_asked", "dk", "refused", "no_answer"]


def missing_by_example(variables, last):
    """{variable: {type: value}} for the Details' missing_by example: the first example variable whose
    latest record (last: {name: record}) has a missing type, or None if none has one."""
    found = []
    for name in variables:
        rec = last.get(name, {})
        types = {t for v in rec.get("values") or [] if v.get("kind") == "missing" for t in v.get("missing_types") or []}
        rank = min((MISSING_BY_TYPES.index(t) for t in types if t in MISSING_BY_TYPES), default=len(MISSING_BY_TYPES))
        if types:
            found.append((rank, name, rec, next((t for t in MISSING_BY_TYPES if t in types), min(types))))
    if not found:
        return None
    _, name, rec, kind = min(found, key=lambda f: f[0])       # a preferred type first, then the first variable
    return {name: {kind: 0 if kind == "inap" and rec.get("measure") == "count" else kind.upper()}}


def load_example(spec, ex, tag=None, local=False):
    args = [repr(spec) if not local else '"path/to/' + spec.split("/")[-1] + '"', repr(ex["variables"])]
    if ex["table"]:
        args.append(f"table={ex['table']!r}")
    if not ex["stack"]:
        args.append(f"releases={ex['latest']!r}")
    if ex["wave_col"] and ex["waves"]:
        args.append(f"waves={ex['waves']!r}")
    if len(ex["weights"]) == 1 or ex.get("by_wave"):
        args.append("design=True")
    elif ex["weights"]:
        args.append(f"design=True, weight={ex['weights'][0]!r}")
    if tag and not local:
        args.append(f"version={tag!r}")
    call = "result = load(" + ", ".join(args) + ")"
    if len(call) > 100:
        call = "result = load(\n    " + ",\n    ".join(args) + ",\n)"
    return call.replace("'", '"')


def missing_by_text(example):
    """`missing_by={...}` for an example variable, or the form alone when no example variable has a
    missing type (naming one that lacks it would show a replacement that does nothing)."""
    if not example:
        return "`missing_by={name: {type: value}}`"
    (name, replace), = example.items()
    (kind, value), = replace.items()
    return f"`missing_by={{{name!r}: {{{kind!r}: {value!r}}}}}`".replace("'", '"')


def render_using(repo, header):
    from .views import GENERATED
    ds = repo.dataset
    root = Path(repo.root)
    title = ds.get("title", ds.get("id"))
    pub = (ds.get("publisher") or {}).get("short_name") or (ds.get("publisher") or {}).get("name") or "the publisher"
    spec, url = repo_spec(root, ds)
    ex = examples(repo)
    tag = data_tag(root)
    ships = (ds.get("terms") or {}).get("data") == "ship"
    terms = ds.get("terms") or {}
    name = f"pdt-{ds.get('id')}"
    out = [GENERATED.format(**header), f"# Using {name}\n"]
    out.append(f"{name} documents a public dataset, {title}, and gives you its data in one form across "
               "releases. Everything you need to use it is in this file and the files it names.\n")

    out.append("## Get the data\n")
    out.append("Install the shared library, then load variables by name:\n")
    out.append("```\n" + INSTALL.format(version=__version__) + "\n```\n")
    if ships and tag:
        out.append("```python\nfrom pdt import load\n" + load_example(spec, ex, tag) +
                   "\nresult.data      # a pandas DataFrame\nprint(result.report)\n```\n")
        out.append(f"`load` downloads the files it needs from this repository's data release `{tag}` (a GitHub "
                   "release), checks each against the release's `manifest.json`, and caches it. Keep "
                   "`version=` in your code so it reads the same data later; without it, `load` reads the "
                   "latest data release and says so.\n")
    else:
        why = ("the publisher's terms don't allow redistributing the data" if not ships
               else "there is no data release yet")
        out.append(f"Here {why}, so build the data from {pub}'s files in a clone of this repository "
                   "(`make download`, then `make data`), and load from the clone:\n")
        out.append("```python\nfrom pdt import load\n" + load_example(spec, ex, local=True) +
                   "\nresult.data      # a pandas DataFrame\nprint(result.report)\n```\n")
        out.append("`load` reads a clone only when it is fully built. If a release has no records or no data "
                   "file, if a variable's codes changed since `make data`, or if the views are behind the "
                   "records, it refuses and names the command to run (`make data` or `make views`). "
                   "`allow_stale=True` reads what is there, with a warning.\n")
    if ex["stack"] and len(ex["current"]) > 1:
        out.append(f"With no `releases=`, `load` reads every current release ({', '.join(ex['current'])}) and "
                   "stacks them: one row per record, one column per variable, and a `release` column. The "
                   "current releases are those of the data release you pin with `version=`, so they don't change "
                   "under you; but a newer version can add one (the publisher's next survey period), so when you "
                   "move to it, either name your releases with `releases=` or check the report's `releases` for "
                   "what's new.\n")
    elif not ex["stack"]:
        out.append(f"The releases here hold overlapping {ex['wave_col']} values (a cumulative file, or revisions "
                   f"of one), so `load` reads one release at a time; choose {ex['wave_col']} values with "
                   "`waves=`.\n")
    key_text = ", ".join(ex["key_names"])
    if ex["key"]:
        out.append(f"Every frame includes the table's key ({key_text})" + (
            f" and `release`. A key value in one release isn't the same record in another, so a stacked "
            f"frame's key is (release, {key_text})." if ex["stack"] and len(ex["current"]) > 1 else ".") + "\n")
    out.append("**The report** (`result.report`; `.to_dict()` for code) says, for every column, which "
               f"of {pub}'s columns each release supplied, or why there is none (`availability`: `present`, "
               "`not_in_repo`, `not_connected`), what was done to the values, the corrections used, and the "
               "cautions to read before combining releases, each once with the releases it applies to; a link's "
               "caution gives both labels and the link's note. A null in the data is a missing answer only "
               "where `availability` says `present`.\n")

    notes = [(r["id"], " ".join(r["repo_note"].split())) for r in ds.get("releases", []) if r.get("repo_note")]
    if notes:
        out.append(f"**{name}'s " + ("note on its release" if len(notes) == 1 else "notes on its releases")
                   + "** (also in the report):\n")
        out += [f"- {rel}: {text}" for rel, text in notes] + [""]

    out.append("**Details** (also in `help(load)`):\n")
    out.append("- The frame's columns: `release`, " + (f"`{ex['wave_name']}`, " if ex["wave_col"] else "")
               + "the table's key, then the variables in the order you asked, under their names across releases, "
               "then the design columns if you asked for them.")
    out.append("- `missing=` replaces missing types with values, e.g. `missing={\"inap\": 0}` or "
               "`{\"dk\": \"DK\", \"refused\": \"DK\"}`; every other missing value is null. The types are those in "
               "each record's `missing_types` (refused, dk, inap, no_answer, not_asked, unspecified, ...), and it applies "
               "to every variable. For a replacement one variable needs, use `missing_by`, keyed by the names you "
               "asked for: " + missing_by_text(ex["missing_by"]) + ".")
    out.append("- Downloads are cached under `$PDT_CACHE`, else `$XDG_CACHE_HOME/pdt`, else `~/.cache/pdt`, as "
               "`<owner>/<repo>/<version>/`, and checked against the release's `manifest.json` on every load.\n")
    out.append("## Which tool\n")
    out.append("| You want to | Use |\n|---|---|")
    out.append("| Get data for variables you know, across releases | `load` (above) |")
    out.append("| Find variables, or read their questions, codes and history | the site, `agent/index.md` "
               "(variables across releases first), or `pdt search . --filter '{...}'`; see `agent/SKILL.md` |")
    out.append(f"| See {pub}'s values exactly, one release and file at a time, or check your own reader against "
               "them | `python scripts/extract.py --help`, or `pdt.extract.extract(..., original=True)` |")
    out.append("")

    out.append("## Names\n")
    naming = ds.get("naming") or {}
    if naming.get("standard_case"):
        text = (f"Each variable has one name across releases, written in {naming['standard_case']}case, "
                f"whatever each release called it. Where {pub} spells a name otherwise, the record keeps "
                "its spelling in `published_name`, and `load` accepts it too.")
    else:
        text = "Each variable has one name across releases, whatever each release called it."
    concepts = ds.get("concepts") or []
    if concepts:
        text += (" Some things you'll need from every release have a different variable in each (" +
                 ", ".join(f"`{c['id']}`" for c in concepts) + "). This repository declares them as concepts, "
                 "listed in `agent/index.md`; `load` takes a concept's name and gives each release's variable in "
                 "one column, and its report says which.")
        if any(m.get("table") for c in concepts for m in c["members"]):
            text += (" Some concepts cross tables, where the publisher moved a variable to another file: ask "
                     "for concepts alone, without `table=`, and `load` reads each release from its members' table.")
    out.append(text + " The names are kept in `metadata/lineages.jsonl` and don't change when releases are "
               "added: a renamed variable keeps its old name as an alias, and a name that turns out to cover "
               "two variables is retired, and `load` names its successors instead of guessing.\n")
    out.append(f"`load` also takes one release's name for a variable, as `release:name` (`{ex['latest']}:NAME`): "
               "the variable that release calls NAME, read from every release you ask for, under its name across "
               "releases. Where a plain name means different items in the releases you ask for (a publisher that "
               "numbers its questions by position), `load` refuses it and says what it is in each release. Where it names one variable whose releases "
               "aren't all connected, `load` reads the part with that name and prints a caution naming the rest.\n")

    out.append("## What this repository does for you, and what it leaves to you\n")
    out.append(f"Done for you, and listed in the report when it applies:\n")
    out.append(f"- {pub}'s files read exactly; each common-format file is checked against the original.")
    out.append(f"- Missing-value codes typed (refused, don't know, inapplicable, ...) from {pub}'s "
               "documentation, by named rules where the documentation doesn't mark them; null by default, "
               "or replaced as you choose with `missing=`.")
    out.append("- One name per variable across releases, and one spelling.")
    out.append("- Numbers stored without their decimal point divided out; padding stripped from text; a "
               "variable stored as text in one release and as numbers in others read as numbers, and so is a "
               "text variable whose valid codes are all whole numbers (\"1\", \"2\"); the report says which.")
    out.append(f"- Corrections to {pub}'s documentation, each with its evidence and confidence.")
    if ex["weights"]:
        out.append("- Each release's declared weight, strata and PSU, with `design=True` (columns "
                   "`design_weight`, `design_strata`, `design_psu`)."
                   + (f" Where weights are declared for their own {ex['wave_label'] or 'wave'}s, each row gets its "
                      f"{ex['wave_label'] or 'wave'}'s weight ({', '.join(sorted(set(ex['by_wave'].values()), key=ex['weights'].index))}); "
                      "`weight=` picks one for every row instead." if ex.get("by_wave") else ""))
        for rep in ex.get("replicates") or []:
            out.append("- Replicate weights for standard errors: " + rep["text"].replace("load(repo,", f"load({spec!r},")
                       + ". The report lists them too.")
    out.append("\nLeft to you:\n")
    out.append("- Recodes and category changes across releases: the report's cautions say what changed, "
               "and you decide whether and how to combine.")
    out.append("- Pooled survey designs: the design columns are each release's own, and strata and PSU codes "
               "can repeat across releases; follow the publisher's guidance for pooling.")
    out.append("- Anything an analysis decides: which respondents, which weight, how to treat partial dates.\n")

    if ds.get("examples"):
        out.append("## Examples\n")
        out.append("Analyses that use this data, each in its own repository, with the code that loads it:\n")
        for e in ds["examples"]:
            out.append(f"- {e['title']}: {e['repository']}"
                       + (f" (post: {e['post']})" if e.get("post") else "")
                       + (f", pinned to `{e['data_release']}`" if e.get("data_release") else "") + "."
                       + (" " + " ".join(e["description"].split()) if e.get("description") else ""))
        out.append("")

    out.append("## Terms and citation\n")
    if terms.get("notice"):
        out.append(" ".join(terms["notice"].split()) + "\n")
    elif terms.get("url"):
        out.append(f"Terms: {terms['url']}\n")
    from .terms import ai_data_full
    out.append(ai_data_full(terms) + "\n")
    out.append("The site's About page gives the citation.\n")

    out.append("## Report a problem or ask for something\n")
    issues = f"{url}/issues/new/choose" if url else "this repository's issue tracker"
    out.append(f"Open an issue at {issues}. The forms ask for what's needed to reproduce a problem: the data "
               "release, release, table, variable and code, what the repository says, what you found, and how. "
               "You don't need to know the fix; report what you see. Agents may file issues with `gh issue create`.\n")
    return "\n".join(out)


ISSUE_FORMS = {
    "data-problem.yml": """name: A wrong code, value or label
description: A code typed wrongly (valid vs missing), a wrong label or value, a number with the wrong scale.
body:
  - type: input
    id: version
    attributes: {label: "Data release or commit", description: "e.g. data-2026-11-30, or the commit you used"}
    validations: {required: true}
  - type: input
    id: where
    attributes: {label: "Release, table and variable", description: "e.g. 1982 / female / AGEBABY1"}
    validations: {required: true}
  - type: input
    id: code
    attributes: {label: "Code or value, if it's about one", description: "e.g. 9999"}
  - type: textarea
    id: current
    attributes: {label: "What the repository says", description: "the classification, label or value, and where you saw it (record, site page, load report)"}
    validations: {required: true}
  - type: textarea
    id: found
    attributes: {label: "What you found, and how", description: "the publisher's documentation (page or file), a count in the data, code you ran"}
    validations: {required: true}
  - type: textarea
    id: proposed
    attributes: {label: "What it should be, if you know", description: "optional: report what you see even if you don't know the fix"}
  - type: textarea
    id: effect
    attributes: {label: "What it does to your work", description: "optional"}
""",
    "link-problem.yml": """name: A wrong or missing connection between releases
description: Two variables that should be one across releases, or one that should be two; a change between releases not listed.
body:
  - type: input
    id: version
    attributes: {label: "Data release or commit"}
    validations: {required: true}
  - type: textarea
    id: variables
    attributes: {label: "The variables", description: "release, table and name of each, e.g. 1988 QDICMO and 2002 CMINTVW"}
    validations: {required: true}
  - type: textarea
    id: found
    attributes: {label: "What's wrong, and the evidence", description: "the publisher's documentation, the data, or code you ran"}
    validations: {required: true}
  - type: textarea
    id: proposed
    attributes: {label: "What it should be, if you know"}
""",
    "request.yml": """name: Something to add
description: A variable, table or release to include; a recode or derived variable worth sharing with other users.
body:
  - type: textarea
    id: what
    attributes: {label: "What to add", description: "variables (release, table, name), a release, or a recode with its recipe"}
    validations: {required: true}
  - type: textarea
    id: why
    attributes: {label: "Why", description: "what you're doing that needs it"}
""",
    "config.yml": "blank_issues_enabled: true\n",
}


def write_issue_forms(root, header):
    out = Path(root) / ".github" / "ISSUE_TEMPLATE"
    out.mkdir(parents=True, exist_ok=True)
    stamp = f"# Generated by pdt {header['pdt_version']}. Do not edit; run `make views`.\n"
    for name, text in ISSUE_FORMS.items():
        (out / name).write_text(stamp + text)
    return sorted(ISSUE_FORMS)
