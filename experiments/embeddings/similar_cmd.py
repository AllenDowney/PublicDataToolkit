"""Rank the GSS variables by embedding similarity to a query, for the eval harness's
`similar` command (Task 98, round 8). Runs in the pdt-embed environment.

Usage: python similar_cmd.py QUERY [--limit N] [--offset N]

Prints one line per variable: rank, name, similarity and label, most similar first.
The model is bge-small-en-v1.5 on template C (label, question text, value labels), the
vectors cached by gssembed.
"""

import argparse
import os
import sys

os.environ.setdefault("TQDM_DISABLE", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")   # the model is cached; no network during a run

import numpy as np  # noqa: E402

import gssembed as ge  # noqa: E402

MODEL = "BAAI/bge-small-en-v1.5"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--offset", type=int, default=0)
    a = p.parse_args()
    if not a.query.strip():
        sys.exit("error: empty query")
    if a.limit < 1 or a.limit > 500:
        sys.exit("error: --limit must be between 1 and 500")

    recs = ge.load_records()
    subjects, batteries, groups = ge.load_groups()
    texts = ge.render_all(recs, "C", subjects, batteries, groups)
    V = ge.embed_cached(texts, MODEL, f"C-v{ge.TEMPLATE_VERSION}")
    s = V @ ge.embed_query(a.query, MODEL)
    order = np.argsort(-s)
    shown = order[a.offset:a.offset + a.limit]

    out = [f"similar: {a.query!r}",
           f"label: approximate (ranked by embedding similarity; there is no point at which "
           f"everything has been found)",
           f"variables {a.offset + 1}-{a.offset + len(shown)} of {len(order)}, most similar first:"]
    for r, i in enumerate(shown, a.offset + 1):
        label = (recs[i].get("label") or "").replace("\n", " ")[:80]
        out.append(f"{r:4d}  {recs[i]['name']:<14} {s[i]:.3f}  {label}")
    print("\n".join(out))


if __name__ == "__main__":
    main()
