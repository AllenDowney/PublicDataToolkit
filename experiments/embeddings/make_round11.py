"""Writes round11_cheap_checks.ipynb: two checks left over from rounds 6 and 7. Run:
python make_round11.py, then execute the notebook (pdt-embed env)."""

import nbformat as nbf

cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip()))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip()))


md("""
# Round 11: two checks

Both use bge-small and template C, as rounds 6 and 7 did, so the numbers compare with theirs.

1. Combining queries. Round 6 scored a variable by its highest similarity to any of several queries, so an item close to one query competes with items closer to another. Here a variable's score is instead its best rank under any one query: the top item of each query, then the second of each, and so on (ties broken by the highest similarity). That's roughly what the agents in round 8 did, reading each query's results separately. Measured as in round 6: recall at 100, 200 and 500 and the median rank of the key's hits, plus the five items round 6 lost (`ancestrs`, `mditate1`, `nirvana`, `readword`, `churhsch`).

2. Subject suggestions without near-duplicates. Round 7 hid a tagged variable's subjects and let its ten nearest neighbours vote, leaving out battery siblings; the top suggestion was right 95% of the time above 80% of the votes. Versions and slots of the same question share subjects, so they probably inflate that. Here we also leave out the variable's family: the members of its round-7 group (pairs at 0.94 or more outside a battery, connected), of its `variants` group in pdt-gss, and the names that share its stem (round 7's rule: one name starts with the other after trailing digits are dropped). Same bands as round 7.

Both definitions were fixed before computing either.
""")

code("""
import re
from collections import Counter, defaultdict

import numpy as np
import pandas as pd
import yaml

import gssembed as ge

recs = ge.load_records()
subjects, batteries, groups = ge.load_groups()
names = [r["name"] for r in recs]
N = len(names)
MODEL = "BAAI/bge-small-en-v1.5"
V = ge.embed_cached(ge.render_all(recs, "C", subjects, batteries, groups), MODEL, f"C-v{ge.TEMPLATE_VERSION}")
PDT = ge.HERE.parents[1]
""")

md("## 1. Combining queries")

code("""
Q = yaml.safe_load(open("round6_queries.yaml"))


def load_key(path):
    k = yaml.safe_load(open(path))
    return {i["name"].lower(): i["status"] for i in k["items"] if i["dataset"] == "gss"}


KEYS = {"religion": load_key(PDT / "eval/keys/full/gss_religion.yaml"),
        "mental health": load_key(PDT / "eval/keys/gss_mental_health_full.yaml")}
hits = {t: np.array([KEYS[t].get(nm.lower()) == "hit" for nm in names]) for t in KEYS}
sims = {t: {q: V @ ge.embed_query(q, MODEL) for q in [Q[t]["general"]] + Q[t]["specific"]} for t in KEYS}


def ranks(s):
    r = np.empty(len(s), int)
    r[np.argsort(-s)] = np.arange(1, len(s) + 1)
    return r


def queries(t, which):
    return {"specific": Q[t]["specific"], "specific + general": Q[t]["specific"] + [Q[t]["general"]]}[which]


def final_ranks(t, which, how):
    M = np.array([sims[t][q] for q in queries(t, which)])
    best = M.max(axis=0)
    if how == "highest similarity":
        return ranks(best)
    best_rank = np.array([ranks(row) for row in M]).min(axis=0)
    order = np.lexsort((-best, best_rank))          # by best rank, then by similarity
    r = np.empty(N, int)
    r[order] = np.arange(1, N + 1)
    return r


HOWS = ["highest similarity", "best rank"]
R = {(t, w, h): final_ranks(t, w, h) for t in KEYS for w in ["specific", "specific + general"] for h in HOWS}
rows = []
for (t, w, h), r in R.items():
    hh = hits[t]
    rows.append([t, w, h] + [round((r[hh] <= k).mean(), 2) for k in (100, 200, 500)] + [int(np.median(r[hh]))])
pd.DataFrame(rows, columns=["topic", "queries", "score", "R@100", "R@200", "R@500", "median rank"])
""")

