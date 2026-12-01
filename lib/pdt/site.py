"""Generate the human-readable site of a dataset repo, `docs/` (STANDARD.md §7).

Plain static HTML, no build tool and no dependencies, so it opens from disk and
GitHub Pages serves `docs/` as it is:

    docs/index.html                        the dataset, its releases, groups and corrections; search
    docs/releases/<release>[-<table>].html every variable in a release or table
    docs/variables/<release>/[<table>/]<name>.html   one page per variable
    docs/groups/<id>.html                  one page per group
    docs/changes/<old>--<new>.html         what changed between adjacent releases
    docs/about.html                        what this repository is and isn't; terms, citation, errors
    docs/using.html                        how to read the pages, get the data and use the records
    docs/search-index.js, style.css, .nojekyll, manifest.json

Every page starts with a comment naming the library version and the input hash, and
docs/manifest.json lists the files, as agent/ does; `is_current` checks it. Every page's nav
links About and Using this site, and its footer carries the terms notice. Those two pages are
generated from the standard's vocabularies (pdt.vocab), and the repo's AGENT_NOTES.md, when it
has one, is About's "Notes".
"""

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

DIRECTORY = "docs"


def esc(value):
    return html.escape("" if value is None else str(value))


def retired_note(value):
    """" (retired)", with the years in use when the publisher gives them (STANDARD.md §4.2)."""
    waves = value.get("waves")
    span = f"{waves['from']}–{waves.get('to', '')}" if waves else ""
    if value.get("retired"):
        return f' <span class="origin">(retired{", in use " + esc(span) if span else ""})</span>'
    return f' <span class="origin">(in use {esc(span)})</span>' if span else ""


def text_block(value):
    return f'<div class="text">{esc(value)}</div>'


# Characters a URL path segment may hold as they are (RFC 3986's unreserved and sub-delims, and
# "@"): a file name keeps them, so its link is the same text. NAME@release (a lineage that ends in
# an older release under a reused name) is one.
PATH_SAFE = "@!$&'()*+,;=-._~"


def file_name(name):
    """A variable name as a file name: kept as published; "/", "%", spaces and the like escaped."""
    return quote(str(name), safe=PATH_SAFE) + ".html"


def href(path):
    """A site path as a URL: percent-encoded, so a "%" in a file name (from an escaped "/") is "%25"
    and the browser asks for the file's own name (Task 77: links to NAME%402016.html broke)."""
    return quote(path, safe="/#" + PATH_SAFE)


