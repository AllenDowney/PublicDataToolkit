"""Writes round7_versions_orphans.ipynb: near-duplicate pairs as candidate versions of a
question, and subjects suggested for untagged variables from their neighbours. Run:
python make_round7.py, then execute the notebook."""

import nbformat as nbf

cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip()))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip()))


md("""
# Round 7: versions and orphans

Two uses that came out of round 5 (bge-small, template C, raw vectors).

1. Versions. The nearest neighbours of many variables are other versions of the same question (ballot versions, web-grid versions, versions with and without a volunteered answer). How many near-duplicate pairs are there, and at what similarity do they stop being versions? pdt-gss has no record of versions within a release to check against, so we read samples.
2. Orphans. 1,288 variables have no publisher subject. Their neighbours' subjects might suggest one. To see how often such a suggestion is right, we first try it on tagged variables, with their own subjects hidden and their battery siblings left out of the neighbours.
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
labels = [r.get("label", "") for r in recs]
texts = ge.render_all(recs, "C", subjects, batteries, groups)
MODEL = "BAAI/bge-small-en-v1.5"
V = ge.embed_cached(texts, MODEL, f"C-v{ge.TEMPLATE_VERSION}")
N = len(names)
SUB = [set(subjects.get(nm, [])) - {"Split Ballots"} for nm in names]
BAT = [set(batteries.get(nm, [])) for nm in names]
waves = [sorted({a["wave"] for a in r.get("availability", []) if "wave" in a}) for r in recs]


def yrs(i):
    w = waves[i]
    return f"{w[0]}-{w[-1]}" if w else "?"


S = V @ V.T
np.fill_diagonal(S, -1)
""")

md("""
## Versions: near-duplicate pairs

All pairs with similarity 0.90 or more, by band. For each pair: whether the two share a battery (`B`), whether their names share a stem (one name starts with the other, after dropping trailing digits), and their years.
""")

code("""
iu, ju = np.where(np.triu(S, 1) >= 0.90)
pairs = pd.DataFrame({"i": iu, "j": ju, "sim": S[iu, ju]})


def stem(nm):
    return re.sub(r"\\d+$", "", nm)


def name_rel(i, j):
    a, b = stem(names[i]), stem(names[j])
    return len(min(a, b, key=len)) >= 3 and (a.startswith(b) or b.startswith(a))


pairs["battery"] = [bool(BAT[i] & BAT[j]) for i, j in zip(pairs.i, pairs.j)]
pairs["name"] = [name_rel(i, j) for i, j in zip(pairs.i, pairs.j)]
BANDS = [(0.98, 1.01), (0.96, 0.98), (0.94, 0.96), (0.92, 0.94), (0.90, 0.92)]
rows = []
for lo, hi in BANDS:
    p = pairs[(pairs.sim >= lo) & (pairs.sim < hi)]
    rows.append([f"{lo:.2f}-{min(hi, 1):.2f}", len(p), round(p.battery.mean(), 2), round(p.name.mean(), 2)])
pd.DataFrame(rows, columns=["similarity", "pairs", "share in same battery", "share with name stem"])
""")

md("""
Samples of pairs that don't share a battery, 12 per band, to read: are they versions of one question?
""")

code("""
rng = np.random.default_rng(7)
for lo, hi in BANDS:
    p = pairs[(pairs.sim >= lo) & (pairs.sim < hi) & ~pairs.battery]
    print(f"### {lo:.2f} to {min(hi, 1):.2f}: {len(p)} pairs outside a shared battery")
    for _, row in p.sample(min(12, len(p)), random_state=7).iterrows():
        i, j = int(row.i), int(row.j)
        flag = "N" if row.name else " "
        print(f"  {row.sim:.3f} {flag} {names[i]:<12} {yrs(i):<10} {labels[i][:40]:<40} | "
              f"{names[j]:<12} {yrs(j):<10} {labels[j][:40]}")
    print()
""")

md("""
Groups: connect every pair at 0.94 or more that doesn't share a battery, and look at the sizes of the connected groups and some examples.
""")

code("""
def components(edges, n):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        parent[find(a)] = find(b)
    comp = defaultdict(list)
    for x in range(n):
        comp[find(x)].append(x)
    return [c for c in comp.values() if len(c) > 1]


p = pairs[(pairs.sim >= 0.94) & ~pairs.battery]
comps = components(zip(p.i, p.j), N)
sizes = Counter(len(c) for c in comps)
print(len(comps), "groups covering", sum(len(c) for c in comps), "variables; sizes:",
      sorted(sizes.items()))
for c in sorted(comps, key=len, reverse=True)[:6] + list(rng.choice(np.array(comps, dtype=object), 10)):
    print(f"  [{len(c)}] " + "; ".join(f"{names[i]} ({labels[i][:30]})" for i in c[:6]))
""")

md("""
## Orphans: subjects from neighbours

A variable's suggested subjects are the subjects of its ten nearest neighbours, each vote weighted by similarity, leaving out neighbours in the same battery. The share is the top subject's fraction of the votes. "Split Ballots" isn't a topic, so it's dropped.

First, the check on tagged variables: hide each one's subjects and see whether the top suggestion is one of them.
""")

code("""
def suggest(i, k=10):
    order = np.argsort(-S[i])
    votes, total, used = Counter(), 0.0, 0
    for j in order:
        if BAT[i] & BAT[j]:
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
check = pd.DataFrame([(i, *suggest(i)) for i in tagged], columns=["i", "top", "share"])
check["right"] = [t in SUB[i] for i, t in zip(check.i, check.top)]
check["band"] = pd.cut(check.share, [0, 0.2, 0.4, 0.6, 0.8, 1.0])
check.groupby("band", observed=True).right.agg(["count", "mean"]).round(2)
""")

md("""
Now the 1,288 variables with no subject: the distribution of their top share, the subjects suggested most often, and a sample to read.
""")

code("""
orph = [i for i in range(N) if not SUB[i]]
sug = pd.DataFrame([(i, names[i], labels[i][:55], *suggest(i)) for i in orph],
                   columns=["i", "name", "label", "top", "share"])
print(len(sug), "variables without a subject")
print(pd.cut(sug.share, [0, 0.2, 0.4, 0.6, 0.8, 1.0]).value_counts().sort_index())
print()
print(sug[sug.share >= 0.6].top.value_counts().head(20))
""")

code("""
pd.set_option("display.width", 200)
print(sug.sample(30, random_state=3).sort_values("share", ascending=False)
      [["name", "label", "top", "share"]].round(2).to_string(index=False))
""")

md("""
## Orphans that are topic hits

The religion and mental-health hits that have no subject: what does this suggest for them? A suggestion of Religion or Mental Health would bring them within reach of a subject-style filter (labeled `approximate`).
""")

code("""
PDT = ge.HERE.parents[1]


def key_hits(path):
    k = yaml.safe_load(open(path))
    return {i["name"].lower() for i in k["items"] if i["dataset"] == "gss" and i["status"] == "hit"}


for topic, path, subj in [("religion", "eval/keys/full/gss_religion.yaml", "Religion"),
                          ("mental health", "eval/keys/gss_mental_health_full.yaml", "Mental Health")]:
    h = key_hits(PDT / path)
    d = sug[sug.name.str.lower().isin(h)]
    print(f"## {topic}: {len(d)} hits with no subject; top suggestion is {subj} for "
          f"{(d.top == subj).sum()}")
    print(d[["name", "label", "top", "share"]].round(2).to_string(index=False))
    print()
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "round7_versions_orphans.ipynb")
print(f"wrote round7_versions_orphans.ipynb, {len(cells)} cells")
