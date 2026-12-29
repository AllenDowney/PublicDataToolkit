"""Writes round9_module_text.ipynb: template C with the variable's GSS modules added
("Module: ..."), against template C, on round 6's queries. Run: python make_round9.py,
then execute the notebook."""

import nbformat as nbf

cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip()))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip()))


md("""
# Round 9: the module name in the text

The families report found follow-ups that no query reaches, because their own text says nothing about the topic: `agerborn` and `numrborn` ("How old were you when this occurred?", "How many times..."), which follow the born-again question, and items such as `relmhsp1` and `cesd2`. Each of them is in a GSS module whose name does name the topic. Here every variable's text is template C plus a line "Module: " with its modules (from `extensions.gss.modules`), and we compare that with template C on round 6's queries: the general query, the specific queries, and both.

We decided before running it what to look at:

- the ranks of `agerborn`, `numrborn` (religion) and `relmhsp1`, `cesd2` (mental health);
- recall at 100, 200 and 500 and the median rank of the key's hits;
- the hits that move down most;
- the top items the key doesn't list, since a module name could pull in a whole module.
""")

code("""
import numpy as np
import pandas as pd
import yaml

import gssembed as ge

recs = ge.load_records()
subjects, batteries, groups = ge.load_groups()
names = [r["name"] for r in recs]
MODEL = "BAAI/bge-small-en-v1.5"


def modules(r):
    return list(dict.fromkeys(r.get("extensions", {}).get("gss", {}).get("modules", [])))


texts_c = ge.render_all(recs, "C", subjects, batteries, groups)
texts_m = [t + ("\\nModule: " + "; ".join(modules(r)) if modules(r) else "") for t, r in zip(texts_c, recs)]
V = {"C": ge.embed_cached(texts_c, MODEL, f"C-v{ge.TEMPLATE_VERSION}"),
     "C + module": ge.embed_cached(texts_m, MODEL, f"CM-v{ge.TEMPLATE_VERSION}")}
print(sum(bool(modules(r)) for r in recs), "of", len(recs), "variables have a module")
print(texts_m[names.index("agerborn")])
""")

code("""
PDT = ge.HERE.parents[1]
Q = yaml.safe_load(open("round6_queries.yaml"))


def load_key(path):
    k = yaml.safe_load(open(path))
    return {i["name"].lower(): i["status"] for i in k["items"] if i["dataset"] == "gss"}


KEYS = {"religion": load_key(PDT / "eval/keys/full/gss_religion.yaml"),
        "mental health": load_key(PDT / "eval/keys/gss_mental_health_full.yaml")}
hits = {t: np.array([KEYS[t].get(nm.lower()) == "hit" for nm in names]) for t in KEYS}
unlisted = {t: np.array([nm.lower() not in KEYS[t] for nm in names]) for t in KEYS}
qv = {t: {q: ge.embed_query(q, MODEL) for q in [Q[t]["general"]] + Q[t]["specific"]} for t in KEYS}
METHODS = ["general", "specific", "specific + general"]
TEXTS = list(V)


def score(text, topic, which):
    g = Q[topic]["general"]
    qs = {"general": [g], "specific": Q[topic]["specific"],
          "specific + general": Q[topic]["specific"] + [g]}[which]
    return np.max([V[text] @ qv[topic][q] for q in qs], axis=0)


def ranks(s):
    r = np.empty(len(s), int)
    r[np.argsort(-s)] = np.arange(1, len(s) + 1)
    return r


R = {(x, t, m): ranks(score(x, t, m)) for x in TEXTS for t in KEYS for m in METHODS}
""")

md("## The four follow-ups")

code("""
TARGETS = {"religion": ["agerborn", "numrborn"], "mental health": ["relmhsp1", "cesd2"]}
rows = []
for t, ns in TARGETS.items():
    for n in ns:
        i = names.index(n)
        rows.append([t, n, KEYS[t].get(n), "; ".join(modules(recs[i]))]
                    + [R[(x, t, m)][i] for m in METHODS for x in TEXTS])
cols = ["topic", "name", "key", "modules"] + [f"{m} / {x}" for m in METHODS for x in TEXTS]
pd.DataFrame(rows, columns=cols).T
""")

md("## Recall and median rank of the key's hits")

code("""
rows = []
for t in KEYS:
    h = hits[t]
    for m in METHODS:
        for x in TEXTS:
            r = R[(x, t, m)]
            rows.append([t, m, x] + [round((r[h] <= k).mean(), 2) for k in (100, 200, 500)]
                        + [int(np.median(r[h]))])
pd.DataFrame(rows, columns=["topic", "queries", "text", "R@100", "R@200", "R@500", "median rank"])
""")

md("""
## Hits that move down most

Under the specific + general queries, the ten hits whose rank gets worst with the module line, and the ten that improve most.
""")

code("""
m = "specific + general"
for t in KEYS:
    idx = np.where(hits[t])[0]
    d = R[("C + module", t, m)][idx] - R[("C", t, m)][idx]
    df = pd.DataFrame({"name": [names[i] for i in idx], "C": R[("C", t, m)][idx],
                       "C + module": R[("C + module", t, m)][idx], "change": d,
                       "modules": ["; ".join(modules(recs[i]))[:40] for i in idx]})
    print(f"## {t}")
    print(df.sort_values("change", ascending=False).head(10).to_string(index=False))
    print(df.sort_values("change").head(10).to_string(index=False))
    print()
""")

md("""
## The top items the key doesn't list

Under the specific + general queries, the 25 highest-ranked items the key lists neither as a hit nor as a neutral, for each text, and how many of the top 100 that is.
""")

code("""
for t in KEYS:
    print(f"## {t}")
    for x in TEXTS:
        r = R[(x, t, m)]
        order = np.argsort(r)
        top = [i for i in order[:100] if unlisted[t][i]]
        print(f"{x}: {len(top)} unlisted in the top 100, {sum(hits[t][i] for i in order[:100])} hits")
        for i in top[:25]:
            print(f"   {r[i]:4d} {names[i]:<12} {recs[i].get('label', '')[:45]:<45} {'; '.join(modules(recs[i]))[:40]}")
    print()
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "round9_module_text.ipynb")
print(f"wrote round9_module_text.ipynb, {len(cells)} cells")
