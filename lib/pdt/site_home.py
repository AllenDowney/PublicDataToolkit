"""The home page, the variables and groups indexes, and each group's page. Part of the Site class (pdt.site), split out (Task 82)."""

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


class SiteHomePages:
    def home(self):
        """The front door (planning/site_docs_rewrite.md): the reader's problem, what the repository
        does about it, its scope, what stays with the reader, where to start; reference material last."""
        ds, here = self.ds, "index.html"
        title = ds.get("title", ds.get("id"))
        short = ds.get("short_title") or title
        pub = ds.get("publisher") or {}
        pub_short = pub.get("short_name") or pub.get("name") or "the publisher"
        repo = self.repo_name()
        releases = release_order(ds)
        multi = len(releases) > 1
        has_extract = (self.root / "scripts" / "extract.py").exists()
        body = []

        nvars = len(self.repo.tables.get(releases[-1], {}).get(None, [])) if releases else 0
        if self.waves_in_file:
            forms = f" and {self.plural('form')}" if "form" in self.dims else ""
            work = ["finding a variable" + (" among thousands" if nvars >= 1000 else ""),
                    f"finding the {self.plural('wave')}{forms} {self.asked()}", "looking up what each code means"]
            if multi:
                work.append(f"keeping up as {esc(pub_short)} revises the data")
            body.append(
                f"<p>Working with {esc(short)} data takes a lot of repetitive work: " + ", ".join(work[:-1])
                + ", and " + work[-1] + ". Researchers often write their own code for this, or adapt code written "
                "for earlier projects, and then maintain it as new releases come out.</p>")
        elif multi:
            body.append(
                f"<p>Working with {esc(short)} data across releases takes a lot of repetitive work: finding the "
                "right files, looking up what each code means, and figuring out how " + ("questions" if self.survey else "variables") + " changed from one release to the next. Researchers often write their own "
                "code for this, or adapt code written for earlier projects, and then maintain it as new releases "
                "come out.</p>")
        else:
            body.append(
                f"<p>Working with {esc(short)} data takes a lot of repetitive work: finding the right files, looking "
                "up what each code means, and distinguishing missing values from actual responses. Researchers often write their "
                "own code for this, or adapt code written for earlier projects.</p>")
        years = sorted(int(y) for r in releases for y in re.findall(r"(?<!\d)(?:19|20)\d\d(?!\d)", str(r)))
        if self.waves_in_file and releases:
            # every release's waves: pdt-yrbss has a cumulative file beside 18 one-year releases
            years = sorted({int(w) for r in releases for w in self.waves.get(r, []) if str(w).isdigit()})
        span = (f" for {years[0]} and {years[1]}" if len(releases) == 2 and len(years) == 2 and not self.waves_in_file
                else f" from {years[0]} to {years[-1]}" if years and years[0] != years[-1]
                else f" for {years[0]}" if years else "")
        held = self.data_waves(releases[-1]) if releases else None
        if held:
            span = (f" (the {esc(', '.join(held))} rows; the records document "
                    + (f"{years[0]} to {years[-1]}" if years and years[0] != years[-1] else "every " + esc(self.dim_label('wave')))
                    + ")")
        extract = ("make an extract, as a CSV file for Python, R or anything else, with a single command"
                   if has_extract else "load it from Python")
        if self.waves_in_file:
            forms = f" and {self.plural('form')}" if "form" in self.dims else ""
            latest = releases[-1] if releases else None
            count = (f" each of the {nvars:,} variables in the current release" + (f" ({esc(latest)})" if multi else "")
                     if nvars and not ds.get("scope") else " each variable")
            parts = [self.documents_what(), f"the {self.plural('wave')}{forms} {self.asked()}"]
            if multi:
                parts.append(f"how it changed between {esc(pub_short)}’s releases of the data")
            body.append(
                f"<p><b>{esc(repo)} does that work once, in the open.</b> It converts "
                f"{owned(pub_short, short)} data file{'s' if self.n_files() > 1 else ''}{span} to a consistent "
                "format, keeping their values (missing-value codes go in a column of their own), and "
                f"documents{count}: its "
                + ", ".join(parts[:-1]) + ", and " + parts[-1]
                + f", recording where each fact came from: {esc(pub_short)}’s documentation, its data, a rule or a "
                "judgment. You can look up a "
                f"variable, see " + ("where it was asked" if self.ds.get("kind") == "survey" else
                                     f"which {self.plural('wave')} it covers") + f", and {extract}.</p>")
        else:
            body.append(
                f"<p><b>{esc(repo)} does that work once, in the open.</b> It converts "
                + (f"{self.selected()} from the {esc(short)} releases{span}" if ds.get("scope") else f"{esc(short)} data{span}")
                + " to "
                + ("one file format, used for every release, and documents each variable\'s " + self.documents_what()
                   + " and history across releases" if multi else
                   "a standard file format, and documents each variable\'s " + self.documents_what())
                + f", recording where each fact came from: {esc(pub_short)}\'s documentation, its data files, a rule or a "
                "judgment. You can look up a variable"
                + (", see how it changed" if multi else "")
                + f", and {extract}, instead of reconstructing all of this yourself.</p>")

        if ds.get("scope"):
            counts = [len(recs) for r in ds.get("releases", []) for recs in self.repo.tables.get(r["id"], {}).values()]
            if self.whole_files:
                n = f"{len(counts)} file{'s' if len(counts) != 1 else ''}, each taken whole"
            elif len(counts) == 1:
                n = f"{counts[0]} variables"
            elif len(counts) == 2 and len(ds.get("releases", [])) == 1:
                n = f"{counts[0]} and {counts[1]} variables in its two files"
            else:
                n = (f"{min(counts)}\u2013{max(counts)} variables per file" if counts and min(counts) != max(counts)
                     else f"{counts[0]} variables per file" if counts else "some of its variables")
            body.append(f"<p><b>The current collection is a subset of the {esc(short)}:</b> {n}, "
                        f"{esc(' '.join(ds['scope'].split()))}. More variables can be added.</p>")

        has_weights = any(declared.is_role(rec, "weight", rec.get("measure") == "weight") for _, _, rec in self.index.entries) or any(
            self.design_of(r["id"], t.get("id"))["weights"] for r in ds.get("releases", []) for t in (r.get("tables") or [{}]))
        has_missing = any(v.get("kind") == "missing" for _, _, rec in self.index.entries for v in rec.get("values") or [])
        choices = (["weights"] if has_weights else []) + ([self.plural("wave")] if self.waves_in_file else []) \
            + ([self.plural("form")] if "form" in self.dims else []) + ["recodes"] + ([] if self.waves_in_file else ["cases"])
        chosen = ", ".join(choices[:-1]) + " or " + choices[-1]
        body.append(
            f"<p><b>Research decisions stay with you.</b> {esc(repo)} keeps {esc(pub_short)}\'s original "
            + ("response codes" if self.survey else "codes")
            + (f"{' and' if self.waves_in_file else ','} classifies the different kinds of missing data{self.missing_examples()}"
               if has_missing else "")
            + (f". It doesn\'t choose {chosen} for you."
               if self.waves_in_file else
               ", and records what changed between releases. That helps you judge whether variables from "
               "different releases are comparable, but it doesn\'t assume they are, and it doesn\'t harmonize them "
               f"or choose {chosen} for you." if multi else
               f". It doesn\'t choose {chosen} for you.") + "</p>")
        if ds.get("description"):
            body.append(f"<p>{esc(' '.join(ds['description'].split()))}</p>")

        starts = ['<li><b>Find a variable</b> by name'
                  + (", label or question text" if any(rec.get("questions") for _, _, rec in self.index.entries)
                     else " or label")
                  + ':\n<input id="q" type="search" '
                  f'placeholder="For example: {esc(self.search_examples())}" autofocus>\n<ul id="hits"></ul>'
                  + (f"Or browse the {self.link(here, 'variables.html', 'list of all variables')}, A to Z."
                     if self.long_lists else "") + "</li>",
                  f'<li><b>{self.link(here, "using.html#data", "Get the data")}:</b> download it from '
                  f"{esc(pub_short)}, convert it, and make an extract with missing values handled the way you "
                  "choose.</li>"]
        if self.link_files_section("index.html", release_order(ds)[-1] if ds.get("releases") else None):
            starts.append(f'<li><b>{self.link(here, "using.html#link", "Link the files")}:</b> how rows of one file '
                          "connect to rows of another, and how to put them on one row.</li>")
        if multi:
            starts.append('<li><b><a href="#changes">Compare releases</a>:</b> see what '
                          + (f"{esc(pub_short)} changed between its releases of the data" if self.revised_releases
                             else "was added, removed or changed between one release and the next") + ".</li>")
        if self.repo.groups:
            starts.append(f'<li><b>{self.link(here, "groups.html", "Browse related variables")}:</b> '
                          + self.groups_summary(lead=True) + ".</li>")
        starts.append(f'<li><b>{self.link(here, "using.html", "Using this site")}:</b> how to read the pages, and '
                      "how to use them from code.</li>")
        body.append('<h2 id="find">Start here</h2><ul class="starts">' + "".join(starts) + "</ul>")

        body.append("<h2>Releases</h2>")
        intro = (f"{esc(pub_short)} releases the data several times, as it updates or corrects it. Each release has a "
                 + ("page describing its file and the variables new, revised or corrected in it." if self.long_lists
                    else "page listing its variables.") if self.revised_releases else
                 "Each data file has a page listing the variables documented for it.")
        if (self.dims.get("wave") or {}).get("note"):
            intro += f" How the releases are named is explained on the {self.link(here, 'about.html#releases', 'About')} page."
        items = []
        for r in ds.get("releases", []):
            tdefs = {t["id"]: t for t in r.get("tables") or []}
            files = []
            for tab, recs in self.repo.tables.get(r["id"], {}).items():
                what = (tdefs.get(tab) or {}).get("label") or tab or r.get("label") or r["id"]
                if tab:
                    what = lower_first(what)
                files.append(self.link(here, self.release_path(r["id"], tab), what))
            name = esc(r["id"]) + (f" ({esc(r['short_label'])})" if r.get("short_label") else "")
            status = f" ({esc(r['status'])})" if self.revised_releases and r.get("status") else ""
            items.append(f"<li><b>{name}:</b> {', '.join(files)}{status}</li>")
        body.append(f"<p>{intro}</p><ul>" + "".join(items) + "</ul>")

        concepts = self.concepts()
        if concepts:
            rows = []
            for c in concepts:
                members = "<br>".join(
                    f"{esc(m['release'])}: " + (self.link(here, m["path"], m["name"]) if m["path"] else esc(m["name"]))
                    + (f" ({esc(' '.join(m['note'].split()))})" if m.get("note") else "") for m in c["members"])
                rows.append([f"<code>{esc(c['id'])}</code><br>{esc(c['label'])}", esc(c["unit"]), members,
                             esc(c["note"] or "")])
            body.append(
                f'<h2 id="concepts">Concepts</h2><p>Some facts appear in many releases under a different '
                f"variable name in each. {esc(repo)} declares them as concepts, from {esc(pub_short)}’s labels: "
                f"a concept is {esc(repo)}’s grouping, not one of {esc(pub_short)}’s variables. Given a concept’s "
                "name, <code>load</code> gives each release’s variable in one column, and its report quotes each "
                "variable’s label. Check each variable’s page for differences in who was asked and how.</p>"
                + table(["Concept", "Unit", "Each release’s variable", "Notes"], rows))

        if multi:
            changed = self.changed_pairs()
            body.append('<h2 id="changes">Changes between releases</h2><p>Each page compares two releases: what '
                        "changed in the variables in both (codes, who is included, "
                        + ("question wording, " if any(rec.get("questions") for _, _, rec in self.index.entries) else "")
                        + "names and labels), and which variables are in only one of them. The changes most likely to break "
                        "code, such as renumbered codes, come first.</p><p>"
                        + " · ".join(self.link(here, f"changes/{a}--{b}.html", f"{a} → {b}") for a, b in changed)
                        + "</p>")
            seq = self.sequence()
            same = [(a, b) for a, b in zip(seq, seq[1:]) if (a, b) not in changed]
            if same:
                body.append(f"<p>No documented changes were found among the variables {esc(repo)} covers between: " + esc(", ".join(f"{a} → {b}" for a, b in same))
                            + ".</p>")


        if self.index.corrected:
            names = {name for (_, _, name) in self.index.corrected}
            body.append(
                f"<h2>Corrections to {esc(pub_short)}\'s documentation</h2><p>Where {esc(pub_short)}\'s documentation "
                f"appears wrong or incomplete, {esc(repo)} records a correction while preserving the original. Each "
                "affected variable\'s page shows the correction and its evidence, and says whether it is confirmed "
                f"by a source or proposed: {esc(repo)}\'s reading, not yet confirmed. {len(names)} "
                f"variable{'s have' if len(names) != 1 else ' has'} corrections; the "
                f"{self.link(here, 'about.html#corrections', 'About')} page lists them.</p>")

        if ds.get("examples"):
            items = []
            for e in ds["examples"]:
                title = (f'<a href="{esc(e["post"])}">{esc(e["title"])}</a>' if e.get("post") else esc(e["title"]))
                code = f'<a href="{esc(e["repository"])}">code</a>'
                pinned = f", data release {esc(e['data_release'])}" if e.get("data_release") else ""
                desc = f" {esc(' '.join(e['description'].split()))}" if e.get("description") else ""
                items.append(f"<li>{title} ({code}{pinned}).{desc}</li>")
            body.append('<h2 id="examples">Examples</h2><p>Analyses that use this data, each in its own '
                        "repository, with the code that loads it.</p><ul>" + "".join(items) + "</ul>")

        src = (f'<a href="{esc(ds["url"])}">{esc(pub.get("name") or pub_short)}</a>' if ds.get("url")
               else esc(pub.get("name") or pub_short))
        terms = ds.get("terms") or {}
        text = (f"<p>The data and documentation come from {src}. {esc(repo)} is not a product of {esc(pub_short)}, "
                f"and {esc(pub_short)} has not reviewed or endorsed it.")
        notice = " ".join((terms.get("notice") or "").split())
        about = self.link(here, "about.html#terms", "About")
        if notice:                  # here instead of in the footer, so the page says it once
            text += " " + self.notice_lead(pub_short) + f" The {about} page says what {esc(pub_short)} says about using its data.</p>" \
                + f'<p class="notice">{esc(notice)}</p>'
        elif terms.get("url"):
            text += (f' The {about} page summarizes what <a href="{esc(terms["url"])}">{esc(pub_short)}</a> says '
                     "about using its data.</p>")
        else:
            text += "</p>"
        citation = " ".join((ds.get("citation") or "").split())
        if citation and citation.rstrip(".") not in notice:
            # With a citation_note ("NCI gives none for the data"), "To cite NCI's data" would contradict it.
            text += ((f"<p><b>Suggested citation:</b> {esc(' '.join(ds['citation_note'].split()).rstrip('.'))}: "
                      if ds.get("citation_note") else f"<p><b>To cite {esc(pub_short)}’s data:</b> ")
                     + f"{esc(citation)} How to cite {esc(repo)} as well is "
                     f"on the {self.link(here, 'about.html#cite', 'About')} page.</p>")
        body.append("<h2>Source and terms</h2>" + text)
        body.append('<script src="search-index.js"></script>\n<script>' + SEARCH_JS + "</script>")
        self.page(here, ds.get("title", ds.get("id")), "\n".join(body), notice=not (ds.get("terms") or {}).get("notice"))

    def variables_index(self):
        """Every variable once, A to Z, by its latest name: for a dataset whose release pages are too long to list
        their variables."""
        here = "variables.html"
        repo = self.repo_name()
        rows = []
        files = any(len(tabs) > 1 for tabs in self.repo.tables.values())
        for lineage in self.lineages:
            key = lineage.latest.last
            rels = {m[0] for m in lineage.members}
            heads, (row,) = self.short_rows(here, [key])
            if files:
                row.insert(1, esc(key[1] or ""))
            if self.waves_in_file and len(self.order) > 1:
                row.append("" if len(rels) == len(self.order) else self.in_releases_text(key))
            rows.append(((key[2].lower(), key[1] or ""), row))
        rows = [r for _, r in sorted(rows, key=lambda x: x[0])]
        if files:
            heads.insert(1, "File")
        multi = self.waves_in_file and len(self.order) > 1
        if multi:
            heads.append("In releases")
        latest = self.order[-1] if self.order else None
        earlier = sum(1 for lin in self.lineages if latest not in {m[0] for m in lin.members})
        count = (f"{len(rows):,} in all, the {len(rows) - earlier:,} in {esc(latest)} and {earlier:,} only in "
                 "earlier releases" if earlier and len(self.order) > 1 else f"{len(rows):,} in all")
        body = [f"<p>Every variable in {esc(repo)}, A to Z by its name in the latest release that has it: {count}. "
                f"Each links to its page. To search names, labels and question text, use the "
                f"{self.link(here, 'index.html#find', 'search box on the home page')}.</p>"]
        if multi:
            body.append(f"<p>“In releases” is empty for a variable in every release in {esc(repo)}.</p>")
        body.append(table(heads, rows))
        self.page(here, "All variables", "\n".join(body))

    def groups_index(self):
        """Every group, by kind, with its size: the place to find what goes with a variable."""
        here = "groups.html"
        explain = []
        pub = self.ds.get("publisher") or {}
        pub_short = pub.get("short_name") or pub.get("name") or "the publisher"
        kinds_here = {g["kind"] for g in self.repo.groups}
        for kind in [k for k in self.GROUP_KINDS if k in kinds_here and k != "other"]:
            plural, what = self.GROUP_KINDS[kind]
            explain.append(f"<b>{esc(plural if not explain else plural.lower())}</b> are "
                           + esc(what.replace("the publisher's", f"{pub_short}’s")))
        body = [f"<p>Browse {esc(self.repo_name())}’s variables in groups: {self.groups_summary(plain=True)}. "
                + ("; ".join(explain) + ". " if explain else "")
                + ("Other groups are explained on their pages. " if "other" in kinds_here else "")
                + "Each group has a page listing its variables, with their labels and "
                + esc(self.plural("wave")) + ".</p>"]
        kinds = {}
        for g in self.repo.groups:
            kinds.setdefault(g["kind"], []).append(g)
        for kind in sorted(kinds, key=lambda k: (k == "other", -len(kinds[k]))):
            plural, what = self.GROUP_KINDS.get(kind, (kind.capitalize() + "s", ""))
            body.append(f'<h2 id="{esc(kind)}">{esc(plural)}</h2>'
                        + (f"<p>{esc(what[0].upper() + what[1:])}.</p>" if what else ""))
            rows = [[self.link(here, self.group_path(g["id"]), self.group_title(g)),
                     esc(", ".join(m["name"] for m in g["members"][:3]) + (", …" if len(g["members"]) > 3 else "")),
                     str(len({m.get("name", "").upper() for m in g["members"]}))]
                    for g in sorted(kinds[kind], key=lambda g: self.group_title(g).lower())]
            body.append(table(["Group", "Variables", "Number"], rows))
        self.page(here, "Groups of related variables", "\n".join(body))

    def group_page(self, g):
        here = self.group_path(g["id"])
        plural, what = self.GROUP_KINDS.get(g["kind"], (g["kind"].capitalize() + "s", ""))
        kind = {"battery": "A battery", "subject": "A subject", "scale": "A scale"}.get(g["kind"], "A group")
        body = [f'<p class="label">{esc(kind + (f": {what}" if what else ""))}</p>',
                dl([("How it was formed", self.plain_origin(g["origin"]))]
                   + ([("Releases", esc(", ".join(g["releases"])))] if g.get("releases") else []))]
        if g.get("stem"):
            body.append("<h2>Shared stem</h2>" + text_block(g["stem"]))
        if g.get("parent"):
            body.append(dl([("Part of", self.link(here, self.group_path(g["parent"]), g["parent"]))]))
        rows = []
        pos = {r: i for i, r in enumerate(self.order)}
        for m in g["members"]:
            hits = [(r, t, rec) for r, t, rec in self.index.entries
                    if rec["name"] == m["name"] and m.get("release") in (None, r)
                    and m.get("table") in (None, t) and (not g.get("releases") or r in g["releases"])]
            if self.waves_in_file and hits:                 # the latest release's record stands for the variable
                hits = [max(hits, key=lambda h: pos.get(h[0], -1))]
            for r, t, rec in hits:
                when = (self.years_text(rec, r, short=True) if self.waves_in_file
                        else availability_line(rec, self.waves[r], self.dim_label("form")))
                rows.append([self.link(here, self.var_path(r, t, rec["name"]), rec["name"]), esc(rec.get("label"))]
                            + ([] if self.waves_in_file else [esc(r + (f" / {t}" if t else ""))]) + [esc(when)])
            if not hits:
                rows.append([esc(m["name"]), "<em>no record in this repository</em>"]
                            + ([] if self.waves_in_file else [""]) + [""])
        body.append(f"<h2>Variables{' (in order)' if g.get('ordered') else ''}</h2>")
        body.append(table(["Name", "Label"] + ([] if self.waves_in_file else ["Release"])
                          + [self.plural("wave").capitalize()], rows))
        self.page(here, self.group_title(g), "\n".join(body), [("groups.html", "Groups")])
