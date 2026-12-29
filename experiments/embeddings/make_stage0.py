"""Writes stage0_explore.ipynb from the cells below, so the notebook's source stays
reviewable as a plain file. Run: python make_stage0.py, then execute the notebook."""

import nbformat as nbf

cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip()))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip()))


md("""
# Task 98, Stage 0: exploring the embedding space

Exploration, not the benchmark: nothing here is preregistered, and nothing here decides what ships. The design is [`planning/embeddings_design.md`](../../planning/embeddings_design.md).

The corpus is pdt-gss release 7224r3a: 6,943 variables. Stage 1 holds out two topics, gender roles and economic insecurity, so this notebook doesn't query them, pick examples from them, or colour maps by their subjects (`gssembed.HELD_OUT_SUBJECTS`).

The vectors are cached in `cache/`, which git ignores: they're derived from NORC's text, and whether to publish them waits for Stage 4.
""")

code("""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import gssembed as ge

recs = ge.load_records()
subjects, batteries, groups = ge.load_groups()
names = [r["name"] for r in recs]
index = {n: i for i, n in enumerate(names)}
len(recs)
""")

md("""
## Texts and truncation

Five templates (see `gssembed.py`): A question only; B label and question; C adds the valid value labels; Cs is C without generic response scales (value-label sets shared by 20 or more variables); D adds subject names and battery stems.
""")

code("""
texts = {t: ge.render_all(recs, t, subjects, batteries, groups) for t in ge.TEMPLATES}
for t in ge.TEMPLATES:
    print(f"--- {t}\\n{texts[t][index['postlf1']]}\\n")
""")

code("""
generic = ge.generic_scales(recs)
counts = pd.Series({" / ".join(k): sum(tuple(ge.valid_labels(r)) == k for r in recs) for k in generic})
counts.sort_values(ascending=False).head(15)
""")

code("""
MODEL = "BAAI/bge-small-en-v1.5"
rep = ge.truncation_report(texts["D"], MODEL)
print({k: v for k, v in rep.items() if k != "lengths"})
long = np.argsort(rep["lengths"])[::-1][:5]
[(names[i], int(rep["lengths"][i])) for i in long]
""")

md("""
## Embedding

bge-small on the CPU, all five templates.
""")

code("""
import time

vecs = {}
for t in ge.TEMPLATES:
    t0 = time.time()
    vecs[t] = ge.embed_cached(texts[t], MODEL, f"{t}-v{ge.TEMPLATE_VERSION}")
    print(t, vecs[t].shape, f"{time.time() - t0:.1f}s")
""")

md("""
## Nearest neighbours of single variables

Twenty variables of different kinds: religious belief and practice, attitudes, demographics, science knowledge, a hypothetical, derived and administrative variables. Template C, document vectors on both sides.
""")

code("""
PROBES = ["biblauth", "attend", "god", "postlf1", "spkath", "cappun", "abany", "gunlaw",
          "polviews", "conarmy", "natheal", "grass", "letdie1", "happy", "health", "fear",
          "anomia5", "tvhours", "hotcore", "age", "educ", "cohort", "zodiac", "feelevel"]


def label(i):
    return recs[i].get("label") or ""


def neighbours(v, i, k=8):
    sims = v @ v[i]
    order = np.argsort(-sims)
    order = order[order != i][:k]
    return [(names[j], round(float(sims[j]), 3), label(j)) for j in order]


V = vecs["C"]
for n in PROBES:
    i = index[n]
    print(f"\\n{n}: {label(i)}  [{', '.join(subjects.get(n, [])) or 'no subject'}]")
    for name, s, lab in neighbours(V, i):
        print(f"   {s:.3f}  {name:12s} {lab}")
""")

md("""
Does adding value labels change the neighbours? The same probes under B (no value labels) and C, as the overlap of the top 10.
""")

code("""
def top(v, i, k=10):
    sims = v @ v[i]
    order = np.argsort(-sims)
    return [j for j in order if j != i][:k]


rows = []
for n in PROBES:
    i = index[n]
    rows.append({"name": n,
                 "B vs C": len(set(top(vecs["B"], i)) & set(top(vecs["C"], i))),
                 "C vs Cs": len(set(top(vecs["C"], i)) & set(top(vecs["Cs"], i))),
                 "A vs B": len(set(top(vecs["A"], i)) & set(top(vecs["B"], i)))})
pd.DataFrame(rows).set_index("name")
""")

md("""
## Distributions of similarity

Pairs of five kinds, for templates A, B, C and Cs (not D, whose text names the groups):

- random pairs;
- pairs that share a publisher subject;
- pairs in the same battery;
- pairs that share a generic response scale but no subject and no battery: the same format, about different things.
""")

