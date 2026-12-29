"""Writes round5_related.ipynb: nearest neighbours of a dozen variables, read as a
possible "related variables" list for the site's variable pages. Run:
python make_round5.py, then execute the notebook."""

import nbformat as nbf

cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip()))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip()))


md("""
# Round 5: related variables

Could a variable's nearest neighbours make a useful "related variables" list on its page? For a dozen variables of different kinds we list the ten nearest (bge-small, template C), with the raw vectors and with the vectors centred (round 2 found centering separates subjects and batteries better). Each neighbour is marked:

- `B`: in the same battery as the variable (the page already lists these);
- `S`: shares a publisher subject;
- `-`: shares neither.

Then, across all 6,943 variables, how many of the ten nearest fall in each class.
""")

code("""
import numpy as np
import pandas as pd

import gssembed as ge

recs = ge.load_records()
subjects, batteries, groups = ge.load_groups()
names = [r["name"] for r in recs]
labels = [r.get("label", "") for r in recs]
index = {nm: i for i, nm in enumerate(names)}
texts = ge.render_all(recs, "C", subjects, batteries, groups)
MODEL = "BAAI/bge-small-en-v1.5"
V = ge.embed_cached(texts, MODEL, f"C-v{ge.TEMPLATE_VERSION}")

Vc = V - V.mean(axis=0)
Vc /= np.linalg.norm(Vc, axis=1, keepdims=True)

sub_sets = [set(subjects.get(nm, [])) for nm in names]
bat_sets = [set(batteries.get(nm, [])) for nm in names]


def relation(i, j):
    if bat_sets[i] & bat_sets[j]:
        return "B"
    if sub_sets[i] & sub_sets[j]:
        return "S"
    return "-"


def neighbours(M, i, k=10):
    s = M @ M[i]
    s[i] = -np.inf
    order = np.argsort(-s)[:k]
    return [(j, s[j]) for j in order]
""")

md("""
## Ten nearest neighbours, raw and centred
""")

code("""
PICKS = ["abany", "cappun", "happy", "god", "polviews", "natspac", "trust", "satjob",
         "age", "decevidc", "agerborn", "bangather", "letdie1", "xmovie"]


def cell(j, s, i):
    return f"{relation(i, j)} {names[j]:<10} {s:.2f} {labels[j][:38]}"


pd.set_option("display.max_colwidth", 70)
for nm in PICKS:
    i = index[nm]
    subs = ", ".join(sorted(sub_sets[i])) or "no subject"
    print(f"### {nm}: {labels[i]}  [{subs}; {len(bat_sets[i])} batteries]")
    raw, cen = neighbours(V, i), neighbours(Vc, i)
    for (j1, s1), (j2, s2) in zip(raw, cen):
        print(f"  {cell(j1, s1, i):<62} | {cell(j2, s2, i)}")
    print()
""")

md("""
## Across all variables: what the ten nearest are

For each variable, the share of its ten nearest neighbours in the same battery (`B`), sharing only a subject (`S`), or neither (`-`). Variables with no subject and no battery can only have `-` neighbours, so they're counted separately.
""")

code("""
def classify_all(M, k=10, chunk=500):
    counts = np.zeros((len(names), 3))
    for a in range(0, len(names), chunk):
        S = M[a:a + chunk] @ M.T
        for r in range(S.shape[0]):
            i = a + r
            S[r, i] = -np.inf
            top = np.argpartition(-S[r], k)[:k]
            for j in top:
                counts[i, "BS-".index(relation(i, j))] += 1
    return counts / k


has_group = np.array([bool(sub_sets[i] or bat_sets[i]) for i in range(len(names))])
in_battery = np.array([bool(bat_sets[i]) for i in range(len(names))])
rows = []
for tag, M in [("raw", V), ("centred", Vc)]:
    c = classify_all(M)
    for who, mask in [("in a battery", in_battery),
                      ("subject only, no battery", has_group & ~in_battery),
                      ("no subject or battery", ~has_group)]:
        rows.append([tag, who, mask.sum(), *c[mask].mean(axis=0).round(2)])
pd.DataFrame(rows, columns=["vectors", "variables", "n", "B", "S", "-"])
""")

md("""
## Neighbours of variables with no subject and no battery

These 1,265 variables are the ones topic search reaches only through text. A sample of them, with their five nearest neighbours and those neighbours' subjects: could neighbours suggest subjects for them?
""")

code("""
rng = np.random.default_rng(1)
orphans = [i for i in range(len(names)) if not (sub_sets[i] or bat_sets[i])]
for i in rng.choice(orphans, 12, replace=False):
    print(f"### {names[i]}: {labels[i]}")
    for j, s in neighbours(V, i, 5):
        subs = ", ".join(sorted(sub_sets[j])) or "-"
        print(f"    {names[j]:<12} {s:.2f} {labels[j][:45]:<45} [{subs}]")
    print()
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "round5_related.ipynb")
print(f"wrote round5_related.ipynb, {len(cells)} cells")
