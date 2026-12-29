"""Writes round3_outside_subject.ipynb: rank the variables outside the Religion
subject with embeddings and with BM25, side by side. Run: python make_round3.py,
then execute the notebook."""

import nbformat as nbf

cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip()))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip()))


md("""
# Round 3: searching outside the Religion subject

The Religion subject finds 205 of the 242 religion hits in the eval's key. The other 37 are elsewhere. Here we rank only the variables outside the subject, with embeddings (bge-small, template C) and with BM25 on the same text, and read what comes up.

Marks: `H` a hit in the religion key, `n` a neutral item, blank for neither.
""")

code("""
import re
import numpy as np
import pandas as pd
import yaml

import gssembed as ge

pd.set_option("display.max_rows", 200)
pd.set_option("display.max_colwidth", 45)
pd.set_option("display.width", 200)

recs = ge.load_records()
subjects, batteries, groups = ge.load_groups()
names = [r["name"] for r in recs]
labels = [r.get("label") or "" for r in recs]
texts = ge.render_all(recs, "C", subjects, batteries, groups)
MODEL = "BAAI/bge-small-en-v1.5"
V = ge.embed_cached(texts, MODEL, f"C-v{ge.TEMPLATE_VERSION}")

key = yaml.safe_load(open(ge.HERE.parents[1] / "eval/keys/full/gss_religion.yaml"))
status = {i["name"].lower(): i["status"] for i in key["items"] if i["dataset"] == "gss"}
mark = {"hit": "H", "neutral": "n"}

outside = np.array(["Religion" not in subjects.get(n, []) for n in names])
out_idx = np.flatnonzero(outside)
out_hits = [i for i in out_idx if status.get(names[i].lower()) == "hit"]
print(f"{outside.sum()} variables outside the Religion subject; {len(out_hits)} of them are hits")
""")

md("""
## BM25

`rank_bm25`'s Okapi BM25 with its defaults, over the same template C text, tokenized as lowercase runs of letters and digits.
""")

code("""
from rank_bm25 import BM25Okapi


def tokens(t):
    return re.findall(r"[a-z0-9]+", t.lower())


bm25 = BM25Okapi([tokens(t) for t in texts])
""")

code("""
QUERIES = ["religious beliefs and practices",
           "belief in God, the Bible and the afterlife"]


def rank_outside(scores):
    order = out_idx[np.argsort(-scores[out_idx], kind="stable")]
    return order


rankings = {}
for q in QUERIES:
    emb = V @ ge.embed_query(q, MODEL)
    bm = bm25.get_scores(tokens(q))
    rankings[q] = {"embeddings": rank_outside(emb), "BM25": rank_outside(bm)}
""")

md("""
## How many of the 37 come early?
""")

code("""
KS = [25, 50, 100, 200, 500]
hitset = set(out_hits)
rows = []
for q in QUERIES:
    for method, order in rankings[q].items():
        rows.append({"query": q, "method": method,
                     **{f"top {k}": len(hitset & set(order[:k])) for k in KS}})
pd.DataFrame(rows).set_index(["query", "method"])
""")

md("""
## The top 100, side by side
""")

code("""
def side_by_side(q, k=100):
    e, b = rankings[q]["embeddings"][:k], rankings[q]["BM25"][:k]
    def col(i):
        return f"{mark.get(status.get(names[i].lower()), ' ')} {names[i]}: {labels[i]}"
    return pd.DataFrame({"embeddings": [col(i) for i in e], "BM25": [col(i) for i in b]},
                        index=range(1, k + 1))


side_by_side(QUERIES[0])
""")

code("""
side_by_side(QUERIES[1])
""")

md("""
## Where each of the 37 lands

Rank among the variables outside the subject, for each query and method (1 is first).
""")