class Site:
    def __init__(self, root, out, toolkit_url=None, repo_url=None):
        self.root = Path(root)
        self.out = Path(out)
        self.toolkit_url = toolkit_url or vocab.TOOLKIT_URL
        if repo_url is None:
            from .daaf import git_remote
            repo_url = git_remote(self.root)
        self.repo_url = repo_url
        self.repo = Repo.load(self.root)
        self.index = Index.from_repo(self.repo)
        self.digest = inputs_hash(self.root)
        self.files = []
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
        for lineage in self.lineages:
            target = self.lineage_page[id(lineage)]
            for _, tab, name in lineage.members:
                stem = "/".join(["variables"] + ([tab] if tab else []))
                path = f"{stem}/{file_name(name)}"
                if path.lower() not in taken and path not in self.aliases:
                    self.aliases[path] = target
        self.signature = {}
        for d in self.repo.derived:
            for rel, tab, rec in self.index.entries:
                t = d["target"]
                if (rec["name"] == t.get("variable") and t.get("release") in (None, rel)
                        and t.get("table") in (None, tab)):
                    self.signature.setdefault((rel, tab, rec["name"]), {})[d["property"]] = d

    # ------------------------------------------------------------ paths

    def var_path(self, release, table, name):
        """The page of a variable's record: its chain's page (one per variable across releases)."""
        return self.page_of[(release, table, name)]

    def release_path(self, release, table):
        return f"releases/{release}{'-' + table if table else ''}.html"

    def group_path(self, gid):
        return f"groups/{file_name(gid)}"

    def link(self, here, target, text):
        depth = here.count("/")
        return f'<a href="{"../" * depth}{href(target)}">{esc(text)}</a>'

    def dim_label(self, dim):
        return self.dims.get(dim, {}).get("label", dim)

    @property
    def waves_in_file(self):
        """True when a release holds several waves in a column (the GSS's years), not one wave per release
        (the NSFG's cycles, a FARS data year)."""
        return bool((self.dims.get("wave") or {}).get("column")) and any(
            len([w for w in ws if w is not None]) > 1 for ws in self.waves.values())

    @property
    def whole_files(self):
        """True when the scope selects whole files, every variable of each (NHANES), not variables."""
        return self.ds.get("scope_unit") == "files"

    def selected(self):
        return "selected files, each taken whole," if self.whole_files else "selected variables"

    @property
    def revised_releases(self):
        """True when the releases are the publisher's revisions of the same data (the GSS's Release 3 and 3a:
        one is superseded), rather than separate years or cycles that are all current."""
        return any(r.get("status") == "superseded" for r in self.ds.get("releases", []))

    def plural(self, dim):
        """"years", "study years", "years the incident occurred"."""
        words = self.dim_label(dim).split()
        i = 0 if len(words) > 2 else len(words) - 1
        if words and not words[i].endswith("s"):
            words[i] += "s"
        return " ".join(words)

    def asked(self):
        """"it was asked in" for a survey; "it covers" for other data."""
        return "it was asked in" if self.ds.get("kind") == "survey" else "it covers"

    def years_text(self, rec, rel, short=False):
        """"30 of the 35 years, 1977–2024 (not 1986); on ballots A and C from 1988", or "1977–2024 (30 years)"
        when short. From availability, in the release's waves, of the corrected record (a correction can
        add a year: ANES VCF0006, 32 study years in the codebook, 33 corrected)."""
        rec = self.records.get((rel, rec.get("table"), rec["name"]), rec)
        av = rec.get("availability") or []
        all_w = [w for w in self.waves.get(rel, []) if w is not None]
        waves = [w for w in all_w if any(a.get("wave") == w for a in av)]
        if not waves:
            other = [w for w in getattr(self, "other_waves", {}).get(rel, []) if any(a.get("wave") == w for a in av)]
            if other:
                return f"across all {self.plural('wave')} (the publisher’s {', '.join(map(str, other))})"
            return ""
        years = self.plural("wave")
        span = f"{waves[0]}–{waves[-1]}" if len(waves) > 1 else str(waves[0])
        if short:
            return span + (f" ({len(waves)} {years})" if len(waves) > 1 else "")
        if len(waves) == len(all_w) and len(waves) > 1:
            text = f"every {self.dim_label('wave')}, {span}"
        elif len(waves) == 1:
            text = f"{span} only"
        else:
            inside = all_w[all_w.index(waves[0]):all_w.index(waves[-1]) + 1]
            gaps = [w for w in inside if w not in waves]
            text = f"{len(waves)} of the {len(all_w)} {years}, {span}" + (
                f" (not {', '.join(str(g) for g in gaps)})" if 0 < len(gaps) <= 3 else "")
        forms = {}
        for a in av:
            if a.get("form") is not None:
                forms.setdefault(a.get("wave"), set()).add(str(a["form"]))
        if forms:
            first = min(w for w in forms if w is not None) if any(w is not None for w in forms) else None
            sets = {frozenset(v) for v in forms.values()}
            word = self.plural("form")
            if len(sets) == 1:
                fs = sorted(next(iter(sets)))
                names = fs[0] if len(fs) == 1 else ", ".join(fs[:-1]) + " and " + fs[-1]
                text += f"; on {self.dim_label('form') if len(fs) == 1 else word} {names}"
            else:
                text += f"; on some {word}"
            if first is not None and first != waves[0]:
                text += f" from {first}"
        return text[0].upper() + text[1:]

    GROUP_KINDS = {"battery": ("Batteries", "items that share a question stem"),
                   "subject": ("Subjects", "variables on one topic, as the publisher's documentation files them"),
                   "scale": ("Scales", "items that make up a scale"),
                   "section": ("Sections", "the publisher's sections of the questionnaire"),
                   "module": ("Modules", "topical modules of the questionnaire, each fielded as a unit"),
                   "other": ("Other groups", "")}

    def group_title(self, g):
        """A group's name for a reader: its label, or for a battery its stem, shortened."""
        if g.get("label"):
            return g["label"]
        if g.get("stem"):
            stem = " ".join(g["stem"].split())
            while True:                                   # leading interviewer instructions and item letters
                m = re.match(r"\(([^)]*)\)\s*|[A-Z]\.\s+", stem)
                if not m or (m.group(1) is not None and sum(c.isupper() for c in m.group(1)) <
                             0.5 * sum(c.isalpha() for c in m.group(1))):
                    break
                stem = stem[m.end():].lstrip(":;,. ")
            stem = stem or " ".join(g["stem"].split())
            stem = re.split(r"(?<=[.?!])\s+(?=[A-Z]{2,})", stem)[0]       # drop trailing instructions
            return (stem[:90].rsplit(" ", 1)[0] + "…") if len(stem) > 90 else stem
        return g["id"]

    # ------------------------------------------------------------ writing

    LONG_LIST = 300     # a release page with more variables than this links to variables.html instead of listing them

    @property
    def long_lists(self):
        """Whether any release page has too many variables to list (the GSS's 6,943): those pages list only
        the variables new, revised or corrected in the release, and variables.html lists them all."""
        return any(len(recs) > self.LONG_LIST for tabs in self.repo.tables.values() for recs in tabs.values())

    def page(self, path, title, body, crumbs=(), notice=True):
        depth = path.count("/")
        up = "../" * depth
        nav = [f'<a href="{up}index.html">{esc(self.ds.get("title", self.ds.get("id")))}</a>']
        nav += [self.link(path, target, text) for target, text in crumbs]
        side = f'<span class="pages"><a href="{up}about.html">About</a> · <a href="{up}using.html">Using {esc(self.repo_name())}</a></span>'
        doc = f"""<!-- Generated by pdt {__version__} from inputs sha256:{self.digest}. Do not edit; run `make views`. -->
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
<nav>{" › ".join(nav)}{side}</nav>
<main>
<h1>{esc(title)}</h1>
{body}
</main>
<footer>{self.footer_terms() if notice else ""}Generated by the PublicDataToolkit library {__version__} from this repository's
metadata, not by the publisher. Corrections to the publisher's documentation are marked
<span class="corrected">confirmed</span> when the evidence cited on the variable's page supports them, and
<span class="corrected">proposed</span> when they are the repository's reading.
<a href="{up}about.html">About this site</a>.</footer>
</body>
</html>
"""
        self.write(path, doc)

    def notice_lead(self, pub_short, this=False):
        """The sentence before the notice: "must carry" only when the publisher requires it (Allen, 2026-11-29)."""
        terms = self.ds.get("terms") or {}
        what = "this notice" if this else f"{esc(pub_short)}’s notice"
        if terms.get("notice_required", True) is False:
            return f"{esc(pub_short)} asks users to credit it as the source; {esc(self.repo_name())} does so with " \
                   + ("this line:" if this else "this line.")
        cond = " ".join((terms.get("notice_condition") or "").split())
        who = f"{esc(pub_short)}’s terms require it of {esc(cond)}" if cond else ""
        return (f"Anything built from the data must carry {what}" if not cond
                else f"{what[0].upper() + what[1:]} is required: {who}") + (":" if this else ".")

    def footer_terms(self):
        """The terms notice, verbatim, or the terms page when there's no notice."""
        terms = self.ds.get("terms") or {}
        if terms.get("notice"):
            return f'<p class="notice">{esc(" ".join(terms["notice"].split()))}</p>\n'
        if terms.get("url"):
            pub = self.ds.get("publisher") or {}
            who = pub.get("short_name") or pub.get("name") or "the publisher"
            return (f'<p class="notice">Using {esc(who)}’s data: <a href="{esc(terms["url"])}">'
                    f'{esc(terms["url"])}</a></p>\n')
        return ""

    def write(self, path, text):
        target = self.out / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
        self.files.append(path)

    # ------------------------------------------------------------ build

    def build(self):
        if self.out.exists():
            if any(self.out.iterdir()) and not (self.out / "manifest.json").exists():
                raise FileExistsError(f"{self.out} exists and wasn't generated by pdt; not overwriting")
            shutil.rmtree(self.out)
        self.out.mkdir(parents=True)
        self.write(".nojekyll", "")
        self.write("style.css", STYLE)
        self.home()
        self.about()
        self.using()
        for r in self.ds.get("releases", []):
            for tab, recs in self.repo.tables.get(r["id"], {}).items():
                self.release_page(r, tab, recs)
        for lineage in self.lineages:
            self.variable_page(lineage)
        for path, target in sorted(self.aliases.items()):
            self.alias_page(path, target)
        for g in self.repo.groups:
            self.group_page(g)
        if self.repo.groups:
            self.groups_index()
        if self.long_lists:
            self.variables_index()
        for old, new in self.changed_pairs():
            self.changes_page(old, new)
        self.search_index()
        manifest = {"pdt_version": __version__, "inputs_sha256": self.digest,
                    "generator_sha256": generator_hash(),
                    "dataset": self.ds.get("id"), "files": sorted(self.files)}
        (self.out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
        return manifest

    # ------------------------------------------------------------ pages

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
            years = sorted(int(w) for w in self.waves.get(releases[-1], []) if str(w).isdigit())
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

        has_weights = any(rec.get("measure") == "weight" for _, _, rec in self.index.entries) or any(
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

        if multi:
            changed = self.changed_pairs()
            body.append('<h2 id="changes">Changes between releases</h2><p>Each page compares two releases: what '
                        "changed in the variables in both (codes, who is included, "
                        + ("question wording, " if any(rec.get("questions") for _, _, rec in self.index.entries) else "")
                        + "names and labels), and which variables are in only one of them. The changes most likely to break "
                        "code, such as renumbered codes, come first.</p><p>"
                        + " · ".join(self.link(here, f"changes/{a}--{b}.html", f"{a} → {b}") for a, b in changed)
                        + "</p>")
            same = [(a, b) for a, b in zip(releases, releases[1:]) if (a, b) not in changed]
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

    # ------------------------------------------------------------ about and using

    PLAIN_MISSING = {"dk": "don\u2019t know", "refused": "refused", "not_asked": "not asked",
                     "inap": "inapplicable", "no_answer": "no answer", "skipped": "skipped",
                     "not_available": "not released", "uncodeable": "uncodeable", "unknown": "unknown"}

    def missing_examples(self):
        """' (such as "don't know", "refused" and "inapplicable")': up to three of the dataset's own
        missing types, most used first, so the home page claims only what the records have."""
        from collections import Counter
        c = Counter(t for _, _, rec in self.index.entries for v in rec.get("values") or []
                    for t in v.get("missing_types") or [])
        top = [t for t, _ in c.most_common() if t in self.PLAIN_MISSING][:3]
        names = [n for t, n in self.PLAIN_MISSING.items() if t in top]   # in a natural order
        if not names:
            return ""
        q = [f"\u201c{n}\u201d" for n in names]
        return " (such as " + (q[0] if len(q) == 1 else ", ".join(q[:-1]) + " and " + q[-1]) + ")"

    @property
    def survey(self):
        return self.ds.get("kind", "survey") == "survey"

    def documents_what(self):
        """'question, response codes' when every record has question text; otherwise say where it's partial."""
        if not self.survey and not any(rec.get("questions") for _, _, rec in self.index.entries):
            return "label, codes"
        recs = [rec for _, _, rec in self.index.entries if rec.get("variable_type", "response") == "response"]
        with_q = {r for r, _, rec in self.index.entries if rec.get("questions")}
        if recs and all(rec.get("questions") for rec in recs):
            return "question, response codes"
        if not with_q:
            return "label, response codes"
        rels = [r for r in release_order(self.ds) if r in with_q]
        where = rels[0] if len(rels) == 1 else ", ".join(rels[:-1]) + " and " + rels[-1]
        return "label, response codes, question text where available"

    def question_coverage(self):
        """' (in pdt-nsfg, for 2017-2019 and 2022-2023)' when only some releases have question text."""
        with_q = {r for r, _, rec in self.index.entries if rec.get("questions")}
        rels = [r for r in release_order(self.ds) if r in with_q]
        if not rels or len(rels) == len(release_order(self.ds)):
            return ""
        where = rels[0] if len(rels) == 1 else ", ".join(rels[:-1]) + " and " + rels[-1]
        return f" (in {self.repo_name()}, for {where})"

    def is_asked(self, rec):
        """Whether a variable is an answer to a question (so the page says "who was asked"): it has question
        text. A weight, an ID, a flag, a derived classification, or any variable whose question isn't documented
        says "who is included"."""
        return self.has_question(rec)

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

    def column_name(self, dim):
        col = (self.dims.get(dim) or {}).get("column")
        return f"<code>{esc(col)}</code>" if col else esc(self.dim_label(dim))

    def common_codes(self, mtype):
        """"<code>.d</code> don't know (4,230 variables), <code>.d</code> can't choose (863)": the publisher's
        codes for a kind of missing value, as labeled, most used first."""
        from collections import Counter
        c, shown, others = Counter(), {}, {}
        for r, _, rec in self.index.entries:
            if r != release_order(self.ds)[-1]:
                continue
            for v in rec.get("values") or []:
                ts = v.get("missing_types") or []
                if mtype in ts:
                    k = (str(v.get("code")), (v.get("label") or "").lower())       # NIU and niu are one code
                    c[k] += 1
                    shown.setdefault(k, v.get("label") or "")
                    others[k] = [self.PLAIN_MISSING.get(t, t) for t in ts if t != mtype]
        top = c.most_common(5)
        text = "; ".join(f"<code>{esc(code)}</code> {esc(shown[(code, low)])} ({n:,} variable{'s' if n > 1 else ''}"
                         + (f"; also {esc(', '.join(others[(code, low)]))}" if others[(code, low)] else "") + ")"
                         for (code, low), n in top)
        return text + (f"; and {len(c) - len(top)} more" if len(c) > len(top) else "")

    def combine_title(self):
        if not (self.waves_in_file and (self.revised_releases or len(self.order) < 2)):
            return "Combine releases"
        return f"{self.plural('wave').capitalize()}, {self.plural('form')} and releases" if (
            "form" in self.dims) else f"{self.plural('wave').capitalize()} and releases"

    def code_example(self):
        """'LMARSTAT__code': a variable of the latest release with missing-value codes, from the records."""
        ex = self.examples()
        coded = [rec["name"] for r, t, rec in self.index.entries if r == ex["rel"] and t == ex["tab"]
                 and rec.get("measure") not in ("weight", "identifier")
                 and any(v.get("kind") == "missing" for v in rec.get("values") or [])]
        return next((v for v in ex["vars"] if v in coded), coded[0] if coded else (ex["vars"] or ["NAME"])[0]) + "__code"

    def search_examples(self):
        """'FMARITAL, or words from a label': the coded variable in the most releases, from the records."""
        from collections import Counter
        c = Counter(rec["name"].upper() for _, _, rec in self.index.entries
                    if rec.get("variable_type", "response") == "response" and rec.get("values"))
        return (c.most_common(1)[0][0] + ", or words from a label") if c else "a name, or words from a label"

    def repo_name(self):
        return f"pdt-{self.ds.get('id')}"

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
        if note:
            body.append(f'<h2 id="releases">Releases</h2><p>{esc(" ".join(note.split()))}</p>')

        body.append('<h2 id="terms">Terms of use</h2>')
        link = (f' The terms: <a href="{esc(terms["url"])}">{esc(terms["url"])}</a>.' if terms.get("url") else "")
        body.append(f"<h3>What {esc(pub_short)} says about using its data</h3>")
        if terms.get("summary") or link:
            body.append(f"<p>{esc(' '.join((terms.get('summary') or '').split()))}{link}</p>".replace("<p> ", "<p>"))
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

    # Plain words for the Using page: only the terms this dataset uses are shown (guideline 9 and the
    # Using brief, planning/site_drafts/nsfg_using.md). Terms not listed fall back to pdt.vocab.
    PLAIN_MISSING_MEANING = {
        "dk": "The respondent didn’t know",
        "refused": "The respondent refused",
        "inap": "Inapplicable: the question didn’t apply, or was skipped by design",
        "no_answer": "No value was recorded, for an unknown reason",
        "skipped": "The respondent skipped it",
        "not_asked": "Not asked of this respondent, including a round or interview the respondent missed",
        "not_available": "Asked, but not released in this file",
        "uncodeable": "Answered, but the answer couldn’t be coded",
        "unknown": "The source records the value as unknown",
        "unspecified": "The source marks the value missing but gives no reason",
    }
    PLAIN_RELATIONS = {
        "same_item": ("Same", "no differences found in the documented attributes compared"),
        "renamed": ("Renamed", "the name changed"),
        "codes_changed": ("Codes changed", "the documented codes changed"),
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

    def examples(self):
        """Names for the Using page's examples, taken from the records so every example can be run: the
        latest release and its first table, the ID and weight variables, two variables with missing codes
        (the longest history first, categorical before numeric), and two missing types (dk and refused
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
                        key=lambda x: (-history[x["name"].upper()], not categorical(x), order[id(x)]))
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

    # ------------------------------------------------------------ a release (Task 80, page 6)

    SOURCE_KINDS = {"data": "Data", "codebook": "Codebook", "questionnaire": "Questionnaire",
                    "release_notes": "Release notes", "user_guide": "User guide",
                    "upstream_package": "Documentation package (third party)"}

    SETUP_FORMATS = {"sas": "SAS setup program", "stata": "Stata dictionary", "spss": "SPSS setup program",
                     "dct": "Stata dictionary"}

    def source_role(self, s):
        """What a source is for: 'Data', 'Codebook', or what a 'codebook' really is ('SAS setup program')."""
        kind = s.get("kind")
        if kind == "codebook" and str(s.get("format", "")).lower() in self.SETUP_FORMATS:
            return self.SETUP_FORMATS[str(s["format"]).lower()]
        return self.SOURCE_KINDS.get(kind, (kind or "").replace("_", " ").capitalize())

    def lineage_of(self, member):
        if not hasattr(self, "_lineage_of"):
            self._lineage_of = {m: l for l in self.lineages for m in l.members}
        return self._lineage_of.get(member)

    def in_releases_text(self, key):
        """"1982 to 2022-2023 (10), also named AGEBABY1; the same name in 1995, not connected"."""
        from .chains import span
        lineage = self.lineage_of(key)
        if lineage is None:
            return ""
        rels = [r for r in self.order if r in {m[0] for m in lineage.members}]
        pos = {r: i for i, r in enumerate(self.order)}
        gaps = len(rels) > 1 and pos[rels[-1]] - pos[rels[0]] + 1 != len(rels)
        # With gaps (rotating content: SLPHOURS_A in 2020, 2022 and 2024), name the releases; a range
        # with a count that disagrees with it reads as a mistake.
        text = ("only this release" if len(rels) == 1 else
                f"{span(rels, self.order)} ({len(rels)})" if gaps else f"{rels[0]} to {rels[-1]} ({len(rels)})")
        names = list(dict.fromkeys(m[2] for m in lineage.members if m[2].upper() != key[2].upper()))
        if names:
            text += ", also named " + ", ".join(names)
        self.by_name()
        others = [o for o in self._by_name.get((key[1], key[2].upper()), []) if o is not lineage]
        if others:
            # Only the releases with this name: a renamed lineage's earlier name (ALCDAY5) isn't counted.
            same = {m[0] for o in others for m in o.members if m[2].upper() == key[2].upper()}
            found = [self.same_name_why(lineage, o, key[2]) for o in others]
            words = list(dict.fromkeys(w for c, ws in found if not c and ws for w in ws))
            whys = list(dict.fromkeys(c for c, _ in found if c)) + ([differs_in(words)] if words else [])
            text += "; the same name in " + span(same, self.order) + ", not connected" \
                + (f" ({'; '.join(whys)})" if whys else "")
        return esc(text)

    def rows_of(self, recs, key):
        """The number of rows: the key variable's single count, when the documentation gives one."""
        return next((self.single_n(rec) for rec in recs if rec["name"] in (key or [])), None)

    def release_page(self, r, tab, recs):
        """What the repository has for one file of a release, the publisher's files it comes from, and how
        the converted file compares with the publisher's (planning/site_drafts/nsfg_release.md)."""
        rel = r["id"]
        here = self.release_path(rel, tab)
        pub = self.ds.get("publisher") or {}
        pub_short = pub.get("short_name") or pub.get("name") or "the publisher"
        repo = self.repo_name()
        tables = r.get("tables") or []
        t = next((t for t in tables if t["id"] == tab), {}) if tab else {}
        tlabel = t.get("label") or tab
        title = rel + (f" ({r['short_label']})" if r.get("short_label") else "") + (f": {tlabel}" if tab else "")
        body = []
        if r.get("label"):
            body.append(f'<p class="label">{esc(r["label"])}</p>')
        release_note = " ".join((r.get("note") or "").split())
        what = (f"the {rel} {file_text(lower_first(tlabel))}" if tab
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
                      for o in tables if o["id"] != tab and o["id"] in self.repo.tables.get(rel, {})]
            text = (f"{esc(rel)}, one of {len(others) + 1} files: {esc(lower_first(tlabel))} (this page), "
                    + ", ".join(others)) if others else f"{esc(rel)}, one file: {esc(lower_first(tlabel))}"
            facts.append(("Release", text))
        elif r.get("status") and len(release_order(self.ds)) > 1 and self.revised_releases:
            order = release_order(self.ds)
            i = order.index(rel)
            text = f"{esc(rel)}, {esc(r['status'])}"
            if i > 0:
                text += f"; it replaces {esc(order[i - 1])}"
            if i < len(order) - 1:
                text += f"; replaced by {esc(order[i + 1])}"
            facts.append(("Release", text))
        if self.waves_in_file and not tab:
            ident = next((x for x in recs if x.get("measure") == "identifier"), None)
            ns = [a.get("n") for a in (ident or {}).get("availability") or []]
            if ns and all(isinstance(x, int) for x in ns):
                facts.append(("Rows", f"{sum(ns):,}, one for each respondent in each {esc(self.dim_label('wave'))}"))
            waves = [w for w in self.waves.get(rel, []) if w is not None]
            col = (self.dims.get("wave") or {}).get("column")
            if waves:
                facts.append((esc(self.plural("wave").capitalize()),
                              f"{len(waves)} {esc(self.plural('wave'))}, {esc(waves[0])}–{esc(waves[-1])}, in the "
                              f"{self.column(here, rel, tab, col)} column"))
            form = self.dims.get("form") or {}
            if form.get("column"):
                facts.append((esc(self.plural("form").capitalize()),
                              (esc(" ".join(form["note"].split())) + " " if form.get("note") else "")
                              + f"In the {self.column(here, rel, tab, form['column'])} column."))
        n = self.rows_of(recs, t.get("key"))
        if t.get("key") or n:
            text = f"{n:,} rows" if n else "One row"
            held = self.data_waves(rel, tab)
            if t.get("key"):
                keys = [self.column(here, rel, tab, k) for k in t["key"]]
                text += (", one for each " if n else " for each ") + ("combination of " if len(t["key"]) > 1 else "value of ") + (
                    keys[0] if len(keys) == 1 else ", ".join(keys[:-1]) + " and " + keys[-1])
            if held:
                text += (f". The converted file holds the {esc(', '.join(held))} rows only; the "
                         f"{esc(self.plural('wave'))} shown for each variable are what the documentation covers")
            facts.append(("Rows", text))
        links = []
        for ref in t.get("references") or []:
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
        for o in tables:
            for ref in o.get("references") or []:
                if ref.get("table") == tab and not ref.get("dataset") and tab and o["id"] != tab:
                    other = self.link(here, self.release_path(rel, o["id"]),
                                      file_text(lower_first(o.get("label") or o["id"])))
                    match = self.match_text(here, rel, o["id"], tab, ref, "its")
                    links.append(f"Each row of the {other} belongs to the row here with {match}"
                                 + self.when_clause(here, rel, o["id"], ref) + ".")
        if links:
            facts.append(("Connects to", " ".join(links)))
        dz = self.design_of(rel, tab)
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
            facts.append(("Weight and design", text))
        releases = release_order(self.ds)
        i = releases.index(rel) if rel in releases else -1
        if i >= 0 and len(releases) > 1:
            pairs = set(self.changed_pairs())
            parts = []
            if i > 0:
                a = releases[i - 1]
                parts.append(self.link(here, f"changes/{a}--{rel}.html", f"What changed from {a}")
                             if (a, rel) in pairs else f"No documented changes found from {esc(a)}")
            if i < len(releases) - 1:
                b = releases[i + 1]
                parts.append(self.link(here, f"changes/{rel}--{b}.html", f"{'W' if i == 0 else 'w'}hat changed in {b}")
                             if (rel, b) in pairs else f"{'N' if i == 0 else 'n'}o documented changes found in {esc(b)}")
            text = "; ".join(parts) + "."
            if i == 0:
                text += f" {esc(rel)} is the earliest release in {esc(repo)}."
            if i == len(releases) - 1:
                text += f" {esc(rel)} is the latest release in {esc(repo)}."
            facts.append(("Changes", text))
        corrected = [(rec, self.index.corrected[(rel, tab, rec["name"])]) for rec in recs
                     if (rel, tab, rec["name"]) in self.index.corrected]
        if corrected:
            unsure = [rec for rec, cs in corrected if any(c.get("confidence") != "verified" for c in cs)]
            sure = len(corrected) - len(unsure)
            parts = []
            if sure:
                parts.append(f"{sure} variable{'s have' if sure > 1 else ' has'} corrections to "
                             f"{esc(pub_short)}’s documentation that the cited evidence confirms (marked "
                             "<span class=\"corrected\">confirmed</span> below).")
            if unsure:
                k = len(unsure)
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
        body.append(dl(facts))

        # The variables: all of them, or, when there are too many to list, those specific to this release
        if len(recs) <= self.LONG_LIST:
            rows = []
            located = any(rec.get("data_location") for rec in recs)
            counts = {rec["name"]: c for rec in recs if (c := self.single_n(rec)) is not None}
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
                    lin = self.lineage_of(key)
                    everywhere = lin is not None and len({m[0] for m in lin.members}) == len(self.order)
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
                counted = all(((rec.get("provenance") or {}).get("fields") or {}).get("availability", {}).get("origin")
                              == "data_file" for rec in recs if rec["name"] in counts)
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
        srcs = {s.get("id"): s for s in self.repo.sources.get("sources", [])}
        sids = list(t.get("sources") or r.get("sources") or [])
        sids += [s for s in r.get("sources") or [] if s not in sids
                 and srcs.get(s, {}).get("kind") in ("release_notes", "user_guide")]   # the release's, not a table's
        order = list(self.SOURCE_KINDS)
        data_notes = []
        found = sorted([srcs[s] for s in sids if s in srcs],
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
            body.extend(f"<p>{x}</p>" for x in data_notes)
            if data_rows:
                body.append("<p>If your copy of the data file has the same size and SHA-256 (<code>sha256sum</code> "
                            "on Linux, <code>shasum -a 256</code> on macOS; the full value is in "
                            f"<code>sources.yaml</code>), it’s the file {esc(repo)} was built from. "
                            "<code>make download</code> checks each file it fetches against this checksum and "
                            f"says so if {esc(pub_short)}’s file has changed.</p>")

        # The converted file
        if (self.root / "scripts" / "build_data.py").exists() or (self.root / "scripts" / "extract.py").exists():
            path = f"data/processed/{self.ds.get('id')}-{rel}" + (f"-{tab}" if tab else "") + ".parquet"
            coded = next((rec["name"] for rec in recs if rec.get("measure") not in ("weight", "identifier")
                          and any(v.get("kind") == "missing" for v in rec.get("values") or [])), None)
            reshaped = any(len(rec.get("source_columns") or []) > 1 for rec in recs)
            wave_col = (self.dims.get("wave") or {}).get("column")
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
                   "spaces from text" if any(x.get("implied_decimals") for x in recs) else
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
            ids, weights, sp, rel_design = self.file_examples(rel, tab)
            skip = {*ids, *weights, *sp}
            example = next((rec["name"] for rec in recs if rec["name"] not in skip
                            and rec.get("measure") in ("categorical", "ordinal")), None) \
                or next((rec["name"] for rec in recs if rec["name"] not in skip), None)
            names = list(dict.fromkeys(x for x in [*ids, example, *weights, *sp] if x))
            if (self.root / "scripts" / "extract.py").exists() and names:
                code = self.command(rel, tab, names, "extract.csv")
                text += (f"<p>To get some of these variables as a CSV file:</p><pre>{esc(code)}</pre>"
                         + self.design_elsewhere(rel, tab, rel_design, ids))
            body.append(text)

        if r.get("revisions"):
            body.append(f"<h2>Revisions</h2><p>{esc(pub_short)} reissued this release’s files without "
                        "a new release.</p>" + table(
                            ["Date", "What changed", "Source"],
                            [[esc(v["date"]), esc(" ".join(v["description"].split())),
                              self.source_ref(v["source"]) if v.get("source") else ""]
                             for v in r["revisions"]]))
        self.page(here, title, "\n".join(body), crumbs=[])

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

    def match_text(self, here, rel, src, dst, ref, whose):
        """"the same PH_SEQ and A_LINENO equal to this row’s PEPAR1": how a reference's columns (in file src) match
        the columns of the file it points to (dst): target_columns, or the same names."""
        cols = ref.get("columns", [])
        parts = []
        for c, tc in zip(cols, ref.get("target_columns") or cols):
            parts.append(f"the same {self.column(here, rel, dst, tc)}" if c == tc else
                         f"{self.column(here, rel, dst, tc)} equal to {whose} {self.column(here, rel, src, c)}")
        return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]

    def when_clause(self, here, rel, tab, ref):
        if not ref.get("when"):
            return ""
        when = ref["when"]
        col = self.column(here, rel, tab, when.get("column", ""))
        return f", when {col}{esc(when_text(when)[len(str(when.get('column', ''))):])}"

    def column(self, here, rel, tab, name):
        """A column name, linked to its variable page when the repo has a record for it."""
        if any(r == rel and t == tab and rec["name"] == name for r, t, rec in self.index.entries):
            return f"<code>{self.link(here, self.var_path(rel, tab, name), name)}</code>"
        return f"<code>{esc(name)}</code>"

    def reference(self, here, rel, tab, ref, source=False):
        """ "ST_CASE, VEH_NO → vehicle, when PER_TYP is 3", with links."""
        cols = ", ".join(self.column(here, rel, tab, c) for c in ref.get("columns", []))
        target = ref.get("table", "?")
        if ref.get("dataset"):
            other = esc(f"{ref['dataset']}: {target}")
        elif source:
            other = self.link(here, self.release_path(rel, tab), tab)
        else:
            other = self.link(here, self.release_path(rel, target), target)
        text = f"{other}: {cols}" if source else f"{cols} → {other}"
        if ref.get("when"):
            when = ref["when"]
            col = self.column(here, rel, tab, when.get("column", ""))
            text += f", when {col}{esc(when_text(when)[len(str(when.get('column', ''))):])}"
        return text

    def code_of_text(self, here, rec):
        """'code 010101, Sleeping, in list atus-lexicon-0325', linked to the code's row on the page
        of a variable whose values come from that list."""
        ref = rec["code_of"]
        cl = next((c for c in self.repo.code_lists if c["id"] == ref["code_list"]), None)
        label = next((c.get("label") for c in (cl or {}).get("codes", []) if str(c["code"]) == str(ref["code"])), None)
        text = f"code <code>{esc(ref['code'])}</code>" + (f", {esc(label)}" if label else "") \
            + f", in code list <code>{esc(ref['code_list'])}</code>"
        users = self.uses_list.get(ref["code_list"], [])
        if users:
            rel, tab, name = users[0]
            text += " (see " + self.link(here, f"{self.var_path(rel, tab, name)}#code-{ref['code']}", name) + ")"
        return text

    def columns_for_code(self, here, code_list, code):
        """Links to the variables that stand for this code of a shared list (code_of)."""
        if not code_list:
            return ""
        found = self.code_of.get((code_list, str(code)), [])
        if not found:
            return ""
        # A space before the line break, and parentheses, so text read off the page (copied, or a text view)
        # keeps the label and the column apart: "Sleeping (column: t010101)", not "SleepingColumn: t010101".
        return ' <br><span class="origin">(column: ' + ", ".join(
            self.link(here, self.var_path(rel, tab, name), name) for rel, tab, name in found) + ")</span>"

    def variable_page(self, lineage):
        chain = lineage.latest
        rel, tab, name = chain.last
        rec = self.records[chain.last]
        here = self.var_path(rel, tab, rec["name"])
        key = (rel, tab, rec["name"])
        applied = {a["field"]: a for a in self.index.corrected.get(key, [])}
        body = []
        ds = self.ds
        pub = ds.get("publisher") or {}
        pub_short = pub.get("short_name") or pub.get("name") or "the publisher"
        repo = self.repo_name()
        has_script = (self.root / "scripts" / "extract.py").exists()
        prov = rec.get("provenance") or {}
        fields_prov = prov.get("fields") or {}
        if rec.get("label"):
            body.append(f'<p class="label">{esc(rec["label"])}{mark(applied, "/label")}</p>')
        if rec.get("derived"):
            # STANDARD.md §5.7: first, that it's the repository's, how it's computed, and from what
            from .derive import describe, inputs as recipe_inputs
            d = rec["derived"]
            links = ", ".join(self.link(here, self.var_path(rel, tab, n), n) for n in recipe_inputs(d["recipe"])
                              if (rel, tab, n) in self.page_of)
            body.append(f'<p class="derived"><b>Derived by {esc(repo)}, not {esc(pub_short)}’s variable.</b> '
                        f'Computed as {esc(describe(d["recipe"]))}, from {links}.'
                        + (f' {esc(" ".join(d["note"].split()))}' if d.get("note") else "") + "</p>")

        tdef = next((t for r in ds.get("releases", []) if r["id"] == rel for t in r.get("tables") or []
                     if t["id"] == tab), {})
        rlabel = next((r.get("label") for r in ds.get("releases", []) if r["id"] == rel), None)
        where = (f"the {rel} {file_text(lower_first(tdef.get('label') or tab))}" if tab
                 else f"{rlabel} (release {rel})" if rlabel else f"release {rel}")
        derived = rec.get("variable_type") in ("recode", "computed")
        asked = self.is_asked(rec)
        who = "who was asked" if asked else "who is included"
        parts = (["the question"] if self.has_question(rec) else []) + ([who] if rec.get("universe") else [])
        codes = ("the response codes" if asked else "its definition and codes" if derived
                 else "its codes" if any(v.get("kind") == "valid" for v in rec.get("values") or []) else "its values")
        what = ", ".join(parts + [codes])
        if self.waves_in_file and rec.get("availability"):
            what += f", the {self.plural('wave')}" + (f" and {self.plural('form')}" if any(
                a.get("form") is not None for a in rec["availability"]) else "") \
                + (" " + self.asked() if self.has_question(rec) else " it covers")
        intro = (f"This page documents <code>{esc(rec['name'])}</code> in {esc(where)}: {what}, and how to load it. "
                 "It also " + ("traces how it changed across releases and " if len(lineage.members) > 1 else "")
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
        if rec.get("units"):
            facts.append(("Units", esc(rec["units"])))
        places = rec.get("implied_decimals")
        if places:
            facts.append(("Stored as", f"a number without its decimal point: {places} implied decimal place"
                          f"{'s' if places > 1 else ''}, so {esc(decimal_example(10 ** places))}. "
                          f"An extract divides by {10 ** places:,}; <code>--original</code> keeps "
                          f"{esc(pub_short)}’s number."))
        targets = [self.link(here, self.var_path(rel, tab, f), f) if (rel, tab, f) in self.records
                   else f"<code>{esc(f)}</code>" for f in rec.get("flag_for") or []]
        if targets:
            which = targets[0] if len(targets) == 1 else ", ".join(targets) + f" ({len(targets)})"
            facts.append(("Flag for", which + (
                (f": it marks the values of {targets[0]} that {esc(pub_short)} imputed during processing"
                 if len(targets) == 1 else f": it gives the imputation status of the record these values belong to, "
                 f"as {esc(pub_short)} codes it")
                if rec.get("variable_type") == "imputation_flag" else "") + "."))
        flags = self.flags_of(*key)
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
        loc = rec.get("source_location") or {}
        docs = []
        if loc.get("url"):
            from urllib.parse import urlparse
            docs.append(f'<a href="{esc(loc["url"])}">{esc(urlparse(loc["url"]).netloc)}, '
                        f'{esc(rec["name"])}</a>')
        elif loc:
            rest = ", ".join((f"under {v}" if k == "anchor" else f"{k.replace('_', ' ')} {v}")
                             for k, v in loc.items() if k != "source")
            docs.append(self.source_ref(loc.get("source")) + (f", {esc(rest)}" if rest else ""))
        q = fields_prov.get("questions") or {}
        if q.get("source") and q.get("source") != loc.get("source"):
            docs.append(self.source_ref(q["source"]) + (f", {esc(q['location'])}" if q.get("location") else ""))
        if docs:
            facts.append((f"{esc(pub_short)}’s documentation", "; ".join(docs)))
        body.append(dl(facts))

        if rec.get("description"):
            body.append(f"<h2>Description{mark(applied, '/description')}</h2>{text_block(rec['description'])}")

        if self.has_question(rec):
            body.append("<h2>Question</h2>" if rec.get("variable_type") not in ("computed", "recode")
                        else f"<h2>Definition</h2><p>As {esc(pub_short)} gives it:</p>")
            for i, q in enumerate(rec["questions"]):
                where = []
                for dim, k in (("wave", "waves"), ("form", "forms"), ("mode", "modes")):
                    if q.get(k):
                        where.append(f"{self.dim_label(dim)}s {', '.join(map(str, q[k]))}")
                if len(rec["questions"]) > 1 or where:
                    head = ("Text" if rec.get("variable_type") in ("computed", "recode") else "Wording") + (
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
            parts = universe_by_wave(rec["universe"])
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
            cl = next((c for c in self.repo.code_lists if c["id"] == rec.get("code_list")), None)
            if cl is not None:
                n_list = len(cl["codes"])
                own = len(values) > n_list
                body.append(f'<p>{"The first " if own else "The "}{n_list:,} codes are the shared code list '
                            f'{esc(cl.get("label") or cl["id"])}, used by every variable that names it'
                            + (f' (<span class="origin">{self.plain_origin(cl["origin"])}</span>)' if cl.get("origin") else "")
                            + ("; the rest are this variable's own." if own else ".") + "</p>")
            counts = any("n" in v for v in values)
            origins = {}
            for v in values:
                if v.get("kind") != "valid":
                    o = v.get("origin") or default
                    origins[origin_text(o) if o else ""] = o
            shared = len(origins) == 1 and next(iter(origins.values())) is not None
            per_code = len(origins) > 1          # codes classified in different ways: say so on each row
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
            by_wave = [v for v in values if v.get("counts")]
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
        if valid_ranges(rec) and rec.get("measure") != "identifier":
            rs = valid_ranges(rec)
            places = rec.get("implied_decimals")
            head = "Valid range" if len(rs) == 1 else "Valid ranges"
            items = [(head + (", as stored" if places else ""), "<br>".join(esc(range_text(r)) for r in rs))]
            if places:
                scale = lambda x: x / 10 ** places if isinstance(x, (int, float)) else x
                items.append((f"{head}, after an extract divides by {10 ** places:,}", "<br>".join(
                    esc(range_text(dict(r, min=scale(r.get("min")), max=scale(r.get("max"))))) for r in rs)))
            if range_notes(rec):
                items.append(("Range note", "<br>".join(esc(n) for n in range_notes(rec))))
            inside = lambda c: any(isinstance(c, (int, float)) and r.get("min") is not None and r.get("max") is not None
                                   and r["min"] <= c <= r["max"] for r in rs)
            outside = [v for v in rec.get("values") or [] if v.get("kind") == "valid"
                       and isinstance(v.get("code"), (int, float)) and not inside(v["code"])]
            if outside and len(outside) <= 5:      # FARS AGE 0 "Less than One Year"; ANES 97 "97-100 Degrees"
                items.append(("Labeled values outside the range", "; ".join(
                    f"{esc(v['code'])} = {esc(v.get('label') or '')}" for v in outside)))
            body.append(dl(items))
            segments = self.value_segments(rec)
            if segments:
                body.append("<p>Some values in the range have their own labels, so not every value is a plain "
                            "number:</p>" + table(["Values", "Meaning"], segments)
                            + "<p>An extract keeps these values as they are, including the labeled ones.</p>")
            vr_origin = (fields_prov.get("valid_range") or {}).get("origin")
            if vr_origin == "data_file":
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

        body.append(self.get_data_section(rec, rel, tab, has_script, repo, here))

        others = [(m, a) for m in lineage.members if m != key for a in self.index.corrected.get(m, [])]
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

        groups = [g for g in self.repo.groups if any(
            m.get("name") == rec["name"] and m.get("table") in (None, tab) and m.get("release") in (None, rel)
            for m in g["members"])]
        if groups:
            body.append("<h2>Groups</h2><ul>" + "".join(
                f"<li>{esc(self.group_kind_word(g['kind']))}: "
                f"{self.link(here, self.group_path(g['id']), self.group_title(g))} "
                f"({len({m.get('name', '').upper() for m in g['members']})} variables)</li>"
                for g in groups) + "</ul>")

        if len(lineage.members) > 1:
            body.append(self.across_section(here, lineage))
        body.append(self.same_name_section(here, lineage))

        links = [x for m in lineage.members for x in self.links_for(*m, here=here)]
        if links:
            body.append("<h2>Other links</h2><ul>" + "".join(dict.fromkeys(links)) + "</ul>")

        topics = sorted({(a["value"], self.plain_origin(a["origin"], short=True)) for a in self.index.topics
                         if a["target"].get("variable") == rec["name"]
                         and a["target"].get("release") in (None, rel)
                         and a["target"].get("table") in (None, tab)})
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
                       "storage_type": self.PLAIN_STORAGE}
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
            rows.append([(("Answer scale" if self.is_asked(rec) else "Scale") if prop == "scale_signature" else esc(prop.replace("_", " ").capitalize()))
                         + f" ({esc(signature_text(d['value']))})",
                         self.plain_origin({"origin": "rule", "rule": d.get("rule"),
                                            "rule_version": d.get("rule_version"), "note": d.get("note")})])
        if rows:
            body.append("<h2>Where each fact came from</h2>" + table(["Fact", "Source"], rows))
        if rec.get("extensions"):
            body.append(self.extensions_section(here, rec))
        crumbs = [(self.release_path(rel, tab), rel + (f" / {tab}" if tab else ""))]
        self.page(here, rec["name"], "\n".join(body), crumbs)

    # ------------------------------------------------------------ variable pages, in plain words

    PLAIN_MEASURE = {"categorical": "categorical", "ordinal": "ordered categories", "continuous": "a number",
                     "count": "a count", "identifier": "an identifier", "weight": "a weight", "text": "text",
                     "date": "a date"}
    PLAIN_VARIABLE_TYPE = {"response": "a direct answer or observation, not a recode",
                           "recode": "a recode of another variable", "computed": "computed from other variables",
                           "imputation_flag": "a flag for imputed values", "weight": "a survey weight",
                           "design": "a survey design variable", "administrative": "administrative"}
    PLAIN_STORAGE = {"integer": "whole numbers", "float": "numbers", "string": "text", "date": "dates",
                     "datetime": "dates and times", "boolean": "true or false", "geometry": "shapes"}
    PLAIN_FIELDS = {"record": "Everything not listed below", "codes": "Which codes are missing values",
                    "values": "Codes and labels", "availability": "Nonmissing count", "questions": "Question text",
                    "universe": "Who is included", "universe_plain": "Who is included, in plain words",
                    "label": "Label", "storage_type": "Stored as",
                    "measure": "Kind of value", "variable_type": "How it was produced", "data_location": "Columns",
                    "description": "Description", "notes": "Notes", "units": "Units"}

    def source_ref(self, sid):
        """A source by its title, linked to its URL, from sources.yaml; its ID if it isn't listed."""
        s = next((s for s in self.repo.sources.get("sources", []) if s.get("id") == sid), None)
        if not s:
            return f"<code>{esc(sid)}</code>"
        title = re.sub(r",? as text$", "", s.get("title") or sid)     # the text is pdt's; the link is the PDF
        if str(s.get("url", "")).lower().endswith(".pdf"):
            title += " (PDF)"
        title = esc(title)
        return f'<a href="{esc(s["url"])}">{title}</a>' if s.get("url") else title

    def plain_origin(self, o, short=False):
        """Where a fact came from, in words: the publisher's document (linked), a rule, or a judgment with
        its date. Never the author's name (Task 80: guideline 10); rule IDs come last, small."""
        pub = self.ds.get("publisher") or {}
        pub_short = pub.get("short_name") or pub.get("name") or "the publisher"
        kind, src = o.get("origin"), o.get("source")
        ref = self.source_ref(src) if src else ""
        if kind == "publisher":
            title = next((s.get("title") or "" for s in self.repo.sources.get("sources", []) if s.get("id") == src), "")
            text = (ref if ref and title.lower().startswith(pub_short.lower()) else
                    f"{esc(pub_short)}’s " + (ref or "documentation"))
        elif kind == "upstream_package":
            text = "Another package" + (f": {ref}" if ref else "")
        elif kind == "data_file":
            text = "The data" + (f": {ref}" if ref else "")
        elif kind == "rule":
            text = "A rule" + (f" reading {ref}" if ref and not short else "")
        elif kind == "hand":
            text = "A judgment" + (f", {esc(o['date'])}" if o.get("date") else "")
        elif kind == "model":
            text = "A model’s judgment" + (f", {esc(o['date'])}" if o.get("date") else "") + (
                "" if o.get("reviewed") else ", not reviewed")
        else:
            text = esc(kind or "")
        if short:
            return text
        if o.get("location"):
            text += f", {esc(o['location'])}"
        text += "."
        if o.get("note"):
            text += f" {esc(o['note'])}"
        if kind == "rule":
            text += f'<br><span class="origin">Rule: <code>{esc(o.get("rule"))}</code>, version {esc(o.get("rule_version"))}</span>'
        return text

    def answers_text(self, rec):
        """"3,334; 1,037 missing values (23 refused, ...)", shown as Valid answers: the answers from a single
        availability count, the missing codes from the codebook's counts. Empty when the counts aren't there."""
        av = rec.get("availability") or []
        if len(av) != 1 or not isinstance(av[0].get("n"), int) or any(d in av[0] for d in AVAIL_DIMS):
            return ""
        text = f"{av[0]['n']:,}"
        miss = [v for v in rec.get("values") or [] if v.get("kind") != "valid" and isinstance(v.get("n"), int)
                and v["n"]]
        if miss:
            by = {}         # by kind (several kinds on one code: "skipped or inapplicable"), not by code
            for v in miss:
                ts = v.get("missing_types") or []
                kind = " or ".join(self.PLAIN_MISSING.get(t, t) for t in ts) or str(v.get("label") or v.get("code"))
                by[kind] = by.get(kind, 0) + v["n"]
            parts = [f"{n:,} {esc(k)}" for k, n in by.items()]
            text += f"; {sum(v['n'] for v in miss):,} missing values ({', '.join(parts)})"
        return text

    @staticmethod
    def value_segments(rec):
        """Rows [values, meaning] for a numeric variable whose one integer range holds codes with their own
        labels (age 80 = "80-84 years of age"): the plain stretches and the labeled codes, in order."""
        rs = valid_ranges(rec)
        if rec.get("measure") not in ("continuous", "count") or len(rs) != 1 or rec.get("storage_type") == "float":
            return []       # a float range (INDFMPIR 0-5 with values to 4.99) isn't a run of whole numbers
        lo, hi = rs[0].get("min"), rs[0].get("max")
        if not all(isinstance(x, int) for x in (lo, hi)):
            return []
        def restates(code, label):      # "1 TIME MARRIED", "0 = none": the number itself, not a group
            if not label.strip():
                return True
            m = re.match(r"\s*(-?[\d,]+)(\s*[-+–]|\s+or\b|\s+to\b)?", label)
            if m and not m.group(2):
                return m.group(1).replace(",", "") == str(code)
            return code == 0 and re.match(r"\s*(none|zero|no\b)", label, re.I) is not None
        inside = sorted((v["code"], v.get("label") or "") for v in rec.get("values") or []
                        if v.get("kind") == "valid" and isinstance(v.get("code"), int) and lo <= v["code"] <= hi
                        and not restates(v["code"], v.get("label") or ""))
        # Only a few labeled codes beside a stretch of plain numbers at either end (top-coded age); a range
        # whose codes are all labeled (NSFG ADDEXP's 0, 5, 10, ...) is already clear from the codes table.
        if not inside or len(inside) > 5 or not (lo < inside[0][0] or inside[-1][0] < hi):
            return []
        rows, start = [], lo
        n = lambda x: f"{x:,}" if abs(x) >= 100_000 else str(x)
        span = lambda a, b: esc(f"{n(a)} to {n(b)}" if b > a and a < 0 else f"{n(a)}–{n(b)}" if b > a else n(a))
        for i, (code, label) in enumerate(inside):
            if code > start:      # a stretch between two labeled codes may not occur at all (80 = 80-84)
                rows.append([span(start, code - 1), "the number itself" if i == 0
                             else "no label in the documentation"])
            rows.append([esc(n(code)), esc(label)])
            start = code + 1
        if start <= hi:     # after a top code ("29 or greater") there may be no values at all
            rows.append([span(start, hi), "no label in the documentation" if lo < inside[0][0]
                         else "the number itself"])
        return rows

    def extensions_section(self, here, rec):
        """A dataset's own fields on a record (STANDARD §2.4), in words: "Built from: AMDEYR" (linked where the
        variable has a page), "Section: Healthy Days". Keys are the dataset's; values are shown as they are."""
        rel, tab = rec.get("release"), rec.get("table")
        items = []
        for ns, fields in (rec.get("extensions") or {}).items():
            if not isinstance(fields, dict):
                items.append((esc(ns), esc(json.dumps(fields, ensure_ascii=False))))
                continue
            for k, v in fields.items():
                label = {"source_variables": "Built from", "section": "Section"}.get(k, k.replace("_", " ").capitalize())
                vals = v if isinstance(v, list) else [v]
                shown = ", ".join(self.link(here, self.var_path(rel, tab, x), x) if isinstance(x, str)
                                  and (rel, tab, x) in self.records else
                                  (f"<code>{esc(x)}</code>" if isinstance(x, str) and re.fullmatch(r"[A-Za-z_][\w]*", x)
                                   else esc(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)))
                                  for x in vals)
                items.append((esc(label), shown))
        pub = self.ds.get("publisher") or {}
        return (f"<h2>More from {esc(pub.get('short_name') or pub.get('name') or 'the publisher')}’s documentation</h2>"
                + dl(items)) if items else ""

    def kind_text(self, rec, signature):
        """"Categorical, yes or no; a direct answer or observation, not a recode; stored as whole numbers"."""
        parts = []
        if rec.get("measure"):
            m = self.PLAIN_MEASURE.get(rec["measure"], rec["measure"])
            for d in signature.values():
                m += f", {signature_text(d['value'])}"
            parts.append(m[0].upper() + m[1:])
        if rec.get("variable_type"):
            vt = self.PLAIN_VARIABLE_TYPE.get(rec["variable_type"], rec["variable_type"])
            if not (parts and parts[0].lower().split(",")[0].replace("a ", "") in vt):   # "A weight; a survey weight"
                parts.append(vt)
        if rec.get("storage_type"):
            places = rec.get("implied_decimals")
            parts.append("stored as " + self.PLAIN_STORAGE.get(rec["storage_type"], rec["storage_type"])
                         + (f" with {places} implied decimal place{'s' if places > 1 else ''}" if places else ""))
        text = "; ".join(parts)
        return esc(text[0].upper() + text[1:]) if text else ""

    def other_releases_text(self, rec, rel, lineage, pub_short, repo):
        """Which other releases have the variable, by this repository's links; with the dataset's scope,
        when it covers selected variables, so absence isn't read as the publisher's."""
        from .chains import span
        rels = [r for r in self.order if r in {m[0] for m in lineage.members}]
        if len(rels) > 1:
            return f"In {len(rels)} releases, {esc(span(rels, self.order))}; see Across releases below."
        self.by_name()
        tab = lineage.members[0][1]
        twins = [o for o in self._by_name.get((tab, rec["name"].upper()), []) if o is not lineage]
        if twins:
            # Another variable has this name in other releases: "only in" would read as no other release
            # having the name (ALCDAY4 2022, not connected to ALCDAY4 2023).
            same = {m[0] for o in twins for m in o.members if m[2].upper() == rec["name"].upper()}
            return (f"{esc(repo)} connects {esc(rec['name'])} here to no other release. A variable with this name "
                    f"in {esc(span(same, self.order))} isn’t connected to it; see “The same name in other "
                    "releases” below.")
        text = f"{esc(repo)} has {esc(rec['name'])} only in {esc(rel)}."
        if self.ds.get("scope") and not self.whole_files:
            text += (f" It covers selected variables ({esc(' '.join(self.ds['scope'].split()))}), so "
                     f"{esc(pub_short)} may have this variable, or one like it, in other releases.")
        return text

    def counts_by_wave_table(self, values, rel):
        """Cases for each code in each wave (values[].counts): waves down, codes across, so a code whose
        label changed between waves (NLSY97 RNI 92, "Technical problem" until 2002, "Gatekeeper refusal"
        after) can be read wave by wave instead of pooled."""
        waves = []
        for v in values:
            for c in v["counts"]:
                if c.get("wave") not in waves:
                    waves.append(c.get("wave"))
        order = {w: i for i, w in enumerate(self.waves.get(rel, []))}
        waves.sort(key=lambda w: (order.get(w, len(order)), str(w)))
        cells = {(str(c.get("wave")), str(v["code"])): c.get("n") for v in values for c in v["counts"]}
        head = [self.dim_label("wave").capitalize()] + [
            esc(v["code"]) + ("*" if v.get("note") else "") for v in values]
        rows = [[esc(w)] + [f'<span class="num">{cells[(str(w), str(v["code"]))]:,}</span>'
                            if isinstance(cells.get((str(w), str(v["code"]))), int) else "" for v in values]
                for w in waves]
        return (f"<p>Cases by {esc(self.dim_label('wave'))}" + (" (* a code whose note gives labels that changed)"
                if any(v.get("note") for v in values) else "") + ":</p>" + table(head, rows))

    def text_columns(self):
        """The names stored as text (storage_type string or text) in the current releases, in record order."""
        current = {r["id"] for r in self.ds.get("releases", []) if r.get("status", "current") == "current"}
        return list(dict.fromkeys(rec["name"] for rel, _, rec in self.index.entries
                                  if rel in current and rec.get("storage_type") in ("string", "text")))

    def text_columns_text(self):
        """": in pdt-chicago-crimes, iucr, beat and fbi_code (pandas: dtype={...})", or nothing."""
        names = self.text_columns()
        if not names:
            return ""
        shown = names[:8]
        more = f", and {len(names) - len(shown)} more (each variable’s page says)" if len(names) > len(shown) else ""
        dtype = ", ".join(f'"{n}": str' for n in shown[:3])
        return (f": in {esc(self.repo_name())}’s current releases, " + ", ".join(f"<code>{esc(n)}</code>" for n in shown)
                + more + f" (in pandas, <code>pd.read_csv(path, dtype={{{esc(dtype)}}})</code>)")

    def means_text(self, v):
        if v.get("kind") == "valid":
            return "not missing"
        if v.get("kind") == "unresolved":
            return "unresolved: the sources don’t say"
        types = [self.PLAIN_MISSING.get(t, t) for t in v.get("missing_types") or []]
        return esc("missing" + (": " + ", ".join(types) if types else ""))

    def in_extract_text(self, v, has_script):
        if v.get("kind") == "valid":
            return f"<code>{esc(v.get('code'))}</code>"
        types = v.get("missing_types") or []
        if v.get("kind") == "missing" and len(types) > 1:
            how = ("--missing " + " ".join(f"{t}=X" for t in types) if has_script
                   else "missing={" + ", ".join(f'"{t}": X' for t in types) + "}")
            return (f"empty; the file can’t tell its {len(types)} kinds apart, so it gets your value X only when "
                    f"every kind is given the same one (<code>{esc(how)}</code>)")
        if v.get("kind") == "missing" and types:
            how = f"--missing {types[0]}=…" if has_script else f'missing={{"{types[0]}": …}}'
            return f"empty, or your value with <code>{esc(how)}</code>"
        return "empty"

    def flags_of(self, rel, tab, name):
        """The imputation flags that mark a variable's values, by their flag_for."""
        if not hasattr(self, "_flags"):
            self._flags = {}
            for (r_rel, r_tab, r_name), r in self.records.items():
                if r.get("variable_type") == "imputation_flag":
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
            for k in ("weights", "strata", "psu"):
                out[k] = [{**w, "elsewhere": w["name"] not in here} for w in out[k]]
            if not any(w["elsewhere"] for k in ("weights", "strata", "psu") for w in out[k]):
                out["table"] = None
        return out

    @staticmethod
    def waves_text(waves):
        """[2003, ..., 2019, 2021, ...] -> "2003–2019, 2021–2025"."""
        ws = list(waves or [])
        if not all(isinstance(w, int) or str(w).isdigit() for w in ws):
            return ", ".join(map(str, ws)) if len(ws) <= 3 else f"{ws[0]} to {ws[-1]}"
        ns = sorted(int(w) for w in ws)
        runs, start = [], None
        for i, n in enumerate(ns):
            if start is None:
                start = n
            if i == len(ns) - 1 or ns[i + 1] != n + 1:
                runs.append(f"{start}–{n}" if n > start else str(n))
                start = None
        return ", ".join(runs)

    def weight_text(self, w):
        """"TU20FWGT (2020: the 2020 weight)": a weight's name with the waves it covers and its note."""
        extra = "; ".join(x for x in [self.waves_text(w.get("waves")) if w.get("waves") else "",
                                       note_phrase(w.get("note"))] if x)
        return f"<code>{esc(w['name'])}</code>" + (f" ({esc(extra)})" if extra else "")

    def file_examples(self, rel, tab):
        """What a command needs to identify and weight one release's file: the columns that identify a row
        (the declared key; else the first ID, with the wave column when the file holds several waves), the
        weights to extract (the first; all of them when they cover different waves), the strata and PSU (both
        or neither), and the design, normalized."""
        recs = [rec for r, t, rec in self.index.entries if r == rel and t == tab]
        names = {x["name"] for x in recs}
        tdef = next((x for r in self.ds.get("releases", []) if r["id"] == rel for x in r.get("tables") or []
                     if x.get("id") == tab), {})
        ids = list(tdef.get("key") or [])
        if not ids:
            ids = [x["name"] for x in recs if x.get("measure") == "identifier"][:1]
            wave_col = (self.dims.get("wave") or {}).get("column")
            if ids and wave_col and wave_col in names and wave_col not in ids and self.multi_wave(rel):
                ids.append(wave_col)
        design = self.design_of(rel, tab)
        ws = [w for w in design["weights"] if not w.get("elsewhere")]    # in another file: design_elsewhere
        if not design["weights"]:
            ws = [{"name": x["name"]} for x in recs if x.get("measure") == "weight"][:1]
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

    @staticmethod
    def shell_word(s):
        import shlex
        return shlex.quote(s)

    def command(self, rel, tab, names, out, labels=None):
        """A scripts/extract.py command, quoted for a POSIX shell."""
        out = re.sub(r"[^A-Za-z0-9_.-]+", "_", out)
        return (f"python scripts/extract.py --release {self.shell_word(rel)}"
                + (f" --table {self.shell_word(tab)}" if tab else "") + " \\\n"
                f"    --vars {self.shell_word(','.join(names))}"
                + (" \\\n    --missing " + " ".join(f"{t}={self.shell_word(l)}" for t, l in labels.items())
                   if labels else "") + f" --out {out}")

    def replicates_text(self, rel, tab, pub_short):
        """Using: the replicate weights, where the design names them (Pulse: PWEIGHT1-80 in the repwgt file),
        with a command that extracts them and how they join."""
        from .design import replicate_columns
        if not rel:
            return ""
        r = next((r for r in self.ds.get("releases", []) if r["id"] == rel), {})
        t = next((x for x in r.get("tables") or [] if x.get("id") == tab), {})
        rep = next((d.get("replicates") for d in (t.get("design"), r.get("design"), self.ds.get("design"))
                    if d and d.get("replicates")), None)
        if not rep:
            return ""
        d = {"replicates": rep}
        rtab = rep.get("table") or tab
        names = [x["name"] for r_, t_, x in self.index.entries if r_ == rel and t_ == rtab]
        _, cols = replicate_columns(d, names or None)
        recorded = bool(cols)
        if not cols:                # the file's records don't list them one by one (Pulse): the declared names
            _, cols = replicate_columns(d, None)
        if not cols:
            return ""
        key = list(rep.get("key") or self.file_examples(rel, rtab)[0])
        here_note = ("" if names else f" {esc(self.repo_name())} doesn’t include them; they’re in {esc(pub_short)}’s files.")
        if names and not recorded:
            here_note = f" {esc(self.repo_name())} doesn’t document them one by one."
        method = {"sdr": "successive difference replication", "brr": "balanced repeated replication",
                  "fay": "Fay’s method", "jk1": "the jackknife", "jk2": "the paired jackknife",
                  "bootstrap": "the bootstrap"}.get(rep.get("method"), rep.get("method") or "")
        text = (f'<p id="replicates"><b>Replicate weights.</b> {esc(pub_short)} publishes {len(cols)} replicate '
                f"weights, <code>{esc(cols[0])}</code> to <code>{esc(cols[-1])}</code>"
                + (f", in the <code>{esc(rtab)}</code> file, joined on " + " and ".join(f"<code>{esc(k)}</code>" for k in key)
                   if rtab != tab else "")
                + (f", for standard errors by {esc(method)}" if method else "") + "." + here_note
                + " Each release’s design note gives the formula.</p>")
        if recorded and (self.root / "scripts" / "extract.py").exists():
            full = self.file_examples(rel, rtab)[1] if rtab == tab else []      # HINTS PERSON_FINWT0
            cmd = self.command(rel, rtab, list(dict.fromkeys(key + full + cols)), "replicates.csv")
            text += f"<pre>{esc(cmd)}</pre>"
        return text

    def design_elsewhere(self, rel, tab, design, ids):
        """A sentence and command for a file whose design variables are in another file (NHANES: in demo)."""
        other = design["table"]
        if not other:
            return ""
        away = [w for k in ("weights", "strata", "psu") for w in design[k] if w.get("elsewhere")]
        names = [w["name"] for w in away]
        if not names:
            return ""
        some_here = any(not w.get("elsewhere") for k in ("weights", "strata", "psu") for w in design[k])
        key = design.get("key") or ids
        r = next((r for r in self.ds.get("releases", []) if r["id"] == rel), {})
        t = next((x for x in r.get("tables") or [] if x.get("id") == other), {})
        label = lower_first(re.split(r":| \(", t.get("label") or other)[0].strip())
        cmd = self.command(rel, other, list(dict.fromkeys([*key, *names])), f"{other}_design.csv")
        what = ("The design variables " + ", ".join(f"<code>{esc(n)}</code>" for n in names) + " for this file are"
                if some_here else "The weights and design variables for this file are")
        return (f"<p>{what} in the {esc(label)} "
                f"(<code>{esc(other)}</code>): extract them and join on "
                + " and ".join(f"<code>{esc(k)}</code>" for k in key) + f":</p><pre>{esc(cmd)}</pre>")

    def get_data_section(self, rec, rel, tab, has_script, repo, here):
        """A command that extracts this variable with the file's ID and weight, keeping the kinds of
        missing value a reader most often separates (any but inapplicable) as text."""
        ids, weights, sp, design = self.file_examples(rel, tab)
        if rec.get("measure") == "weight":        # a weight's own page uses it (NHANES WTMEC2YR, not WTINT2YR)
            weights = [rec["name"]]
        flagged = [f for f in rec.get("flag_for") or [] if (rel, tab, f) in self.records]
        flags = self.flags_of(rel, tab, rec["name"])
        names = list(dict.fromkeys(n for n in [*ids, *flagged, rec["name"], *flags, *weights, *sp] if n))
        types = []
        for v in rec.get("values") or []:
            for t in v.get("missing_types") or []:
                if t != "inap" and t not in types:
                    types.append(t)
        rank = {t: i for i, (t, *_) in enumerate(vocab.MISSING_TYPES)}
        types = sorted(types, key=lambda t: rank.get(t, len(rank)))[:2]
        if rec.get("measure") in ("continuous", "count", "weight", "identifier"):
            types = []      # a numeric column stays numeric: missing codes become empty
        labels = same_text_for_shared_codes(
            {t: "DK" if t == "dk" else self.PLAIN_MISSING.get(t, t).capitalize() for t in types}, [rec])
        out = f"{rec['name'].lower()}.csv"
        if has_script:
            code = self.command(rel, tab, names, out, labels)
        else:
            miss = ", ".join(f'"{t}": "{l}"' for t, l in labels.items())
            code = ("from pdt.extract import extract\n\n"
                    f'ex = extract(".", "{rel}", {names!r}' + (f', table="{tab}"' if tab else "")
                    + (f", missing={{{miss}}}" if miss else "") + ")\nex.frame")
        text = f"<h2>Get the data</h2><pre>{esc(code)}</pre>" + (self.design_elsewhere(rel, tab, design, ids)
                                                                if has_script else "") + "<p>"
        ws = [w for w in design["weights"] if w["name"] in weights]
        if len(ws) > 1:
            text += ("The weights cover different " + esc(self.plural("wave")) + ": "
                     + "; ".join(self.weight_text(w) + ("" if w.get("waves") else f" (every {esc(self.dim_label('wave'))})")
                                 for w in ws) + ". ")
        elif weights and weights[0] != rec["name"]:
            text += f"<code>{esc(weights[0])}</code> is the file’s weight"
            text += (", and " + " and ".join(f"<code>{esc(x)}</code>" for x in sp) + " are its variance strata and "
                     "clusters. " if sp else ". ")
        text += ("See " + self.link(here, "using.html", f"Using {repo}")
                 + " to set up, get the data, and load it from Python.</p>")
        return text

    # ------------------------------------------------------------ a variable across releases (Task 80, page 5)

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

    def compare_records(self, a, b, link):
        """What changed from record a to the next release's record b, for a reader combining releases.

        Returns a dict: items [(short text, important)], renumbered [(label, old, new)], codes (rows for a
        side-by-side table, or []), texts [(what, before, after)], absent {field: side}, judged [relation]."""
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
        if renumbered:
            items.append((f"codes renumbered ({codes_text(sorted({c for _, o, n in renumbered for c in (o, n)}, key=lambda c: natural_code(str(c))))})", True))
        # A code listed with no cases (the codebook's n is 0 where it appears) changes no data: it's marked,
        # and ranked with the minor changes, after codes that have cases.
        empty_added = [c for c in added if (vb.get(c) or {}).get("n") == 0]
        empty_dropped = [c for c in dropped if (va.get(c) or {}).get("n") == 0]
        added = [c for c in added if c not in empty_added]
        dropped = [c for c in dropped if c not in empty_dropped]
        if added:
            items.append((f"codes added ({codes_text(added)})", True))
        if dropped:
            items.append((f"codes dropped ({codes_text(dropped)})", True))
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
            def cell(v):
                if v is None:
                    return "—"
                text = esc(v.get("label") or "")
                if v.get("kind") != "valid":
                    text += f' <span class="origin">({esc(self.means_text(v))})</span>'
                return text
            for c in sorted(show, key=lambda c: natural_code(str(c))):
                rows.append([f"<code>{esc(c)}</code>", cell(va.get(c)), cell(vb.get(c))])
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
                 "labels_changed": bool(relabeled or renumbered) or any(w == "label" for w, _, _ in texts)
                 or bool(cc.get("relabeled_text_only")),
                 "range_changed": "valid range" in {w for w, _ in items},
                 "renamed": a["name"].upper() != b["name"].upper()}
        if "data_revised" in (link or {}).get("relations", []):
            items.append((f"data revised ({self.how_linked(link)})", True))
        for r in (link or {}).get("relations", []):
            if r in shown and not shown[r]:
                judged.append(r)
                items.append((f"{self.PLAIN_RELATIONS[r][0].lower()} ({self.how_linked(link)})", True))
        items.sort(key=lambda x: not x[1])          # what matters for combining first
        return {"items": items, "renumbered": renumbered, "codes": rows, "texts": texts, "absent": absent,
                "recoded": [(c, va[c].get("label"), vb[c].get("label")) for c in recoded],
                "judged": judged}

    def how_linked(self, link, short=True):
        """How a connection was made, in words: the publisher says so, a rule, or a judgment."""
        o = (link or {}).get("origin") or {}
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
        if self.waves_in_file:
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
                what = "nothing in the documentation" + (f"; {what}" if what else "")
                nothing = True
                if link and link.get("note"):
                    what += "; a note (below)"
                    quiet_notes.append((f"{prev[0]} → {m[0]}", link))
            how = (self.how_linked(link) + (f' <span class="origin">({esc(link["origin"].get("rule"))})</span>'
                                             if (link.get("origin") or {}).get("origin") == "rule" else "")
                   if link else "not connected directly")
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
                    parts.append(table(["Code", esc(prev[0]), esc(m[0])], c["codes"]))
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
        if latest.get("variable_type") in ("recode", "computed"):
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
            for head, xs in ((f"Changes in {esc(pub_short)}’s documentation"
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
            if (last and r[3] == "nothing in the documentation" and last[0][-1] is not None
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
        if nothing:
            out.append('<p class="origin">“Nothing in the documentation” means the labels, codes, and (where '
                       "given) who is included and the question are the same apart from case, spacing and markers "
                       "like item numbers; it doesn’t mean the two releases measure the same thing.</p>")
        if blocks:
            out.append("<h3>The changes, release by release</h3>")
            first_big = next((i for i, (big, _) in enumerate(blocks) if big), None)
            for i, (_, block) in enumerate(blocks):
                out.append(f"<details{' open' if i == first_big else ''}>{block}</details>")
        return "\n".join(out)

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

    def same_name_reason(self, lineage, other, name):
        """same_name_why as words for a page."""
        counterpart, words = self.same_name_why(lineage, other, name)
        if counterpart:
            return counterpart
        if words is None:
            return ""
        return differs_in(words) if words else "no documented difference, but no source or rule connects them"

    def same_name_why(self, lineage, other, name):
        """Why `other`, a variable with the same name as `lineage`'s, isn't connected to it, in a few
        words: a different variable that continues under another name in a release both cover
        (YRBS sadc-2021 q26 is sadc-2023's q27), or the documented attributes that differ between the
        two nearest releases ("question wording, codes added")."""
        mine = {m[0]: m for m in lineage.members}
        theirs = {m[0]: m for m in other.members}
        for rel in self.order:
            if rel in mine and rel in theirs and theirs[rel][2].upper() != name.upper():
                return f"a different variable, {theirs[rel][2]} in {rel}", None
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

    def same_name_section(self, here, lineage):
        """Pages for other releases of a variable with the same name (any case) in the same table
        that no link joins to this one: navigation only, saying plainly that they aren't connected."""
        from .chains import span
        self.by_name()
        mine = {(tab, name.upper()) for _, tab, name in lineage.members}
        others, seen = [], {id(lineage)}
        for key in sorted(mine):
            for other in self._by_name.get(key, []):
                if id(other) not in seen:
                    seen.add(id(other))
                    others.append(other)
        if not others:
            return ""
        pos = {r: i for i, r in enumerate(self.order)}
        others.sort(key=lambda o: -pos[o.latest.last[0]])
        name = lineage.latest.last[2]
        items = ""
        for o in others:
            why = self.same_name_reason(lineage, o, name)
            items += (f"<li>{self.link(here, self.lineage_page[id(o)], span([m[0] for m in o.members if m[2].upper() == name.upper()] or [m[0] for m in o.members], self.order))}"
                      + (f": {esc(why)}" if why else "") + "</li>")
        intro = ("These releases have a variable with this name that this repository doesn\'t connect to this "
                 "page, for the reason given with each: a different variable that continues under another name, "
                 "or documentation that differs (in the labels, codes, question or who was asked) where no source "
                 "or rule says they are the same. Compare the pages before combining them.")
        return f"<h2>The same name in other releases</h2><p>{intro}</p><ul>" + items + "</ul>"

    def alias_page(self, path, target):
        """A page at an older name that sends the reader to the variable's page."""
        depth = path.count("/")
        url = "../" * depth + href(target)
        name = unquote(path.rsplit("/", 1)[-1].removesuffix(".html"))
        self.write(path, f"""<!-- Generated by pdt {__version__} from inputs sha256:{self.digest}. Do not edit; run `make views`. -->
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={url}">
<title>{esc(name)}</title><link rel="canonical" href="{url}"></head>
<body><p>{esc(name)} is an earlier name of this variable: <a href="{url}">{esc(unquote(target))}</a>.</p></body></html>
""")

    def changed_pairs(self):
        """Adjacent releases with any difference: a variable added, removed or changed."""
        if not hasattr(self, "_changed_pairs"):
            releases = release_order(self.ds)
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

    def years_caution(self, rel):
        """A caution beside a Years table: the wave dimension's `caution` (proposed field), and each
        partial wave with its note."""
        out = []
        caution = (self.dims.get("wave") or {}).get("caution")
        if caution:
            out.append(esc(" ".join(caution.split())))
        for w, note in self.partial_waves(rel).items():
            out.append(f"{esc(w)} is partial" + (f": {esc(' '.join(note.split()))}" if note else "."))
        return "".join(f'<p class="note">{x}</p>' for x in out)

    def availability_summary(self, rec, rel):
        """The line above the availability table. Counts by geography (BRFSS states) are summed for
        each wave, with the number of places, rather than listing each place by its code; the table
        names them. Anything else is the agent view's wave summary."""
        av = rec.get("availability") or []
        if not any("geography" in a for a in av):
            return availability_line(rec, self.waves[rel], self.dim_label("form"))
        by_wave = {}
        for a in av:
            places, n = by_wave.setdefault(a.get("wave"), (set(), [0]))
            if "geography" in a:
                places.add(str(a["geography"]))
            if a.get("n") is not None:
                n[0] += a["n"]
        order = [w for w in self.waves[rel] if w in by_wave] + [w for w in by_wave if w not in self.waves[rel]]
        parts = []
        for w in order:
            places, n = by_wave[w]
            where = (f"{len(places)} {self.plural('geography') if len(places) != 1 else self.dim_label('geography')}"
                     if places else f"every {self.dim_label('geography')}")
            parts.append(f"{w}: {where}" + (f", {n[0]:,} nonmissing values" if n[0] else ""))
        return "; ".join(parts)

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
        tick = (f"✓ means asked on that {esc(self.dim_label('form'))}" if "form" in self.dims
                else f"✓ means the variable is in that {esc(self.dim_label('wave'))}") + ", where the documentation gives no count"
        note = ('<p class="origin">' + "; ".join(x for x in [
            "Numbers are nonmissing values" if numbers else "", tick if ticks else ""] if x) + ".</p>"
            if numbers or ticks else "")
        return table([self.dim_label("wave")] + cols, rows, numeric=True) + note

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

    def history_table(self, h):
        """The publisher's code history (STANDARD.md §5.4): periods across, attributes down."""
        def period(p):
            if "to" not in p:
                return f"{p['from']}–"
            return str(p["from"]) if p["to"] == p["from"] else f"{p['from']}–{p['to']}"
        rows = [[esc(a["label"])] + [f"<code>{esc(c)}</code>" if c is not None else "—" for c in a["codes"]]
                for a in h.get("attributes", [])]
        parts = [f"<h2>Code history</h2><p>Codes by {esc(self.dim_label('wave'))} range, as the "
                 f"publisher documents them; — where it shows none. "
                 f'<span class="origin">{self.plain_origin(h["origin"], short=True)}'
                 f'{", " + esc(h["origin"]["location"]) if h["origin"].get("location") else ""}</span></p>']
        renamed = [n for n in h.get("names", []) if n.get("name") != h["name"]]
        if renamed:
            parts.append(dl([("Earlier names", esc("; ".join(
                f"{n['name']} ({period(n['waves'])})" for n in renamed)))]))
        if h.get("note"):
            parts.append(f"<p>{esc(h['note'])}</p>")
        parts.append(table(["Attribute"] + [period(p) for p in h.get("periods", [])], rows))
        return "\n".join(parts)

    def links_for(self, rel, tab, name, here=None, skip=()):
        """Links from or to this record that leave its page (renames and continuations are the page)."""
        out = []
        here = here or self.var_path(rel, tab, name)
        for link in self.repo.links:
            for this, other in (("from", "to"), ("to", "from")):
                ref = link[this]
                if ref.get("name") == name and ref.get("release") == rel and ref.get("table") in (None, tab):
                    o = link[other]
                    target = self.var_path(o["release"], o.get("table"), o["name"])
                    text = f"{o['release']}: {o['name']}"
                    exists = (o["release"], o.get("table"), o["name"]) in self.page_of
                    if exists and self.var_path(o["release"], o.get("table"), o["name"]) in {here, *skip}:
                        continue                                  # this variable (Releases) or a related one
                    a = self.link(here, target, text) if exists else esc(text)
                    words = [self.PLAIN_RELATIONS.get(r, (r.replace("_", " "),))[0].lower() for r in link["relations"]]
                    out.append(f"<li>{a} — {esc(', '.join(words))} "
                               f'<span class="origin">({self.how_linked(link)})</span></li>')
        return out

    def short_rows(self, here, keys):
        """Name, label and years (or releases) for a list of variables, as on a release page."""
        rows = []
        for key in keys:
            rec = self.records[key]
            name = self.link(here, self.var_path(*key), key[2])
            if key in self.index.corrected:
                name += marker([c.get("confidence") for c in self.index.corrected[key]])
            rows.append([name, esc(rec.get("label")),
                         esc(self.years_text(rec, key[0], short=True)) if self.waves_in_file
                         else self.in_releases_text(key)])
        heads = ["Name", "Label", self.plural("wave").capitalize() if self.waves_in_file else "In releases"]
        return heads, rows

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
            only_new = [k for k in only_new if k[1] == tab]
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

    def group_kind_word(self, kind):
        """'Battery', 'Subject', 'Group'."""
        return {"battery": "Battery", "subject": "Subject", "scale": "Scale"}.get(kind, "Group")

    def groups_summary(self, lead=False, plain=False):
        """"485 batteries (items that share a question stem) and 168 subjects"; with lead, "question batteries
        (items that share a question stem), subjects and other groups: 485, 168 and 1"."""
        from collections import Counter
        c = Counter(g["kind"] for g in self.repo.groups)
        parts, kinds = [], []
        for kind, n in sorted(c.items(), key=lambda kv: (kv[0] == "other", -kv[1])):
            kinds.append(kind)
            plural, what = self.GROUP_KINDS.get(kind, (kind.capitalize() + "s", ""))
            word = plural.lower() if n > 1 else self.group_kind_word(kind).lower()
            if kind == "other":
                word = "other group" + ("s" if n > 1 else "")
            parts.append(f"{n:,} {word}" + (f" ({what})" if what and kind == "battery" and not plain else ""))
        if lead:
            def join(xs):
                return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
            names = []
            for kind in kinds:
                plural, what = self.GROUP_KINDS.get(kind, (kind.capitalize() + "s", ""))
                if c[kind] == 1:
                    g = next(g for g in self.repo.groups if g["kind"] == kind)
                    names.append(f"<i>{esc(self.group_title(g))}</i>")
                elif kind == "battery":
                    names.append(f"question batteries ({what})")
                else:
                    names.append(f"{c[kind]:,} {plural.lower()}" + (f" ({what})" if what else ""))
            return join(names)
        return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]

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

    # ------------------------------------------------------------ two releases compared (Task 80, page 7)

    CHANGE_RANK = ("renumbered", "codes", "universe", "wording", "renamed", "other", "nothing")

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
        return pairs, [k for k in A if k not in linked_a], [k for k in B if k not in linked_b]

    @staticmethod
    def real_items(c):
        return [(x, imp) for x, imp in c["items"] if not x.endswith("first documented")
                and not x.endswith("not documented")]

    def change_rank(self, a, b, c):
        texts = " | ".join(x for x, _ in self.real_items(c))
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

    @staticmethod
    def short_item(text):
        """"code labels (15, 16, ..., 48)" -> "34 code labels"; long lists of codes counted, short ones kept."""
        m = re.fullmatch(r"(codes renumbered|codes added|codes dropped|missing-value kinds|code labels) \((.*)\)", text)
        if not m:
            return text
        what, codes = m.group(1), m.group(2).split(", ")
        if what == "code labels":
            return f"new label{'s' if len(codes) > 1 else ''} for {len(codes)} code{'s' if len(codes) > 1 else ''}"
        if what == "missing-value kinds":
            what = "kind of missing value changed"
        if len(codes) == 1 and what in ("codes added", "codes dropped"):
            what = what.replace("codes", "code")
        return f"{what} ({', '.join(codes)})" if len(codes) <= 6 else f"{what} ({len(codes)} codes)"

    def changes_page(self, old, new):
        """What changed between two adjacent releases, by the links between them, worst first
        (planning/site_drafts/nsfg_changes.md). The documentation's differences only (guideline 3)."""
        here = f"changes/{old}--{new}.html"
        pub = self.ds.get("publisher") or {}
        pub_short = pub.get("short_name") or pub.get("name") or "the publisher"
        repo = self.repo_name()
        pairs, only_old, only_new = self.pair_changes(old, new)
        rels = {r["id"]: r for r in self.ds.get("releases", [])}
        body = []

        short = self.ds.get("short_title") or self.ds.get("title") or ""
        intro = (f"This page compares the variables {esc(repo)} includes from the {esc(old)} and {esc(new)} "
                 f"releases{' of the ' + esc(short) if short else ''}. It lists the variables in both releases "
                 f"with what changed in {esc(pub_short)}’s documentation of each, and the variables in only one "
                 "release. The comparison covers labels, codes, valid ranges, implied decimals, question wording and who "
                 "is included (the documented universe: the people, families or households a variable applies "
                 "to). A variable "
                 "whose documentation didn’t change isn’t shown to measure the same thing, and decisions about "
                 "recoding or combining releases are yours (see "
                 f"{self.link(here, 'using.html#combine', self.combine_title())}).")
        body.append(f"<p>{intro}</p>")
        if self.ds.get("scope") and self.whole_files:
            body.append(f"<p>{esc(repo)} includes {self.selected()} ({esc(' '.join(self.ds['scope'].split()))}), "
                        f"so a variable in only one release is one {esc(pub_short)} added to or dropped from that "
                        "file, unless it has a different name in the other release.</p>")
        elif self.ds.get("scope"):
            body.append(f"<p>{esc(repo)} includes selected variables ({esc(' '.join(self.ds['scope'].split()))}), "
                        f"so “only in one release” means only in {esc(repo)}’s selection, not that the variable "
                        f"is missing from {esc(pub_short)}’s files.</p>")
        srcs = {s.get("id"): s for s in self.repo.sources.get("sources", [])}
        notes = [s for s in (rels.get(new) or {}).get("sources") or [] if srcs.get(s, {}).get("kind") == "release_notes"]
        if notes:
            body.append(f"<p>{esc(pub_short)}’s own account: " + "; ".join(self.source_ref(s) for s in notes) + ".</p>")

        def var_link(k, text=None):
            return self.link(here, self.var_path(*k), text or k[2])

        def grouped(keys):
            """One link per name, with the tables it's in: "HIEDUC (female, male)"."""
            by = {}
            for k in keys:
                by.setdefault(k[2].upper(), []).append(k)
            out = []
            for ks in by.values():
                tabs = [k[1] for k in ks if k[1]]
                out.append(var_link(ks[0]) + (f" ({esc(', '.join(tabs))})" if len(tabs) > 1 or (
                    tabs and len({k[1] for k in self.records if k[0] == new}) > 1) else ""))
            return out

        def in_some(keys, n=3):
            """"in 17 variables, such as A, B, C, and others", or "in 2 variables: A, B"."""
            g = grouped(keys)
            head = f"in {len(keys)} variable{'s' if len(keys) > 1 else ''}"
            if len(g) <= n:
                return f"{head}: {', '.join(g)}"
            return f"{head}, such as {', '.join(g[:n])}, and others"

        # Check first
        check = []
        ren = [p for p in pairs if p[3]["renumbered"]]
        if ren:
            def answer_first(p):
                vb = {v["code"]: v for v in self.records[p[1]].get("values") or []}
                return [(vb.get(n, {}).get("kind") != "valid", label, o, n) for label, o, n in p[3]["renumbered"]]
            _, label, o, n = min(x for p in ren for x in answer_first(p))
            check.append("<b>Codes renumbered</b> in " + ", ".join(grouped([p[1] for p in ren]))
                         + f": the same labels have different codes, for example “{esc(label)}” is {esc(o)} in "
                         f"{esc(old)} and {esc(n)} in {esc(new)}.")
        recoded = [p for p in pairs if p[3].get("recoded")]
        if recoded:
            c0, l0, l1 = recoded[0][3]["recoded"][0]
            check.append("<b>Codes relabeled as others were added</b> in " + ", ".join(grouped([p[1] for p in recoded]))
                         + f": the categories may have been redrawn, so the same code can mean something else, for "
                         f"example {esc(c0)} is “{esc(l0)}” in {esc(old)} and “{esc(l1)}” in {esc(new)}.")
        codes = [p for p in pairs if re.search(r"codes? (added|dropped)|missing-value kinds",
                                               " | ".join(x for x, _ in p[3]["items"]))]
        revised = [p for p in pairs if "data_revised" in (p[2] or {}).get("relations", [])]
        said = [p for p in revised if ((p[2] or {}).get("origin") or {}).get("origin") == "publisher"]
        judged_rev = [p for p in revised if p not in said]
        if said:
            check.append(f"<b>Data revised</b> by {esc(pub_short)} {in_some([p[1] for p in said])}. The table "
                         f"gives {esc(pub_short)}’s reason for each, from its release notes.")
        if judged_rev:
            check.append(f"<b>Data revised</b>, by {esc(self.repo_name())}’s judgment, {in_some([p[1] for p in judged_rev])}; "
                         "the reason is on each variable’s page.")
        if codes:
            check.append(f"<b>Codes added, dropped or reclassified</b> {in_some([p[1] for p in codes])}. A "
                         "variable is counted once per file, however many of its codes changed; reclassified means "
                         "a code became missing or valid, or changed its kind of missing value.")
        noted = [p for p in pairs if (p[2] or {}).get("note")
                 and ((p[2] or {}).get("origin") or {}).get("origin") != "publisher"]
        if noted:
            check.append(f"<b>Notes on the connection</b> {in_some([p[1] for p in noted])}: from "
                         f"{esc(pub_short)}’s documentation, from the data, or a dated judgment, on each variable’s "
                         "page under Across releases.")
        who = [p for p in pairs if any("who is included" in x for x, _ in self.real_items(p[3]))]
        if who:
            judged = [p for p in who if "universe_changed" in p[3]["judged"]]
            stated = [p for p in who if p not in judged]
            text = f"<b>Who is included changed</b> {in_some([p[1] for p in stated + judged])}."
            if judged:
                dates = sorted({(p[2].get("origin") or {}).get("date") for p in judged} - {None})
                g = grouped([p[1] for p in judged])
                names = g[0] if len(g) == 1 else ", ".join(g[:-1]) + " and " + g[-1]
                text += (f" For {names}, the change is {esc(repo)}’s judgment"
                         + (f" ({esc(', '.join(dates))})" if dates else "")
                         + f", not a difference in {esc(pub_short)}’s universe text; each variable’s page gives "
                         "the reason.")
            check.append(text)
        wording = [p for p in pairs if any(x == "question wording" for x, _ in p[3]["items"])]
        if wording:
            check.append(f"<b>Question wording changed</b> {in_some([p[1] for p in wording])}.")
        renamed = [p for p in pairs if p[0][2].upper() != p[1][2].upper()]
        if renamed:
            check.append("<b>Renamed:</b> " + ", ".join(
                f"<code>{esc(p[0][2])}</code> → {var_link(p[1])}" for p in renamed[:10])
                + (f", and {len(renamed) - 10} more (in the tables below)" if len(renamed) > 10 else "") + ".")
        design = self.design_pairs(old, new, pairs)
        if design:
            check.append("<b>Weight and design:</b> " + "; ".join(
                f"the {word} is <code>{esc(a)}</code> in {esc(old)} and <code>{esc(b)}</code> in {esc(new)}"
                + (" (connected below)" if linked else f" ({esc(repo)} doesn’t connect them, so they appear below "
                   "as in one release only)") for word, a, b, linked in design) + ".")
        spelled = [p for p in pairs if p[0][2] != p[1][2] and p[0][2].upper() == p[1][2].upper()]
        if spelled:
            ex = list(dict.fromkeys(f"<code>{esc(p[0][2])}</code> → <code>{esc(p[1][2])}</code>" for p in spelled))
            check.append(f"<b>Names, spelling only:</b> changed in {len(spelled)} name{'s' if len(spelled) > 1 else ''}, only in "
                         f"upper or lower case: {', '.join(ex[:3])}" + (", and others (in the tables below)"
                                                                        if len(ex) > 3 else "")
                         + ". An extract matches names regardless of case, but its columns keep each release’s "
                         "spelling.")
        if check:
            body.append('<h2 id="check">Check first</h2><ul>' + "".join(f"<li>{x}</li>" for x in check) + "</ul>")
        design_names = {x for _, a, b, linked in design if not linked for x in (a, b)}

        # One table per file
        renamed = any(ka[2] != kb[2] for ka, kb, *_ in pairs)
        tabs = list(dict.fromkeys([k[1] for k in self.records if k[0] in (old, new)]))
        labels = {tt["id"]: tt.get("label") for r in (rels.get(old), rels.get(new)) if r
                  for tt in r.get("tables") or []}
        nothing_said = False
        legend_done = False
        listed = list(dict.fromkeys(tt["id"] for r in (rels.get(new), rels.get(old)) if r for tt in r.get("tables") or []))
        for tab in sorted(tabs, key=lambda x: (x is None, listed.index(x) if x in listed else len(listed), str(x))):
            mine = sorted([p for p in pairs if p[1][1] == tab], key=lambda p: (p[4], p[1][2].upper()))
            if tab is not None and len(tabs) > 1:
                body.append(f'<h2 id="{esc(tab)}">{esc(labels.get(tab) or tab)}</h2>')
            elif tab is None:
                body.append('<h2 id="variables">Variables</h2>')
            unchanged = [p for p in mine if p[4] == 6]
            shown = [p for p in mine if p[4] != 6] if len(unchanged) > 100 else mine
            rows = []
            for ka, kb, link, c, rank in shown:
                items = self.real_items(c)
                what = "; ".join(f"<b>{esc(self.short_item(x))}</b>" if x.startswith("codes renumbered")
                                 else esc(self.short_item(x)) for x, _ in items) or "nothing in the documentation"
                if (link or {}).get("note") and ((link or {}).get("origin") or {}).get("origin") != "publisher":
                    what += "; a note on the variable’s page"
                nothing_said = nothing_said or not items
                how = self.how_linked(link)
                why = ((link or {}).get("note") or "") if ((link or {}).get("origin") or {}).get("origin") == "publisher" else ""
                rows.append([var_link(kb), f"<code>{esc(ka[2])}</code>" if ka[2] != kb[2] else esc(ka[2]),
                             what, esc(how[0].upper() + how[1:])
                             + (f'<br><span class="origin">{esc(why)}</span>' if why else "")])
            if mine and not legend_done:
                legend_done = True
                body.append(self.changes_legend(old, pub_short, repo, revised=bool(revised), renamed=renamed))
            if mine:
                n_vars = len({p[1] for p in mine})      # link pairs, counted by the newer variable (CES)
                body.append(f"<p>{n_vars:,} variable{'s' if n_vars > 1 else ''} in both releases"
                            + (f", in {len(mine):,} connections" if len(mine) != n_vars else "") + ".")
                if len(shown) < len(mine):
                    body[-1] += (f" The {len(unchanged):,} with nothing changed in the documentation aren’t listed; "
                                 "each variable’s page has its history.")
                body[-1] += "</p>"
                body.append(table(["Variable"] + ([f"Name in {esc(old)}"] if renamed else []) + ["What changed",
                                  "How connected"], [r if renamed else [r[0]] + r[2:] for r in rows]))
            for which, keys, other in ((old, [k for k in only_old if k[1] == tab], new),
                                       (new, [k for k in only_new if k[1] == tab], old)):
                if not keys:
                    continue
                names = {k[2].upper() for k in (only_new if which == old else only_old) if k[1] == tab}
                items = []
                for k in sorted(keys, key=lambda k: (k[2] in design_names, k[2].upper())):
                    text = var_link(k)
                    if k[2].upper() in names:
                        twin = next(x for x in (only_new if which == old else only_old)
                                    if x[1] == tab and x[2].upper() == k[2].upper())
                        la, lb = self.lineage_of(k), self.lineage_of(twin)
                        why = self.same_name_reason(la, lb, k[2]) if la and lb else ""
                        text += f" (the same name in {esc(other)}, not connected" + (f"; {esc(why)}" if why else "") + ")"
                    items.append(text)
                note = " (see Weight and design above)" if any(k[2] in design_names for k in keys) else ""
                body.append(f"<p><b>Only in {esc(which)}:</b> " + ", ".join(items) + f"{note}.</p>")
        self.page(here, f"What changed from {old} to {new}", "\n".join(body))

    def changes_legend(self, old, pub_short, repo, revised=False, renamed=True):
        """How to read the tables on a changes page: the columns, the change names, the order."""
        return (
            "<p><b>How to read the tables:</b></p><ul>"
            + (f"<li><b>Name in {esc(old)}:</b> the variable’s name in the earlier release, in code style where the "
               "spelling differs.</li>" if renamed else "") +
            "<li><b>What changed:</b> <i>codes renumbered</i>, the same label has a different code; <i>code "
            "added</i> or <i>dropped</i>, a code in only one release; <i>kind of missing value changed</i>, a code "
            "that became missing or valid, or changed its kind of missing value; "
            + ("<i>data revised</i>, the publisher says it changed values in the data; " if revised else "")
            + "<i>new labels for N codes</i>, "
            "codes whose labels were reworded; <i>label</i>, the variable’s label; <i>nothing in the "
            "documentation</i>, the labels, codes, and (where given) who is included and the question are the same "
            "apart from case, spacing and markers like item numbers. That doesn’t mean the two releases measure "
            "the same thing.</li>"
            f"<li><b>How connected:</b> the basis for linking the variables across releases. <i>{esc(pub_short)} says "
            f"so</i>: {esc(pub_short)}’s documentation names them as one variable. <i>A rule</i>: a written rule, "
            f"such as “the same name”, applied the same way everywhere; not a statement by {esc(pub_short)}. "
            "<i>A judgment</i>: dated, with the reason on the variable’s page.</li>"
            "<li><b>Order:</b> by the kind of change, the kinds most likely to need recoding first: renumbered "
            "codes; codes added, dropped or reclassified; who is included; question wording; names; other changes; "
            "nothing. It isn’t a measure of how much the meaning changed.</li></ul>")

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

    def search_index(self):
        """One row per variable page: its latest name, label, releases and question text."""
        from .chains import names_text
        rows = []
        for lineage in self.lineages:
            chain = lineage.latest
            rel, tab, name = chain.last
            rec = self.records[chain.last]
            q = " ".join(q.get("text", "") for q in rec.get("questions") or [])
            names = ("; ".join(names_text(c, self.order) for c in lineage.chains)
                     if len(self.order) > 1 else rel)
            rows.append([name, rec.get("label") or "", (f"{tab}: " if tab else "") + names,
                         href(self.var_path(rel, tab, name)), " ".join(q.split())[:400]])
        self.write("search-index.js", "window.PDT_INDEX = " + json.dumps(rows, ensure_ascii=False) + ";\n")


# ---------------------------------------------------------------- helpers

def code_diff(old, new):
    """Code-by-code differences between two value lists, as HTML list items."""
    def key(v):
        return (isinstance(v["code"], str), str(v["code"]))
    a, b = {key(v): v for v in old}, {key(v): v for v in new}
    out = []
    for k in sorted(set(a) | set(b), key=lambda k: (k[0], natural_code(k[1]))):
        x, y = a.get(k), b.get(k)
        code = f"<code>{esc(k[1])}</code>"
        if x is None:
            out.append(f"added {code} {esc(y.get('label'))} <span class=\"origin\">{esc(y.get('kind'))}</span>")
        elif y is None:
            out.append(f"removed {code} {esc(x.get('label'))}")
        else:
            parts = []
            if x.get("label") != y.get("label"):
                parts.append(f"{esc(x.get('label'))} → {esc(y.get('label'))}")
            if x.get("kind") != y.get("kind") or x.get("missing_types") != y.get("missing_types"):
                kx = x.get("kind", "") + (f" ({', '.join(x['missing_types'])})" if x.get("missing_types") else "")
                ky = y.get("kind", "") + (f" ({', '.join(y['missing_types'])})" if y.get("missing_types") else "")
                parts.append(f"{esc(kx)} → {esc(ky)}")
            if parts:
                out.append(f"{code} " + "; ".join(parts))
    return out or ["order or other code fields changed"]


def natural_code(text):
    try:
        return (0, float(text), "")
    except ValueError:
        return (1, 0.0, text)


def differs_in(words):
    """"its documentation differs in question wording and code labels"."""
    words = list(words)
    return "its documentation differs in " + (", ".join(words[:-1]) + " and " + words[-1] if len(words) > 1 else words[0])


def availability_line(rec, all_waves, form_label="form"):
    """The agent view's wave summary, with the dataset's word for a form and room to wrap."""
    text = wave_summary(rec, all_waves)
    if form_label != "form":
        text = text.replace("form ", f"{form_label} ")
    return text.replace(",", ", ")


def md_inline(text):
    """Inline markdown, escaped: `code`, **bold**, *italic* and [text](url)."""
    out = esc(text)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![*\w])\*([^*\s][^*]*?)\*(?![*\w])", r"<em>\1</em>", out)
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', out)


ITEM = re.compile(r"( *)(?:([-*])|(\d+)\.)\s+(.*)")


def md_list(items):
    """[(indent, ordered, text)] as nested <ul>/<ol>: an item indented past its parent nests in it."""
    out, i = [], 0
    ordered = items[0][1]
    base = items[0][0]
    tag = "ol" if ordered else "ul"
    while i < len(items):
        indent, _, text = items[i]
        j = i + 1
        while j < len(items) and items[j][0] > base:
            j += 1
        inner = md_list(items[i + 1:j]) if j > i + 1 else ""
        out.append(f"<li>{md_inline(text)}{inner}</li>")
        i = j
    return f"<{tag}>" + "".join(out) + f"</{tag}>"


def md_blocks(text):
    """A hand-written markdown file as HTML: headings, nested lists, fenced code and paragraphs."""
    out, para, items, fence = [], [], [], None

    def flush():
        if para:
            out.append(f"<p>{md_inline(' '.join(para))}</p>")
            para.clear()
        if items:
            out.append(md_list(items))
            items.clear()

    for line in text.splitlines():
        if fence is not None:
            if line.strip().startswith("```"):
                out.append(f"<pre>{esc(chr(10).join(fence))}</pre>")
                fence = None
            else:
                fence.append(line)
            continue
        stripped = line.strip()
        if stripped.startswith("```"):
            flush()
            fence = []
        elif m := re.match(r"(#{1,6})\s+(.*)", stripped):
            flush()
            level = min(len(m.group(1)) + 2, 6)
            out.append(f"<h{level}>{md_inline(m.group(2))}</h{level}>")
        elif m := ITEM.match(line.expandtabs(4)):
            if para:
                flush()
            items.append((len(m.group(1)), m.group(3) is not None, m.group(4)))
        elif not stripped:
            flush()
        elif items and line.startswith((" ", "\t")):
            indent, ordered, prev = items[-1]
            items[-1] = (indent, ordered, prev + " " + stripped)
        else:
            if items:
                flush()
            para.append(stripped)
    if fence is not None:
        out.append(f"<pre>{esc(chr(10).join(fence))}</pre>")
    flush()
    return "\n".join(out)

def lower_first(text):
    """"Female respondents" -> "female respondents"; "NHIS Person" stays."""
    text = str(text or "")
    words = text.split()
    common = len(words) < 2 or not words[1][:1].isupper()
    return text[0].lower() + text[1:] if common and len(text) > 1 and text[0].isupper() and text[1].islower() else text


def file_text(label):
    """"the female respondents file", or "the vehicles in transport (VEHICLE data file)" when the label
    already says file."""
    return label if "file" in label.lower() else f"{label} file"


def autolink(text):
    """Escaped text with bare http(s) URLs as links."""
    return re.sub(r"(https?://[^\s)]+?)([.,;]?(?:\s|$))", r'<a href="\1">\1</a>\2', esc(text))


def same_text_for_shared_codes(labels, recs):
    """A code with several kinds (FARS INJ_SEV 9, "Unknown/Not Reported") is replaced only when every kind
    gets the same text, so the kinds it shares get the first one's text, and its other kinds are added."""
    out = dict(labels)
    for rec in recs:
        for v in rec.get("values") or []:
            ts = v.get("missing_types") or []
            if len(ts) > 1 and any(t in out for t in ts):
                text = next(out[t] for t in ts if t in out)
                for t in ts:
                    out[t] = text
    return out


def join_and(xs):
    """["a", "b", "c"] -> "a, b and c"."""
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def note_phrase(note):
    """A note as a phrase inside parentheses: "the ATUS final weight, 2006 method; -1 in 2020" from
    "The ATUS final weight, 2006 method; -1 in 2020."."""
    text = " ".join((note or "").split()).rstrip(".")
    first = text.split(" ", 1)[0]
    return (text[0].lower() + text[1:] if first in ("The", "A", "An", "This", "Its") else lower_first(text)) if text else ""


def decimal_example(divisor):
    """"2345 means 23.45" for two implied decimal places; "12345 means 12.345" for three."""
    places = len(str(divisor)) - 1
    stored = 2345 if places <= 2 else 12345
    return f"{stored} means {stored / divisor:,.{places}f}"


def minor_wording(a, b):
    """Two texts that differ by at most one word once case, punctuation and plural s are set aside
    ("All person's born before 2003" / "All persons born before 2003")."""
    from collections import Counter
    def words(t):
        return Counter(re.sub(r"(?<=[a-z])s$", "", w) for w in re.findall(r"[a-z0-9+]+", str(t or "").lower().replace("'", "")))
    wa, wb = words(a), words(b)
    diff = (wa - wb) + (wb - wa)
    return set(diff) <= {"age", "aged", "all", "the", "of", "who", "are", "is", "a", "an"}   # never "not", a number


def owned(pub_short, thing):
    """"NHTSA’s FARS", but "the ANES CDF" when the thing already starts with the publisher's name."""
    if thing.lower().startswith(pub_short.lower()):
        return "the " + esc(thing)
    return f"{esc(pub_short)}’s {esc(thing)}"


def correction_value(v):
    """A correction's original or corrected value in words: text as is; a list of waves ("1948, 1952, ...")
    rather than a Python list of dicts."""
    if isinstance(v, str) or v is None:
        return v or ""
    if isinstance(v, list):
        return "; ".join(correction_value(i) if isinstance(i, dict) and "code" in i else
                         ", ".join(str(x) for k, x in i.items() if k not in HIDDEN_KEYS) if isinstance(i, dict)
                         else str(i) for i in v)
    if isinstance(v, dict):
        if "code" in v:         # a value: "." Inapplicable, missing (inapplicable)
            kind = v.get("kind")
            types = ", ".join(v.get("missing_types") or [])
            return (f"{v['code']} {v.get('label') or ''}".strip()
                    + (f", missing ({types})" if kind == "missing" and types else f", {kind}" if kind and kind != "valid" else ""))
        return "; ".join(f"{k}: {correction_value(x)}" for k, x in v.items() if k not in HIDDEN_KEYS)
    return str(v)


HIDDEN_KEYS = {"origin", "author", "provenance"}    # who made a fact stays off the pages (Task 80, guideline 10)


def marker(confidences):
    """'confirmed' when the cited evidence supports every correction, else 'proposed' (pdt's reading)."""
    word = "confirmed" if confidences and all(c == "verified" for c in confidences) else "proposed"
    return f' <span class="corrected">{word}</span>'


def mark(applied, field):
    return marker([applied[field].get("confidence")]) if field in applied else ""


def dl(items):
    return "<dl>" + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in items) + "</dl>"


def signature_text(value):
    """yes_no → "yes or no"; thermometer → "thermometer scale"."""
    return value.replace("_", " or ") if "_" in value else f"{value} scale"


def columns_text(loc):
    """'976–982' (or '606') from a data_location; '' without one."""
    if not loc:
        return ""
    return str(loc["start"]) if loc["start"] == loc["end"] else f"{loc['start']}–{loc['end']}"


CORRECTED_FIELD = {"questions": "Question text", "label": "Label", "values": "Codes", "availability": "Years asked",
                   "universe": "Who is included", "description": "Description"}
STATUS = {True: "Confirmed", False: "Proposed"}


def table(headers, rows, numeric=False):
    cls = ' class="numeric"' if numeric else ""
    head = "".join(f"<th>{esc(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f'<div class="scroll"><table{cls}><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def build(root, out=None, toolkit_url=None, repo_url=None):
    """Write docs/ for the dataset repo at root. Returns the manifest.

    toolkit_url: the toolkit linked from About (default pdt.vocab.TOOLKIT_URL). repo_url: this
    repository's URL, for citing it and reporting errors (default: its git remote, if any)."""
    root = Path(root)
    return Site(root, Path(out) if out else root / DIRECTORY, toolkit_url, repo_url).build()


def is_current(root):
    """True if docs/ was generated by this library version from the current inputs."""
    path = Path(root) / DIRECTORY / "manifest.json"
    if not path.exists():
        return False
    m = json.loads(path.read_text())
    return (m.get("pdt_version") == __version__ and m.get("inputs_sha256") == inputs_hash(root)
            and m.get("generator_sha256") == generator_hash())


SEARCH_JS = """
(function () {
  var q = document.getElementById('q'), hits = document.getElementById('hits');
  var index = window.PDT_INDEX || [];
  function show() {
    var s = q.value.trim().toLowerCase();
    hits.innerHTML = '';
    if (!s) return;
    var exact = [], name = [], other = [];
    index.forEach(function (r) {
      var n = r[0].toLowerCase();
      if (n === s) exact.push(r);
      else if (n.indexOf(s) === 0) name.push(r);
      else if ((r[1] + ' ' + r[4]).toLowerCase().indexOf(s) >= 0) other.push(r);
    });
    exact.concat(name, other).slice(0, 50).forEach(function (r) {
      var li = document.createElement('li'), a = document.createElement('a');
      a.href = r[3]; a.textContent = r[0];
      li.appendChild(a);
      li.appendChild(document.createTextNode(' — ' + r[1] + ' (' + r[2] + ')'));
      hits.appendChild(li);
    });
  }
  q.addEventListener('input', show);
  q.addEventListener('keydown', function (e) {
    var first = hits.querySelector('a');
    if (e.key === 'Enter' && first) location.href = first.href;
  });
})();
"""

STYLE = """:root {
  --bg: #ffffff; --fg: #1d1d1f; --muted: #5f6368; --line: #dadce0; --accent: #1a5fb4;
  --head: #f3f4f6; --warn-bg: #fff4d6; --warn-fg: #7a4d00; --missing: #8a3b12;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #17181a; --fg: #e8e8ea; --muted: #a0a4ab; --line: #3a3d42; --accent: #8ab4f8;
    --head: #222428; --warn-bg: #3d2f0d; --warn-fg: #f5d68a; --missing: #f2a37b;
  }
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--fg);
  font: 16px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; }
nav, main, footer { max-width: 960px; margin: 0 auto; padding: 0 16px; }
nav .pages { float: right; }
.notice { margin: 0 0 8px; color: var(--fg); }
.notice-box { background: var(--warn-bg); color: var(--warn-fg); padding: 10px 14px; border-radius: 6px; }
ul.toc { columns: 2; }
@media (max-width: 600px) { nav .pages { float: none; display: block; } ul.toc { columns: 1; } }
nav { padding-top: 16px; color: var(--muted); font-size: 14px; }
footer { padding: 32px 16px; color: var(--muted); font-size: 13px; }
a { color: var(--accent); }
a, code { overflow-wrap: anywhere; }
h1 { font-size: 28px; margin: 12px 0 4px; word-break: break-word; }
ul.starts li { margin-bottom: 6px; }
ul.starts input { display: block; margin-top: 6px; }
h2 { font-size: 20px; margin: 28px 0 8px; border-bottom: 1px solid var(--line); padding-bottom: 4px; }
h3 { font-size: 16px; margin: 16px 0 4px; }
.label { font-size: 18px; color: var(--muted); margin-top: 0; }
.text { white-space: pre-wrap; background: var(--head); padding: 8px 12px; border-radius: 6px; }
dl { display: grid; grid-template-columns: max-content 1fr; gap: 4px 16px; }
dt { color: var(--muted); }
dd { margin: 0; min-width: 0; overflow-wrap: anywhere; }
.scroll { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; font-size: 14px; }
th, td { text-align: left; padding: 4px 8px; border-bottom: 1px solid var(--line); vertical-align: top; }
th { background: var(--head); position: sticky; top: 0; }
table.numeric td + td, table.numeric th + th { text-align: right; font-variant-numeric: tabular-nums; }
@media (max-width: 600px) {
  dl { grid-template-columns: 1fr; gap: 0; }
  dt { margin-top: 8px; }
}
code { font-size: 90%; }
.origin { color: var(--muted); font-size: 13px; }
.gap { white-space: nowrap; }
.num { font-variant-numeric: tabular-nums; }
ul.diff { margin: 0; padding-left: 18px; }
blockquote { margin: 4px 0 8px; padding: 4px 10px; border-left: 3px solid var(--line);
  color: var(--muted); white-space: pre-wrap; }
.corrected { background: var(--warn-bg); color: var(--warn-fg); font-size: 12px; padding: 1px 6px;
  border-radius: 4px; }
.kind-missing { color: var(--missing); }
.kind-unresolved { color: var(--warn-fg); background: var(--warn-bg); padding: 0 4px; }
.correction { border-left: 3px solid var(--warn-fg); padding-left: 12px; margin: 12px 0; }
input[type=search] { width: 100%; font-size: 16px; padding: 8px 10px; border: 1px solid var(--line);
  border-radius: 6px; background: var(--bg); color: var(--fg); }
#hits { padding-left: 20px; }
pre { overflow-x: auto; background: var(--head); padding: 8px; }
"""
