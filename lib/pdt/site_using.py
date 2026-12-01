"""Using: how to read the pages, get the data, and use the records. Part of the Site class (pdt.site), split out (Task 82)."""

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


class SiteUsingPages:
    def using(self):
        """For a researcher ready to use the repository (planning/site_drafts/nsfg_using.md): set up, get
        the data, make an extract, combine releases, switch from their own code, read a variable page,
        missing values, following a variable across releases, then reference material."""
        ds, here = self.ds, "using.html"
        name = self.repo_name()
        pub = ds.get("publisher") or {}
        pub_short = pub.get("short_name") or pub.get("name") or "the publisher"
        terms = ds.get("terms") or {}
        multi = len(release_order(ds)) > 1
        types, kinds, origins, relations = self.counts()
        ex = self.examples()
        rel, tab = ex["rel"], ex["tab"]
        has_script = (self.root / "scripts" / "extract.py").exists()
        import shlex
        miss_args = " ".join(f"{t}={shlex.quote(label)}" for t, label in ex["missing"].items())
        miss_dict = ", ".join(f'"{t}": "{label}"' for t, label in ex["missing"].items())

        toc = [("setup", "Set up"), ("data", "Get the data"), ("extract", "Make an extract")]
        link_section = self.link_files_section(here, release_order(ds)[-1] if ds.get("releases") else None)
        if link_section:
            toc.append(("link", "Link the files"))
        if self.weights_section(here, release_order(ds)[-1] if ds.get("releases") else None, ex.get("tab")):
            toc.append(("weights", "Weights and standard errors"))
        if multi:
            toc.append(("combine", self.combine_title()))
        toc += [("switching", "Switching from your own code"), ("page", "Reading a variable page"),
                ("missing", "Missing values")]
        if multi:
            toc.append(("following", "Following a variable across releases"))
        toc.append(("reference", "Reference: using the documentation from code and AI assistants"))
        body = [f"<p>This page is for researchers ready to use {esc(name)} in their own work: how to set it up, "
                "get the data, make an extract"
                + (f", choose {esc(self.plural('wave'))}" + (f" and {esc(self.plural('form'))}," if "form" in self.dims else ",")
                   if self.waves_in_file else ", combine releases," if multi else ",")
                + f" and move existing {esc(ds.get('short_title') or ds.get('title', ''))} code over one piece "
                "at a time. The last section is reference material for writing code against the documentation "
                "and for AI assistants.</p>",
                '<ul class="toc">' + "".join(f'<li><a href="#{a}">{esc(t)}</a></li>' for a, t in toc) + "</ul>"]

        # Set up
        repo_dir = name
        clone = [f"git clone {self.repo_url}" if self.repo_url else f"# get {name}",
                 f"git clone {self.toolkit_url}",
                 'pip install -e "PublicDataToolkit[data]"', f"cd {repo_dir}"]
        body.append(f'<h2 id="setup">Set up</h2><p>You need Python 3.10 or later and git. Clone {esc(name)} and '
                    "PublicDataToolkit side by side, and install the toolkit from the folder that holds both:</p><pre>"
                    + esc("\n".join(clone)) + "</pre><p>The <code>pip</code> command installs the toolkit in "
                    f"editable mode, with the packages it needs to read and write data, so {esc(name)}\'s "
                    "commands can use it.</p>")

        # Get the data
        dr = ds.get("data_release") or {}
        if terms.get("data") == "ship" and dr.get("url"):
            intro = (f"<p>The converted files are in this repository’s data release, "
                     f'<a href="{esc(dr["url"])}">{esc(dr.get("tag") or dr["url"])}</a>. Or build them from '
                     f"{esc(pub_short)}’s files")
        else:
            srcs = {x.get("id"): x for x in self.repo.sources.get("sources", [])}
            latest = next((r for r in ds.get("releases", []) if r["id"] == rel), {})
            manual = any(srcs.get(x, {}).get("kind") == "data" and srcs.get(x, {}).get("acquisition") == "manual"
                         for x in latest.get("sources") or [])
            intro = "<p>" + (f"{esc(name)} doesn’t distribute {esc(pub_short)}’s data, so it comes from "
                             f"{esc(pub_short)}. " if terms.get("data") != "ship" else "")
            all_manual = all(srcs.get(x, {}).get("acquisition") == "manual" for x in latest.get("sources") or [])
            if manual and all_manual:
                intro += (f"{esc(name)} converts {esc(pub_short)}’s public files. They have to be downloaded by "
                          "hand: <code>make download</code> says where to get each one and where to put it, and "
                          "checks them")
            elif manual:
                intro += (f"{esc(name)} converts {esc(pub_short)}’s public files. {esc(pub_short)}’s data file "
                          "has to be downloaded by hand: <code>make download</code> says where to get it and "
                          "where to put it, and fetches the rest")
            else:
                intro += f"{esc(name)} downloads {esc(pub_short)}’s public files and converts them"
        if terms.get("url"):
            intro += (f'. First read what <a href="{esc(terms["url"])}">{esc(pub_short)} says about using its data</a> '
                      "(the About page summarizes it); <code>--accept-terms</code> says you have:</p>")
        else:
            intro += (f". First read what {esc(pub_short)} says about using its data (the About page summarizes it); "
                      "<code>--accept-terms</code> says you have:</p>")
        example = f"data/processed/{ds.get('id')}-{rel}" + (f"-{tab}" if tab else "") + ".parquet"
        body.append(
            '<h2 id="data">Get the data</h2>' + intro
            + f"<pre>make download ARGS=--accept-terms   # {esc(pub_short)}’s files, into data/raw\n"
            "make data                           # the converted files, into data/processed</pre>"
            f"<p><code>make data</code> writes one file per release and data file, such as "
            f"<code>{esc(example)}</code>, and checks each one against {esc(pub_short)}’s file, cell by "
            "cell, so none of the variables it covers is lost or changed in conversion.</p><p>Each variable with missing-value codes has a value column and a "
            f"companion <code>__code</code> column (<code>{esc(self.code_example())}</code>). Values are in the "
            f"value column; where a value is missing, the value column is empty and {esc(pub_short)}’s code is "
            "in the companion column, so a missing-value code is never read as a value.</p>")

        # Make an extract
        names = list(dict.fromkeys(n for n in [*ex.get("ids", []), *ex["vars"], *ex.get("weights", []),
                                               *ex.get("sp", [])] if n))
        if has_script:
            cmd = self.command(rel, tab, names or ["NAME1", "NAME2"], "extract.csv", ex["missing"])
            body.append(
                '<h2 id="extract">Make an extract</h2><p>Name '
                + join_and(["the release"] + (["the data file"] if tab else []) + ["the variables"]
                           + (["what each kind of missing value should become"] if ex["missing"] else []))
                + f":</p><pre>{esc(cmd)}</pre>"
                + (self.design_elsewhere(rel, tab, self.design_of(rel, tab), ex.get("ids", [])) if tab else "")
                + "<p>The result is a CSV file you can read in Python, R or anything else. Missing values of the "
                "kinds you name are replaced with the text you give; other missing values are left empty. The "
                "extract doesn’t recode answers or harmonize variables. It also prints what it relied on, including any correction to "
                f"{esc(pub_short)}’s documentation that is {esc(name)}’s best reading rather than "
                "confirmed by a source, so you can check those values yourself.</p>")
        else:
            body.append(
                '<h2 id="extract">Make an extract</h2><p>From Python, name the release, the data file, the '
                "variables, and what each kind of missing value should become:</p><pre>"
                + esc("from pdt.extract import extract\n\n"
                      f'ex = extract(".", "{rel}", {names!r}' + (f', table="{tab}"' if tab else "")
                      + (f", missing={{{miss_dict}}}" if miss_dict else "") + ")\n"
                      "ex.frame    # a pandas DataFrame\nex.report   # what the extract relied on")
                + "</pre><p>Missing values of the kinds you name are replaced with the value you give; other "
                "missing values are left empty. The extract doesn’t recode answers or harmonize variables.</p>")

        divisor = {rec["name"]: 10 ** rec["implied_decimals"] for _, _, rec in self.index.entries
                   if rec.get("implied_decimals")}
        decimals = sorted({rec["name"] for _, _, rec in self.index.entries if rec.get("implied_decimals")},
                          key=lambda n: (n != ex.get("weight"), n))
        if decimals:
            body.append(f"<p>Some variables, such as <code>{esc(decimals[0])}</code>, are stored without their "
                        f"decimal point ({esc(decimal_example(divisor[decimals[0]]))}). An extract divides them, and the report says so; "
                        f"<code>--original</code> keeps {esc(pub_short)}’s number.</p>")
        if link_section:
            body.append(link_section)
        weights_section = self.weights_section(here, rel, ex.get("tab"))
        if weights_section:
            body.append(weights_section)
        reps = self.replicates_text(rel, ex.get("tab"), pub_short)
        if reps:
            body.append(reps)

        # Combine releases (one wave per release), or years, ballots and releases (waves in the file)
        if multi and self.waves_in_file and self.revised_releases:
            years, forms = self.plural("wave"), self.plural("form")
            waves = [w for w in self.waves.get(rel, []) if w is not None]
            span = f", {waves[0]}–{waves[-1]}" if len(waves) > 1 else ""
            var = (ex["vars"] or names or ["NAME"])[0]
            cmd = (f"python scripts/extract.py --release {rel} \\\n    --vars {var}"
                   + (f",{ex['weight']}" if ex.get("weight") else "")
                   + (f" --waves {waves[-10]}-{waves[-1]}" if len(waves) >= 10 else "") + " --out extract.csv")
            text = (f'<h2 id="combine">{esc(self.combine_title())}</h2><p><b>A release and a '
                    f"{esc(self.dim_label('wave'))} are different things.</b> A release is a version of "
                    f"{esc(pub_short)}’s data, issued as {esc(pub_short)} updates or corrects it; the {esc(years)} are inside "
                    f"each release, in the {esc(self.dim_label('wave'))} column. The latest release holds every "
                    f"{esc(self.dim_label('wave'))}{esc(span)}, so you don’t combine releases: use the "
                    f"latest, {esc(rel)}. The earlier ones are here so you can see what {esc(pub_short)} changed "
                    f"({self.link(here, 'index.html#changes', 'Changes between releases')}).</p>"
                    f"<p>To keep some {esc(years)}, name them with <code>--waves</code>; the extract includes the "
                    f"{esc(self.dim_label('wave'))} column:</p><pre>{esc(cmd)}</pre>")
            if "form" in self.dims:
                off_form = self.off_form_code()
                text += (f"<p>Before using a variable, check its “{esc(years.capitalize())} and {esc(forms)}” table. "
                         f"In a {esc(self.dim_label('wave'))} when it was asked on some {esc(forms)} only, respondents "
                         "on the others weren’t asked the question. Their missing values aren’t item nonresponse"
                         + (f": {esc(pub_short)} codes them <code>{esc(off_form)}</code> (inapplicable), the code it "
                            "also uses for other questions skipped by design" if off_form else "")
                         + f", so use the {self.column_name('form')} column to tell them apart. Whether to compare "
                         f"{esc(years)} with different {esc(forms)} is yours to judge.</p>")
            text += (f"<p>Questions and codes can change over the {esc(years)}. {esc(name)} documents each "
                     f"variable as {esc(pub_short)}’s documentation describes it now; it doesn’t say whether a "
                     f"question meant the same thing in every {esc(self.dim_label('wave'))}.</p>")
            body.append(text)
        elif multi:
            period = next((r.get("reference_period", {}).get("note") for r in reversed(ds.get("releases", []))
                           if (r.get("reference_period") or {}).get("note")), None)
            body.append('<h2 id="combine">Combine releases</h2>'
                        + (f"<p>Check each release’s reference period before comparing releases. In {esc(rel)}: "
                           f"{esc(' '.join(period.split()))}</p>" if period else "") + '<p>Each release is a separate file. '
                        f"{esc(name)} leaves combining them to you, because deciding whether and how to combine "
                        "releases involves analytical choices.</p><p>Before combining releases, check the page of "
                        "every variable you plan to stack. A shared name, or a connection between releases, "
                        "doesn’t mean the variables are equivalent: "
                        + ("the question" if self.survey else "the definition") + ", the codes, and who is included "
                        "may have changed.</p>")
            earlier = ex["earlier"]
            var = next((v for v in ex["vars"] if v.upper() in ex["earlier_names"]), None)
            if earlier and var:
                ids = [x for x in (ex["earlier_id"], ex["id"]) if x]
                canon = ids[0] if ids else None
                rename = {i: canon for i in ids if i != canon}
                weights = ex["earlier_weight"] and ex["weight"]
                lines = ["import pandas as pd", "from pdt.extract import extract", ""]
                both = {x.upper() for x in ex.get("earlier_ids", []) + ex.get("earlier_sp", [])}
                extra = [x for x in ex.get("ids", [])[1:] + ex.get("sp", []) if x.upper() in both]
                for n_ in [var] + extra:        # an extract matches names regardless of case, but its columns keep
                    e_ = ex["earlier_names"].get(n_.upper())   # each release's spelling (NSDUH irmarit, IRMARIT)
                    if e_ and e_ != n_:
                        rename[e_] = n_
                cols = ([f'"{canon}"'] if canon else []) + [f'"{x}"' for x in extra] + [f'"{var}"']
                tab_arg = f', table="{tab}"' if tab else ""
                var_rec = next((x for r_, t_, x in self.index.entries if r_ == rel and t_ == tab and x["name"] == var), {})
                numeric = var_rec.get("measure") in ("continuous", "count", "weight", "identifier")
                miss_arg = f",\n                 missing={{{miss_dict}}}" if miss_dict and not numeric else ""
                if weights:
                    lines += [f'weights = {{"{earlier}": "{ex["earlier_weight"]}", "{rel}": "{ex["weight"]}"}}',
                              "frames = []", "for release, weight in weights.items():",
                              f"    ex = extract(\".\", release, [{', '.join(cols)}, weight]{tab_arg}{miss_arg})"]
                    ren = ", ".join(['weight: "weight"'] + [f'"{a}": "{b}"' for a, b in rename.items()])
                else:
                    lines += ["frames = []", f'for release in ["{earlier}", "{rel}"]:',
                              f"    ex = extract(\".\", release, [{', '.join(cols)}]{tab_arg}{miss_arg})"]
                    ren = ", ".join(f'"{a}": "{b}"' for a, b in rename.items())
                lines += [f"    df = ex.frame.rename(columns={{{ren}}})" if ren else "    df = ex.frame",
                          '    df["release"] = release', "    frames.append(df)", "",
                          "combined = pd.concat(frames, ignore_index=True)"]
                body.append("<p>This example shows the mechanics of stacking two releases, not a recommendation to "
                            "combine these variables:</p><pre>"
                            + esc("\n".join(lines)) + "</pre>"
                            + ("<p>The <code>release</code> column keeps the rows apart: an ID can repeat across "
                               "releases. " + ("Each release’s weight is for that release alone; whether and how to "
                               "rescale weights when pooling releases, and how to set up the design for standard "
                               f"errors, is covered by {esc(pub_short)}’s guidance (see each release’s "
                               "<i>Weight and design</i>)." if weights else "") + "</p>"))
            spelled = (f" (<code>{esc(ex['earlier_id'])}</code> in {esc(earlier)}, <code>{esc(ex['id'])}</code> "
                       f"in {esc(rel)})" if ex["earlier_id"] and ex["id"] and ex["earlier_id"] != ex["id"] else "")
            weights_named = (", and some variables, like the weights, have a different name in each release"
                             if ex["earlier_weight"] and ex["weight"] and ex["earlier_weight"] != ex["weight"]
                             else "")
            split = any(len(v) > 1 for v in self.by_name().values())
            body.append(
                "<p>Variable names are matched regardless of case, but the columns keep each release’s "
                f"spelling{spelled}{weights_named}. Where {esc(name)} "
                "connects the variable across releases, its “Across releases” section compares each release with "
                "the one before and lists what to check before combining, such as renumbered codes, changed "
                "wording, or a change in who is included."
                + (" Where it doesn’t, because the documentation differs in a way a rule can’t judge, "
                   "the variable has a separate page for each group of releases, and each page lists the others "
                   "under “The same name in other releases”." if split else "")
                + " Whether to combine them is yours to judge.</p>")

        # Switching from your own code
        body.append(
            f'<h2 id="switching">Switching from your own code</h2><p>If you already have code that reads '
            f"{esc(ds.get('short_title') or pub_short)} files, you can switch "
            + ("one analysis" if self.waves_in_file else "one release") + " at a time and check that "
            f"your results don’t change. Two different things are checked: that the converted data keep "
            f"{esc(pub_short)}’s values (<code>make data</code> checks this for every file; see "
            f"{self.link(here, 'using.html#data', 'Get the data')}), and that your results are the same when your "
            f"code reads an extract instead of {esc(pub_short)}’s file (steps 2 and 3). {esc(name)} replaces the step that reads the files and the lists of "
            "missing-value codes. Everything after that stays yours: recodes, harmonizing variables across "
            + (esc(self.plural("wave")) if self.waves_in_file else "releases")
            + ", choosing weights, and choosing cases.</p><ol>"
            "<li><b>Replace only the reading.</b> Where your code reads a file (column positions, a dictionary "
            "file, or a SAS, Stata or SPSS reader), make an extract of the same variables instead, and leave the "
            "rest of your code as it is."
            + (f" One exception: {esc(name)}’s file is reshaped, one row per {esc(self.dim_label('wave'))}, with a "
               f"question’s columns from {esc(pub_short)}’s wide file (one per {esc(self.dim_label('wave'))}) "
               "made into one column under the question’s name. Code that reads the wide file’s columns by their "
               "reference numbers has to change where it picks a column: each variable’s page lists its source "
               f"columns by {esc(self.dim_label('wave'))}, so you can map them."
               if any(len(rec.get("source_columns") or []) > 1 for _, _, rec in self.index.entries) else "")
            + "</li>"
            "<li><b>Check that your results don’t change.</b> Make the extract with <code>--original</code> "
            f"(<code>original=True</code> from Python): it puts {esc(pub_short)}’s missing-value codes back into "
            f"the variable columns, so every value is as {esc(pub_short)}’s file has it and your own "
            "missing-value handling still works. Run your code on it and compare its results with the old ones. "
            "They should match; if they don’t, check the differences in names, types and spaces below.</li>"
            "<li><b>Then adopt the extract’s defaults.</b> Make the extract without <code>--original</code>. "
            "It separates missing-value codes from answers (missing values are empty or the text you give)"
            + (", divides numbers stored without their decimal point (such as "
               f"<code>{esc(decimals[0])}</code>)" if decimals else "")
            + ", and trims leading and trailing spaces from text answers. Remove the steps in your own code that "
            "did the same"
            + (f" (a line such as <code>df[\"{esc(decimals[0])}\"] / {divisor[decimals[0]]:,}</code> would now "
               "divide twice)"
               if decimals else "")
            + ", and compare the results again. Where a result changes, your code and the documentation may "
            "disagree about whether a code is an answer; the variable’s page shows the code, "
            f"{esc(pub_short)}’s label, and how {esc(self.repo_name())} classified it, with the source of that "
            "classification.</li></ol>"
            "<p>Two things to check when you switch:</p><ul>"
            f"<li><b>Names.</b> An extract uses {esc(pub_short)}’s names. Where your code gave columns its own "
            "names, which is common with fixed-width files, map them once: "
            + (f"the {self.link(here, 'variables.html', 'list of all variables')} gives their labels"
               if self.long_lists else "each release’s page lists its variables with their labels")
            + (", and, for a fixed-width file, the columns each one occupies, so you can match them to the "
               "column positions in your code" if any(rec.get("data_location") for _, _, rec in self.index.entries)
               else "") + ".</li>"
            f"<li><b>Types.</b> From Python, or as a Parquet file (<code>--out extract.parquet</code>), an extract "
            "keeps each column’s type in the converted file, so an ID stored as text stays text where your reader may "
            "have turned it into a number. A variable’s page says how its type was decided (under "
            "“Where each fact came from”). A CSV file doesn’t record types, so tell your reader which columns are "
            "text" + self.text_columns_text() + ". The extract removes the spaces a fixed-width file pads text "
            "with, and the report says where (<code>--original</code> keeps them).</li></ul>")

        # Reading a variable page
        recs = [rec for _, _, rec in self.index.entries]
        rows = [["Summary (the top of the page)", ("the label, release, the " + esc(self.plural("wave"))
                             + (f" and {esc(self.plural('form'))}" if "form" in self.dims else "")
                             + " " + self.asked() + ", kind of value" if self.waves_in_file else
                             "the label, release, data file, nonmissing values, kind of value")
                            + f", links to other releases, and where the variable is in {esc(pub_short)}’s documentation"]]
        if any(r.get("description") for r in recs):
            rows.append(["Description", f"what the variable is, as {esc(pub_short)} describes it"])
        if any(r.get("universe") for r in recs):
            both = any(r.get("universe") and not self.is_asked(r) for r in recs)
            rows.append(["Who was asked" + (" (or who is included)" if both else ""),
                         f"the universe, as {esc(pub_short)} states it" + (": who a variable covers" if both else "")])
        if any(r.get("questions") for r in recs):
            rows.append(["Question", f"the question text, word for word, where {esc(pub_short)} published it"
                         + esc(self.question_coverage())])
        rows.append(["Codes", "each code, its label, whether it is an answer or a kind of missing value, and how "
                              "that was decided; what an extract gives for it; the number of cases, where the "
                              "codebook gives it"])
        if any(r.get("valid_range") for r in recs):
            rows.append(["Valid range", "the range of valid values, for numeric variables"])
        if any(len(r.get("availability") or []) > 1 for r in recs):
            if self.waves_in_file:
                rows.append([esc(self.plural("wave").capitalize())
                             + (f" and {esc(self.plural('form'))}" if "form" in self.dims else ""),
                             "the nonmissing values in each " + esc(self.dim_label("wave"))
                             + (f", and the {esc(self.plural('form'))} it was asked on" if "form" in self.dims else "")])
            else:
                rows.append(["Availability", "the number of answers in each " + esc(self.dim_label("wave"))
                             + (" or form" if any(d in a for r in recs for a in r.get("availability") or []
                                                 for d in AVAIL_DIMS) else "")])
        if any(r.get("notes") for r in recs):
            rows.append(["Notes", f"{esc(pub_short)}’s notes on the variable"])
        rows.append(["Get the data", "a command to copy, which extracts the variable with the columns that identify a "
                     "row, and the file’s weight and design variables where it has them"])
        if self.index.corrected:
            rows.append(["Corrections", f"errors in {esc(pub_short)}’s documentation that {esc(name)} "
                                        "corrects, with the evidence"])
        if self.repo.groups:
            rows.append(["Groups", "the sets of related variables it belongs to, such as questions with a "
                                   "shared stem"])
        if multi:
            rows.append(["Across releases (the variable’s history)", "a summary of the variable’s history, what to check before combining, "
                                            "and each release compared with the one before, with how the "
                                            "connection was made"])
            if any(len(v) > 1 for v in self.by_name().values()):
                rows.append(["The same name in other releases", "variables with the same name that "
                             f"{esc(name)} doesn’t connect to this one, to compare before combining"])
        if any(r.get("topics") for r in recs):
            rows.append(["Topics", "subjects, for finding variables; not facts about the data"])
        rows.append(["Where each fact came from (sources)", f"the source of each fact: {esc(pub_short)}’s documentation, the "
                                                  "data, a rule, or a judgment"])
        body.append(f'<h2 id="page">Reading a variable page</h2><p>Most of what {esc(name)} knows about a '
                    "variable is on its page:</p>" + table(["Section", "What it shows"], rows))

        # Missing values
        vocab_missing = {t: m for t, m, _ in vocab.MISSING_TYPES}
        used = [t for t, _, _ in vocab.MISSING_TYPES if types.get(t)]
        if used:
            from collections import Counter
            latest = release_order(self.ds)[-1] if self.ds.get("releases") else None
            variety = Counter((v.get("missing_types") or [None])[0] for r, _, rec in self.index.entries if r == latest
                              for v in {(str(x.get("code")), x.get("label")): x for x in rec.get("values") or []
                                        if x.get("kind") == "missing"}.values())
            show_codes = self.waves_in_file or (used and max(variety.get(t, 0) for t in used) <= 12
                                                and len({(str(v.get("code")), (v.get("label") or "").lower())
                                                         for r, _, rec in self.index.entries if r == latest
                                                         for v in rec.get("values") or []
                                                         if v.get("kind") == "missing"}) <= 6)
            key = used[0]
            key_example = f"{key}=" + shlex.quote("DK" if key == "dk" else self.PLAIN_MISSING.get(key, key).capitalize())
            body.append(
                '<h2 id="missing">Missing values</h2><p>Each missing-value code has a kind, so you can treat '
                + (f"“{esc(self.PLAIN_MISSING.get(used[0], used[0]))}” differently from "
                   f"“{esc(self.PLAIN_MISSING.get(used[1], used[1]))}”" if len(used) > 1 else
                   "each kind of missing value your own way")
                + " instead of turning every "
                f"missing code into the same blank. Every kind {esc(name)}\'s records use:</p>"
                + table(["Kind", "Meaning"] + ([f"{pub_short}’s codes"] if show_codes else []),
                        [[f"<code>{esc(t)}</code>",
                          esc(self.PLAIN_MISSING_MEANING.get(t)) if t in self.PLAIN_MISSING_MEANING
                          else md_inline(vocab_missing[t])]
                         + ([self.common_codes(t)] if show_codes else []) for t in used])
                + (f"<p>Use these names as the keys of <code>--missing</code> (<code>{esc(key_example)}</code>).</p>"
                   if has_script else
                   "<p>Use these names as the keys of <code>missing=</code>.</p>"))
        if kinds.get("unresolved"):
            body.append(f"<p>A few codes are <i>unresolved</i>: the sources don’t say what they mean, and {esc(name)} "
                        "doesn’t guess. They aren’t necessarily missing for the same reason. An extract leaves them "
                        "empty unless you ask for them.</p>")

        flags = [(rec["name"], rec["flag_for"][0]) for _, _, rec in self.index.entries
                 if rec.get("variable_type") == "imputation_flag" and rec.get("flag_for")]
        if flags:
            flag, target = flags[0]
            body.append(f"<p><b>Imputed values aren’t missing.</b> {esc(pub_short)} fills in some answers that "
                        "weren’t collected (imputation), and an extract keeps them as answers. Where a variable has "
                        f"an imputation flag, such as <code>{esc(flag)}</code> for <code>{esc(target)}</code>, its "
                        "page links to the flag; extract the flag too if you want to tell imputed values from reported "
                        "ones in your analysis.</p>")

        # Following a variable across releases
        if multi:
            vocab_rel = dict(vocab.RELATIONS)
            rule_links = any((l.get("origin") or {}).get("origin") == "rule" for l in self.repo.links)
            same_name = any("same_name" in str((l.get("origin") or {}).get("rule", "")) for l in self.repo.links)
            text = (f"<p>{esc(name)} records connections between corresponding variables in successive releases, "
                    "and each connection says what changed in the documentation. A connection is evidence for "
                    "comparing them, not a finding that they measure the same thing. ")
            if same_name:
                text += (f"When {esc(pub_short)} says the two are the same, or their documentation is identical, "
                         "the connection says so. Where the documentation differs, a variable that kept its name "
                         "is still connected, and the connection lists the differences the comparison of the "
                         "documentation finds, quoting both versions:</p>")
            elif rule_links:
                text += (f"A connection comes from {esc(pub_short)}, or from a written rule that compares the "
                         "documentation:</p>")
            else:
                text += f"Each connection comes from {esc(pub_short)} or a named judgment:</p>"
            seen, rel_rows = set(), []
            for r, _ in vocab.RELATIONS:
                if relations.get(r):
                    label, meaning = self.PLAIN_RELATIONS.get(r, (r, vocab_rel[r]))
                    if label not in seen:
                        seen.add(label)
                        rel_rows.append([esc(label), esc(meaning)])
            body.append('<h2 id="following">Following a variable across releases</h2>' + text
                        + (table(["Change", "Meaning"], rel_rows) if rel_rows else "")
                        + "<p>A connection with a change is a signal to check before combining releases, not a "
                        "judgment that the variables can’t be compared.</p>")

        # Reference
        search_name = (ex["vars"] or names or ["NAME"])[0]
        body.append(
            '<h2 id="reference">Reference: using the documentation from code and AI assistants</h2>'
            "<p>Everything on this site is generated from files in the repository, which you can use directly:</p>"
            + table(["What", "Where", "For"], [
                ["This site", "<code>docs/</code>", "reading"],
                ["The documentation as data", "<code>dataset.yaml</code>, <code>sources.yaml</code>, "
                 "<code>metadata/</code> (one JSON record per line)", "code"],
                ["Views for AI assistants", "<code>agent/</code>: <code>SKILL.md</code>, <code>index.md</code>, "
                 "and small files by release and topic", "AI assistants, which read <code>SKILL.md</code> first"]])
            + "<p>From Python, the toolkit reads the records with corrections applied, and searches them:</p>"
            + "<pre>" + esc("from pdt.check import Repo\nfrom pdt.search import Index, search\n\n"
                            'index = Index.from_repo(Repo.load("."))\n'
                            f'result = search(index, {{"name": "{search_name}"}})') + "</pre>"
            "<p>Every search result says whether it is <b>complete</b> (every matching variable, found from "
            f"{esc(pub_short)}’s documentation and the data), <b>complete by rule</b> (the same, but using "
            "rules too), or <b>approximate</b> (a text search, or anything else that might miss something). An "
            "answer from an AI assistant using the <code>agent/</code> files should say the same. The difference matters "
            "when you use the documentation to answer a question: a complete search finds every matching variable "
            f"among those {esc(name)} documents, by the search’s criteria, and an approximate one may miss some. "
            + (f"A complete search doesn’t show that {esc(pub_short)} has no other relevant variables: {esc(name)} "
               "covers selected ones. " if ds.get("scope") else "") + "The <code>agent/</code> files "
            "give an assistant the facts and these rules; they don’t guarantee that it reads them correctly. The full "
            f"vocabularies are in the toolkit’s <a href=\"{esc(self.toolkit_url)}\">standard</a>.</p>"
            + ("<p>The repository’s <code>AGENT_NOTES.md</code>, copied into <code>agent/SKILL.md</code>, "
               f"says what the records can’t; it’s also on the {self.link(here, 'about.html', 'About')} "
               "page.</p>" if (self.root / "AGENT_NOTES.md").exists() else ""))
        self.page(here, f"Using {name}", "\n".join(body))
