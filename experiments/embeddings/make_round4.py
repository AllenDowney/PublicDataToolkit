"""Writes round4_misses.ipynb: the hits embeddings rank lowest and the highest-ranked
items the key doesn't list, for religion and mental health, with their text, for
reading. Run: python make_round4.py, then execute the notebook."""

import nbformat as nbf

cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip()))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip()))


md("""
# Round 4: misses and false hits

For each topic, one query ranks all 6,943 variables (bge-small, template C). We print:

- the hits ranked lowest: what does the model miss, and why?
- the highest-ranked items that the key doesn't list as a hit or neutral: are they the model's mistakes, or the key's?

Each item is shown with its rank, label, subjects and the start of its question text and answers.
""")

code("""
import numpy as np
import yaml

import gssembed as ge

recs = ge.load_records()
subjects, batteries, groups = ge.load_groups()
names = [r["name"] for r in recs]
texts = ge.render_all(recs, "C", subjects, batteries, groups)
MODEL = "BAAI/bge-small-en-v1.5"
V = ge.embed_cached(texts, MODEL, f"C-v{ge.TEMPLATE_VERSION}")
PDT = ge.HERE.parents[1]


def load_key(path):
    k = yaml.safe_load(open(path))
    return {i["name"].lower(): i["status"] for i in k["items"] if i["dataset"] == "gss"}


TOPICS = {
    "religion": (load_key(PDT / "eval/keys/full/gss_religion.yaml"),
                 "religious beliefs and practices"),
    "mental health": (load_key(PDT / "eval/keys/gss_mental_health_full.yaml"),
                      "mental health, emotional wellbeing, depression and anxiety"),
}


def show(i, rank, width=300):
    r = recs[i]
    subs = ", ".join(subjects.get(names[i], [])) or "no subject"
    body = texts[i].replace("\\n", " | ")
    print(f"{rank:5d}  {names[i]}  [{subs}]")
    print(f"       {body[:width]}")


ranks = {}
for topic, (key, query) in TOPICS.items():
    order = np.argsort(-(V @ ge.embed_query(query, MODEL)))
    ranks[topic] = {j: r for r, j in enumerate(order, 1)}
""")

md("""
## Religion: the 25 hits ranked lowest
""")

code("""
def lowest_hits(topic, n=25):
    key = TOPICS[topic][0]
    hits = [i for i, nm in enumerate(names) if key.get(nm.lower()) == "hit"]
    hits.sort(key=lambda i: ranks[topic][i])
    for i in hits[-n:]:
        show(i, ranks[topic][i])


lowest_hits("religion")
""")

md("""
## Religion: the 40 highest-ranked items not in the key
""")

code("""
def top_unlisted(topic, n=40):
    key = TOPICS[topic][0]
    order = sorted(range(len(names)), key=lambda i: ranks[topic][i])
    shown = 0
    for i in order:
        if names[i].lower() not in key:
            show(i, ranks[topic][i])
            shown += 1
            if shown == n:
                break


top_unlisted("religion")
""")

md("""
## Mental health: the 25 hits ranked lowest
""")

code("""
lowest_hits("mental health")
""")

md("""
## Mental health: the 40 highest-ranked items not in the key
""")

code("""
top_unlisted("mental health")
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "round4_misses.ipynb")
print(f"wrote round4_misses.ipynb, {len(cells)} cells")
