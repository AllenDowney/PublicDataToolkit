"""Writes stage0_round2.ipynb: the second round of Stage 0, after the reviewer's
comments on the first (embeddings_design.md, second review). Two experiments:
centering and removing top principal components, and a fourth model,
nomic-embed-text-v1.5. Run: python make_stage0b.py, then execute the notebook."""

import nbformat as nbf

cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip()))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip()))


md("""
# Task 98, Stage 0, round 2: centering, and a fourth model

Exploration, like round 1 ([`stage0_explore.ipynb`](stage0_explore.ipynb)). Two experiments chosen after the second review:

1. Centering and removing top principal components ("all-but-the-top"). Random pairs of GSS variables have a median similarity above 0.5, and pairs in the same subject are only about 0.08 higher. One explanation is a common direction shared by all the vectors (anisotropy), part of what makes any text a survey question. Subtracting the mean, and optionally the top few principal components, then renormalizing, might bring out what separates questions. It might also remove useful information.
2. `nomic-ai/nomic-embed-text-v1.5`, a different model family, compared with bge-small on recall and on which hits each finds.

The held-out topics (gender roles, economic insecurity) stay out, as in round 1.
""")

code("""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yaml

import gssembed as ge

recs = ge.load_records()
subjects, batteries, groups = ge.load_groups()
names = [r["name"] for r in recs]
lower = [n.lower() for n in names]
index = {n: i for i, n in enumerate(names)}
texts = {t: ge.render_all(recs, t, subjects, batteries, groups) for t in ["B", "C", "Cs", "D"]}

SMALL = "BAAI/bge-small-en-v1.5"
NOMIC = "nomic-ai/nomic-embed-text-v1.5"
vecs = {t: ge.embed_cached(texts[t], SMALL, f"{t}-v{ge.TEMPLATE_VERSION}") for t in texts}
""")

md("""
## Pairs, keys and queries

The same pair samples as round 1 (same seed), the religion and mental-health keys, and one query per topic.
""")

code("""
rng = np.random.default_rng(17)
N = len(recs)
subj_sets = [set(subjects.get(n, [])) for n in names]
bat_sets = [set(batteries.get(n, [])) for n in names]
scale_of = [tuple(ge.valid_labels(r)) for r in recs]
generic = ge.generic_scales(recs)


def sample_pairs(members_by_group, n_pairs):
    groups_ = [m for m in members_by_group if len(m) > 1]
    sizes = np.array([len(m) * (len(m) - 1) for m in groups_], float)
    pick = rng.choice(len(groups_), size=n_pairs, p=sizes / sizes.sum())
    return np.array([rng.choice(groups_[g], size=2, replace=False) for g in pick])


subject_members, battery_members, scale_members = {}, {}, {}
for i, n in enumerate(names):
    for s in subjects.get(n, []):
        subject_members.setdefault(s, []).append(i)
    for b in batteries.get(n, []):
        battery_members.setdefault(b, []).append(i)
    if scale_of[i] in generic:
        scale_members.setdefault(scale_of[i], []).append(i)

pairs = {
    "random": rng.integers(0, N, size=(20000, 2)),
    "same subject": sample_pairs(list(subject_members.values()), 20000),
    "same battery": sample_pairs(list(battery_members.values()), 20000),
}
fmt = sample_pairs(list(scale_members.values()), 60000)
keep = [not (subj_sets[a] & subj_sets[b]) and not (bat_sets[a] & bat_sets[b]) for a, b in fmt]
pairs["same scale only"] = fmt[keep][:20000]
pairs = {k: p[p[:, 0] != p[:, 1]] for k, p in pairs.items()}

PDT = ge.HERE.parents[1]


def key_hits(path):
    k = yaml.safe_load(open(path))
    return {i["name"].lower() for i in k["items"] if i["dataset"] == "gss" and i["status"] == "hit"}


keys = {"religion": key_hits(PDT / "eval/keys/full/gss_religion.yaml"),
        "mental health": key_hits(PDT / "eval/keys/gss_mental_health_full.yaml")}
SUBJECT = {"religion": "Religion", "mental health": "Mental Health"}
outside = {t: {h for h in keys[t] if SUBJECT[t] not in subjects.get(h, [])} for t in keys}
TOPIC_QUERY = {"religion": "religion and religious beliefs and practices",
               "mental health": "mental health, emotional wellbeing, depression and anxiety"}
KS = [50, 100, 200, 500, 1000]
{t: (len(keys[t]), len(outside[t])) for t in keys}
""")

