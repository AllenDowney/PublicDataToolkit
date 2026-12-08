"""The site's facts, computed from the records once per build (Task 82, planning/v03_refactor.md,
Part 2): page paths, lineages, designs and weights, examples, links and changes between releases.
No HTML here; pdt.site and its page modules turn these into pages. Site inherits SiteModel, and
SiteModel(root) alone gives the facts without building anything, for tests.
"""


import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote, unquote
from . import __version__, declared
from .check import Repo
from .search import Index
from .ranges import notes as range_notes, range_text, valid_ranges
from .views import (AVAIL_DIMS, generator_hash, inputs_hash, natural, origin_text, release_order, sort_key, wave_list,
                    wave_summary, when_text)
from .universe import universe_by_wave, universe_text
from . import vocab

from .sitecommon import *  # noqa: F401,F403


class SiteModel:
    def __init__(self, root):
        self.root = Path(root)
        self.repo = Repo.load(self.root)
        self.index = Index.from_repo(self.repo)
        self.digest = inputs_hash(self.root)
        self.ds = self.repo.dataset
        self.dims = self.ds.get("dimensions", {})
        self.waves = {}
        for rel, ts in self.repo.tables.items():
            found = {a["wave"] for recs in ts.values() for rec in recs
                     for a in rec.get("availability") or [] if "wave" in a}
            self.waves[rel] = sorted(found, key=sort_key)
        # A wave outside the declared values (NLS's "XRND", for variables across rounds) isn't a survey year.
        declared = {str(v) for v in (self.dims.get("wave") or {}).get("values") or []}
        self.other_waves = {}
        if declared:
            for rel, ws in list(self.waves.items()):
                self.other_waves[rel] = [w for w in ws if w is not None and str(w) not in declared]
                self.waves[rel] = [w for w in ws if w is None or str(w) in declared]
        self.corrections = {c["id"]: c for c in self.repo.corrections}
        self.histories = {}
        hist = self.root / "metadata" / "histories.jsonl"
        if hist.exists():
            for line in hist.read_text().splitlines():
                if line.strip():
                    h = json.loads(line)
                    self.histories.setdefault((h.get("table"), h["name"]), []).append(h)
        # One page per variable across releases: a lineage (pdt.chains), the runs of records joined
        # by links that keep the meaning, and the one-to-one links that change it between runs. A
        # page is named after the lineage's latest name; when two lineages end in the same name,
        # the one ending in the older release gets "@<release>". Other names get an alias page.
        from . import chains as chains_mod
        self.chains, self.order = chains_mod.build(self.repo)
        self.lineages = chains_mod.lineages(self.chains, self.order)
        self.records = {(rel, tab, rec["name"]): rec for rel, tab, rec in self.index.entries}
        # code_of (STANDARD.md §4.1): (code list, code) -> the variables that stand for that code,
        # and code list -> the variables whose values come from it, for links both ways.
        self.code_of = {}
        self.uses_list = {}
        for (rel, tab, name), rec in self.records.items():
            if rec.get("code_of"):
                key = (rec["code_of"]["code_list"], str(rec["code_of"]["code"]))
                self.code_of.setdefault(key, []).append((rel, tab, name))
            if rec.get("code_list"):
                self.uses_list.setdefault(rec["code_list"], []).append((rel, tab, name))
        pos = {r: i for i, r in enumerate(self.order)}
        self.page_of, self.chain_of, self.lineage_page, taken = {}, {}, {}, set()
        # Lineage names (metadata/lineages.jsonl, pdt.lineages) name the pages where the file exists;
        # they were first made by the same rule as below, and stay fixed when releases are added.
        from . import lineages as lineages_mod
        stored = lineages_mod.names_of(lineages_mod.read(self.root))
        for lineage in sorted(self.lineages, key=lambda l: -pos[l.latest.last[0]]):
            rel, tab, name = lineage.latest.last
            stem = "/".join(["variables"] + ([tab] if tab else []))
            path = f"{stem}/{file_name(stored.get(lineage.latest.last, name))}"
            if path.lower() in taken:
                path = f"{stem}/{file_name(f'{name}@{rel}')}"
            taken.add(path.lower())
            self.lineage_page[id(lineage)] = path
            for chain in lineage.chains:
                for m in chain.members:
                    self.page_of[m] = path
                    self.chain_of[m] = chain
        # Alias pages: a lineage's other names (ADDEPEV2 for ADDEPEV3), where no page has the name.
        self.aliases = {}
        self.alias_later = set()        # alias paths whose name is later than the page's (orange 10: YRBS 2025's q15)
        self.alias_items = {}           # alias path -> [(release, name, page)] when the name means several variables
        by_path = {}
        for lineage in self.lineages:
            for rel, tab, name in lineage.members:
                path = f"{'/'.join(['variables'] + ([tab] if tab else []))}/{file_name(name)}"
                by_path.setdefault(path, []).append((rel, name, self.lineage_page[id(lineage)]))
        for path, items in by_path.items():
            if path.lower() not in taken and len({p for _, _, p in items}) > 1:
                self.alias_items[path] = sorted(items, key=lambda x: pos.get(x[0], -1))
        for lineage in self.lineages:
            target = self.lineage_page[id(lineage)]
            page_name = unquote(target.rsplit("/", 1)[-1].removesuffix(".html")).upper()
            last = {}
            for rel, _, name in lineage.members:
                last[name.upper()] = max(last.get(name.upper(), -1), pos.get(rel, -1))
            for _, tab, name in lineage.members:
                stem = "/".join(["variables"] + ([tab] if tab else []))
                path = f"{stem}/{file_name(name)}"
                if path.lower() not in taken and path not in self.aliases:
                    self.aliases[path] = target
                    if last[name.upper()] > last.get(page_name, -1):
                        self.alias_later.add(path)
        self.signature = {}
        for d in self.repo.derived:
            for rel, tab, rec in self.index.entries:
                t = d["target"]
                if (rec["name"] == t.get("variable") and t.get("release") in (None, rel)
                        and t.get("table") in (None, tab)):
                    self.signature.setdefault((rel, tab, rec["name"]), {})[d["property"]] = d

    def is_derived(self, lineage):
        """True when every record of the lineage is a variable the repository derives (`derived` in the
        record, STANDARD §5.7: the NSFG's EVRMARRY_H), so its records are the repository's, not the
        publisher's documentation, and one derived name in a table is one variable across releases."""
        return all(self.records[m].get("derived") for m in lineage.members)

    def concepts(self):
        """The concepts the repository declares (`concepts` in dataset.yaml, STANDARD §5.6): one thing
        in every release under a different variable in each (the NSFG's interview date). Each member
        has the page of its variable, in release order."""
        pos = {r: i for i, r in enumerate(self.order)}
        out = []
        for c in self.ds.get("concepts") or []:
            tab = c.get("table")
            members = [{"release": m["release"], "name": m["name"], "note": m.get("note"),
                        "path": self.page_of.get((m["release"], tab, m["name"]))}
                       for m in sorted(c["members"], key=lambda m: pos.get(m["release"], len(pos)))]
            out.append({"id": c["id"], "label": c.get("label") or "", "unit": c.get("unit") or "", "table": tab,
                        "note": " ".join((c.get("note") or "").split()) or None, "members": members})
        return out

    def var_path(self, release, table, name):
        """The page of a variable's record: its chain's page (one per variable across releases)."""
        return self.page_of[(release, table, name)]

    def release_path(self, release, table):
        return f"releases/{release}{'-' + table if table else ''}.html"

    def group_path(self, gid):
        return f"groups/{file_name(gid)}"

    def dim_label(self, dim):
        return self.dims.get(dim, {}).get("label", dim)

    @property
    def waves_in_file(self):
        """True when a release holds several waves in a column (the GSS's years), not one wave per release
        (the NSFG's cycles, a FARS data year)."""
        return any(self.release_kind(r["id"]) in ("cumulative", "compiled") for r in self.ds.get("releases") or [])

    def release_kind(self, rel):
        """The release's declared `kind`, else inferred: `cumulative` when the wave column holds several
        waves in it, else `wave` (pdt.declared)."""
        return declared.release_kind(self.ds, rel, self.waves.get(rel))[0]

    def reshaped(self, rel, tab, recs):
        """Whether the file is reshaped from the publisher's wide columns: its declared `shape`, else
        inferred from the records' source_columns (pdt.declared)."""
        r = declared.release_def(self.ds, rel)
        tdef = next((x for x in r.get("tables") or [] if x.get("id") == tab), r) if tab else r
        return declared.table_shape(tdef.get("shape"), recs)[0] == "long_from_wide"

    @property
    def releases_caution(self):
        """The wave dimension's `caution`, as one line, when each release is one wave (CPS ASEC: consecutive
        years share half their households), so it applies to combining releases. Where the waves are a
        column in each release (Chicago), the caution goes beside the Years table instead (`years_caution`)."""
        caution = (self.dims.get("wave") or {}).get("caution")
        if caution and not self.waves_in_file and len(self.ds.get("releases") or []) > 1:
            return " ".join(caution.split())
        return None

    @property
    def whole_files(self):
        """True when the scope selects whole files, every variable of each (NHANES), not variables."""
        return self.ds.get("scope_unit") == "files"

    @property
    def revised_releases(self):
        """True when the releases are the publisher's revisions of the same data (the GSS's Release 3 and 3a:
        one is superseded), rather than separate years or cycles that are all current."""
        return any(r.get("status") == "superseded" for r in self.ds.get("releases", []))

    @property
    def long_lists(self):
        """Whether any release page has too many variables to list (the GSS's 6,943): those pages list only
        the variables new, revised or corrected in the release, and variables.html lists them all."""
        return any(len(recs) > self.LONG_LIST for tabs in self.repo.tables.values() for recs in tabs.values())

    @property
    def survey(self):
        return self.ds.get("kind", "survey") == "survey"

    def is_asked(self, rec):
        """Whether a variable is an answer to a question (so the page says "who was asked"): it has question
        text. A weight, an ID, a flag, a derived classification, or any variable whose question isn't documented
        says "who is included"."""
        return declared.is_role(rec, "answer", self.has_question(rec))

    @staticmethod
    def has_question(rec):
        """Question text that says more than the label (gssrdoc repeats the label as the 'question' of a
        weight or an ID)."""
        qs = rec.get("questions") or []
        norm = lambda t: re.sub(r"\W+", " ", str(t or "")).strip().lower()
        return bool(qs) and not (len(qs) == 1 and norm(qs[0].get("text")) == norm(rec.get("label")))

    def off_form_code(self):
        """The code the publisher gives respondents on a form (ballot) that wasn't asked an item: its most used
        code for questions skipped by design (the GSS's .i, checked against the data on 2026-11-29)."""
        from collections import Counter
        c = Counter(str(v.get("code")) for r, _, rec in self.index.entries if r == release_order(self.ds)[-1]
                    for v in rec.get("values") or [] if v.get("missing_types") == ["inap"])
        return c.most_common(1)[0][0] if c else None

    def counts(self):
        """How often this dataset uses each missing type, kind, origin and relation."""
        from collections import Counter
        types, kinds, origins, relations = Counter(), Counter(), Counter(), Counter()
        for _, _, rec in self.index.entries:
            for v in rec.get("values") or []:
                kinds[v.get("kind")] += 1
                for t in v.get("missing_types") or []:
                    types[t] += 1
            prov = rec.get("provenance") or {}
            for o in [prov.get("record"), prov.get("codes"), *(prov.get("fields") or {}).values()]:
                if o:
                    origins[o.get("origin")] += 1
        for link in self.repo.links:
            origins[(link.get("origin") or {}).get("origin")] += 1
            for r in link.get("relations") or []:
                relations[r] += 1
        for g in self.repo.groups:
            origins[(g.get("origin") or {}).get("origin")] += 1
        return types, kinds, origins, relations

    def carried(self, lineage, field, skip=None):
        """(value, release) of a field from the newest record of skip's run that has it, other than `skip`:
        a fact the newest documentation leaves out (CDC's 2025 guide has no description of the weight), shown
        from the latest release that gives it, and labeled so (alpha round 2, §2.6). None if none has it."""
        pos = {r: i for i, r in enumerate(self.order)}
        # only within the run of the same meaning that holds `skip` (a chain): not across a change of meaning
        chain = next((c for c in getattr(lineage, "chains", []) if skip in c.members), None)
        members = chain.members if chain else lineage.members
        for m in sorted(members, key=lambda m: -pos.get(m[0], -1)):
            if m == skip:
                continue
            value = (self.records.get(m) or {}).get(field)
            if value:
                return value, m[0]
        return None

    def lineage_of(self, member):
        if not hasattr(self, "_lineage_of"):
            self._lineage_of = {m: l for l in self.lineages for m in l.members}
        return self._lineage_of.get(member)

    def rows_of(self, recs, key):
        """The number of rows: the key variable's single count, when the documentation gives one."""
        return next((self.single_n(rec) for rec in recs if rec["name"] in (key or [])), None)

    def single_n(self, rec):
        """The variable's count in its file: the one entry's n, or the sum over a split that covers the file
        once (BRFSS counts by state), when every entry has a count and they're all of one wave."""
        av = rec.get("availability") or []
        if len(av) == 1 and isinstance(av[0].get("n"), int) and not any(d in av[0] for d in AVAIL_DIMS):
            return av[0]["n"]
        if (len(av) > 1 and all(isinstance(a.get("n"), int) for a in av) and len({a.get("wave") for a in av}) == 1
                and len({tuple(d for d in AVAIL_DIMS if d in a) for a in av}) == 1
                and all(any(d in a for d in AVAIL_DIMS) for a in av) and "form" not in av[0]):
            return sum(a["n"] for a in av)
        return None

    def text_columns(self):
        """The names stored as text (storage_type string or text) in the current releases, in record order."""
        current = {r["id"] for r in self.ds.get("releases", []) if r.get("status", "current") == "current"}
        return list(dict.fromkeys(rec["name"] for rel, _, rec in self.index.entries
                                  if rel in current and rec.get("storage_type") in ("string", "text")))

    def flags_of(self, rel, tab, name):
        """The imputation flags that mark a variable's values, by their flag_for."""
        if not hasattr(self, "_flags"):
            self._flags = {}
            for (r_rel, r_tab, r_name), r in self.records.items():
                if declared.is_role(r, "flag", r.get("variable_type") == "imputation_flag"):
                    for f in r.get("flag_for") or []:
                        self._flags.setdefault((r_rel, r_tab, f), []).append(r_name)
        return self._flags.get((rel, tab, name), [])

    def design_of(self, rel, tab=None):
        """One file's design, normalized: weights as [{name, waves?, note?}], strata and psu as lists of names,
        the note, and the table that holds them when it isn't this one (with the key to join on)."""
        r = next((r for r in self.ds.get("releases", []) if r["id"] == rel), {})
        t = next((x for x in r.get("tables") or [] if x.get("id") == tab), {}) if tab else {}
        d = t.get("design") or r.get("design") or self.ds.get("design") or {}
        out = {}
        for k in ("weights", "strata", "psu"):
            v = d.get(k) or []
            v = [v] if isinstance(v, (str, dict)) else v
            out[k] = [w if isinstance(w, dict) else {"name": w} for w in v]
        out["note"] = d.get("note")
        out["table"] = d.get("table") if d.get("table") and d.get("table") != tab else None
        out["key"] = d.get("key")
        if out["table"]:
            # design.table holds the design variables this file has no record of: NLSY97's person_year has
            # its weight (SAMPLING_WEIGHT_CC) and only the strata and PSU are in person. NHANES's files have
            # none of them, so all are in demo.
            here = {x["name"] for r_, t_, x in self.index.entries if r_ == rel and t_ == tab}
            away, _ = declared.held_elsewhere(d, tab, here)
            for k in ("weights", "strata", "psu"):
                out[k] = [{**w, "elsewhere": w["name"] in away} for w in out[k]]
            if not any(w["elsewhere"] for k in ("weights", "strata", "psu") for w in out[k]):
                out["table"] = None
        return out

    def file_examples(self, rel, tab):
        """What a command needs to identify and weight one release's file: the columns that identify a row
        (the declared key; else the first ID, with the wave column when the file holds several waves), the
        weights to extract (the first; all of them when they cover different waves), the strata and PSU (both
        or neither), and the design, normalized."""
        recs = [rec for r, t, rec in self.index.entries if r == rel and t == tab]
        names = {x["name"] for x in recs}
        rdef = declared.release_def(self.ds, rel)
        tdef = next((x for x in rdef.get("tables") or [] if x.get("id") == tab), {}) if tab else rdef
        ids = list(tdef.get("key") or [])     # the table's key, or a release's without tables (GSS: year, id)
        if not ids:
            ids = [x["name"] for x in recs if declared.is_role(x, "identifier", x.get("measure") == "identifier")][:1]
            wave_col = (self.dims.get("wave") or {}).get("column")
            if ids and wave_col and wave_col in names and wave_col not in ids and self.multi_wave(rel):
                ids.append(wave_col)
        design = self.design_of(rel, tab)
        from .design import effective_design
        for d in (effective_design(self.ds, rel, tab) or {}).get("domains") or []:   # PISA's CNT
            if d in names and d not in ids:
                ids.append(d)
        ws = [w for w in design["weights"] if not w.get("elsewhere")]    # in another file: design_elsewhere
        if not design["weights"]:
            # no design: the old guess, a record measured as a weight, only where roles aren't declared (a
            # declared weight isn't the file's weight unless the design says so: NCVS's V2116)
            ws = [{"name": x["name"]} for x in recs if not x.get("role") and x.get("measure") == "weight"][:1]
        if any(w.get("waves") for w in ws):
            weights = [w["name"] for w in ws]
            wave_col = (self.dims.get("wave") or {}).get("column")
            if wave_col and wave_col in names and wave_col not in ids:
                ids.append(wave_col)
        else:
            weights = [w["name"] for w in ws[:1]]
        sp = [x["name"] for x in design["strata"] + design["psu"] if not x.get("elsewhere")]
        if len(sp) < 2:
            sp = []
        return ids, weights, sp, design

    def data_waves(self, rel, tab=None):
        """The waves a release's (or one file's) converted data holds, when only some (STANDARD §2.1
        data_waves: Chicago's crimes file holds 2024); None when it holds them all."""
        r = next((r for r in self.ds.get("releases", []) if r["id"] == rel), {})
        ts = [t for t in r.get("tables") or [] if tab is None or t.get("id") == tab]
        found = [w for t in ts for w in t.get("data_waves") or []] or list(r.get("data_waves") or [])
        return sorted(set(map(str, found))) or None

    def n_files(self):
        """How many data files the repository converts, over all releases."""
        return sum(len(ts) for ts in self.repo.tables.values()) or 1

    def multi_wave(self, rel):
        """Whether a release's files hold several waves (the GSS's years), rather than one (a FARS data year)."""
        r = next((r for r in self.ds.get("releases", []) if r["id"] == rel), {})
        waves = r.get("data_waves") or r.get("waves") or []
        if waves:
            return len(waves) > 1
        return self.waves_in_file

    def link_between(self, a, b):
        """The link joining two records, either direction, or None."""
        if not hasattr(self, "_link_index"):
            self._link_index = {}
            for link in self.repo.links:
                f, t = link["from"], link["to"]
                ka = (f.get("release"), f.get("table"), f["name"])
                kb = (t.get("release"), t.get("table"), t["name"])
                self._link_index[(ka, kb)] = self._link_index[(kb, ka)] = link
        return self._link_index.get((a, b))

    def see_also(self, key):
        """The variables a link's note names (`see_also`) on any link to or from this record, in order."""
        if not hasattr(self, "_see_also"):
            self._see_also = {}
            for link in self.repo.links:
                for end in ("from", "to"):
                    e = link[end]
                    k = (e.get("release"), e.get("table"), e["name"])
                    self._see_also.setdefault(k, []).extend(link.get("see_also") or [])
        return list(dict.fromkeys(self._see_also.get(key, [])))

    def by_name(self):
        """{(table, NAME): [lineages with a member of that name, any case]}, each lineage once."""
        if not hasattr(self, "_by_name"):
            self._by_name = {}
            for other in self.lineages:
                for _, tab, name in other.members:
                    found = self._by_name.setdefault((tab, name.upper()), [])
                    if not any(o is other for o in found):
                        found.append(other)
        return self._by_name

    def recode_inputs(self, lineage):
        """The variables a recode is built from, by its links (derived_from) and its record's
        source_variables extension, in the order first found."""
        mine = set(lineage.members)
        out = []
        for link in self.repo.links:
            f, t = link.get("from") or {}, link.get("to") or {}
            if "derived_from" in link.get("relations", []) and (f.get("release"), f.get("table"), f.get("name")) in mine:
                out.append(t.get("name"))
        for m in lineage.members:
            for ext in ((self.records.get(m) or {}).get("extensions") or {}).values():
                if isinstance(ext, dict):
                    v = ext.get("source_variables")
                    out += v if isinstance(v, list) else [v] if v else []
        return [x for x in dict.fromkeys(out) if x]

    def same_name_why(self, lineage, other, name):
        """Why `other`, a variable with the same name as `lineage`'s, isn't connected to it, in a few
        words: a different variable that continues under another name in a release both cover
        (YRBS sadc-2021 q26 is sadc-2023's q27), or the documented attributes that differ between the
        two nearest releases ("question wording, codes added")."""
        mine = {m[0]: m for m in lineage.members}
        theirs = {m[0]: m for m in other.members}
        for rel in self.order:
            if rel in mine and rel in theirs and theirs[rel][2].upper() != name.upper():
                # name it in each release, so a reader can find it in the publisher's documents (orange 7)
                from .chains import span
                by = {}
                for m in sorted(other.members, key=lambda m: self.order.index(m[0]) if m[0] in self.order else 0):
                    by.setdefault(m[2], []).append(m[0])
                return "a different variable: " + ", ".join(f"{n} in {span(rs, self.order)}" for n, rs in by.items()), None
        pos = {r: i for i, r in enumerate(self.order)}
        same = [m for m in other.members if m[2].upper() == name.upper()]
        best = None
        for o in same:
            for m in lineage.members:
                if o[1] == m[1] and o[0] in pos and m[0] in pos:
                    d = abs(pos[o[0]] - pos[m[0]])
                    if best is None or d < best[0]:
                        best = (d, o, m)
        if best is None:
            return None, None
        _, o, m = best
        a, b = (o, m) if pos[o[0]] < pos[m[0]] else (m, o)
        ra, rb = self.records.get(a), self.records.get(b)
        if not (ra and rb):
            return None, None
        return None, list(dict.fromkeys(text.split(" (")[0] for text, _ in self.compare_records(ra, rb, None)["items"]))

    def sequence(self):
        """The releases in order, without compiled ones: a release built from others (the CES cumulative
        file, from the yearly files) isn't the next release after its inputs, so it isn't compared with them."""
        return [r for r in release_order(self.ds) if self.release_kind(r) != "compiled"]

    def built_from(self, rel):
        """The releases a compiled release is built from, as declared; else []."""
        if self.release_kind(rel) != "compiled":
            return []
        return list(declared.release_def(self.ds, rel).get("built_from") or [])

    def changed_pairs(self):
        """Adjacent releases with any difference: a variable added, removed or changed."""
        if not hasattr(self, "_changed_pairs"):
            releases = self.sequence()
            self._changed_pairs = []
            for a, b in zip(releases, releases[1:]):
                added, removed, differ = self.changes(a, b)
                pairs, _, _ = self.pair_changes(a, b)
                linked = {p[1] for p in pairs}
                if (added or removed or any(rank != len(self.CHANGE_RANK) - 1 for *_, rank in pairs)
                        or any((b, *k) not in linked for k, _ in differ)):   # by the comparison when linked
                    self._changed_pairs.append((a, b))
        return self._changed_pairs

    def changes(self, old, new):
        """(added, removed, changed) between two releases, by name and table."""
        def records(rel):
            return {(t, rec["name"]): rec for r, t, rec in self.index.entries if r == rel}
        a, b = records(old), records(new)
        added = sorted(set(b) - set(a), key=str)
        removed = sorted(set(a) - set(b), key=str)
        changed = []
        for k in sorted(set(a) & set(b), key=str):
            fields = [f for f in ("label", "questions", "values", "universe", "description")
                      if a[k].get(f) != b[k].get(f)]
            if fields:
                changed.append((k, fields))
        return added, removed, changed

    def partial_waves(self, rel):
        """{wave text: note} for a release's waves that hold only part of the period (proposed field
        `partial_waves: [{wave, note}]` on a release: Chicago's 2026, through the snapshot date)."""
        r = next((r for r in self.ds.get("releases", []) if r["id"] == rel), {})
        return {str(p.get("wave")): p.get("note") or "" for p in r.get("partial_waves") or []}

    def history_for(self, tab, rec):
        """The history whose names cover this record's release. Two histories can share a name (BRFSS:
        ALCDAY4 of 2016–2022, renamed from ALCDAY5, and an unconnected ALCDAY4 in 2023)."""
        hs = self.histories.get((tab, rec["name"])) or []
        if len(hs) <= 1:
            return hs[0] if hs else None
        waves = {str(w) for w in self.waves.get(rec.get("release"), []) if w is not None} or {str(rec.get("release"))}
        def within(x, w):
            try:
                return int(w["from"]) <= int(x) <= int(w["to"])
            except (KeyError, TypeError, ValueError):
                return x in (str(w.get("from")), str(w.get("to")))
        def covers(h):
            return any(n.get("name") == rec["name"] and any(within(x, n.get("waves") or {}) for x in waves)
                       for n in h.get("names") or [])
        found = [h for h in hs if covers(h)]
        return found[0] if len(found) == 1 else None

    def pair_changes(self, old, new):
        """Each variable in both releases, by the links between them: [(old key, new key, link, comparison,
        rank)], and the records of each release that no link joins to the other."""
        A = {k: rec for k, rec in self.records.items() if k[0] == old}
        B = {k: rec for k, rec in self.records.items() if k[0] == new}
        pairs, seen = [], set()
        for link in self.repo.links:
            f, to = link["from"], link["to"]
            ka = (f.get("release"), f.get("table"), f["name"])
            kb = (to.get("release"), to.get("table"), to["name"])
            if ka[0] == new and kb[0] == old:
                ka, kb = kb, ka
            if ka not in A or kb not in B or (ka, kb) in seen:
                continue
            seen.add((ka, kb))
            c = self.compare_records(A[ka], B[kb], link)
            pairs.append((ka, kb, link, c, self.change_rank(A[ka], B[kb], c)))
        linked_a = {p[0] for p in pairs}
        linked_b = {p[1] for p in pairs}
        # A derived variable (STANDARD.md §5.7) is one variable across releases by its name in a table, joined
        # without a link: pair it so, not as "the same name, not connected" (green, pdt-nhis OBESE_H)
        for ka, ra in A.items():
            kb = (new, ka[1], ka[2])
            if ra.get("derived") and kb in B and B[kb].get("derived") and ka not in linked_a and kb not in linked_b:
                same = {"relations": [], "origin": {"origin": "derived"}}
                c = self.compare_records(ra, B[kb], same)
                pairs.append((ka, kb, same, c, self.change_rank(ra, B[kb], c)))
                linked_a.add(ka)
                linked_b.add(kb)
        return pairs, [k for k in A if k not in linked_a], [k for k in B if k not in linked_b]

    @staticmethod
    def real_items(c):
        return [(x, imp) for x, imp in c["items"] if not x.endswith("first documented")
                and not x.endswith("not documented")]

    def change_rank(self, a, b, c):
        texts = " | ".join(x for x, _ in self.real_items(c) if not x.startswith("the same item, as linked"))
        if c["renumbered"] or c.get("recoded"):
            return 0
        if re.search(r"codes? (added|dropped)|missing-value kinds|data revised", texts):
            return 1
        if "who is included" in texts:
            return 2
        if "question wording" in texts:
            return 3
        if a["name"].upper() != b["name"].upper():
            return 4
        return 5 if texts else 6

    def design_pairs(self, old, new, pairs=()):
        """[(word, old name, new name, connected)] for each file's weights, strata and clusters whose names
        differ (ignoring case) between two releases; connected says whether a link joins the two."""
        def tables(rel):
            r = next((r for r in self.ds.get("releases", []) if r["id"] == rel), {})
            return [t["id"] for t in r.get("tables") or []] or [None]
        linked = {(a[2].upper(), b[2].upper()) for a, b, *_ in pairs}
        out, seen = [], set()
        for tab in tables(new):
            otab = tab if tab in tables(old) else (tables(old)[0] if len(tables(old)) == 1 else None)
            if otab is None and tab is not None:
                continue
            a, b = self.design_of(old, otab), self.design_of(new, tab)
            for field, word in (("weights", "weight"), ("strata", "variance stratum variable"),
                                ("psu", "cluster (PSU) variable")):
                xs, ys = [w["name"] for w in a[field]], [w["name"] for w in b[field]]
                for x, y in zip(xs, ys):
                    if x.upper() != y.upper() and (x, y) not in seen:
                        seen.add((x, y))
                        out.append((word, x, y, (x.upper(), y.upper()) in linked))
        return out

    def compare_records(self, a, b, link):
        """What changed from record a to the next release's record b, for a reader combining releases.

        Returns a dict: items [(short text, important)], renumbered [(label, old, new)], codes [(code, value
        in a, value in b)] for a side-by-side table (or []), texts [(what, before, after)], absent {field: side}, judged [relation]."""
        from .compare import compare_text, strip_refs
        from .diff import code_changes, compare_pair, question
        changes = compare_pair(a, b)
        items, texts, absent, judged = [], [], {}, []
        if a["name"].upper() != b["name"].upper():
            items.append((f"name ({a['name']} → {b['name']})", True))
        for field, getter, word in (("label", lambda r: r.get("label"), "label"),
                                    ("question", question, "question wording"),
                                    ("universe", lambda r: universe_text(r.get("universe")) or None, "who is included"),
                                    ("description", lambda r: r.get("description"), "description")):
            x, y = getter(a), getter(b)
            if not x and not y:
                continue
            if not x or not y:
                absent[field] = "first documented" if y else "not documented"
                if field in ("universe", "question"):
                    items.append((f"{word} {absent[field]}", False))
                continue
            if (changes.get(field) or {}).get("how") == "changed":
                if field == "universe" and minor_wording(x, y):    # "Sample adults age 18+" / "Sample adults 18+"
                    items.append(("universe wording", False))
                    texts.append(("universe wording", x, y))
                    continue
                items.append((word, field != "label"))
                texts.append((word, x, y))
        # Codes: renumbered (a label that moved to another code), added, dropped, relabeled, kind changed.
        va = {v["code"]: v for v in a.get("values") or []}
        vb = {v["code"]: v for v in b.get("values") or []}
        key = lambda v: strip_refs(v.get("label"))
        la, lb = {}, {}
        for v in va.values():
            la.setdefault(key(v), []).append(v["code"])
        for v in vb.values():
            lb.setdefault(key(v), []).append(v["code"])
        renumbered = [(vb[lb[k][0]].get("label"), la[k][0], lb[k][0]) for k in lb
                      if k and len(lb[k]) == 1 and len(la.get(k, [])) == 1 and la[k][0] != lb[k][0]]
        moved_old = {o for _, o, _ in renumbered}
        moved_new = {n for _, _, n in renumbered}
        # A code missing from a release whose codebook lists only codes that occur (sources.yaml
        # lists_only_occurring_codes), where zero cases there is plausible by chance, isn't a change.
        from .diff import lists_only_occurring
        cc = code_changes(a, b, omits=(lists_only_occurring(self.repo, a), lists_only_occurring(self.repo, b)))
        added = [e["code"] for e in cc.get("added", []) if e["code"] not in moved_new]
        dropped = [e["code"] for e in cc.get("dropped", []) if e["code"] not in moved_old]
        relabeled = [e["code"] for e in cc.get("relabeled", []) if e["code"] not in moved_new]
        kinds = [e["code"] for e in cc.get("kind_changed", [])]
        def codes_text(cs):
            return ", ".join(str(c) for c in cs)

        def labeled(cs, side, cap=30):
            """Codes with their labels, "21 Kentucky, 42 Pennsylvania" (yellow, codes_extended), at most cap."""
            shown = [f"{c} {side[c]['label']}" if (side.get(c) or {}).get("label") else str(c) for c in cs[:cap]]
            return "; ".join(shown) + (f"; and {len(cs) - cap} more" if len(cs) > cap else "")    # labels have commas
        if renumbered:
            items.append((f"codes renumbered ({codes_text(sorted({c for _, o, n in renumbered for c in (o, n)}, key=lambda c: natural_code(str(c))))})", True))
        # A code listed with no cases (the codebook's n is 0 where it appears) changes no data: it's marked,
        # and ranked with the minor changes, after codes that have cases.
        empty_added = [c for c in added if (vb.get(c) or {}).get("n") == 0]
        empty_dropped = [c for c in dropped if (va.get(c) or {}).get("n") == 0]
        added = [c for c in added if c not in empty_added]
        dropped = [c for c in dropped if c not in empty_dropped]
        if added:
            items.append((f"codes added ({labeled(added, vb)})", True))
        if dropped:
            items.append((f"codes dropped ({labeled(dropped, va)})", True))
        if empty_added:
            items.append((f"added with no cases ({codes_text(empty_added)})", False))
        if empty_dropped:
            items.append((f"dropped with no cases ({codes_text(empty_dropped)})", False))
        added, dropped = added + empty_added, dropped + empty_dropped
        if kinds:
            items.append((f"missing-value kinds ({codes_text(kinds)})", True))
        # A valid code relabeled in the same release that adds codes with cases suggests the categories were
        # redrawn (HINTS HHInc: 5 "$75,000 or More" becomes "$75,000 to < $100,000" as 6 and 7 are added).
        added_answers = [c for c in added if (vb.get(c) or {}).get("kind") == "valid"]   # not a new missing code
        recoded = [c for c in relabeled if (va.get(c) or {}).get("kind") == "valid"
                   and (vb.get(c) or {}).get("kind") == "valid"] if added_answers else []
        if recoded:
            items.append((f"codes relabeled as others were added ({codes_text(recoded)})", True))
        relabeled = [c for c in relabeled if c not in recoded]
        if relabeled:
            items.append((f"code labels ({codes_text(relabeled)})", True))
        relabeled = relabeled + recoded
        rows = []
        if renumbered or added or dropped or kinds or relabeled:
            show = set(va) | set(vb) if renumbered else set(added + dropped + kinds + relabeled)
            for c in sorted(show, key=lambda c: natural_code(str(c))):
                rows.append((c, va.get(c), vb.get(c)))
        if (changes.get("valid_range") or {}).get("how") == "documented":
            items.append(("valid range", True))
            texts.append(("valid range", "; ".join(range_text(r) for r in valid_ranges(a)) or "none",
                          "; ".join(range_text(r) for r in valid_ranges(b)) or "none"))
        if "implied_decimals" in changes:
            d = changes["implied_decimals"]
            items.append((f"implied decimals ({d['from'] or 0} → {d['to'] or 0})", True))
        if "measure" in changes:
            items.append(("kind of value", False))
        # Relations the link states that the documentation doesn't show: a judgment, or the publisher's word.
        shown = {"universe_changed": bool({"who is included", "universe wording"} & {w for w, _, _ in texts}),
                 "wording_changed": "question wording" in {w for w, _, _ in texts},
                 "codes_changed": bool(renumbered or added or dropped or kinds),
                 "codes_extended": bool(added or dropped),
                 "labels_changed": bool(relabeled or renumbered) or any(w == "label" for w, _, _ in texts)
                 or bool(cc.get("relabeled_text_only")),
                 "range_changed": "valid range" in {w for w, _ in items},
                 "renamed": a["name"].upper() != b["name"].upper(),
                 "rescaled": False}                  # never visible in the documentation (PISA ESCS)
        recoded_out = [(c, va[c].get("label"), vb[c].get("label")) for c in recoded]
        if link and "same_item" in (link.get("relations") or []):
            # A same_item link says the two are the same item, by the publisher's word or a rule that compared them
            # (alpha round 2, §2.6: NHIS's "SA" / "Sample Adult" label; a skip instruction's section number a rule
            # strips). What the documentation's text still shows is listed as that, not as a change, so the page and
            # the link agree and "Check first" doesn't count it.
            kept = ("name (", "implied decimals", "kind of value")     # facts about the values, not the text
            noise = [x for x, _ in items if not x.endswith("documented") and not x.startswith(kept)]
            items = [(x, imp) for x, imp in items if x.endswith("documented") or x.startswith(kept)]
            if noise:
                items.append((f"the same item, as linked; the documentation differs in {', '.join(noise)}", False))
            renumbered, recoded_out = [], []
        if "data_revised" in (link or {}).get("relations", []):
            items.append((f"data revised ({self.how_linked(link)})", True))
        for r in (link or {}).get("relations", []):
            if r in shown and not shown[r]:
                judged.append(r)
                items.append((f"{self.PLAIN_RELATIONS[r][0].lower()} ({self.how_linked(link)})", True))
        items.sort(key=lambda x: not x[1])          # what matters for combining first
        return {"items": items, "renumbered": renumbered, "codes": rows, "texts": texts, "absent": absent,
                "recoded": recoded_out, "judged": judged}

    # ------------------------------------------------------------- terms the facts use

    LONG_LIST = 300     # a release page with more variables than this links to variables.html instead of listing them
    CHANGE_RANK = ("renumbered", "codes", "universe", "wording", "renamed", "other", "nothing")

    PLAIN_RELATIONS = {
        "same_item": ("Same", "no differences found in the documented attributes compared"),
        "renamed": ("Renamed", "the name changed"),
        "codes_changed": ("Codes changed", "the documented codes changed"),
        "codes_extended": ("Codes added or removed", "codes were added or removed, and every code kept its meaning"),
        "labels_changed": ("Labels changed", "the variable or value labels changed"),
        "wording_changed": ("Wording changed", "the question text changed"),
        "universe_changed": ("Who is included changed", "the documented universe (who is included) changed"),
        "range_changed": ("Range changed", "the valid range or a top code moved, and every code kept its meaning"),
        "data_revised": ("Data revised", "the values in the data were revised between releases"),
        "derived_from": ("Built from", "one variable is built from the other"),
        "split_from": ("Split or merged", "one variable became several, or several became one"),
        "merged_into": ("Split or merged", "one variable became several, or several became one"),
        "rescaled": ("Rescaled", "the scale was re-estimated, so values aren’t comparable without the "
                                 "publisher’s linking file"),
    }

    def how_linked(self, link, short=True):
        """How a connection was made, in words: the publisher says so, a rule, or a judgment."""
        o = (link or {}).get("origin") or {}
        if o.get("origin") == "derived":
            return f"the same derived variable ({self.repo_name()}’s, one name across releases)"
        if o.get("origin") == "hand":
            return "a judgment" + (f", {o['date']}" if o.get("date") else "")
        if o.get("origin") == "model":
            return "a model’s judgment" + ("" if o.get("reviewed") else ", not reviewed")
        if o.get("origin") == "rule":
            return "a rule"
        pub = self.ds.get("publisher") or {}
        src = next((s for s in self.repo.sources.get("sources", []) if s.get("id") == o.get("source")), {})
        if src.get("kind") == "code":       # the CES cumulative file's build code, not the documentation
            return "the build code says so (" + esc(re.split(r":", src.get("title") or src["id"])[0]) + ")"
        return f"{pub.get('short_name') or pub.get('name') or 'the publisher'} says so"

    PLAIN_MISSING = {"dk": "don\u2019t know", "refused": "refused", "not_asked": "not asked",
                     "inap": "inapplicable", "no_answer": "no answer", "skipped": "skipped",
                     "not_available": "not released", "uncodeable": "uncodeable", "unknown": "unknown"}

    # ------------------------------------------------------------- facts for a variable's page

    @property
    def pub_short(self):
        """The publisher's short name (NCHS), else its name, else "the publisher"."""
        pub = self.ds.get("publisher") or {}
        return pub.get("short_name") or pub.get("name") or "the publisher"

    @property
    def has_script(self):
        """Whether the repo has scripts/extract.py, so examples can be commands rather than Python."""
        return (self.root / "scripts" / "extract.py").exists()

    def variable_facts(self, lineage):
        """VariableFacts for a variable's page: the latest record of its lineage and what the page
        says about it, as data (pdt.site_variable writes the words)."""
        from .derive import inputs as recipe_inputs
        chain = lineage.latest
        rel, tab, _ = chain.last
        rec = self.records[chain.last]
        key = (rel, tab, rec["name"])
        prov = rec.get("provenance") or {}
        release = next((r for r in self.ds.get("releases", []) if r["id"] == rel), {})
        tdef = next((t for t in release.get("tables") or [] if t["id"] == tab), {}) if tab else {}
        values = rec.get("values") or []
        default = prov.get("codes")
        origins = {}
        for v in values:
            if v.get("kind") != "valid":
                o = v.get("origin") or default
                origins[origin_text(o) if o else ""] = o
        rs = valid_ranges(rec)
        inside = lambda c: any(isinstance(c, (int, float)) and r.get("min") is not None and r.get("max") is not None
                               and r["min"] <= c <= r["max"] for r in rs)
        loc = rec.get("source_location") or {}
        q = (prov.get("fields") or {}).get("questions") or {}
        return VariableFacts(
            rel=rel, tab=tab, rec=rec, key=key, here=self.var_path(rel, tab, rec["name"]),
            applied={a["field"]: a for a in self.index.corrected.get(key, [])},
            provenance=prov, fields_provenance=prov.get("fields") or {},
            table_label=tdef.get("label") or tab, release_label=release.get("label"),
            is_recode=declared.is_role(rec, "recode", rec.get("variable_type") in ("recode", "computed")),
            asked=self.is_asked(rec), has_question=self.has_question(rec),
            has_valid_codes=any(v.get("kind") == "valid" for v in values),
            on_forms=any(a.get("form") is not None for a in rec.get("availability") or []),
            in_several=len(lineage.members) > 1,
            derived_inputs=[n for n in recipe_inputs(rec["derived"]["recipe"]) if (rel, tab, n) in self.page_of]
            if rec.get("derived") else [],
            flag_targets=[(f, (rel, tab, f) in self.records) for f in rec.get("flag_for") or []],
            flags=self.flags_of(*key),
            doc_url=loc.get("url"), doc_source=loc.get("source") if loc else None,
            doc_rest=[(f"under {v}" if k == "anchor" else f"{k.replace('_', ' ')} {v}")
                      for k, v in loc.items() if k != "source"],
            has_doc=bool(loc),
            question_source=q.get("source") if q.get("source") and q.get("source") != loc.get("source") else None,
            question_location=q.get("location"),
            universe=universe_by_wave(rec["universe"]) if rec.get("universe") else [],
            code_list=next((c for c in self.repo.code_lists if c["id"] == rec.get("code_list")), None),
            has_counts=any("n" in v for v in values),
            missing_origins=origins,
            origins_shared=len(origins) == 1 and next(iter(origins.values())) is not None,
            origins_per_code=len(origins) > 1,
            counts_by_wave=[v for v in values if v.get("counts")],
            ranges=rs,
            outside_labeled=[v for v in values if v.get("kind") == "valid"
                             and isinstance(v.get("code"), (int, float)) and not inside(v["code"])],
            range_observed=((prov.get("fields") or {}).get("valid_range") or {}).get("origin") == "data_file",
            other_corrections=[(m, a) for m in lineage.members if m != key for a in self.index.corrected.get(m, [])],
            groups=[g for g in self.repo.groups if any(
                m.get("name") == rec["name"] and m.get("table") in (None, tab) and m.get("release") in (None, rel)
                for m in g["members"])],
            topics=[a for a in self.index.topics if a["target"].get("variable") == rec["name"]
                    and a["target"].get("release") in (None, rel) and a["target"].get("table") in (None, tab)],
        )


    # ------------------------------------------------------------- facts for a release's page

    def release_facts(self, r, tab, recs):
        """ReleaseFacts for one file of a release (or a release without files): what its page states,
        as data (pdt.site_release writes the words)."""
        rel = r["id"]
        tables = r.get("tables") or []
        t = next((t for t in tables if t["id"] == tab), {}) if tab else {}
        order = self.sequence()                     # a compiled release stands apart (built_from)
        i = order.index(rel) if rel in order else -1
        ident = next((x for x in recs if declared.is_role(x, "identifier", x.get("measure") == "identifier")), None)
        ns = [a.get("n") for a in (ident or {}).get("availability") or []]
        pairs = set(self.changed_pairs()) if i >= 0 and len(order) > 1 else set()
        corrected = [(rec, self.index.corrected[(rel, tab, rec["name"])]) for rec in recs
                     if (rel, tab, rec["name"]) in self.index.corrected]
        unsure = [rec for rec, cs in corrected if any(c.get("confidence") != "verified" for c in cs)]
        srcs = {s.get("id"): s for s in self.repo.sources.get("sources", [])}
        sids = list(t.get("sources") or r.get("sources") or [])
        sids += [s for s in r.get("sources") or [] if s not in sids
                 and srcs.get(s, {}).get("kind") in ("release_notes", "user_guide")]   # the release's, not a table's
        # the release's other documents (a survey description: green, §2.6), listed apart: a release-level source
        # may be another table's (NSFG's male recode specifications), so it isn't put in this file's table
        claimed = {x for tt in tables for x in tt.get("sources") or []}
        other_docs = [srcs[s] for s in r.get("sources") or [] if s in srcs and s not in sids and s not in claimed
                      and srcs[s].get("kind") != "data"]
        everywhere = {}
        for rec in recs:
            lin = self.lineage_of((rel, tab, rec["name"]))
            everywhere[rec["name"]] = lin is not None and len({m[0] for m in lin.members}) == len(self.order)
        ids, weights, sp, rel_design = self.file_examples(rel, tab)
        skip = {*ids, *weights, *sp}
        example = next((rec["name"] for rec in recs if rec["name"] not in skip
                        and rec.get("measure") in ("categorical", "ordinal")), None) \
            or next((rec["name"] for rec in recs if rec["name"] not in skip), None)
        counts = {rec["name"]: c for rec in recs if (c := self.single_n(rec)) is not None}
        return ReleaseFacts(
            rel=rel, tab=tab, here=self.release_path(rel, tab), table=t, tables=tables,
            table_label=t.get("label") or tab,
            release_note=" ".join((r.get("note") or "").split()),
            other_tables=[o for o in tables if o["id"] != tab and o["id"] in self.repo.tables.get(rel, {})],
            replaces=order[i - 1] if i > 0 else None,
            replaced_by=order[i + 1] if 0 <= i < len(order) - 1 else None,
            respondent_rows=sum(ns) if ns and all(isinstance(x, int) for x in ns) else None,
            waves=[w for w in self.waves.get(rel, []) if w is not None],
            wave_column=(self.dims.get("wave") or {}).get("column"),
            form=self.dims.get("form") or {},
            n_rows=self.rows_of(recs, t.get("key")), key=t.get("key"), held_waves=self.data_waves(rel, tab),
            references=t.get("references") or [],
            referenced_by=[(o, ref) for o in tables for ref in o.get("references") or []
                           if ref.get("table") == tab and not ref.get("dataset") and tab and o["id"] != tab],
            design=self.design_of(rel, tab),
            earlier=(order[i - 1], (order[i - 1], rel) in pairs) if i > 0 and len(order) > 1 else None,
            later=(order[i + 1], (rel, order[i + 1]) in pairs) if 0 <= i < len(order) - 1 and len(order) > 1 else None,
            first=i == 0 and len(order) > 1, last=i == len(order) - 1 and len(order) > 1,
            in_order=i >= 0 and len(order) > 1,
            built_from=self.built_from(rel),
            n_corrected=len(corrected), n_confirmed=len(corrected) - len(unsure), n_proposed=len(unsure),
            located=any(rec.get("data_location") for rec in recs),
            counts=counts,
            counted_in_data=all(((rec.get("provenance") or {}).get("fields") or {}).get("availability", {}).get("origin")
                                == "data_file" for rec in recs if rec["name"] in counts),
            in_every_release=everywhere,
            sources=[srcs[s] for s in sids if s in srcs], other_docs=other_docs,
            converted=(self.root / "scripts" / "build_data.py").exists() or self.has_script,
            data_path=f"data/processed/{self.ds.get('id')}-{rel}" + (f"-{tab}" if tab else "") + ".parquet",
            coded_example=next((rec["name"] for rec in recs if rec.get("measure") not in ("weight", "identifier")
                                and any(v.get("kind") == "missing" for v in rec.get("values") or [])), None),
            reshaped=self.reshaped(rel, tab, recs),
            implied_decimals=any(x.get("implied_decimals") for x in recs),
            example_ids=ids, example_design=rel_design,
            example_names=list(dict.fromkeys(x for x in [*ids, example, *weights, *sp] if x)),
            revisions=r.get("revisions") or [],
        )


    # ------------------------------------------------------------- facts for the Using page

    def examples(self):
        """Names for the Using page's examples, taken from the records so every example can be run: the
        latest release and its first table, the ID and weight variables, two variables with missing codes
        (the publisher's before the repository's derived ones, then the longest history first, categorical
        before numeric), and two missing types (dk and refused
        when the dataset has them, otherwise the most used)."""
        from collections import Counter
        rels = release_order(self.ds)
        rel = rels[-1] if rels else "<release>"
        tabs = self.repo.tables.get(rel, {})                # the file with the most variables (CPS: person),
        wave_col = (self.dims.get("wave") or {}).get("column")     # preferring one with the wave column (NLSY97)
        tab = max(tabs, key=lambda t: (any(x["name"] == wave_col for x in tabs[t]), len(tabs[t]),
                                       -list(tabs).index(t))) if tabs else None
        recs = [rec for r, t, rec in self.index.entries if r == rel and t == tab]

        def first(measure, rs):
            return next((x["name"] for x in rs if x.get("measure") == measure), None)

        def categorical(x):
            return any(v.get("kind") == "valid" and v.get("label") for v in x.get("values") or [])

        history = Counter(rec["name"].upper() for r, t, rec in self.index.entries if t == tab)
        order = {id(x): i for i, x in enumerate(recs)}
        chosen = sorted((x for x in recs if x.get("variable_type", "response") in ("response", "recode")
                         and any(v.get("kind") == "missing" for v in x.get("values") or [])),
                        key=lambda x: (bool(x.get("derived")), -history[x["name"].upper()], not categorical(x),
                                       order[id(x)]))
        ids, weights, sp, _ = self.file_examples(rel, tab) if rels else ([], [], [], {})
        skip = {*ids, *weights, *sp}
        chosen = [x for x in chosen if x["name"] not in skip]
        if len(chosen) < 2:     # nothing with missing codes (ATUS summary minutes): any substantive variable
            chosen += [x for x in recs if x not in chosen and x["name"] not in skip
                       and x.get("measure") not in ("identifier", "weight") and x.get("variable_type") != "imputation_flag"
                       ][:2 - len(chosen)]
        vars_ = chosen[:2]
        # the kinds of missing value the chosen variables have, if they're categorical (a numeric column given
        # text for its missing values becomes a text column)
        present = Counter(t for x in vars_ if x.get("measure") not in ("continuous", "count", "weight", "identifier")
                          for v in x.get("values") or [] if v.get("kind") == "missing"
                          for t in v.get("missing_types") or [])
        top = [t for t in ("dk", "refused") if present.get(t)]
        top += [t for t, _ in present.most_common() if t not in top and t not in ("inap", "not_asked")][:2 - len(top)]
        labels = same_text_for_shared_codes(
            {t: "DK" if t == "dk" else self.PLAIN_MISSING.get(t, t).capitalize() for t in top[:2]}, vars_)
        earlier = next((r for r in reversed(rels[:-1]) if tab in self.repo.tables.get(r, {})), None)
        prev = [rec for r, t, rec in self.index.entries if r == earlier and t == tab] if earlier else []
        e_ids, e_weights, e_sp, _ = self.file_examples(earlier, tab) if earlier else ([], [], [], {})
        return {"rel": rel, "tab": tab, "id": ids[0] if ids else first("identifier", recs),
                "ids": ids, "weights": weights, "sp": sp,
                "weight": weights[0] if weights else first("weight", recs),
                "vars": [x["name"] for x in vars_], "missing": labels, "earlier": earlier,
                "earlier_id": e_ids[0] if e_ids else first("identifier", prev),
                "earlier_ids": e_ids, "earlier_sp": e_sp,
                "earlier_weight": e_weights[0] if e_weights else first("weight", prev),
                "earlier_names": {x["name"].upper(): x["name"] for x in prev}}

    def using_facts(self):
        """UsingFacts for the Using page: the examples and what the records have, as data
        (pdt.site_using writes the words)."""
        from collections import Counter
        ds = self.ds
        terms = ds.get("terms") or {}
        dr = ds.get("data_release") or {}
        ex = self.examples()
        rel, tab = ex["rel"], ex["tab"]
        srcs = {x.get("id"): x for x in self.repo.sources.get("sources", [])}
        latest_rel = next((r for r in ds.get("releases", []) if r["id"] == rel), {})
        entries = self.index.entries
        recs = [rec for _, _, rec in entries]
        types, kinds, origins, relations = self.counts()
        used = [t for t, _, _ in vocab.MISSING_TYPES if types.get(t)]
        latest = release_order(ds)[-1] if ds.get("releases") else None
        show_codes = False
        if used:
            variety = Counter((v.get("missing_types") or [None])[0] for r, _, rec in entries if r == latest
                              for v in {(str(x.get("code")), x.get("label")): x for x in rec.get("values") or []
                                        if x.get("kind") == "missing"}.values())
            show_codes = self.waves_in_file or (used and max(variety.get(t, 0) for t in used) <= 12
                                                and len({(str(v.get("code")), (v.get("label") or "").lower())
                                                         for r, _, rec in entries if r == latest
                                                         for v in rec.get("values") or []
                                                         if v.get("kind") == "missing"}) <= 6)
        names = list(dict.fromkeys(n for n in [*ex.get("ids", []), *ex["vars"], *ex.get("weights", []),
                                               *ex.get("sp", [])] if n))
        stack_var = next((v for v in ex["vars"] if v.upper() in ex["earlier_names"]), None)
        stack_rec = next((x for r_, t_, x in entries if r_ == rel and t_ == tab and x["name"] == stack_var), {})
        flags = [(rec["name"], rec["flag_for"][0]) for rec in recs
                 if declared.is_role(rec, "flag", rec.get("variable_type") == "imputation_flag") and rec.get("flag_for")]
        return UsingFacts(
            examples=ex, rel=rel, tab=tab, latest=latest,
            multi=len(release_order(ds)) > 1,
            types=types, kinds=kinds, relations=relations,
            data_release=dr if terms.get("data") == "ship" and dr.get("url") else None,
            manual_data=any(srcs.get(x, {}).get("kind") == "data" and srcs.get(x, {}).get("acquisition") == "manual"
                            for x in latest_rel.get("sources") or []),
            all_manual=all(srcs.get(x, {}).get("acquisition") == "manual" for x in latest_rel.get("sources") or []),
            data_example=f"data/processed/{ds.get('id')}-{rel}" + (f"-{tab}" if tab else "") + ".parquet",
            extract_names=names,
            divisor={rec["name"]: 10 ** rec["implied_decimals"] for rec in recs if rec.get("implied_decimals")},
            decimals=sorted({rec["name"] for rec in recs if rec.get("implied_decimals")},
                            key=lambda n: (n != ex.get("weight"), n)),
            waves=[w for w in self.waves.get(rel, []) if w is not None],
            reference_period=next((r.get("reference_period", {}).get("note") for r in reversed(ds.get("releases", []))
                                   if (r.get("reference_period") or {}).get("note")), None),
            stack_var=stack_var,
            stack_var_numeric=stack_rec.get("measure") in ("continuous", "count", "weight", "identifier"),
            names_split=any(len(v) > 1 for v in self.by_name().values()),
            reshaped=self.reshaped(rel, tab, recs),
            located=any(rec.get("data_location") for rec in recs),
            has={f: any(r.get(f) for r in recs)
                 for f in ("description", "universe", "questions", "valid_range", "notes", "topics")},
            universe_not_asked=any(r.get("universe") and not self.is_asked(r) for r in recs),
            several_availability=any(len(r.get("availability") or []) > 1 for r in recs),
            availability_dims=any(d in a for r in recs for a in r.get("availability") or [] for d in AVAIL_DIMS),
            missing_used=used, show_missing_codes=show_codes,
            flags=flags,
            rule_links=any((l.get("origin") or {}).get("origin") == "rule" for l in self.repo.links),
            same_name_links=any("same_name" in str((l.get("origin") or {}).get("rule", "")) for l in self.repo.links),
            agent_notes=(self.root / "AGENT_NOTES.md").exists(),
        )