code("""
rng = np.random.default_rng(17)
N = len(recs)
subj_sets = [set(subjects.get(n, [])) for n in names]
bat_sets = [set(batteries.get(n, [])) for n in names]
scale_of = [tuple(ge.valid_labels(r)) for r in recs]


def sample_pairs(members_by_group, n_pairs):
    groups_ = [m for m in members_by_group if len(m) > 1]
    sizes = np.array([len(m) * (len(m) - 1) for m in groups_], float)
    pick = rng.choice(len(groups_), size=n_pairs, p=sizes / sizes.sum())
    out = []
    for g in pick:
        a, b = rng.choice(groups_[g], size=2, replace=False)
        out.append((a, b))
    return np.array(out)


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
{k: len(p) for k, p in pairs.items()}
""")

code("""
fig, axes = plt.subplots(1, 4, figsize=(16, 3.5), sharey=True)
bins = np.linspace(0.2, 1.0, 81)
summary = []
for ax, t in zip(axes, ["A", "B", "C", "Cs"]):
    v = vecs[t]
    for kind, p in pairs.items():
        s = np.einsum("ij,ij->i", v[p[:, 0]], v[p[:, 1]])
        ax.hist(s, bins=bins, histtype="step", density=True, label=kind)
        summary.append({"template": t, "pairs": kind, "median": np.median(s),
                        "p10": np.quantile(s, 0.1), "p90": np.quantile(s, 0.9)})
    ax.set_title(f"template {t}")
    ax.set_xlabel("cosine similarity")
axes[0].legend(fontsize=8)
plt.tight_layout()
pd.DataFrame(summary).pivot(index="pairs", columns="template", values="median").round(3)
""")

md("""
## Maps of the space

PCA and UMAP of template B (no value labels, no group names), coloured by the ten largest subjects that aren't held out; other variables in grey. The maps are for looking around, not evidence of quality. The interactive version, with the name and question text on hover, is written to `stage0_umap.html` (git ignores it).
""")

code("""
from sklearn.decomposition import PCA
import umap

Vb = vecs["B"]
pca = PCA(n_components=10, random_state=0).fit(Vb)
P = pca.transform(Vb)
print("explained variance, first 10 components:", pca.explained_variance_ratio_.round(3))
U = umap.UMAP(n_neighbors=15, min_dist=0.1, metric="cosine", random_state=0).fit_transform(Vb)
""")

code("""
sizes = {s: len(m) for s, m in subject_members.items() if s not in ge.HELD_OUT_SUBJECTS}
shown = sorted(sizes, key=sizes.get, reverse=True)[:10]


def colour_of(n):
    subs = [s for s in subjects.get(n, []) if s in shown]
    return subs[0] if subs else ("untagged" if n not in subjects else "other")


colour = [colour_of(n) for n in names]

fig, axes = plt.subplots(1, 2, figsize=(15, 7))
for ax, XY, title in [(axes[0], P[:, :2], "PCA"), (axes[1], U, "UMAP")]:
    for c in ["other", "untagged"] + shown:
        m = np.array([x == c for x in colour])
        style = dict(s=3, alpha=0.25, color="0.75") if c == "other" else dict(s=4, alpha=0.6)
        if c == "untagged":
            style = dict(s=4, alpha=0.5, color="black")
        ax.scatter(XY[m, 0], XY[m, 1], label=c, **style)
    ax.set_title(title)
    ax.set_xticks([]); ax.set_yticks([])
axes[1].legend(markerscale=4, fontsize=8, loc="upper left", bbox_to_anchor=(1, 1))
plt.tight_layout()
""")

code("""
import plotly.express as px

hover = [f"{n}: {label(i)}<br>{ge.question(recs[i])[:160]}" for i, n in enumerate(names)]
fig = px.scatter(x=U[:, 0], y=U[:, 1], color=colour, hover_name=hover, opacity=0.6,
                 width=1100, height=800, title="UMAP, template B")
fig.update_traces(marker_size=4)
fig.write_html("stage0_umap.html")
""")

md("""
What do the first principal components pick up? The variables at each end of the first four.
""")

code("""
held = np.array([bool(set(subjects.get(n, [])) & ge.HELD_OUT_SUBJECTS) for n in names])
for c in range(4):
    order = [i for i in np.argsort(P[:, c]) if not held[i]]
    print(f"\\nPC{c + 1} low:  " + "; ".join(label(i)[:40] for i in order[:6]))
    print(f"PC{c + 1} high: " + "; ".join(label(i)[:40] for i in order[-6:]))
""")

md("""
## Sensitivity to wording

Related queries about religion, with and without BGE's query prefix. For each, the top 10 under template C, the similarity between the query vectors, and how much their top 50 overlap.
""")

code("""
QUERIES = ["religion", "religious beliefs", "belief in supernatural beings",
           "whether God exists", "atheism and disbelief in God",
           "how often people attend church"]

qv = {(q, p): ge.embed_query(q, MODEL, prefix=None if p else "") for q in QUERIES for p in (True, False)}


def search(qvec, v, k=10):
    sims = v @ qvec
    order = np.argsort(-sims)[:k]
    return [(names[j], round(float(sims[j]), 3), label(j)) for j in order]


for q in QUERIES:
    print(f"\\n{q!r} (with prefix)")
    for name, s, lab in search(qv[(q, True)], vecs["C"]):
        print(f"   {s:.3f}  {name:12s} {lab}")
""")

