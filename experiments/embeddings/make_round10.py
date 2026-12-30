"""Writes round10_cross_survey.ipynb: GSS against the ANES cumulative data file. Run:
python make_round10.py, then execute the notebook (pdt-embed env; needs pdt-anes-cdf's
data/raw codebook)."""

import nbformat as nbf

cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip()))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip()))


md("""
# Round 10: GSS against ANES

Can embeddings find the same question in two surveys from different publishers? The ANES Time Series Cumulative Data File (CDF) and the GSS overlap on politics, race, abortion and religion, with different conventions and wording.

pdt-anes-cdf holds records for a slice of 39 CDF variables, so for the whole CDF (about 1,000 variables) we parse its codebook here with pdt-anes-cdf's own parser (`build/build_slice.py`), and build the same text as template C: the codebook's title, the question text (all its wordings), and the labels of the valid codes. The GSS side is template C too, without the module line, so the two sides are built alike. Both are embedded as documents (bge-small, no query prefix), and a pair's score is the cosine similarity.

Fixed before computing any similarity:

- For the 33 slice variables with question text, the GSS counterparts we expect (`EXPECTED` below, written from the GSS names and labels), and for 15 of them, that the GSS has none. We look at the rank of the expected counterpart among all 6,943 GSS variables, and the top five.
- Whether the best similarity separates the items that have a counterpart from those that don't.
- For the whole CDF: the distribution of each variable's best GSS similarity, and ten random examples from each band of it.
- A check, labeled as one: the ANES text used as a query (with the query prefix) instead of as a document.
""")

code("""
import importlib.util
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import gssembed as ge

ANES = Path.home() / "pdt-anes-cdf"
spec = importlib.util.spec_from_file_location("build_slice", ANES / "build" / "build_slice.py")
bs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bs)

raw = (ANES / "data" / "raw" / "anes_cdf_codebook_20260205.html").read_text(encoding="utf-8", errors="replace")
titles = {m.group(1): bs.unwrap(bs.html_to_text(m.group(2))) for m in bs.VAR_HEADER_RE.finditer(raw)}
sections = bs.parse_codebook(ANES / "data" / "raw" / "anes_cdf_codebook_20260205.html")


def anes_text(name):
    s = sections[name]
    parts = [titles.get(name, "")]
    q = " ".join(x["text"] for x in bs.parse_questions(s.get("question", "")))
    parts.append(q)
    valid = [lab for tok, lab in bs.parse_codes(s.get("valid", "")) if not re.search(r"\\d\\s*-\\s*-?\\d", tok.lstrip("-")) and lab]
    if valid:
        parts.append("Answers: " + "; ".join(valid))
    return "\\n".join(p for p in parts if p), bool(q)


anes = {n: anes_text(n) for n in sections}
anes_names = [n for n, (t, has_q) in anes.items() if has_q]
anes_texts = [anes[n][0] for n in anes_names]
print(len(sections), "CDF variables in the codebook;", len(anes_names), "with question text")
print(anes_texts[anes_names.index("VCF0301")][:600])
""")

code("""
MODEL = "BAAI/bge-small-en-v1.5"
recs = ge.load_records()
subjects, batteries, groups = ge.load_groups()
gnames = [r["name"] for r in recs]
glabel = {r["name"]: r.get("label", "") for r in recs}
G = ge.embed_cached(ge.render_all(recs, "C", subjects, batteries, groups), MODEL, f"C-v{ge.TEMPLATE_VERSION}")
A = ge.embed_cached(anes_texts, MODEL, f"anes-cdf-C-v{ge.TEMPLATE_VERSION}")
S = A @ G.T                                   # ANES x GSS, documents both sides
print(S.shape)
ge.truncation_report(anes_texts, MODEL)
""")

md("""
## The slice: expected counterparts

`EXPECTED` maps an ANES variable to the GSS names that would count as its counterpart; any one of them counts. An empty list means we expect none. The "close to" items (`closeblk`, `closewht`) are a different question from a thermometer, so the Blacks and Whites thermometers are listed as having none.
""")