from dataclasses import dataclass, field  # noqa: E402


@dataclass
class VariableFacts:
    """What a variable's page states about the latest record of its lineage, as data."""
    rel: str
    tab: object
    rec: dict
    key: tuple
    here: str
    applied: dict                       # {field: correction applied}
    provenance: dict
    fields_provenance: dict
    table_label: object
    release_label: object
    is_recode: bool                     # NCHS's recode or computed variable
    asked: bool                         # an answer to a question
    has_question: bool
    has_valid_codes: bool
    on_forms: bool                      # availability names forms (ballots)
    in_several: bool                    # the lineage has records in more than one release
    derived_inputs: list                # a derived variable's inputs that have pages
    flag_targets: list                  # [(name, has a record)] this variable flags
    flags: list                         # the imputation flags that mark this variable
    doc_url: object
    doc_source: object
    doc_rest: list                      # the location in the document: "under X", "page 3"
    has_doc: bool
    question_source: object             # the question text's source, when it isn't the record's
    question_location: object
    universe: list                      # [(text, waves or None)]
    code_list: object                   # the shared code list it uses
    has_counts: bool
    missing_origins: dict               # {origin text: origin} of the missing codes
    origins_shared: bool                # every missing code classified one way
    origins_per_code: bool              # classified in different ways: said on each code
    counts_by_wave: list                # values with counts by wave
    ranges: list
    outside_labeled: list               # valid labeled codes outside the ranges
    range_observed: bool                # the range comes from the data, not the documentation
    other_corrections: list             # [(member, applied)] in the lineage's other releases
    groups: list
    topics: list = field(default_factory=list)


