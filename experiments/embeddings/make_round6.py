"""Writes round6_specific_queries.ipynb: several specific queries per topic, written
by a fresh agent that saw no results, against one general query. Run:
python make_round6.py, then execute the notebook."""

import nbformat as nbf

cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip()))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip()))


md("""
# Round 6: specific queries per topic

Round 4 found that one general query reaches the specific hits late. Here, for religion and mental health, a set of specific queries ranks all 6,943 variables (bge-small, template C). A variable's score is its highest similarity to any query in the set.

The specific queries are in `round6_queries.yaml`. A fresh agent (Claude Sonnet) wrote them from a description of the topic and the GSS, without seeing any results, because the queries we'd write after reading round 4's misses would be tuned to them.

We compare three rankings: the general query from round 4; the specific queries; and the specific queries plus the general one.
""")

code("""
import numpy as np
import pandas as pd
import yaml

import gssembed as ge

recs = ge.load_records()
subjects, batteries, groups = ge.load_groups()
names = [r["name"] for r in recs]
texts = ge.render_all(recs, "C", subjects, batteries, groups)
MODEL = "BAAI/bge-small-en-v1.5"
V = ge.embed_cached(texts, MODEL, f"C-v{ge.TEMPLATE_VERSION}")
PDT = ge.HERE.parents[1]
Q = yaml.safe_load(open("round6_queries.yaml"))


def load_key(path):
    k = yaml.safe_load(open(path))
    return {i["name"].lower(): i["status"] for i in k["items"] if i["dataset"] == "gss"}


KEYS = {"religion": load_key(PDT / "eval/keys/full/gss_religion.yaml"),
        "mental health": load_key(PDT / "eval/keys/gss_mental_health_full.yaml")}
hits = {t: np.array([KEYS[t].get(nm.lower()) == "hit" for nm in names]) for t in KEYS}
unlisted = {t: np.array([nm.lower() not in KEYS[t] for nm in names]) for t in KEYS}
sims = {t: {q: V @ ge.embed_query(q, MODEL) for q in [Q[t]["general"]] + Q[t]["specific"]}
        for t in KEYS}


def score(topic, which):
    g = Q[topic]["general"]
    qs = {"general": [g], "specific": Q[topic]["specific"],
          "specific + general": Q[topic]["specific"] + [g]}[which]
    return np.max([sims[topic][q] for q in qs], axis=0)


def ranks(s):
    r = np.empty(len(s), int)
    r[np.argsort(-s)] = np.arange(1, len(s) + 1)
    return r


METHODS = ["general", "specific", "specific + general"]
for t in KEYS:
    print(t, "general:", Q[t]["general"])
    for q in Q[t]["specific"]:
        print("   ", q)
""")

md("""
## Recall at 100, 200 and 500

The religion key has 242 GSS hits, so recall at 100 can be at most 0.41; mental health has 71.
""")

code("""
rows = []
for t in KEYS:
    for m in METHODS:
        r = ranks(score(t, m))
        h = hits[t]
        rows.append([t, m] + [round((r[h] <= k).mean(), 2) for k in (100, 200, 500)]
                    + [int(np.median(r[h]))])
pd.DataFrame(rows, columns=["topic", "queries", "R@100", "R@200", "R@500", "median rank of hits"])
""")

md("""
## Each specific query alone

How many hits each query puts in its top 100, how many of those no other query has in its top 100, and its top ten.
""")

code("""
for t in KEYS:
    print(f"## {t}")
    tops = {q: set(np.argsort(-sims[t][q])[:100]) for q in Q[t]["specific"]}
    for q in Q[t]["specific"]:
        others = set().union(*(tops[o] for o in tops if o != q))
        mine = tops[q]
        nh = sum(hits[t][i] for i in mine)
        only = sum(hits[t][i] for i in mine - others)
        print(f"{q!r}: {nh} hits in top 100, {only} found by no other query")
        top10 = np.argsort(-sims[t][q])[:10]
        print("    " + ", ".join(("*" if hits[t][i] else "") + names[i] for i in top10))
    print()
""")

md("""
## Where round 4's lowest-ranked hits move

The 25 hits the general query ranked lowest, with their ranks under each set of queries.
""")

code("""
for t in KEYS:
    R = {m: ranks(score(t, m)) for m in METHODS}
    low = sorted(np.where(hits[t])[0], key=lambda i: R["general"][i])[-25:]
    df = pd.DataFrame({"name": [names[i] for i in low],
                       **{m: [R[m][i] for i in low] for m in METHODS}})
    print(f"## {t}")
    print(df.to_string(index=False))
    print()
""")

md("""
## The top items the key doesn't list, under the specific queries

The 30 highest-ranked items that the key lists neither as a hit nor as a neutral, with the query that scored each highest.
""")

code("""
for t in KEYS:
    s = score(t, "specific")
    order = np.argsort(-s)
    qs = Q[t]["specific"]
    print(f"## {t}")
    shown = 0
    for rnk, i in enumerate(order, 1):
        if unlisted[t][i]:
            best = qs[int(np.argmax([sims[t][q][i] for q in qs]))]
            print(f"{rnk:5d} {names[i]:<12} {recs[i].get('label', '')[:50]:<50} <- {best}")
            shown += 1
            if shown == 30:
                break
    print()
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "round6_specific_queries.ipynb")
print(f"wrote round6_specific_queries.ipynb, {len(cells)} cells")