code("""
EXPECTED = {
    "VCF0101": ["age"], "VCF0104": ["sex"],
    "VCF0201": [], "VCF0202": [], "VCF0206": [], "VCF0207": [],
    "VCF0211": ["libtemp"], "VCF0212": ["contemp"], "VCF0218": [], "VCF0224": [], "VCF0230": [], "VCF0232": [],
    "VCF0803": ["polviews"], "VCF0301": ["partyid"], "VCF0830": ["helpblk"], "VCF0806": ["helpsick"],
    "VCF0837": ["abany"], "VCF0838": ["abany"],
    "VCF0876": [], "VCF0876a": [], "VCF0877": [], "VCF0877a": [], "VCF0878": [],
    "VCF9236": ["cappun"], "VCF9237": ["capfirm"],
    "VCF0702": [n for n in gnames if re.fullmatch(r"vote\\d\\d", n)],
    "VCF0704": [n for n in gnames if re.fullmatch(r"pres\\d\\d", n)],
    "VCF0713": [], "VCF0847": [],
    "VCF0128": ["relig"], "VCF0130": ["attend"], "VCF0846": ["religimp"],
    "VCF0850": ["bible", "biblev", "biblenv", "bibley", "bible1"],
}
missing = [n for n in EXPECTED if n not in anes_names]
print("not in the CDF text set:", missing)


def ranks_row(s):
    r = np.empty(len(s), int)
    r[np.argsort(-s)] = np.arange(1, len(s) + 1)
    return r


qA = {n: ge.embed_query(anes[n][0], MODEL) for n in EXPECTED if n in anes_names}
rows = []
for n, exp in EXPECTED.items():
    if n not in anes_names:
        continue
    s = S[anes_names.index(n)]
    r = ranks_row(s)
    rq = ranks_row(G @ qA[n])
    top = np.argsort(-s)[:5]
    best = min(exp, key=lambda e: r[gnames.index(e)]) if exp else None
    rows.append({"anes": n, "title": titles[n][:40], "expected": best or "-",
                 "rank": r[gnames.index(best)] if best else None,
                 "sim": round(float(s[gnames.index(best)]), 3) if best else None,
                 "rank as query": rq[gnames.index(best)] if best else None,
                 "top sim": round(float(s[top[0]]), 3),
                 "top 5": ", ".join(f"{gnames[i]} {s[i]:.2f}" for i in top)})
slice_df = pd.DataFrame(rows)
pd.set_option("display.max_colwidth", 120, "display.width", 250)
slice_df
""")

md("## Does the best similarity say whether there is a counterpart?")

code("""
has = slice_df["expected"] != "-"
print(slice_df.groupby(has)["top sim"].describe().rename(index={True: "expected one", False: "expected none"}))
""")

md("""
## The whole CDF

Each CDF variable's best GSS match, its similarity, and ten random examples (fixed seed) from each band.
""")

code("""
best = S.argmax(axis=1)
bsim = S.max(axis=1)
print(pd.Series(bsim).describe(percentiles=[.1, .25, .5, .75, .9]).round(3))
bands = [(0.90, 1.01), (0.85, 0.90), (0.80, 0.85), (0.75, 0.80), (0.0, 0.75)]
rng = np.random.default_rng(10)
for lo, hi in bands:
    idx = np.where((bsim >= lo) & (bsim < hi))[0]
    print(f"\\n## {lo:.2f} to {min(hi, 1):.2f}: {len(idx)} variables")
    for i in rng.choice(idx, size=min(10, len(idx)), replace=False):
        g = gnames[best[i]]
        print(f"  {bsim[i]:.3f}  {anes_names[i]:<9} {titles[anes_names[i]][:48]:<48} -> {g:<10} {glabel[g][:45]}")
""")

md("""
## Mutual best matches

Pairs where each is the other's best match across the two surveys, a stricter test than a best match one way.
""")

code("""
gbest = S.argmax(axis=0)                      # each GSS variable's best ANES match
mutual = [i for i in range(len(anes_names)) if gbest[best[i]] == i]
print(len(mutual), "of", len(anes_names), "CDF variables have a mutual best match")
ms = sorted(mutual, key=lambda i: -bsim[i])
for i in ms[::max(1, len(ms) // 40)]:
    g = gnames[best[i]]
    print(f"  {bsim[i]:.3f}  {anes_names[i]:<9} {titles[anes_names[i]][:48]:<48} <-> {g:<10} {glabel[g][:45]}")
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "round10_cross_survey.ipynb")
print(f"wrote round10_cross_survey.ipynb, {len(cells)} cells")