@dataclass
class ReleaseFacts:
    """What a release's page (one file of it) states, as data."""
    rel: str
    tab: object
    here: str
    table: dict                         # the table's definition, {} for a release without tables
    tables: list                        # the release's tables
    table_label: object
    release_note: str
    other_tables: list                  # the release's other tables that the repository has
    replaces: object                    # the release before it, in order
    replaced_by: object
    respondent_rows: object             # rows of a file with waves: the identifier's counts, summed
    waves: list
    wave_column: object
    form: dict                          # the form dimension (ballots)
    n_rows: object
    key: object
    held_waves: list                    # the waves the converted file holds, when not all
    references: list                    # this file's rows point to other files' rows
    referenced_by: list                 # [(table, reference)]: other files' rows point here
    design: dict                        # design_of
    earlier: object                     # (release, changes found) before it
    later: object                       # (release, changes found) after it
    first: bool
    last: bool
    in_order: bool
    built_from: list                    # a compiled release's inputs, declared
    n_corrected: int                    # variables with corrections
    n_confirmed: int
    n_proposed: int
    located: bool                       # columns in a fixed-width file
    counts: dict                        # {name: single nonmissing count}
    counted_in_data: bool               # the counts are from the data file, not the documentation
    in_every_release: dict              # {name: in every release}
    sources: list                       # the publisher's files for it, unsorted
    other_docs: list                    # the release's other documents, not this file's (a survey description)
    converted: bool                     # the repo writes a converted file
    data_path: str
    coded_example: object               # a variable with missing-value codes
    reshaped: bool
    implied_decimals: bool
    example_ids: list
    example_design: object
    example_names: list
    revisions: list


