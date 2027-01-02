"""About: what the repository is and isn't, where facts come from, terms, citation, errors. Part of the Site class (pdt.site), split out (Task 82)."""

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
from . import vocab

from .sitecommon import *  # noqa: F401,F403


class SiteAboutPages:
    def about(self):
        """For a reader deciding whether to rely on the repository (planning/site_drafts/nsfg_about.md):
        how it was made, where facts come from, how it's checked, the publisher, terms, citation, errors.
        No personal names and no hand-written counts (guidelines 9 and 10)."""
        ds, here = self.ds, "about.html"
        pub = ds.get("publisher") or {}
        pub_short = pub.get("short_name") or pub.get("name") or "the publisher"
        terms = ds.get("terms") or {}
        title = ds.get("title", ds.get("id"))
        short = ds.get("short_title") or title
        name = self.repo_name()
        multi = len(release_order(ds)) > 1
        toolkit = f'<a href="{esc(self.toolkit_url)}">PublicDataToolkit</a>'
        body = [f"<p>If you\'re considering using {esc(name)} in your research, this page explains where its "
                "information comes from, how the data and documentation are checked, what the checks establish and "
                "what they don\'t, and how to cite and use the results.</p>"]

        body.append(
            f"<h2>How the repository was built</h2><p>{esc(name)} is part of {toolkit}, an open-source project that turns "
            "public datasets into well-documented repositories with the same structure, so the same tools work "
            f"with each of them. Contributions are welcome: "
            + (f"more {esc(short)} variables, corrections, and other datasets" if ds.get("scope")
               else "corrections and other datasets") + f".</p><p>{esc(name)} was built with AI assistance, following the toolkit\'s instructions. AI tools "
            f"read {esc(pub_short)}\'s documentation and data files and recorded what they say in structured "
            "records, with the source of each fact and each judgment labeled. Automated checks (below) test that "
            "the records are consistent with the data and that the conversion is faithful; they don\'t guarantee "
            "that every interpretation is right. The aim is work that anyone can inspect, share and correct.</p>")

        sources = [[f"{esc(pub_short)}\'s documentation",
                    "Copied from the publisher\'s codebooks, questionnaires or other documentation, word for word"],
                   ["The data files", "Counted or read from the publisher\'s data files, such as which releases "
                    "have a variable" if multi else "Counted or read from the publisher\'s data files"],
                   ["A rule", "Derived by applying a documented rule the same way everywhere, such as classifying a "
                    "code labeled \u201cREFUSED\u201d as a refusal"
                    + (", or connecting variables with the same name in two releases and listing what differs"
                       if multi else "")],
                   ["A judgment", "Decided case by case, with its reason and date"]]
        text = (f"<h2>Where each piece of information comes from</h2><p>Every fact in {esc(name)} is labeled with "
                "where it came from, and each variable\'s page shows the label next to the fact:</p>"
                + table(["Source", "What it means"], sources))
        with_q = {r for r, _, rec in self.index.entries if rec.get("questions")}
        if multi and with_q and with_q != set(release_order(ds)):
            text += (f"<p>How much is documented depends on what {esc(pub_short)} published for each release. "
                     f"Where it published questionnaires or codebooks with question text, {esc(name)} has the "
                     "question text; where it didn\'t, it has variable and value labels only.</p>")
        body.append(text)

        body.append(
            f"<h2>How it\'s checked</h2><p>Before changes are published, <code>pdt check</code> and the data "
            f"build confirm that:</p><ul><li>{esc(name)}\'s converted files hold exactly the variables it has records "
            f"for: every column has a record, and every record has a column;</li><li>every code the conversion sets aside as missing appears in the variable\'s record, with its "
            "label and kind, and the " + (f"releases each variable is listed in" if multi else
                                         f"{esc(self.plural('wave'))} each variable is listed in"
                                         if self.waves_in_file else "counts of its values")
            + " match the data;</li><li>the records follow the same structure as every other "
            "PublicDataToolkit repository;</li><li>for the variables it covers, the converted data, with the "
            "missing-value codes put back, give the publisher\'s original values, cell by cell.</li></ul><p>These checks show that "
            f"{esc(name)} is consistent with the publisher\'s files. They don\'t show that every judgment is right, "
            "or that every code meaning a missing answer was recognized as one, which is why judgments are labeled "
            "and corrections carry their evidence.</p>")

        body.append(
            f"<h2>Relationship to {esc(pub_short)}</h2><p>{esc(name)} is not a product of {esc(pub_short)}, and "
            f"{esc(pub_short)} has not reviewed or endorsed it. {esc(pub_short)}\'s documentation remains the "
            f"authoritative record of what {esc(pub_short)} published. {esc(name)} doesn\'t change it silently: "
            "where it finds an error or an ambiguity, it keeps the original and records a correction separately, "
            "with the evidence."
            + (f' The publisher\'s own page for the dataset is <a href="{esc(ds["url"])}">{esc(ds["url"])}</a>.'
               if ds.get("url") else "") + "</p>")

        if self.index.corrected:
            kinds, fields = {}, {}
            for (rel, tab, vname), applied in sorted(self.index.corrected.items(), key=lambda kv: str(kv[0])):
                for c in applied:
                    field = str((self.corrections.get(c.get("id")) or {}).get("target", {}).get("field", "")).split("/")
                    fields.setdefault((c["problem"], c["confidence"]), field[1] if len(field) > 1 else "")
                    kinds.setdefault((c["problem"], c["confidence"]), {}).setdefault(
                        vname, self.link(here, self.var_path(rel, tab, vname), vname))
            body.append('<h2 id="corrections">Corrections</h2><p>The variables with corrections to '
                        f"{esc(pub_short)}\'s documentation, by problem. <i>Confirmed</i>: the evidence cited "
                        f"on the variable\'s page ({esc(pub_short)}\'s own documentation or data) supports it. "
                        f"<i>Proposed</i>: it is {esc(name)}\'s reading, not confirmed by evidence. Whether "
                        f"{esc(pub_short)} has been told is on each variable\'s page. "
                        "Each variable\'s page shows the original, the corrected text, and the evidence.</p>")
            rows = []
            for (problem, conf), links in sorted(kinds.items(), key=lambda kv: -len(kv[1])):
                rows.append([esc(problem), CORRECTED_FIELD.get(fields[(problem, conf)], "The documentation"),
                             ", ".join(links.values()), STATUS[conf == "verified"]])
            body.append(table(["Problem", "What was corrected", "Variables", "Status"], rows))

        note = (self.dims.get("wave") or {}).get("note")
        caution = self.releases_caution
        if note or caution:
            body.append('<h2 id="releases">Releases</h2>' + (f'<p>{esc(" ".join(note.split()))}</p>' if note else "")
                        + (f'<p class="note">{esc(caution)}</p>' if caution else ""))

        body.append('<h2 id="terms">Terms of use</h2>')
        link = (f' The terms: <a href="{esc(terms["url"])}">{esc(terms["url"])}</a>.' if terms.get("url") else "")
        body.append(f"<h3>What {esc(pub_short)} says about using its data</h3>")
        if terms.get("summary") or link:
            body.append(f"<p>{esc(' '.join((terms.get('summary') or '').split()))}{link}</p>".replace("<p> ", "<p>"))
        from .terms import ai_data_text
        body.append(f"<p>{esc(ai_data_text(terms))}</p>")
        if terms.get("notice"):
            body.append(f"<p>{self.notice_lead(pub_short, this=True)}</p>"
                        f'<div class="notice-box">{esc(" ".join(terms["notice"].split()))}</div>')
        shares = {"ship": "shares", "build-only": "doesn\'t share"}
        data, docs = terms.get("data"), terms.get("metadata", terms.get("documentation"))
        if data or docs:
            body.append(f"<h3>What {esc(name)} shares, and why</h3>")
            what = []
            if docs:
                what.append(f"{esc(name)} {shares.get(docs, 'doesn&#39;t yet share')} its documentation of the "
                            + ("variables, which quotes " + esc(pub_short) + "\'s labels and codes word for word"
                               if docs == "ship" else "variables"))
            if data:
                dr = self.ds.get("data_release") or {}
                what.append(("it shares the converted data in a data release" if data == "ship" and dr.get("url")
                             else f"it has no data release of its own: you get the data from {esc(pub_short)}"))
            text = "<p>" + ", and ".join(what) + ".</p>"
            if terms.get("basis"):
                when = f", {esc(str(terms['reviewed_on']))}" if terms.get("reviewed_on") else ""
                text += (f"<p>A judgment{when}: {esc(' '.join(terms['basis'].split()))} This is {esc(name)}\'s "
                         "reading of the terms, not legal advice.</p>")
            body.append(text)
        body.append(f"<p>{esc(name)}\'s own code is under the MIT License, and its documentation (this site "
                    "included) is under CC BY 4.0, for what the repository wrote. Material quoted or copied from the "
                    "publisher keeps its own status and terms.</p>")

        cites = []
        if ds.get("citation"):
            cites.append((f"<li><b>Suggested citation:</b> {esc(' '.join(ds['citation_note'].split()).rstrip('.'))}: "
                          if ds.get("citation_note") else "<li><b>The data:</b> ")
                         + f"{esc(' '.join(ds['citation'].split()))}"
                         + (" Name each release you use." if multi else "") + "</li>")
        url = f", {esc(self.repo_url)}" if self.repo_url else ""
        cites.append(f"<li><b>This repository:</b> {esc(name)}: documentation and data for the {esc(title)}, "
                     f"PublicDataToolkit{url}. Add the year and the Git commit or tagged release you used, so your "
                     "results can be reproduced.</li>")
        body.append('<h2 id="cite">How to cite</h2><ul>' + "".join(cites) + "</ul>")

        where = (f'<a href="{esc(self.repo_url)}/issues">{esc(self.repo_url)}/issues</a>' if self.repo_url
                 else f"the issue tracker of the repository <code>{esc(name)}</code>")
        body.append("<h2>Reporting an error</h2><ul>"
                    f"<li><b>An error in {esc(pub_short)}\'s documentation</b> (a wrong label, a missing code): open "
                    f"an issue at {where} with where you found it. The maintainers will look into it and, "
                    f"where it holds up, record a correction with the evidence and say whether it was reported to "
                    f"{esc(pub_short)}.</li>"
                    f"<li><b>An error in {esc(name)}</b> (a wrong link between releases, a code classified wrongly, "
                    "a variable left out): open an issue at the same place.</li></ul>")

        notes = self.root / "AGENT_NOTES.md"
        if notes.exists() and notes.read_text().strip():
            body.append("<h2>Notes</h2><p class=\"origin\">From the repository\'s <code>AGENT_NOTES.md</code>, "
                        "written by hand: what the records can\'t say.</p>" + md_blocks(notes.read_text()))
        self.page(here, f"About {name}", "\n".join(body))
