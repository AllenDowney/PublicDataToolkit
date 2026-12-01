"""What changed between two adjacent releases. Part of the Site class (pdt.site), split out (Task 82)."""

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


class SiteChangesPages:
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