@dataclass
class UsingFacts:
    """What the Using page states about the repository, as data."""
    examples: dict                      # SiteModel.examples
    rel: str                            # the examples' release and table
    tab: object
    latest: object
    multi: bool                         # more than one release
    types: dict                         # counts of missing types, kinds and relations (SiteModel.counts)
    kinds: dict
    relations: dict
    data_release: object                # the repo's data release, when its terms let it ship the data
    manual_data: bool                   # the latest release's data file is downloaded by hand
    all_manual: bool
    data_example: str
    extract_names: list
    divisor: dict                       # {name: 10 ** implied decimals}
    decimals: list                      # names with implied decimals, the example's weight first
    waves: list
    reference_period: object
    stack_var: object                   # a variable in both releases of the stacking example
    stack_var_numeric: bool
    names_split: bool                   # a name in more than one lineage
    reshaped: bool
    located: bool
    has: dict                           # {field: any record has it}
    universe_not_asked: bool            # a universe on a variable that isn't a question
    several_availability: bool
    availability_dims: bool
    missing_used: list                  # the missing types the records use, in vocabulary order
    show_missing_codes: bool            # few enough codes per kind to list them
    flags: list                         # [(flag, variable it flags)]
    rule_links: bool
    same_name_links: bool
    agent_notes: bool
