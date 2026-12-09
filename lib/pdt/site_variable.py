"""A variable's page: its facts, codes, how to get it, and its history across releases. Part of the Site class (pdt.site), split out (Task 82)."""

import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote, unquote
from . import __version__
from .check import Repo
from .search import Index
from .ranges import notes as range_notes, range_text, valid_ranges
from .views import (AVAIL_DIMS, generator_hash, inputs_hash, natural, origin_text, release_order, sort_key, wave_list,
                    wave_summary, when_text)
from .universe import universe_by_wave, universe_text
from . import declared, vocab

from .sitecommon import *  # noqa: F401,F403


class SiteVariablePages:
    def variable_page(self, lineage):
        F = self.variable_facts(lineage)       # the facts (pdt.sitemodel); this method writes the words
        rel, tab, rec, key, here, applied = F.rel, F.tab, F.rec, F.key, F.here, F.applied
        body = []
        pub_short = self.pub_short
        repo = self.repo_name()
        has_script = self.has_script
        prov, fields_prov = F.provenance, F.fields_provenance
        if rec.get("label"):
            body.append(f'<p class="label">{esc(rec["label"])}{mark(applied, "/label")}</p>')
        if rec.get("derived"):
            # STANDARD.md §5.7: first, that it's the repository's, how it's computed, and from what
            from .derive import describe
            d = rec["derived"]
            links = ", ".join(self.link(here, self.var_path(rel, tab, n), n) for n in F.derived_inputs)
            body.append(f'<p class="derived"><b>Derived by {esc(repo)}, not {esc(pub_short)}’s variable.</b> '
                        f'Computed as {esc(describe(d["recipe"]))}, from {links}.'
                        + (f' {esc(" ".join(d["note"].split()))}' if d.get("note") else "") + "</p>")

        rlabel = F.release_label
        where = (release_file(rel, F.table_label) if tab
                 else f"{rlabel} (release {rel})" if rlabel else f"release {rel}")
        asked = F.asked
        who = "who was asked" if asked else "who is included"
        # a variable declared as recorded rather than asked (an interviewer's observation, paradata) has no
        # question to list, even where the documentation gives text (the GSS's year: "GSS year")
        unasked = rec.get("role") in ("administrative", "observed", "identifier", "weight", "design")
        quoted = F.has_question and not unasked and not F.is_recode    # a recode's text is its definition
        parts = (["the question"] if quoted else []) + ([who] if rec.get("universe") else [])
        codes = ("the response codes" if asked and F.has_valid_codes else "its values" if asked
                 else ("its definition and " if F.is_recode and not quoted else "its ")
                 + ("codes" if F.has_valid_codes else "values"))
        what = ", ".join(parts + [codes])
        if self.waves_in_file and rec.get("availability"):
            what += f", the {self.plural('wave')}" + (f" and {self.plural('form')}" if F.on_forms else "") \
                + (" " + self.asked() if quoted else " it covers")
        intro = (f"This page documents <code>{esc(rec['name'])}</code> in {esc(where)}: {what}, and how to load it. "
                 "It also " + ("traces how it changed across releases and " if F.in_several else "")
                 + "shows where each fact came from.")
        body.append(f"<p>{intro}</p>")

        # The facts at a glance
        facts = [("Release", self.link(here, self.release_path(rel, tab), rel + (f" / {tab}" if tab else "")))]
        if rec.get("published_name"):
            facts.append(("Name in the file", f"<code>{esc(rec['published_name'])}</code>, as {esc(pub_short)} "
                          f"spells it; {esc(repo)} writes every name in {esc(self.ds['naming']['standard_case'])}"
                          f"case, so the records and extracts call it <code>{esc(rec['name'])}</code>"))
        if self.waves_in_file and self.years_text(rec, rel):
            facts.append((esc(self.plural("wave").capitalize()), esc(self.years_text(rec, rel))))
        answers = self.answers_text(rec)
        if answers:
            facts.append(("Nonmissing values", answers))
        kind = self.kind_text(rec, self.signature.get(key, {}))
        if kind:
            facts.append(("Kind of answer" if asked else "Kind of value", kind))
        if rec.get("imputed"):
            flags = self.flags_of(rel, tab, rec["name"])
            facts.append(("Imputed", f"{esc(pub_short)} filled in missing answers by imputation, so some values are "
                          "imputed rather than reported" + (
                              "; " + " and ".join(f"<code>{esc(f)}</code>" for f in flags)
                              + (" marks" if len(flags) == 1 else " mark") + " which" if flags else "")
                          + mark(applied, "/imputed")))
        if rec.get("units"):
            facts.append(("Units", esc(rec["units"])))
        places = rec.get("implied_decimals")
        if places:
            facts.append(("Stored as", f"a number without its decimal point: {places} implied decimal place"
                          f"{'s' if places > 1 else ''}, so {esc(decimal_example(10 ** places))}. "
                          f"An extract divides by {10 ** places:,}; <code>--original</code> keeps "
                          f"{esc(pub_short)}’s number."))
        targets = [self.link(here, self.var_path(rel, tab, f), f) if known else f"<code>{esc(f)}</code>"
                   for f, known in F.flag_targets]
        if targets:
            which = targets[0] if len(targets) == 1 else ", ".join(targets) + f" ({len(targets)})"
            facts.append(("Flag for", which + (
                (f": it marks the values of {targets[0]} that {esc(pub_short)} imputed during processing"
                 if len(targets) == 1 else f": it gives the imputation status of the record these values belong to, "
                 f"as {esc(pub_short)} codes it")
                if declared.is_role(rec, "flag", rec.get("variable_type") == "imputation_flag") else "") + "."))
        flags = F.flags
        if flags:
            facts.append(("Imputed values", f"{esc(pub_short)} imputed some values during processing; "
                          + ", ".join(self.link(here, self.var_path(rel, tab, f), f) for f in flags)
                          + (" marks" if len(flags) == 1 else " mark") + " which. An extract keeps the imputed values."))
        if rec.get("code_of"):
            facts.append(("Stands for", self.code_of_text(here, rec)))
        if rec.get("data_location"):
            facts.append(("Columns", columns_text(rec["data_location"]) + f" in {esc(rel)}’s fixed-width data file"))
        if len(self.order) > 1:
            facts.append(("Other releases", self.other_releases_text(rec, rel, lineage, pub_short, repo)))
        docs = []
        if F.doc_url:
            from urllib.parse import urlparse
            docs.append(f'<a href="{esc(F.doc_url)}">{esc(urlparse(F.doc_url).netloc)}, '
                        f'{esc(rec["name"])}</a>')
        elif F.has_doc:
            rest = ", ".join(F.doc_rest)
            docs.append(self.source_ref(F.doc_source) + (f", {esc(rest)}" if rest else ""))
        if F.question_source:
            docs.append(self.source_ref(F.question_source)
                        + (f", {esc(F.question_location)}" if F.question_location else ""))
        if docs:
            facts.append((f"{esc(pub_short)}’s documentation", "; ".join(docs)))
        body.append(dl(facts))

        if rec.get("description"):
            body.append(f"<h2>Description{mark(applied, '/description')}</h2>{text_block(rec['description'])}")
        elif (got := self.carried(lineage, "description", skip=key)):
            body.append(f"<h2>Description</h2><p class=\"origin\">From {esc(pub_short)}’s {esc(got[1])} "
                        f"documentation; its {esc(rel)} documentation gives none.</p>{text_block(got[0])}")

        if rec.get("repo_note"):        # the repository's own note, beside the publisher's description (yellow)
            who = (fields_prov or {}).get("repo_note") or {}
            by = ", ".join(x for x in (who.get("author"), who.get("date")) if x)
            body.append(f"<h2>{esc(repo)}’s note</h2>{text_block(rec['repo_note'])}"
                        + (f'<p class="origin">{esc(by)}</p>' if by else ""))

        if F.has_question:
            body.append("<h2>Question</h2>" if not F.is_recode
                        else f"<h2>Definition</h2><p>As {esc(pub_short)} gives it:</p>")
            for i, q in enumerate(rec["questions"]):
                where = []
                for dim, k in (("wave", "waves"), ("form", "forms"), ("mode", "modes")):
                    if q.get(k):
                        where.append(f"{self.dim_label(dim)}s {', '.join(map(str, q[k]))}")
                if len(rec["questions"]) > 1 or where:
                    head = ("Text" if declared.is_role(rec, "recode", rec.get("variable_type") in ("computed", "recode")) else "Wording") + (
                        f" in {self.waves_text(q['waves'])}" if q.get("waves") else f" {i + 1}")
                    rest = [w for w in where if not w.startswith(self.dim_label("wave"))] if q.get("waves") else where
                    body.append(f"<h3>{esc(head)}{': ' + esc('; '.join(rest)) if rest else ''}</h3>")
                text = q.get("text", "")
                if q.get("number") and not str(text).startswith(str(q["number"])):
                    text = f"{q['number']}. {text}"
                body.append(text_block(text) + mark(applied, f"/questions/{i}/text"))
                if q.get("instructions") or q.get("note"):
                    body.append(dl([(k.capitalize(), esc(q[k])) for k in ("instructions", "note") if q.get(k)]))

        if rec.get("universe"):
            parts = F.universe
            head = f"<h2>{who[0].upper() + who[1:]}{mark(applied, '/universe')}</h2>"
            if rec.get("universe_plain"):
                head += (f"<p>{esc(rec['universe_plain'])} <span class=\"origin\">("
                         + self.plain_origin(fields_prov.get("universe_plain") or {}, short=True) + ")</span></p>")
            head += f"<p>As {esc(pub_short)} states it:</p>"
            if len(parts) == 1 and parts[0][1] is None:
                body.append(head + text_block(parts[0][0]))
            else:  # a universe by wave (STANDARD.md §4.1)
                body.append(head + table([self.dim_label("wave").capitalize() + "s", "Universe"],
                                         [[esc(", ".join(map(str, w or []))), esc(t)] for t, w in parts]))

        values = rec.get("values") or []
        if values:
            default = prov.get("codes")
            body.append("<h2>Codes</h2>")
            cl = F.code_list
            if cl is not None:
                n_list = len(cl["codes"])
                own = len(values) > n_list
                body.append(f'<p>{"The first " if own else "The "}{n_list:,} codes are the shared code list '
                            f'{esc(cl.get("label") or cl["id"])}, used by every variable that names it'
                            + (f' (<span class="origin">{self.plain_origin(cl["origin"])}</span>)' if cl.get("origin") else "")
                            + ("; the rest are this variable's own." if own else ".") + "</p>")
            counts = F.has_counts
            origins = F.missing_origins
            shared = F.origins_shared
            per_code = F.origins_per_code        # codes classified in different ways: say so on each row
            rows = []
            for i, v in enumerate(values):
                anchor = f' id="code-{esc(v.get("code"))}"' if cl is not None else ""  # code_of links here
                row = [f"<code{anchor}>{esc(v.get('code'))}</code>",
                       esc(v.get("label")) + mark(applied, f"/values/{i}/label") + retired_note(v)
                       + self.columns_for_code(here, rec.get("code_list"), v.get("code"))
                       + (f'<br><span class="origin">Note: {esc(v["note"])}</span>' if v.get("note") else ""),
                       self.means_text(v), self.in_extract_text(v, has_script)]
                if counts:
                    row.insert(2, f'<span class="num">{v["n"]:,}</span>' if isinstance(v.get("n"), int) else "")
                if per_code:
                    o = v.get("origin") or (default if v.get("kind") != "valid" else None)
                    row.append(self.plain_origin(o, short=True) if o else "")
                rows.append(row)
            headers = ["Code", "Label", "Status", "In an extract"] + (["Decided by"] if per_code else [])
            if counts:
                headers.insert(2, "Cases")
            body.append(table(headers, rows))
            notes = []
            by_wave = F.counts_by_wave
            if counts:
                notes.append(f"Cases are the counts in {esc(pub_short)}’s codebook for this release"
                             + (f", summed over its {esc(self.plural('wave'))}; the counts for each "
                                f"{esc(self.dim_label('wave'))} are below, and a code whose label changed between "
                                f"{esc(self.plural('wave'))} (see its note) counts every label under it."
                                if by_wave else "."))
            if shared:
                notes.append("Which codes are missing values, and of what kind: "
                             + self.plain_origin(next(iter(origins.values()))))
            if any(v.get("kind") == "missing" for v in values):
                notes.append(f"The converted file keeps each missing-value code in the companion column "
                             f"<code>{esc(rec['name'])}__code</code>; an extract leaves it out unless you ask for it "
                             + ("with <code>--codes</code>." if has_script else "with <code>codes=True</code>."))
            body.append("".join(f"<p>{n}</p>" for n in notes))
            if by_wave and len(by_wave) <= 30:
                body.append(self.counts_by_wave_table(by_wave, rel))
        if F.ranges and rec.get("measure") != "identifier":
            rs = F.ranges
            places = rec.get("implied_decimals")
            head = "Valid range" if len(rs) == 1 else "Valid ranges"
            items = [(head + (", as stored" if places else ""), "<br>".join(esc(range_text(r)) for r in rs))]
            if places:
                scale = lambda x: x / 10 ** places if isinstance(x, (int, float)) else x
                items.append((f"{head}, after an extract divides by {10 ** places:,}", "<br>".join(
                    esc(range_text(dict(r, min=scale(r.get("min")), max=scale(r.get("max"))))) for r in rs)))
            if range_notes(rec):
                items.append(("Range note", "<br>".join(esc(n) for n in range_notes(rec))))
            outside = F.outside_labeled
            if outside and len(outside) <= 5:      # FARS AGE 0 "Less than One Year"; ANES 97 "97-100 Degrees"
                items.append(("Labeled values outside the range", "; ".join(
                    f"{esc(v['code'])} = {esc(v.get('label') or '')}" for v in outside)))
            body.append(dl(items))
            segments = self.value_segments(rec)
            if segments:
                body.append("<p>Some values in the range have their own labels, so not every value is a plain "
                            "number:</p>" + table(["Values", "Meaning"], segments)
                            + "<p>An extract keeps these values as they are, including the labeled ones.</p>")
            if F.range_observed:
                body.append('<p class="origin">The range is observed: the smallest and largest values in '
                            f"{esc(pub_short)}’s data file, not documented bounds.</p>")
            else:
                body.append(f'<p class="origin">The range is from {esc(pub_short)}’s documentation: its bounds, not '
                            "the smallest and largest values in the data.</p>")

        av = rec.get("availability") or []
        if av and not (answers and len(av) == 1 and not any(d in av[0] for d in AVAIL_DIMS)):
            if self.waves_in_file:
                head = self.plural("wave").capitalize() + (f" and {self.plural('form')}" if any(
                    a.get("form") is not None for a in av) else "")
                body.append(f"<h2>{esc(head)}</h2>")
            else:
                body.append(f"<h2>Availability</h2><p>{esc(self.availability_summary(rec, rel))}</p>")
            body.append(self.availability_table(rec, self.waves[rel]))
            caution = self.years_caution(rel)
            if caution:
                body.append(caution)

        history = self.history_for(tab, rec)
        if history:
            body.append(self.history_table(history))

        if rec.get("notes"):
            notes = rec["notes"] if isinstance(rec["notes"], list) else [rec["notes"]]
            body.append(f"<h2>Notes{mark(applied, '/notes')}</h2>" + "".join(text_block(n) for n in notes))
        elif (got := self.carried(lineage, "notes", skip=key)):
            notes = got[0] if isinstance(got[0], list) else [got[0]]
            body.append(f"<h2>Notes</h2><p class=\"origin\">From {esc(pub_short)}’s {esc(got[1])} documentation; "
                        f"its {esc(rel)} documentation has none.</p>" + "".join(text_block(n) for n in notes))

        own = {}                        # the repository's notes on the releases this variable is in (§2.5)
        for r_ in dict.fromkeys(m[0] for m in lineage.members):
            note_ = " ".join((next((x for x in self.ds.get("releases", []) if x["id"] == r_), {}).get("repo_note")
                              or "").split())
            if note_:
                own.setdefault(note_, []).append(r_)
        from .chains import span as span_
        if own:
            body.append(f"<h2>{esc(repo)}’s notes on its releases</h2>" + "".join(
                f"<p><b>{esc(span_(rs, self.order))}</b>: {autolink(n)}</p>" for n, rs in own.items()))
        # Releases whose publisher's file lacks it, as each release declares (§2.4): one line per note and source
        from .declared import declared_absent, nearest_name
        held = {m[0] for m in lineage.members}
        gone_by = {}
        for r_ in self.order:
            # a release without the lineage's table (NHIS samadult before 2019, for an adult variable): its
            # declaration in whatever table it gives (green, §2.4)
            other = lineage.latest.table not in self.repo.tables.get(r_, {})
            near = nearest_name([(m[0], m[2]) for m in lineage.members], r_, self.order)
            gone = None if r_ in held or not near else declared_absent(self.ds, r_, lineage.latest.table, [near],
                                                                       any_table=other)
            if gone:
                gone_by.setdefault((" ".join((gone.get("note") or "").split()).rstrip("."), gone["source"]), []).append(r_)
        if gone_by:
            body.append("<h2>Releases without it</h2>" + "".join(
                f"<p>{esc(pub_short)}’s {esc(span_(rs, self.order))} "
                + ("files don’t" if len(rs) > 1 else "file doesn’t") + " have it"
                + (f": {esc(note_)}" if note_ else "") + f" ({self.source_ref(src)}).</p>"
                for (note_, src), rs in gone_by.items()))
        body.append(self.get_data_section(rec, rel, tab, has_script, repo, here))

        others = F.other_corrections
        if applied or others:
            body.append("<h2>Corrections</h2>")
            if others and not applied:
                body.append(f"<p>None in {esc(rel)}. These are in other releases on this page.</p>")
            for m, a in [(key, a) for a in applied.values()] + others:
                c = self.corrections[a["id"]]
                if m != key:
                    body.append(f'<p class="label">In {esc(m[0])}' + (f" / {esc(m[1])}" if m[1] else "")
                                + (f" (as <code>{esc(m[2])}</code>)" if m[2] != rec["name"] else "") + ":</p>")
                ev = "".join(f"<li>{esc(e.get('citation'))}"
                             + (f' — <a href="{esc(e["url"])}">{esc(e["url"])}</a>' if e.get("url") else "")
                             + (f'<blockquote>{esc(e["quote"])}</blockquote>' if e.get("quote") else "")
                             + "</li>" for e in c.get("evidence", []))
                up = c.get("upstream") or {}
                upstream = esc({"not_filed": f"not reported to {pub_short}", "filed": f"reported to {pub_short}",
                                "acknowledged": f"reported; {pub_short} acknowledged it",
                                "fixed": f"reported; {pub_short} fixed it", "declined": f"reported; {pub_short} declined it"}
                               .get(up.get("status"), up.get("status", ""))) + (
                    f' — <a href="{esc(up["url"])}">{esc(up["url"])}</a>' if up.get("url") else "")
                body.append(f'<div class="correction"><p><code>{esc(c["target"]["field"])}</code>: '
                            f'{esc(c["problem"])}</p>'
                            + dl([("Original", text_block(correction_value(c["original"]))),
                                  ("Corrected", text_block(correction_value(c["corrected"]))),
                                  ("Status", STATUS[c["confidence"] == "verified"]
                                   + ("" if c["confidence"] == "verified" else
                                      f": {esc(repo)}’s reading, not confirmed by evidence")),
                                  ("Evidence", f"<ul>{ev}</ul>"),
                                  ("Reported upstream", upstream),
                                  ("Date", esc(c.get("date")))])
                            + "</div>")

        groups = F.groups
        if groups:
            body.append("<h2>Groups</h2><ul>" + "".join(
                f"<li>{esc(self.group_kind_word(g['kind']))}: "
                f"{self.link(here, self.group_path(g['id']), self.group_title(g))} "
                f"({len({m.get('name', '').upper() for m in g['members']})} variables)</li>"
                for g in groups) + "</ul>")

        if F.in_several:
            body.append(self.across_section(here, lineage))
        body.append(self.same_name_section(here, lineage))

        links = [x for m in lineage.members for x in self.links_for(*m, here=here)]
        if links:
            body.append("<h2>Other links</h2><ul>" + "".join(dict.fromkeys(links)) + "</ul>")

        topics = sorted({(a["value"], self.plain_origin(a["origin"], short=True)) for a in F.topics})
        if topics:
            body.append("<h2>Topics</h2><p>Annotations, for finding variables; not facts about "
                        "the data.</p><ul>" + "".join(
                            f'<li>{esc(v)} <span class="origin">{esc(o)}</span></li>' for v, o in topics)
                        + "</ul>")

        rows = []
        rec_o = prov.get("record") or {}
        def same_doc(o):        # from the same document as the record, by the publisher: no row of its own
            return (rec_o and o.get("origin") == rec_o.get("origin") == "publisher"
                    and o.get("source") == rec_o.get("source") and not o.get("location"))
        # A field the record doesn't have (values, for a variable with no codes) gets no row.
        fields_prov = {f: o for f, o in fields_prov.items() if f not in rec or rec.get(f) not in (None, [], {}, "")}
        folded = [(f, o) for f, o in fields_prov.items() if same_doc(o)]
        if rec_o:
            text = self.plain_origin(rec_o)
            bare = []
            for f, o in folded:
                label = self.PLAIN_FIELDS.get(f, f.replace("_", " ").capitalize())
                note = o.get("note") or ""
                if not note:
                    bare.append(lower_first(label))
                    continue
                text += "<br>" + (esc(note) if note.lower().startswith(label.lower())
                                  else esc(label) + f": {esc(note)}")
            if bare:
                text += "<br>Also from it: " + esc(join_and(bare)) + "."
            rows.append([self.PLAIN_FIELDS["record"], text])
        if prov.get("codes"):
            rows.append([self.PLAIN_FIELDS["codes"], self.plain_origin(prov["codes"])])
        plain_value = {"measure": self.PLAIN_MEASURE, "variable_type": self.PLAIN_VARIABLE_TYPE,
                       "storage_type": self.PLAIN_STORAGE, "role": self.PLAIN_ROLE}
        # Fields with the same origin, source and note share a row ("Valid range, Codes and labels").
        merged = {}
        for f, o in fields_prov.items():
            if (f, o) in folded:
                continue
            label = self.PLAIN_FIELDS.get(f, f.replace("_", " ").capitalize())
            if f in plain_value and rec.get(f):
                label += f" ({plain_value[f].get(rec[f], rec[f])})"
            merged.setdefault(self.plain_origin(o), []).append(label)
        for source_text, labels in merged.items():
            rows.append([esc(", ".join([labels[0]] + [lower_first(x) for x in labels[1:]])), source_text])
        for prop, d in sorted(self.signature.get(key, {}).items()):
            rows.append([(("Answer scale" if asked else "Scale") if prop == "scale_signature" else esc(prop.replace("_", " ").capitalize()))
                         + f" ({esc(signature_text(d['value']))})",
                         self.plain_origin({"origin": "rule", "rule": d.get("rule"),
                                            "rule_version": d.get("rule_version"), "note": d.get("note")})])
        if rows:
            body.append("<h2>Where each fact came from</h2>" + table(["Fact", "Source"], rows))
        if rec.get("extensions"):
            body.append(self.extensions_section(here, rec))
        crumbs = [(self.release_path(rel, tab), rel + (f" / {tab}" if tab else ""))]
        # titled by the lineage's name, which is the page's (STANDARD.md §5.5), not the newest release's name: YRBS's
        # q41.html was titled "q40" (orange 3)
        title = unquote(here.rsplit("/", 1)[-1].removesuffix(".html"))
        if title.lower() != rec["name"].lower():
            body.insert(0, f'<p class="names">{esc(rec["name"])} in {esc(rel)}; each release’s name is under '
                           f'{"Across releases" if F.in_several else "Get the data"}.</p>')
        self.page(here, title, "\n".join(body), crumbs)

    def across_section(self, here, lineage):
        """The variable in each release, each compared with the release before: a generated summary, what
        to check before combining, a row per release, and each change side by side. The documentation's
        differences only; never that two releases measure the same thing (guideline 3)."""
        from .chains import span
        pub = self.ds.get("publisher") or {}
        pub_short = pub.get("short_name") or pub.get("name") or "the publisher"
        repo = self.repo_name()
        pos = {r: i for i, r in enumerate(self.order)}
        members = sorted(lineage.members, key=lambda m: (pos[m[0]], str(m[1]), m[2]))
        rels = list(dict.fromkeys(m[0] for m in members))
        latest = self.records[lineage.latest.last]
        name = latest["name"]

        names = list(dict.fromkeys(m[2].upper() for m in members))
        text = f"{esc(name)} is in {len(rels)} releases, from {esc(rels[0])} to {esc(rels[-1])}"
        if len(names) == 1:
            text += ", always under this name"
        else:
            by = {}
            for m in members:
                by.setdefault(m[2], []).append(m[0])
            text += ", under the names " + ", ".join(f"{esc(n)} ({esc(span(r, self.order))})" for n, r in by.items())
        text += "."
        gaps = [r for r in self.order[pos[rels[0]]:pos[rels[-1]] + 1] if r not in rels]
        if gaps:
            text += f" It isn’t in {esc(', '.join(gaps))}."
        derived = self.is_derived(lineage)
        nothing_text = "nothing in its label or codes" if derived else "nothing in the documentation"
        if derived:
            text += (f" {esc(repo)} defines it in each release (see “Derived by” above), and lists what changed "
                     "in its label and codes from one release to the next. These are "
                     f"{esc(repo)}’s records, not {esc(pub_short)}’s documentation; they don’t establish that the "
                     "releases are comparable, or decide how you should combine the data (see "
                     f"{self.link(here, 'using.html#combine', self.combine_title())}).")
        elif self.waves_in_file:
            text += (f" {esc(repo)} connects each release to the next and lists what changed in "
                     f"{esc(pub_short)}’s documentation and data.")
        else:
            text += (f" {esc(repo)} connects each release to the next release that has it and lists what changed "
                     f"in {esc(pub_short)}’s documentation. These connections document continuity and changes across releases; they don’t "
                     "establish that the variables are comparable, or decide how you should combine the data (see "
                     f"{self.link(here, 'using.html#combine', self.combine_title())}).")
        out = ['<h2 id="across">Across releases</h2>', f"<p>{text}</p>"]

        rows, blocks, check, nothing, quiet_notes, noted_pairs = [], [], {}, False, [], []
        absent_rels = {"universe": [], "question": []}
        for i, m in enumerate(members):
            rec = self.records[m]
            for f in absent_rels:
                if not (rec.get("questions") if f == "question" else rec.get("universe")):
                    absent_rels[f].append(m[0])
            av = rec.get("availability") or []
            line = availability_line(rec, self.waves[m[0]], self.dim_label("form"))
            answers = (av[0]["n"] if len(av) == 1 and isinstance(av[0].get("n"), int)
                       else "" if line == m[0] else esc(line))
            name_cell = f"<code>{esc(m[2])}</code>"
            if self.records[m].get("published_name"):
                name_cell += f" (file: <code>{esc(self.records[m]['published_name'])}</code>)"
            if self.index.corrected.get(m):
                name_cell += marker([c.get("confidence") for c in self.index.corrected[m]])
            if i == 0:
                rows.append([m, name_cell, answers, "(first release)", ""])
                continue
            prev = members[i - 1]
            link = self.link_between(prev, m)
            if link and link.get("note"):
                noted_pairs.append(f"{prev[0]} → {m[0]}")
            c = self.compare_records(self.records[prev], rec, link)
            real = [(t, imp) for t, imp in c["items"] if not t.endswith("first documented")
                    and not t.endswith("not documented")]
            what = "; ".join(f"<b>{esc(t)}</b>" if t.startswith("codes renumbered") else esc(t)
                             for t, _ in c["items"])
            if not real:
                what = nothing_text + (f"; {what}" if what else "")
                nothing = True
                if link and link.get("note"):
                    what += "; a note (below)"
                    quiet_notes.append((f"{prev[0]} → {m[0]}", link))
            how = (self.how_linked(link) + (f' <span class="origin">({esc(link["origin"].get("rule"))})</span>'
                                             if (link.get("origin") or {}).get("origin") == "rule" else "")
                   if link else f"the same name, defined by {esc(repo)}" if derived else "not connected directly")
            rows.append([m, name_cell, answers, what, how])
            pair = f"{prev[0]} → {m[0]}"
            for t, imp in real:
                if imp:
                    kind = t.split(" (")[0]
                    check.setdefault(kind, []).append((m[0], c, link, prev[0]))
            evidence = "".join(f"<li>{esc(e.get('citation'))}"
                               + (f' — <a href="{esc(e["url"])}">{esc(e["url"])}</a>' if e.get("url") else "")
                               + (f'<blockquote>{esc(e["quote"])}</blockquote>' if e.get("quote") else "")
                               + "</li>" for e in (link or {}).get("evidence", []))
            if real or evidence:
                parts = []
                if c["codes"]:
                    def cell(v):
                        if v is None:
                            return "—"
                        text = esc(v.get("label") or "")
                        if v.get("kind") != "valid":
                            text += f' <span class="origin">({esc(self.means_text(v))})</span>'
                        return text
                    parts.append(table(["Code", esc(prev[0]), esc(m[0])],
                                       [[f"<code>{esc(k)}</code>", cell(x), cell(y)] for k, x, y in c["codes"]]))
                for word, x, y in c["texts"]:
                    parts.append(f"<p>{esc(word.capitalize())}: “{esc(x)}” in {esc(prev[0])}; "
                                 f"“{esc(y)}” in {esc(m[0])}.</p>")
                for r in c["judged"]:
                    parts.append(f"<p>{esc(self.PLAIN_RELATIONS[r][0])}: {esc(self.how_linked(link))}; "
                                 f"{esc(pub_short)}’s documentation doesn’t show it.</p>")
                if link:
                    o = link.get("origin") or {}
                    parts.append(f"<p>How the connection was made: {esc(self.how_linked(link))}"
                                 + (f' <span class="origin">({esc(o.get("rule"))} {esc(o.get("rule_version"))})</span>'
                                    if o.get("origin") == "rule" else "")
                                 + (f". {esc(o['note'])}" if o.get("note") else ".") + "</p>"
                                 + (f'<p class="origin">Note: {esc(link["note"])}</p>' if link.get("note") else "")
                                 + (f"<p>Evidence:</p><ul>{evidence}</ul>" if evidence else ""))
                summary = "; ".join(t for t, _ in real) or "the evidence for the connection"
                blocks.append((bool(c["renumbered"]) or any(t.startswith(("codes added", "codes dropped"))
                                                            for t, _ in real),
                               f"<summary>{esc(pair)}: {esc(summary)}</summary>" + "".join(parts)))

        # What to check before combining, from the comparisons: what the documentation shows, the
        # repository's judgments beyond it, and what the documentation doesn't let anyone compare
        items, judged_items, absent_items = [], [], []
        if noted_pairs:
            items.append(f"<b>A note on the connection</b> for {esc(join_and(noted_pairs))}: read it below "
                         "before combining.")
        for m_rel, c, link, p_rel in check.get("codes renumbered", []):
            (l0, o0, n0), *more = c["renumbered"]
            moves = f"{esc(l0)} is {esc(o0)} in {esc(p_rel)} and {esc(n0)} in {esc(m_rel)}" + "".join(
                f"; {esc(l)} {esc(o)} → {esc(n)}" for l, o, n in more)
            items.append(f"<b>Codes renumbered in {esc(m_rel)}.</b> The same labels have different codes "
                         f"before and after: {moves}.")
        for kind, label in (("data revised", "Data revised"), ("codes added", "Codes added"),
                            ("codes dropped", "Codes dropped"),
                            ("missing-value kinds", "Missing-value kinds changed"),
                            ("codes relabeled as others were added", "Codes relabeled as others were added (the categories may have been redrawn)"),
                            ("code labels", "Code labels changed"), ("question wording", "Question wording changed"),
                            ("who is included", "Who is included changed"), ("valid range", "Valid range changed"),
                            ("name", "Renamed")):
            if check.get(kind):
                items.append(f"<b>{label}</b> in {esc(', '.join(e[0] for e in check[kind]))}.")
        for kind, entries in check.items():
            for m_rel, c, link, _ in entries:
                for r in c["judged"]:
                    if self.PLAIN_RELATIONS[r][0].lower() == kind:
                        judged_items.append(f"<b>{esc(self.PLAIN_RELATIONS[r][0])} in {esc(m_rel)}</b> "
                                            f"({esc(self.how_linked(link))})"
                                            + (f": {esc(link['note'])}" if link.get("note") else "."))
        if absent_rels["universe"] and len(absent_rels["universe"]) < len(rels):
            absent_items.append(f"Who is included isn’t in {esc(pub_short)}’s documentation for "
                         f"{esc(span(absent_rels['universe'], self.order))}, so changes in it there can’t be seen.")
        if absent_rels["question"] and len(absent_rels["question"]) < len(rels):
            absent_items.append(f"The question text isn’t in {esc(pub_short)}’s documentation for "
                         f"{esc(span(absent_rels['question'], self.order))}, so changes in it there can’t be seen.")
        if declared.is_role(latest, "recode", latest.get("variable_type") in ("recode", "computed")):
            inputs = self.recode_inputs(lineage)
            absent_items.append(
                f"{esc(name)} is a recode"
                + (", so there’s no question text to compare" if absent_rels["question"] else "")
                + ". The comparison covers its own documentation (its label, description and codes), not the variables "
                + "it’s built from" + (f" ({esc(', '.join(inputs))}), which have their own pages" if inputs else "")
                + ": a change in them can change it without a change here.")
        if items or judged_items or absent_items:
            out.append("<p><b>" + ("Check before moving to a new release:" if self.waves_in_file
                                   else "Check before combining:") + "</b></p>")
            for head, xs in (("Changes in its label and codes:" if derived else
                              f"Changes in {esc(pub_short)}’s documentation"
                              + (" and data" if any("Data revised" in x for x in items) else "") + ":", items),
                             (f"{esc(repo)}’s judgments, beyond what {esc(pub_short)}’s documentation shows:",
                              judged_items),
                             ("What the documentation doesn’t let you compare:", absent_items)):
                if xs:
                    out.append(f"<p>{head}</p><ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>")

        # Consecutive releases with nothing changed, the same name and the same kind of connection: one row.
        merged = []
        for r in rows:
            last = merged[-1] if merged else None
            if (last and r[3] == nothing_text and last[0][-1] is not None
                    and last[3] == r[3] and last[1] == r[1] and last[4] == r[4]):
                last[0].append(r[0])
                last[2].append(r[2])
            else:
                merged.append([[r[0]], r[1], [r[2]], r[3], r[4]])
        cells = []
        for ms, name_cell, ans, what, how in merged:
            if len(ms) == 1:
                rel_cell = self.link(here, self.release_path(ms[0][0], ms[0][1]), ms[0][0])
            else:
                rel_cell = (self.link(here, self.release_path(ms[0][0], ms[0][1]), ms[0][0]) + "–"
                            + self.link(here, self.release_path(ms[-1][0], ms[-1][1]), ms[-1][0]))
            nums = [a for a in ans if isinstance(a, int)]
            if len(ans) == 1:
                a_cell = f"{ans[0]:,}" if isinstance(ans[0], int) else ans[0]
            elif len(nums) == len(ans):
                a_cell = f"{min(nums):,} to {max(nums):,}"
            else:
                a_cell = ""
            cells.append([rel_cell, name_cell, a_cell, what, how])
        headers = ["Release", "Name", "Nonmissing values", "What changed from the release before", "How the connection was made"]
        if not any(c[2] for c in cells):
            headers.pop(2)
            cells = [c[:2] + c[3:] for c in cells]
        out.append(table(headers, cells))
        for pair, link in quiet_notes:
            out.append(f'<p><b>Note on {esc(pair)}</b> ({esc(self.how_linked(link))}): {esc(link["note"])}</p>')
        if nothing and derived:
            out.append('<p class="origin">“Nothing in its label or codes” means they are the same apart from case '
                       "and spacing. Its recipe, which can differ between releases because their inputs differ, isn’t "
                       "compared here. It doesn’t mean the two releases measure the same thing.</p>")
        elif nothing:
            out.append('<p class="origin">“Nothing in the documentation” means the labels, codes, and (where '
                       "given) who is included and the question are the same apart from case, spacing and markers "
                       "like item numbers; it doesn’t mean the two releases measure the same thing.</p>")
        if blocks:
            out.append("<h3>The changes, release by release</h3>")
            first_big = next((i for i, (big, _) in enumerate(blocks) if big), None)
            for i, (_, block) in enumerate(blocks):
                out.append(f"<details{' open' if i == first_big else ''}>{block}</details>")
        return "\n".join(out)

    def availability_table(self, rec, all_waves):
        """Waves down, forms (and other dimensions) across; cells hold n when known.

        Release waves inside the variable's span that it skipped get a row too, so a
        gap reads as "not in this wave", not as a missing survey.
        """
        cols, cells, sort = [], {}, {}
        partial = self.partial_waves(rec.get("release"))
        def named(d, v):
            """A dimension's value by its label (BRFSS geography 1 -> Alabama), from the variable that holds it."""
            col = (self.dims.get(d) or {}).get("column")
            r = self.records.get((rec.get("release"), rec.get("table"), col)) if col else None
            label = next((x.get("label") for x in (r or {}).get("values") or [] if str(x.get("code")) == str(v)), None)
            return label or f"{self.dim_label(d)} {v}"
        for a in rec["availability"]:
            dims = [d for d in AVAIL_DIMS if d in a]
            col = ", ".join(named(d, a[d]) for d in dims)
            col = col or "nonmissing values"
            if col not in cols:
                cols.append(col)
                sort[col] = tuple((0, float(a[d])) if str(a[d]).replace(".", "", 1).isdigit() else (1, str(a[d]))
                                  for d in dims)
            cells[(a.get("wave"), col)] = a.get("n")
        cols.sort(key=lambda c: (c != "nonmissing values", sort.get(c, ())))
        present = {w for w, _ in cells if w is not None}
        all_waves = list(all_waves) + sorted((w for w in present if w not in all_waves), key=str)   # XRND, last
        order = [w for w in all_waves if w in present]
        span = all_waves[all_waves.index(order[0]):all_waves.index(order[-1]) + 1] if order else []
        waves = span + ([None] if (None, "all") in cells or any(w is None for w, _ in cells) else [])
        rows = []
        for w in waves:
            if w is not None and w not in present:
                rows.append([esc(w), f'<span class="origin gap">not in this {esc(self.dim_label("wave"))}</span>']
                            + [""] * (len(cols) - 1))
                continue
            row = [esc(w if w is not None else "-") + (" (partial)" if str(w) in partial else "")]
            for c in cols:
                if (w, c) in cells:
                    n = cells[(w, c)]
                    row.append(f"{n:,}" if isinstance(n, int) else "✓")
                else:
                    row.append("")
            rows.append(row)
        ticks = any(not isinstance(n, int) for n in cells.values())
        numbers = any(isinstance(n, int) for n in cells.values())
        answer = declared.is_role(rec, "answer", True)   # weights, IDs and indices are on a form, not asked
        tick = (f"✓ means {'asked on' if answer else 'the variable is on'} that {esc(self.dim_label('form'))}"
                if "form" in self.dims
                else f"✓ means the variable is in that {esc(self.dim_label('wave'))}") + ", where the documentation gives no count"
        note = ('<p class="origin">' + "; ".join(x for x in [
            "Numbers are nonmissing values" if numbers else "", tick if ticks else ""] if x) + ".</p>"
            if numbers or ticks else "")
        return table([self.dim_label("wave")] + cols, rows, numeric=True) + note
