"""A release's (or table's) page: its variables, weights and design, and how its files connect. Part of the Site class (pdt.site), split out (Task 82)."""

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


class SiteReleasePages:
    def release_page(self, r, tab, recs):
        """What the repository has for one file of a release, the publisher's files it comes from, and how
        the converted file compares with the publisher's (planning/site_drafts/nsfg_release.md)."""
        F = self.release_facts(r, tab, recs)   # the facts (pdt.sitemodel); this method writes the words
        rel, here, tables, t, tlabel = F.rel, F.here, F.tables, F.table, F.table_label
        pub_short = self.pub_short
        repo = self.repo_name()
        title = rel + (f" ({r['short_label']})" if r.get("short_label") else "") + (f": {tlabel}" if tab else "")
        body = []
        if r.get("label"):
            body.append(f'<p class="label">{esc(r["label"])}</p>')
        release_note = F.release_note
        what = (release_file(rel, tlabel) if tab
                else f"release {rel}, {r['label']}" if r.get("label") else f"release {rel}")
        intro = (f"This page documents {esc(what)}: the variables {esc(repo)} includes, their "
                 f"{esc(pub_short)} sources, and how the converted file compares with the original.")
        if self.ds.get("scope"):
            intro += (f" {esc(repo)} includes {self.selected()}, {esc(' '.join(self.ds['scope'].split()))}"
                      + ("." if self.whole_files else f"; {esc(pub_short)}’s file has many more."))
        body.append(f"<p>{intro}</p>")
        if t.get("description"):
            body.append(f"<p>{esc(' '.join(t['description'].split()))}</p>")

        # The facts at a glance
        facts = []
        if tab:
            others = [self.link(here, self.release_path(rel, o["id"]), lower_first(o.get("label") or o["id"]))
                      for o in F.other_tables]
            text = (f"{esc(rel)}, one of {len(others) + 1} files: {esc(lower_first(tlabel))} (this page), "
                    + ", ".join(others)) if others else f"{esc(rel)}, one file: {esc(lower_first(tlabel))}"
            facts.append(("Release", text))
        elif r.get("status") and len(release_order(self.ds)) > 1 and self.revised_releases:
            text = f"{esc(rel)}, {esc(r['status'])}"
            if F.replaces:
                text += f"; it replaces {esc(F.replaces)}"
            if F.replaced_by:
                text += f"; replaced by {esc(F.replaced_by)}"
            facts.append(("Release", text))
        if self.waves_in_file and not tab:
            if F.respondent_rows is not None:
                facts.append(("Rows", f"{F.respondent_rows:,}, one for each respondent in each "
                              f"{esc(self.dim_label('wave'))}"))
            waves = F.waves
            col = F.wave_column
            if waves:
                facts.append((esc(self.plural("wave").capitalize()),
                              f"{len(waves)} {esc(self.plural('wave'))}, {esc(waves[0])}–{esc(waves[-1])}, in the "
                              f"{self.column(here, rel, tab, col)} column"))
            form = F.form
            if form.get("column"):
                facts.append((esc(self.plural("form").capitalize()),
                              (esc(" ".join(form["note"].split())) + " " if form.get("note") else "")
                              + f"In the {self.column(here, rel, tab, form['column'])} column."))
        n = F.n_rows
        if F.key or n:
            text = f"{n:,} rows" if n else "One row"
            held = F.held_waves
            if F.key:
                keys = [self.column(here, rel, tab, k) for k in F.key]
                text += (", one for each " if n else " for each ") + ("combination of " if len(F.key) > 1 else "value of ") + (
                    keys[0] if len(keys) == 1 else ", ".join(keys[:-1]) + " and " + keys[-1])
            if held:
                text += (f". The converted file holds the {esc(', '.join(held))} rows only; the "
                         f"{esc(self.plural('wave'))} shown for each variable are what the documentation covers")
            facts.append(("Rows", text))
        links = []
        for ref in F.references:
            target = ref.get("table", "?")
            if ref.get("dataset"):
                other = esc(f"{ref['dataset']}: {target}")
            else:
                o = next((o for o in tables if o["id"] == target), {})
                other = self.link(here, self.release_path(rel, target), file_text(lower_first(o.get("label") or target)))
            match = self.match_text(here, rel, tab, target, ref, "this row’s")
            what = esc(ref["description"]) if ref.get("description") else ""
            if target == tab:
                links.append(f"Each row points to {what + ': ' if what else 'another row of this file: '}the row "
                             f"{'of this file ' if what else ''}with {match}" + self.when_clause(here, rel, tab, ref) + ".")
            else:
                links.append(f"Each row belongs to the row of the {other} with {match}"
                             + self.when_clause(here, rel, tab, ref) + (f" ({what})" if what else "") + ".")
        for o, ref in F.referenced_by:
            other = self.link(here, self.release_path(rel, o["id"]),
                              file_text(lower_first(o.get("label") or o["id"])))
            match = self.match_text(here, rel, o["id"], tab, ref, "its")
            links.append(f"Each row of the {other} belongs to the row here with {match}"
                         + self.when_clause(here, rel, o["id"], ref) + ".")
        if links:
            facts.append(("Connects to", " ".join(links)))
        dz = F.design
        design = {k: [w["name"] for w in dz[k]] for k in ("weights", "strata", "psu") if dz[k]}
        if dz["note"]:
            design["note"] = [dz["note"]]
        if design:
            parts = []
            where = dz["table"] or tab
            for field, word in (("weights", "Weight"), ("strata", "variance strata"), ("psu", "clusters")):
                ws = dz[field]
                if ws:
                    word = (word + "s") if field == "weights" and len(ws) > 1 else word
                    split = dz["table"] and any(not w.get("elsewhere") for k in ("weights", "strata", "psu")
                                                for w in dz[k])
                    parts.append(f"{word} " + ", ".join(
                        self.column(here, rel, dz["table"] if w.get("elsewhere") else tab, w["name"])
                        + ((" (in this file)" if not w.get("elsewhere") else "") if split else "")
                        + (" (" + esc("; ".join(x for x in [self.waves_text(w.get("waves")) if w.get("waves") else "",
                                                            note_phrase(w.get("note"))] if x)) + ")"
                           if w.get("waves") or w.get("note") else "") for w in ws))
            text = "; ".join(parts)
            text = (text[0].upper() + text[1:] + ".") if text else ""
            split = dz["table"] and any(not w.get("elsewhere") for k in ("weights", "strata", "psu") for w in dz[k])
            if split and text:
                o = next((x for x in tables if x["id"] == dz["table"]), {})
                away = [f"{word} " + ", ".join(self.column(here, rel, dz["table"], w["name"]) for w in dz[field] if w.get("elsewhere"))
                        for field, word in (("weights", "weight"), ("strata", "variance strata"), ("psu", "clusters"))
                        if any(w.get("elsewhere") for w in dz[field])]
                local = [p for p in parts if "(in this file)" in p]
                text = ("; ".join(local) + "; " + " and ".join(away) + " in the "
                        + self.link(here, self.release_path(rel, dz['table']), file_text(lower_first(o.get('label') or dz['table'])))
                        + (", joined on " + " and ".join(f"<code>{esc(k)}</code>" for k in dz["key"]) if dz.get("key") else "")
                        + ".")
                text = text[0].upper() + text[1:]
            elif dz["table"] and text:
                o = next((x for x in tables if x["id"] == dz["table"]), {})
                text = (f"In the {self.link(here, self.release_path(rel, dz['table']), file_text(lower_first(o.get('label') or dz['table'])))}"
                        + (", joined on " + " and ".join(f"<code>{esc(k)}</code>" for k in dz["key"]) if dz.get("key") else "")
                        + ": " + lower_first(text))
            if design.get("note"):
                text += " " + autolink(" ".join(design["note"][0].split()))
            text += self.replicates_fact(rel, tab)
            facts.append(("Weight and design", text))
        if F.in_order:
            parts = []
            if F.earlier:
                a, found = F.earlier
                parts.append(self.link(here, f"changes/{a}--{rel}.html", f"What changed from {a}")
                             if found else f"No documented changes found from {esc(a)}")
            if F.later:
                b, found = F.later
                parts.append(self.link(here, f"changes/{rel}--{b}.html", f"{'W' if F.first else 'w'}hat changed in {b}")
                             if found else f"{'N' if F.first else 'n'}o documented changes found in {esc(b)}")
            text = "; ".join(parts) + "."
            if F.first:
                text += f" {esc(rel)} is the earliest release in {esc(repo)}."
            if F.last:
                text += f" {esc(rel)} is the latest release in {esc(repo)}."
            facts.append(("Changes", text))
        elif F.built_from:
            ins = [self.link(here, self.release_path(b, ((declared.release_def(self.ds, b).get("tables") or [{}])[0]
                                                         ).get("id")), b) for b in F.built_from]
            facts.append(("Built from", f"{esc(pub_short)} compiles it from its other releases; of those, "
                          f"{esc(repo)} has " + (ins[0] if len(ins) == 1 else ", ".join(ins[:-1]) + " and " + ins[-1])
                          + ". It isn’t compared with them as a later release; each variable’s page shows the "
                          "variables it’s built from."))
        if F.n_corrected:
            sure = F.n_confirmed
            parts = []
            if sure:
                parts.append(f"{sure} variable{'s have' if sure > 1 else ' has'} corrections to "
                             f"{esc(pub_short)}’s documentation that the cited evidence confirms (marked "
                             "<span class=\"corrected\">confirmed</span> below).")
            if F.n_proposed:
                k = F.n_proposed
                parts.append(f"{k} variable{'s have' if k > 1 else ' has'} proposed corrections (marked "
                             f"<span class=\"corrected\">proposed</span> below): {esc(repo)}’s reading "
                             f"of {esc(pub_short)}’s documentation, not confirmed by evidence. An extract lists "
                             "them when it uses them.")
            text = " ".join(parts)
            facts.append(("Corrections", text))
        else:
            facts.append(("Corrections", f"None to {esc(pub_short)}’s documentation of this file."))
        if release_note:
            facts.append((f"{esc(pub_short)}’s notes on this release", autolink(release_note)))
        rdef = next((r for r in self.ds.get("releases", []) if r["id"] == rel), {})
        if rdef.get("terms_reviewed_on"):
            facts.append(("Terms checked", f"for this release on {esc(str(rdef['terms_reviewed_on']))}"
                          + (f": {autolink(' '.join(rdef['terms_note'].split()))}" if rdef.get("terms_note") else "")))
        own = " ".join((rdef.get("repo_note") or "").split())
        if own:
            facts.append((f"{esc(self.repo_name())}’s note on this release", autolink(own)))
        body.append(dl(facts))

        # The variables: all of them, or, when there are too many to list, those specific to this release
        if len(recs) <= self.LONG_LIST:
            rows = []
            located = F.located
            counts = F.counts
            for rec in recs:
                key = (rel, tab, rec["name"])
                name = self.link(here, self.var_path(*key), rec["name"])
                if key in self.index.corrected:
                    name += marker([c.get("confidence") for c in self.index.corrected[key]])
                row = [name, esc(rec.get("label"))]
                if located:
                    row.append(columns_text(rec.get("data_location") or {}))
                if self.waves_in_file:
                    row.append(esc(self.years_text(rec, rel, short=True)))
                elif counts:
                    row.append(f"{counts[rec['name']]:,}" if rec["name"] in counts else "")
                if len(self.order) > 1:
                    everywhere = F.in_every_release[rec["name"]]
                    row.append("" if self.waves_in_file and everywhere else self.in_releases_text(key))
                rows.append(row)
            same_everywhere = len(self.order) > 1 and len({row[-1] for row in rows}) == 1
            if same_everywhere:
                rows = [row[:-1] for row in rows]
            heads = ["Name", "Label"] + (["Columns"] if located else []) \
                + ([self.plural("wave").capitalize()] if self.waves_in_file else ["Nonmissing values"] if counts else []) \
                + (["In releases"] if len(self.order) > 1 and not same_everywhere else [])
            body.append(f'<h2 id="variables">Variables</h2><p>{len(recs):,} variables, in the order of the records.</p>')
            body.append(table(heads, rows))
            notes = []
            if located:
                notes.append(f"Columns are the positions in {esc(pub_short)}’s fixed-width data file, counting from 1.")
            if counts and not self.waves_in_file:
                counted = F.counted_in_data
                notes.append(("Nonmissing values are the values that aren’t a missing-value code, counted in "
                              + f"{esc(pub_short)}’s data file" if counted else
                              f"Nonmissing values are {esc(pub_short)}’s counts, from its documentation")
                             + (f"; the rest of the {n:,} rows have a missing-value code." if n else "."))
            if same_everywhere:
                notes.append(f"Every variable here is in {rows and esc(self.in_releases_text((rel, tab, recs[0]['name'])))}.")
            elif len(self.order) > 1 and self.waves_in_file:
                notes.append(f"“In releases” is empty for a variable in every release in {esc(repo)}.")
            elif len(self.order) > 1:
                notes.append(f"“In releases” counts only the releases in {esc(repo)}"
                             + (f", so “only this release” means only in {esc(repo)}: other releases of "
                                f"{esc(pub_short)}’s data may have the variable, or one like it." if self.ds.get("scope")
                                else "."))
            if notes:
                body.append(f"<p>{' '.join(notes)}</p>")

        else:
            body.append(self.release_variables_long(here, rel, tab, recs))

        # The publisher's files
        order = list(self.SOURCE_KINDS)
        data_notes = []
        found = sorted(F.sources,
                       key=lambda s: order.index(s.get("kind")) if s.get("kind") in order else len(order))
        if found:
            data_rows, srows = False, []
            for s in found:
                kind = self.source_role(s)
                exact = s.get("kind") == "data" and not s.get("convert") and s.get("acquisition") != "manual"
                if s.get("kind") == "data" and s.get("acquisition") == "manual" and s.get("manual_steps"):
                    data_notes.append(f"{self.source_ref(s['id'])}: downloaded by hand. "
                                      + esc(" ".join(s["manual_steps"].split()))
                                      + (" The checksum in <code>sources.yaml</code> is of the file that step makes, "
                                         f"so it won’t match {esc(pub_short)}’s download; <code>make download</code> "
                                         "checks it." if s.get("convert") else
                                         " <code>make download</code> checks it against the checksum below."))
                exact = not s.get("convert")
                size = f"{s['bytes']:,} bytes" if exact and isinstance(s.get("bytes"), int) else ""
                digest = f"<code>{esc(s['sha256'][:8])}…{esc(s['sha256'][-7:])}</code>" if exact and s.get("sha256") else ""
                data_rows = data_rows or bool(size or digest)
                srows.append([esc(kind), self.source_ref(s["id"]), size, digest, esc(s.get("fetched_on") or "")])
                if s.get("kind") == "data" and s.get("note"):
                    data_notes.append(f"{self.source_ref(s['id'])}: {esc(' '.join(s['note'].split()))}")
            heads = ["Role", f"File from {pub_short}", "Size", "SHA-256", "Fetched"]
            if not data_rows:
                heads, srows = [heads[0], heads[1], heads[4]], [[a, b, e] for a, b, c, d, e in srows]
            body.append(f'<h2 id="sources">{esc(pub_short)}’s files</h2>' + table(heads, srows))
            if F.other_docs:
                body.append(f"<p>The release’s other documents: "
                            + "; ".join(self.source_ref(d["id"]) for d in F.other_docs) + ".</p>")
            body.extend(f"<p>{x}</p>" for x in data_notes)
            if data_rows:
                body.append("<p>If your copy of the data file has the same size and SHA-256 (<code>sha256sum</code> "
                            "on Linux, <code>shasum -a 256</code> on macOS; the full value is in "
                            f"<code>sources.yaml</code>), it’s the file {esc(repo)} was built from. "
                            "<code>make download</code> checks each file it fetches against this checksum and "
                            f"says so if {esc(pub_short)}’s file has changed.</p>")

        # The converted file
        if F.converted:
            path = F.data_path
            coded = F.coded_example
            reshaped = F.reshaped
            wave_col = F.wave_column
            row_note = any(re.search(r"\b(order|sorted|record type|rows? (are|were) (dropped|removed|added))\b", x.lower())
                           for x in data_notes)
            items = [
                (f"<b>Reshaped:</b> each of {esc(pub_short)}’s rows becomes one row per "
                 f"{esc(self.dim_label('wave'))}. A question’s columns, one per {esc(self.dim_label('wave'))} in "
                 f"{esc(pub_short)}’s file, become one column, and <code>{esc(wave_col or 'the wave column')}</code> "
                 "says which; each variable’s page lists its source columns. The reshape is checked both ways "
                 "when the file is written." if reshaped else
                 "<b>The same rows,</b> in the same order"
                 + (" (see the note on the data file above)" if row_note else "") + "."),
                (f"<b>All {len(recs):,} variables,</b> under " if len(recs) > self.LONG_LIST else
                 f"<b>{'Only the' if self.ds.get('scope') else 'The'} {len(recs):,} variables above,</b> under ")
                + f"{esc(pub_short)}’s names.",
                f"<b>The same values,</b> with missing-value codes moved to a column of their own (below). Each "
                f"value is checked against {esc(pub_short)}’s file, cell by cell, when the file is written. An extract then changes "
                + ("three things by default: it divides implied decimals, leaves missing values empty, and trims "
                   "spaces from text" if F.implied_decimals else
                   "two things by default: it leaves missing values empty and trims spaces from text")
                + "; <code>--original</code> rebuilds the publisher’s values."]
            if coded:
                items.append("<b>Missing-value codes in their own column.</b> Where a variable has missing-value "
                             f"codes, the codes are in a column beside it (<code>{esc(coded)}__code</code>) and the "
                             "variable’s column is empty there, so a code is never read as a value.")
            text = (f'<h2 id="converted">{esc(repo)}’s file and {esc(pub_short)}’s</h2><p><code>make data</code> '
                    f"writes <code>{esc(path)}</code> from {esc(pub_short)}’s data file (see "
                    f"{self.link(here, 'using.html#data', f'Using {repo}')}). Compared with "
                    f"{esc(pub_short)}’s file:</p><ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>")
            names = F.example_names
            if self.has_script and names:
                code = self.command(rel, tab, names, "extract.csv")
                text += (f"<p>To get some of these variables as a CSV file:</p><pre>{esc(code)}</pre>"
                         + self.design_elsewhere(rel, tab, F.example_design, F.example_ids))
            body.append(text)

        if F.revisions:
            body.append(f"<h2>Revisions</h2><p>{esc(pub_short)} reissued this release’s files without "
                        "a new release.</p>" + table(
                            ["Date", "What changed", "Source"],
                            [[esc(v["date"]), esc(" ".join(v["description"].split())),
                              self.source_ref(v["source"]) if v.get("source") else ""]
                             for v in F.revisions]))
        self.page(here, title, "\n".join(body), crumbs=[])

    def weights_section(self, here, rel, main):
        """Using: each file's weight, when a release's files have different weights (CPS ASEC: household, family,
        person), and the guidance for standard errors from the main file's design note."""
        if rel is None:
            return ""
        r = next((r for r in self.ds.get("releases", []) if r["id"] == rel), {})
        files = []
        for t in r.get("tables") or []:
            names = [w["name"] for w in self.design_of(rel, t["id"])["weights"]]
            if names:
                files.append((t, names))
        if len(files) < 2 or len({tuple(n) for _, n in files}) < 2:
            return ""
        pub = self.ds.get("publisher") or {}
        pub_short = pub.get("short_name") or pub.get("name") or "the publisher"

        def short(t):
            return lower_first(re.split(r":| \(", t.get("label") or t["id"])[0].strip())

        items = "".join(f"<li><b>{esc(short(t))}:</b> " + ", ".join(self.column(here, rel, t["id"], n) for n in names)
                        + "</li>" for t, names in files)
        text = (f'<h2 id="weights">Weights and standard errors</h2><p>{esc(self.repo_name())} includes '
                f"the weight for each file (in {esc(rel)}; each file’s page says whether {esc(pub_short)} names it):</p><ul>{items}</ul>")
        main_t = next((t for t, _ in files if t["id"] == main), files[0][0])
        note = (main_t.get("design") or {}).get("note")
        if note:
            text += (f"<p>The {esc(short(main_t))}’s page says: "
                     f"{autolink(' '.join(note.split()))}</p>")
        text += ("<p>Each file’s page gives its weight and what " + esc(pub_short)
                 + " publishes for standard errors (<i>Weight and design</i>). Which weight and which method suit an "
                 "analysis is your choice.</p>")
        return text

    def link_files_section(self, here, rel):
        """Using: how a release's files connect, and how to put variables from two of them on one row."""
        if rel is None:
            return ""
        r = next((r for r in self.ds.get("releases", []) if r["id"] == rel), {})
        tables = {t["id"]: t for t in r.get("tables") or []}
        refs = [(src, ref) for src, t in tables.items() for ref in t.get("references") or []
                if not ref.get("dataset") and ref.get("table") in tables]
        if not refs:
            return ""
        pub = self.ds.get("publisher") or {}
        pub_short = pub.get("short_name") or pub.get("name") or "the publisher"

        def label(tid):
            """"activity summary file", from "Activity summary file: one record per respondent, ..."."""
            text = re.split(r":| \(", tables[tid].get("label") or tid)[0].strip()
            return lower_first(text)

        items = []
        for src, ref in refs:
            cols, tcols = ref.get("columns", []), ref.get("target_columns") or ref.get("columns", [])
            pairs = ", ".join(f"<code>{esc(c)}</code>" if c == tc else f"<code>{esc(c)}</code> = <code>{esc(tc)}</code>"
                              for c, tc in zip(cols, tcols))
            when = f", when {esc(when_text(ref['when']))}" if ref.get("when") else ""
            dst = ref["table"]
            what = f" ({esc(ref['description'])})" if ref.get("description") else ""
            items.append(f"<li><b>{esc(label(src))} → {esc(label(dst))}{' (another row)' if dst == src and not what else ''}:"
                         f"</b> {pairs}{when}{what}</li>")
        cross = [(src, ref) for src, ref in refs if ref["table"] != src]
        text = (f'<h2 id="link">Link the files</h2><p>Each release has {len(tables)} files, and an extract reads '
                "one file at a time. The files connect through these columns "
                f"(in {esc(rel)}):</p><ul>" + "".join(items) + "</ul>"
                + ("<p>Each release’s file pages give the connecting columns for that release. " if len(self.order) > 1
                   else "<p>")
                + "When the data are built, <code>pdt check</code> confirms that each row the connection applies to "
                  "(where it has a condition, the rows that meet it) finds the row it points to"
                + (", in every release" if len(self.order) > 1 else "") + ".</p>")
        if cross:
            wave_col = (self.dims.get("wave") or {}).get("column")

            def example_var(tid, skip):
                recs = self.repo.tables.get(rel, {}).get(tid, [])
                skip = set(skip) | {w["name"] for w in self.design_of(rel, tid)["weights"]} \
                    | set(tables[tid].get("key") or []) | {wave_col}
                fit = [x for x in recs if x["name"] not in skip and x.get("variable_type") != "imputation_flag"]
                for measure in ("continuous", "count", "ordinal", "categorical"):
                    found = next((x["name"] for x in fit if x.get("measure") == measure), None)
                    if found:
                        return found
                return next((x["name"] for x in fit if x.get("measure") not in ("identifier", "weight")), None)

            def score(x):
                src, ref = x
                cols = ref.get("columns", [])
                both = example_var(src, cols) is not None and example_var(ref["table"], ref.get("target_columns") or cols) is not None
                return (both, len(tables[src].get("references") or []), len(self.repo.tables.get(rel, {}).get(src, [])))

            src, ref = max(cross, key=score)
            dst = ref["table"]
            cols, tcols = ref.get("columns", []), ref.get("target_columns") or ref.get("columns", [])
            a = example_var(src, cols)
            src_names = {x["name"] for x in self.repo.tables.get(rel, {}).get(src, [])}
            b = example_var(dst, list(tcols) + sorted(src_names))      # not a column src already has (TEAGE)
            s_ids, s_w, _, _ = self.file_examples(rel, src)
            d_ids, _, _, _ = self.file_examples(rel, dst)
            s_cols = list(dict.fromkeys(s_ids + cols + ([a] if a else []) + s_w))
            d_cols = list(dict.fromkeys(tcols + ([b] if b else [])))
            one = set(tcols) == set(d_ids) and set(cols) == set(s_ids)
            validate = "one_to_one" if one else "many_to_one"
            on = (f"on={cols!r}" if cols == tcols else f"left_on={cols!r}, right_on={tcols!r}")
            code = ("from pdt.extract import extract" + "\n\n"
                    + f'{src} = extract(".", "{rel}", {s_cols!r}, table="{src}").frame' + "\n"
                    + f'{dst} = extract(".", "{rel}", {d_cols!r}, table="{dst}").frame' + "\n"
                    + f'rows = {src}.merge({dst}, {on}, how="left", validate="{validate}")')
            when = (f" Rows where the connection doesn’t apply (it holds only when {esc(when_text(ref['when']))}) "
                    "match none." if ref.get("when") else "")
            text += (f"<p>To put variables from two files on one row, make an extract of each, with the columns "
                     f"that connect them, and merge them. For example, to add {esc(dst)} variables to "
                     f"{esc(src)} rows, from Python:</p><pre>{esc(code)}</pre><p>Each {esc(src)} row gets the "
                     f"values of the {esc(dst)} row it belongs to. <code>how=\"left\"</code> keeps the {esc(src)} rows "
                     f"that match no {esc(dst)} row, with the {esc(dst)} columns empty.{when} <code>validate</code> stops with an "
                     + ("error unless each row matches at most one on each side" if one else
                        f"error if a {esc(src)} row matches more than one {esc(dst)} row")
                     + "; it doesn’t report rows that match none.</p>")
        return text

    def replicates_fact(self, rel, tab):
        """" Replicate weights: for WGTHHCY, HHREPWGTCY1 to HHREPWGTCY160; ... Fay’s method, factor 0.5." and the
        replicates' note, for a file whose design has replicate weights (STANDARD §2.1)."""
        from .design import effective_design, replicate_columns, replicate_sets
        sets = replicate_sets(effective_design(self.ds, rel, tab))
        if not sets:
            return ""
        rep = sets[0][1]["replicates"]
        rtab = rep.get("table") or tab
        names = [x["name"] for r_, t_, x in self.index.entries if r_ == rel and t_ == rtab] or None
        parts = []
        for weight, d in sets:
            cols = replicate_columns(d, names)[1] or replicate_columns(d, None)[1]
            if cols:
                parts.append((f"for <code>{esc(weight)}</code>, " if weight and len(sets) > 1 else "")
                             + f"<code>{esc(cols[0])}</code> to <code>{esc(cols[-1])}</code>")
        if not parts:
            return ""
        method = {"sdr": "successive difference replication", "brr": "balanced repeated replication",
                  "fay": "Fay’s method", "jk1": "the jackknife", "jkn": "the jackknife",
                  "bootstrap": "the bootstrap"}.get(rep.get("method"), rep.get("method") or "")
        text = (" Replicate weights: " + "; ".join(parts)
                + (f", in the <code>{esc(rtab)}</code> file" if rtab != tab else "")
                + (f"; {esc(method)}" if method else "")
                + (f", factor {rep['fay_factor']}" if rep.get("fay_factor") is not None else "") + ".")
        if rep.get("note"):
            text += " " + autolink(" ".join(rep["note"].split()))
        return text

    def release_variables_long(self, here, rel, tab, recs):
        """A release page's variables when there are too many to list: the count, where to find one, and the
        variables new, revised or corrected in this release."""
        pub = self.ds.get("publisher") or {}
        pub_short = pub.get("short_name") or pub.get("name") or "the publisher"
        order = release_order(self.ds)
        i = order.index(rel) if rel in order else -1
        prev = order[i - 1] if i > 0 else None
        parts = [f'<h2 id="variables">Variables</h2><p>{len(recs):,} variables, too many to list on one page. To '
                 f"find one, use the search box on the {self.link(here, 'index.html#find', 'home page')}, or the "
                 f"{self.link(here, 'variables.html', 'list of all variables')}, A to Z."]
        lists = []
        if prev and (prev, rel) in set(self.changed_pairs()):
            pairs, _, only_new = self.pair_changes(prev, rel)
            only_new = [k for k in only_new if k[1] == tab
                        and (self.records.get(k) or {}).get("role") not in UNLINKED_ROLES]
            revised = [p[1] for p in pairs if p[1][1] == tab and "data_revised" in (p[2] or {}).get("relations", [])]
            changes = self.link(here, f"changes/{prev}--{rel}.html", f"What changed from {prev}")
            if only_new:
                lists.append(("new", f"New in {rel}", f"Variables in {esc(rel)} that weren’t in {esc(prev)}.", only_new,
                              f"the variables new in {esc(rel)}"))
            if revised:
                lists.append(("revised", f"Data revised in {rel}",
                              f"Variables whose values {esc(pub_short)} revised from {esc(prev)}; {changes} gives "
                              f"{esc(pub_short)}’s reason for each.", revised,
                              f"those whose data {esc(pub_short)} revised"))
        corrected = [(rel, tab, rec["name"]) for rec in recs if (rel, tab, rec["name"]) in self.index.corrected]
        if corrected:
            lists.append(("corrected", "With corrections",
                          f"Variables with corrections to {esc(pub_short)}’s documentation.", corrected,
                          "those with corrections"))
        if lists:
            said = [x[4] for x in lists]
            said[0] = said[0].replace("those", "the variables", 1)
            parts[0] += (" Below are " + (said[0] if len(said) == 1 else ", ".join(said[:-1]) + " and " + said[-1])
                         + ".</p>")
        elif prev:
            parts[0] += (f" No variable was added to it or revised since {esc(prev)}, and none has corrections to "
                         f"{esc(pub_short)}’s documentation.</p>")
        else:
            parts[0] += f" None has corrections to {esc(pub_short)}’s documentation.</p>"
        for anchor, head, what, keys, _ in lists:
            heads, rows = self.short_rows(here, keys)
            parts.append(f'<h3 id="{anchor}">{esc(head)}</h3><p>{what}</p>' + table(heads, rows))
        return "\n".join(parts)