md("""
## Centering and removing top components

For a matrix of unit vectors `V`: subtract the corpus mean, project out the top `d` principal components of the centred vectors (`d = 0` is centering alone), and renormalize. Queries get the same transformation, with the mean and components from the corpus.
""")

code("""
def make_transform(V, d):
    mu = V.mean(0)
    X = V - mu
    if d:
        _, _, Vt = np.linalg.svd(X, full_matrices=False)
        U = Vt[:d]
    else:
        U = np.zeros((0, V.shape[1]), V.dtype)

    def f(Y):
        Y = np.atleast_2d(Y) - mu
        Y = Y - (Y @ U.T) @ U
        return Y / np.linalg.norm(Y, axis=1, keepdims=True)
    return f


VARIANTS = {"original": None, "centred": 0, "minus 1 PC": 1, "minus 3 PCs": 3, "minus 5 PCs": 5}


def transformed(V):
    out = {}
    for name, d in VARIANTS.items():
        if d is None:
            out[name] = (V, lambda y: np.atleast_2d(y))
        else:
            f = make_transform(V, d)
            out[name] = (f(V), f)
    return out


tv = transformed(vecs["C"])
print("norm of the corpus mean, template C:", round(float(np.linalg.norm(vecs["C"].mean(0))), 3))
""")

md("""
### Similarity distributions under each variant (template C)
""")

code("""
rows = []
for vname, (V, _) in tv.items():
    for kind, p in pairs.items():
        s = np.einsum("ij,ij->i", V[p[:, 0]], V[p[:, 1]])
        rows.append({"variant": vname, "pairs": kind, "median": np.median(s)})
med = pd.DataFrame(rows).pivot(index="variant", columns="pairs", values="median").loc[list(VARIANTS)]
med["subject - random"] = med["same subject"] - med["random"]
med["scale only - random"] = med["same scale only"] - med["random"]
med.round(3)
""")

md("""
The gaps between kinds of pairs only mean something relative to the spread, so the same comparison in standard units: each kind's median minus the random median, divided by the standard deviation of random pairs.
""")

code("""
rows = []
for vname, (V, _) in tv.items():
    s_rand = np.einsum("ij,ij->i", V[pairs["random"][:, 0]], V[pairs["random"][:, 1]])
    row = {"variant": vname}
    for kind, p in pairs.items():
        if kind == "random":
            continue
        s = np.einsum("ij,ij->i", V[p[:, 0]], V[p[:, 1]])
        row[kind] = (np.median(s) - np.median(s_rand)) / s_rand.std()
    rows.append(row)
pd.DataFrame(rows).set_index("variant").round(2)
""")

code("""
fig, axes = plt.subplots(1, 3, figsize=(14, 3.5), sharey=True)
bins = np.linspace(-0.4, 1.0, 101)
for ax, vname in zip(axes, ["original", "centred", "minus 3 PCs"]):
    V = tv[vname][0]
    for kind, p in pairs.items():
        s = np.einsum("ij,ij->i", V[p[:, 0]], V[p[:, 1]])
        ax.hist(s, bins=bins, histtype="step", density=True, label=kind)
    ax.set_title(vname)
    ax.set_xlabel("cosine similarity")
axes[0].legend(fontsize=8)
plt.tight_layout()
""")

md("""
### Neighbours under each variant

Top-10 overlap with the original neighbours, and the neighbours of the format-driven example from round 1, `cappun`, before and after.
""")

code("""
PROBES = ["biblauth", "attend", "god", "postlf1", "spkath", "cappun", "abany", "gunlaw",
          "polviews", "conarmy", "natheal", "grass", "letdie1", "happy", "health", "fear",
          "anomia5", "tvhours", "hotcore", "age", "educ", "cohort", "zodiac", "feelevel"]


def top(V, i, k=10):
    order = np.argsort(-(V @ V[i]))
    return [j for j in order if j != i][:k]


base = tv["original"][0]
rows = []
for n in PROBES:
    i = index[n]
    t0 = set(top(base, i))
    rows.append({"name": n, **{v: len(t0 & set(top(tv[v][0], i))) for v in VARIANTS if v != "original"}})
pd.DataFrame(rows).set_index("name")
""")

code("""
def label(i):
    return recs[i].get("label") or ""


for n in ["cappun", "gunlaw", "tvhours"]:
    i = index[n]
    for vname in ["original", "centred", "minus 3 PCs"]:
        V = tv[vname][0]
        print(f"{n}, {vname}: " + "; ".join(f"{names[j]} ({label(j)[:30]})" for j in top(V, i, 6)))
    print()
""")