code("""
rows = []
for i in out_hits:
    row = {"name": names[i], "label": labels[i][:50], "subjects": ", ".join(subjects.get(names[i], []))[:40]}
    for q in QUERIES:
        for method, order in rankings[q].items():
            pos = {j: r for r, j in enumerate(order, 1)}
            row[f"{method}, q{QUERIES.index(q) + 1}"] = pos[i]
    rows.append(row)
where = pd.DataFrame(rows).set_index("name")
where.sort_values("embeddings, q1")
""")

md("""
## What one method has in its top 100 and the other doesn't

Only marked items (hits and neutrals), for the first query.
""")

code("""
q = QUERIES[0]
e = set(rankings[q]["embeddings"][:100])
b = set(rankings[q]["BM25"][:100])
for title, s in [("embeddings only", e - b), ("BM25 only", b - e)]:
    marked = sorted((status.get(names[i].lower()), names[i], labels[i]) for i in s if names[i].lower() in status)
    print(f"\\n{title}: {len(s)} items, {len(marked)} marked")
    for st, n, lab in marked:
        print(f"  {mark[st]} {n}: {lab}")
""")

md("""
## BM25 with stemming and stopwords

The BM25 above has no stemming, so "religious" doesn't match "religion", and common words like "the" count. Here the same BM25 with the Snowball English stemmer and scikit-learn's English stopword list, applied to both the texts and the queries.
""")

code("""
import snowballstemmer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

stem = snowballstemmer.stemmer("english").stemWord


def stemmed_tokens(t):
    return [stem(w) for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in ENGLISH_STOP_WORDS]


print(stemmed_tokens(QUERIES[0]), stemmed_tokens(QUERIES[1]))
bm25s = BM25Okapi([stemmed_tokens(t) for t in texts])
for q in QUERIES:
    rankings[q]["BM25 stemmed"] = rank_outside(bm25s.get_scores(stemmed_tokens(q)))

rows = []
for q in QUERIES:
    for method, order in rankings[q].items():
        rows.append({"query": q, "method": method,
                     **{f"top {k}": len(hitset & set(order[:k])) for k in KS}})
pd.DataFrame(rows).set_index(["query", "method"])
""")

code("""
def side_by_side2(q, k=100):
    e, b = rankings[q]["embeddings"][:k], rankings[q]["BM25 stemmed"][:k]
    def col(i):
        return f"{mark.get(status.get(names[i].lower()), ' ')} {names[i]}: {labels[i]}"
    return pd.DataFrame({"embeddings": [col(i) for i in e], "BM25 stemmed": [col(i) for i in b]},
                        index=range(1, k + 1))


side_by_side2(QUERIES[0])
""")

code("""
side_by_side2(QUERIES[1])
""")

code("""
rows = []
for i in out_hits:
    row = {"name": names[i], "label": labels[i][:50]}
    for q in QUERIES:
        for method in ["embeddings", "BM25 stemmed"]:
            pos = {j: r for r, j in enumerate(rankings[q][method], 1)}
            row[f"{method}, q{QUERIES.index(q) + 1}"] = pos[i]
    rows.append(row)
pd.DataFrame(rows).set_index("name").sort_values("embeddings, q1")
""")

code("""
for q in QUERIES:
    e = set(rankings[q]["embeddings"][:100])
    b = set(rankings[q]["BM25 stemmed"][:100])
    print(f"\\n=== {q!r}: top-100 overlap {len(e & b)}")
    for title, s in [("embeddings only", e - b), ("BM25 stemmed only", b - e)]:
        marked = sorted((status.get(names[i].lower()), names[i], labels[i]) for i in s if names[i].lower() in status)
        print(f"{title}: {len(s)} items, {sum(m[0] == 'hit' for m in marked)} hits, "
              f"{sum(m[0] == 'neutral' for m in marked)} neutral")
        for st, n, lab in marked:
            if st == "hit":
                print(f"   H {n}: {lab}")
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "round3_outside_subject.ipynb")
print(f"wrote round3_outside_subject.ipynb, {len(cells)} cells")
