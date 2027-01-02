"""Helpers shared by the site's modules (pdt.site and its page modules): escaping, file names,
links, tables and the small text functions the pages share. Split from site.py (Task 82).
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

# roles left unconnected across releases on purpose: listed apart from the variables a link could join
UNLINKED_ROLES = ("identifier", "weight", "design")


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
    """A sort key: numbers by value, then text. Codes with the same value ("1" and "1 ") sort by their text,
    so the order doesn't depend on set order (pdt-yrbss: raceeth and Q4 pages changed from run to run)."""
    try:
        return (0, float(text), text)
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


def release_file(rel, label):
    """"the 2022 female respondents file"; a label that already starts with "the 2024 ..." (CES) as it is."""
    text = file_text(lower_first(label))
    return text if text.startswith(f"the {rel} ") else f"the {rel} {text}"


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