md("""
### Recall under each variant

Templates C and D, one query per topic, all hits and the hits outside the publisher subject.
""")

code("""
def recall_at(scores, hits, ks=KS):
    order = np.argsort(-scores)
    found = np.cumsum([lower[j] in hits for j in order])
    return [found[k - 1] / len(hits) for k in ks]


qraw = {t: ge.embed_query(q, SMALL) for t, q in TOPIC_QUERY.items()}
rows = []
for template in ["C", "D"]:
    for vname, (V, f) in transformed(vecs[template]).items():
        for topic in keys:
            q = f(qraw[topic])[0]
            s = V @ q
            for which, hits in [("all", keys[topic]), ("outside subject", outside[topic])]:
                rows.append({"template": template, "variant": vname, "topic": topic, "hits": which,
                             **{f"R@{k}": r for k, r in zip(KS, recall_at(s, hits))}})
rec = pd.DataFrame(rows)
rec[rec.hits == "all"].drop(columns="hits").round(2)
""")

code("""
rec[rec.hits == "outside subject"].drop(columns="hits").round(2)
""")

md("""
## A fourth model: nomic-embed-text-v1.5

nomic's model needs a prefix on documents (`search_document: `) and on queries (`search_query: `); `gssembed` adds them. Its context is 8,192 tokens, but here it's capped at 512, like BGE's, to keep the CPU run short. Templates B, C and D.
""")

code("""
import time

nvecs = {}
for t in ["B", "C", "D"]:
    t0 = time.time()
    nvecs[t] = ge.embed_cached(texts[t], NOMIC, f"{t}-v{ge.TEMPLATE_VERSION}")
    print(t, nvecs[t].shape, f"{time.time() - t0:.0f}s")
""")

code("""
rows = []
for model in [SMALL, "BAAI/bge-base-en-v1.5", "sentence-transformers/all-MiniLM-L6-v2", NOMIC]:
    rep = ge.truncation_report(texts["D"], model)
    rows.append({"model": model, "limit": rep["limit"], "over limit": rep["over"], "longest": rep["max"]})
pd.DataFrame(rows)
""")

code("""
rows = []
for kind, p in pairs.items():
    for model, V in [("bge-small", vecs["C"]), ("nomic", nvecs["C"])]:
        s = np.einsum("ij,ij->i", V[p[:, 0]], V[p[:, 1]])
        rows.append({"model": model, "pairs": kind, "median": np.median(s)})
pd.DataFrame(rows).pivot(index="pairs", columns="model", values="median").round(3)
""")

code("""
qn = {t: ge.embed_query(q, NOMIC) for t, q in TOPIC_QUERY.items()}
rows = []
for template in ["B", "C", "D"]:
    for topic in keys:
        s = nvecs[template] @ qn[topic]
        for which, hits in [("all", keys[topic]), ("outside subject", outside[topic])]:
            rows.append({"template": template, "topic": topic, "hits": which,
                         **{f"R@{k}": r for k, r in zip(KS, recall_at(s, hits))}})
pd.DataFrame(rows).round(2)
""")

md("""
### Do the two models find the same hits?

For each topic, the hits each model has in its top 500 (template C), and how many only one of them finds. If they differ, combining them could help.
""")

code("""
def found_in_top(scores, hits, k):
    order = np.argsort(-scores)[:k]
    return {lower[j] for j in order} & hits


rows = []
for topic in keys:
    a = found_in_top(vecs["C"] @ qraw[topic], keys[topic], 500)
    b = found_in_top(nvecs["C"] @ qn[topic], keys[topic], 500)
    rows.append({"topic": topic, "hits": len(keys[topic]), "bge-small": len(a), "nomic": len(b),
                 "both": len(a & b), "only bge-small": len(a - b), "only nomic": len(b - a),
                 "either": len(a | b)})
pd.DataFrame(rows).set_index("topic")
""")

code("""
rows = []
for n in PROBES:
    i = index[n]
    rows.append({"name": n, "top-10 overlap, bge-small vs nomic": len(set(top(vecs["C"], i)) & set(top(nvecs["C"], i)))})
pd.DataFrame(rows).set_index("name").T
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "stage0_round2.ipynb")
print(f"wrote stage0_round2.ipynb, {len(cells)} cells")
