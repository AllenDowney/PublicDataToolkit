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

from .sitecommon import *  # noqa: F401,F403
from .site_home import SiteHomePages
from .site_about import SiteAboutPages
from .site_using import SiteUsingPages
from .site_release import SiteReleasePages
from .site_variable import SiteVariablePages
from .site_changes import SiteChangesPages


class Site(SiteHomePages, SiteAboutPages, SiteUsingPages, SiteReleasePages, SiteVariablePages, SiteChangesPages):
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