code("""
LOST = ["ancestrs", "mditate1", "nirvana", "readword", "churhsch"]
pd.DataFrame({f"{w} / {h}": [R[("religion", w, h)][names.index(n)] for n in LOST]
              for w in ["specific", "specific + general"] for h in HOWS}, index=LOST)
""")

md("""
The hits that move most between the two scores (specific queries), each way.
""")

code("""
for t in KEYS:
    idx = np.where(hits[t])[0]
    a, b = R[(t, "specific", "highest similarity")][idx], R[(t, "specific", "best rank")][idx]
    df = pd.DataFrame({"name": [names[i] for i in idx], "highest similarity": a, "best rank": b, "change": b - a})
    print(f"## {t}")
    print(df.sort_values("change").head(8).to_string(index=False))
    print(df.sort_values("change").tail(8).to_string(index=False))
    print()
""")

md("## 2. Subject suggestions without near-duplicates")

code("""
SUB = [set(subjects.get(nm, [])) - {"Split Ballots"} for nm in names]
BAT = [set(batteries.get(nm, [])) for nm in names]
S = V @ V.T
np.fill_diagonal(S, -1)
pos = {n: i for i, n in enumerate(names)}

# round 7's groups: pairs at 0.94 or more outside a battery, connected
parent = list(range(N))


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


iu, ju = np.where(np.triu(S, 1) >= 0.94)
for i, j in zip(iu, ju):
    if not (BAT[i] & BAT[j]):
        parent[find(i)] = find(j)
group7 = [find(i) for i in range(N)]

variants = {}
for g in groups:
    if g["kind"] == "variants":
        for m in g["members"]:
            variants[m["name"]] = g["id"]


def stem(nm):
    return re.sub(r"\\d+$", "", nm)


STEM = [stem(n) for n in names]


def same_family(i, j):
    if group7[i] == group7[j]:
        return True
    if names[i] in variants and variants.get(names[j]) == variants[names[i]]:
        return True
    a, b = STEM[i], STEM[j]
    return len(min(a, b, key=len)) >= 3 and (a.startswith(b) or b.startswith(a))


def suggest(i, leave_out_family, k=10):
    votes, total, used = Counter(), 0.0, 0
    for j in np.argsort(-S[i]):
        if BAT[i] & BAT[j] or (leave_out_family and same_family(i, j)):
            continue
        for s in SUB[j]:
            votes[s] += S[i, j]
        total += S[i, j]
        used += 1
        if used == k:
            break
    if not votes:
        return None, 0.0
    s, v = votes.most_common(1)[0]
    return s, v / total


tagged = [i for i in range(N) if SUB[i]]
out = []
for label, fam in [("battery left out (round 7)", False), ("battery and family left out", True)]:
    c = pd.DataFrame([(i, *suggest(i, fam)) for i in tagged], columns=["i", "top", "share"])
    c["right"] = [t in SUB[i] for i, t in zip(c.i, c.top)]
    c["band"] = pd.cut(c.share, [0, 0.2, 0.4, 0.6, 0.8, 1.0])
    g = c.groupby("band", observed=True).right.agg(["count", "mean"]).round(2)
    g.columns = pd.MultiIndex.from_product([[label], ["count", "right"]])
    out.append(g)
    print(label, "- right overall:", round(c.right.mean(), 3))
pd.concat(out, axis=1)
""")

code("""
n_fam = [sum(same_family(i, j) for j in np.argsort(-S[i])[:10]) for i in tagged]
print("tagged variables with at least one family member among their ten nearest:",
      sum(x > 0 for x in n_fam), "of", len(tagged))
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "round11_cheap_checks.ipynb")
print(f"wrote round11_cheap_checks.ipynb, {len(cells)} cells")