code("""
Q = np.array([qv[(q, True)] for q in QUERIES])
sim = pd.DataFrame(Q @ Q.T, index=QUERIES, columns=QUERIES).round(2)
sim
""")

code("""
def topset(qvec, v, k=50):
    return set(np.argsort(-(v @ qvec))[:k])


ov = pd.DataFrame([[len(topset(qv[(a, True)], vecs["C"]) & topset(qv[(b, True)], vecs["C"]))
                    for b in QUERIES] for a in QUERIES], index=QUERIES, columns=QUERIES)
prefix_effect = pd.Series({q: len(topset(qv[(q, True)], vecs["C"]) & topset(qv[(q, False)], vecs["C"]))
                           for q in QUERIES}, name="top-50 overlap, with vs without prefix")
display(ov)
prefix_effect
""")

md("""
## Examples as queries

The normalized mean of a few belief items as a query, then the same minus a weighted mean of attendance and prayer items: belief, but not practice.
""")

code("""
def unit(x):
    return x / np.linalg.norm(x)


V = vecs["C"]
belief = ["god", "postlife", "biblauth", "chrstsav"]
practice = ["attend", "pray"]
q_pos = unit(V[[index[n] for n in belief]].mean(0))
q_neg = unit(q_pos - 0.5 * unit(V[[index[n] for n in practice]].mean(0)))

for title, q in [("belief items", q_pos), ("belief minus practice", q_neg)]:
    print(f"\\n{title}")
    for name, s, lab in search(q, V, 15):
        flag = "*" if name in belief else " "
        print(f"  {flag}{s:.3f}  {name:12s} {lab}")
""")

md("""
## Models and templates against the religion and mental-health keys

Stage 0 may look at these two keys (Allen, 2026-12-29), so their Stage 1 scores will be reported as not held out. One plain query per topic; recall at k over the key's hits, neutral items ignored. A first look at whether the model and template matter, not the benchmark.
""")

code("""
import yaml

PDT = ge.HERE.parents[1]


def key_hits(path):
    k = yaml.safe_load(open(path))
    return {i["name"].lower() for i in k["items"] if i["dataset"] == "gss" and i["status"] == "hit"}


keys = {"religion": key_hits(PDT / "eval/keys/full/gss_religion.yaml"),
        "mental health": key_hits(PDT / "eval/keys/gss_mental_health_full.yaml")}
TOPIC_QUERY = {"religion": "religion and religious beliefs and practices",
               "mental health": "mental health, emotional wellbeing, depression and anxiety"}
lower = [n.lower() for n in names]
{k: len(v) for k, v in keys.items()}
""")

code("""
KS = [50, 100, 200, 500, 1000]


def recall_at(qvec, v, hits, ks=KS):
    order = np.argsort(-(v @ qvec))
    found = np.cumsum([lower[j] in hits for j in order])
    return [found[k - 1] / len(hits) for k in ks]


MODELS = ["BAAI/bge-small-en-v1.5", "sentence-transformers/all-MiniLM-L6-v2", "BAAI/bge-base-en-v1.5"]
rows = []
for model in MODELS:
    for t in ["B", "C", "Cs", "D"]:
        v = ge.embed_cached(texts[t], model, f"{t}-v{ge.TEMPLATE_VERSION}")
        for topic, hits in keys.items():
            qvec = ge.embed_query(TOPIC_QUERY[topic], model)
            rows.append({"model": model.split("/")[1], "template": t, "topic": topic,
                         **{f"R@{k}": r for k, r in zip(KS, recall_at(qvec, v, hits))}})
res = pd.DataFrame(rows)
res.round(2)
""")

md("""
Recall outside the publisher subjects: the hits a subject filter can't reach. For religion, the hits not in the Religion subject; for mental health, the hits not in the Mental Health subject.
""")

code("""
outside = {"religion": {h for h in keys["religion"] if "Religion" not in subjects.get(h, [])},
           "mental health": {h for h in keys["mental health"] if "Mental Health" not in subjects.get(h, [])}}
print({k: len(v) for k, v in outside.items()})
rows = []
for model in MODELS:
    for t in ["B", "C", "D"]:
        v = ge.embed_cached(texts[t], model, f"{t}-v{ge.TEMPLATE_VERSION}")
        for topic, hits in outside.items():
            qvec = ge.embed_query(TOPIC_QUERY[topic], model)
            rows.append({"model": model.split("/")[1], "template": t, "topic": topic,
                         **{f"R@{k}": r for k, r in zip(KS, recall_at(qvec, v, hits))}})
pd.DataFrame(rows).round(2)
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "stage0_explore.ipynb")
print(f"wrote stage0_explore.ipynb, {len(cells)} cells")
