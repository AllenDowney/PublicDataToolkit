"""Embedding similarity for `pdt search` (Task 98; experimental).

A variable's text is its label, its question text, the labels of its valid codes
("template C" in experiments/embeddings/) and the labels of the module groups it's in
(round 9: a follow-up such as "How old were you when this occurred?" says nothing about
its topic, but its module's name may). The model is BAAI/bge-small-en-v1.5, run
locally on the CPU with sentence-transformers, the `embed` extra:

    pip install 'pdt[embed]'

Vectors are cached under $PDT_CACHE/embeddings/ (see remote.cache_root), one file per
model and dataset, keyed by a hash of the model, its pinned revision, the text version
and each text: a record whose text changes, or a change of model, is embedded again, and nothing is written into the dataset repo. The vectors are derived
from the publisher's text, so they stay in the user's cache until it's settled whether
they can be published.

`pdt embed REPO` builds them ahead of time; a search that needs them builds what's
missing first, which for a large release takes a few minutes.
"""

import hashlib
import os
import sys
import time

MODEL = "BAAI/bge-small-en-v1.5"
REVISION = "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a"   # the model's commit on Hugging Face, pinned
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
TEXT_VERSION = "CM-1"          # changes when text() changes, so old vectors aren't reused

_encoder = None               # tests replace this: (texts, is_query) -> array of unit vectors


def modules_by_name(groups):
    """name -> labels of the groups of kind module it's in, in the groups' order."""
    out = {}
    for g in groups or ():
        if g.get("kind") == "module":
            for m in g["members"]:
                labels = out.setdefault(m["name"], [])
                if (g.get("label") or g["id"]) not in labels:
                    labels.append(g.get("label") or g["id"])
    return out


def text(record, modules=()):
    """The text embedded for a record: label, question text, valid code labels, and
    "Module: " with the labels of the module groups it's in."""
    label = (record.get("label") or "").strip()
    question = " ".join(q.get("text", "") for q in record.get("questions", [])).strip()
    parts = [label, question]
    answers = [v["label"] for v in record.get("values") or []
               if v.get("kind") == "valid" and v.get("label")]
    if answers:
        parts.append("Answers: " + "; ".join(answers))
    if modules:
        parts.append("Module: " + "; ".join(modules))
    return "\n".join(p for p in parts if p)


def _key(t):
    return hashlib.sha256(f"{MODEL}\0{REVISION}\0{TEXT_VERSION}\0{t}".encode()).hexdigest()[:32]


def _numpy():
    try:
        import numpy as np
    except ImportError:
        raise RuntimeError("similarity search needs the embed extra: pip install 'pdt[embed]'") from None
    return np


def _default_encoder(texts, is_query):
    np = _numpy()
    for k, v in (("TOKENIZERS_PARALLELISM", "false"), ("TQDM_DISABLE", "1"),
                 ("HF_HUB_DISABLE_PROGRESS_BARS", "1"), ("TRANSFORMERS_VERBOSITY", "error")):
        os.environ.setdefault(k, v)
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        raise RuntimeError("similarity search needs the embed extra: pip install 'pdt[embed]'") from None
    global _model
    if "_model" not in globals():
        _model = SentenceTransformer(MODEL, revision=REVISION, device="cpu")
    prefix = QUERY_PREFIX if is_query else ""
    v = _model.encode([prefix + t for t in texts], batch_size=64, normalize_embeddings=True,
                      convert_to_numpy=True, show_progress_bar=False)
    return np.asarray(v, dtype=np.float32)


def encode(texts, is_query=False):
    return (_encoder or _default_encoder)(list(texts), is_query)


def cache_path(dataset):
    from .remote import cache_root
    return cache_root() / "embeddings" / MODEL.replace("/", "__") / f"{dataset}.npz"


def texts(records, groups=()):
    mods = modules_by_name(groups)
    return [text(r, mods.get(r["name"], ())) for r in records]


def vectors(dataset, records, progress=False, groups=()):
    """Unit vectors for records, one row each, from the cache; missing ones are embedded
    and added. Returns (matrix, number of distinct texts embedded now). Records with the
    same text share a vector. groups are the repo's groups, for the module labels."""
    np = _numpy()
    path = cache_path(dataset)
    cached = {}
    if path.exists():
        z = np.load(path)
        cached = dict(zip(z["keys"].tolist(), z["vectors"]))
    ts = texts(records, groups)
    keys = [_key(t) for t in ts]
    missing = sorted({k: t for k, t in zip(keys, ts) if k not in cached}.items())
    if missing:
        if progress:
            print(f"embedding {len(missing)} texts with {MODEL} (CPU; a large release takes "
                  "a few minutes)...", file=sys.stderr)
        start = time.time()
        new = encode([t for _, t in missing])
        cached.update(zip([k for k, _ in missing], new))
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp.npz")
        np.savez(tmp, keys=np.array(list(cached)), vectors=np.stack(list(cached.values())))
        os.replace(tmp, path)
        if progress:
            print(f"done in {time.time() - start:.0f} s; cached in {path}", file=sys.stderr)
    dim = len(next(iter(cached.values()))) if cached else 0
    matrix = np.stack([cached[k] for k in keys]) if keys else np.zeros((0, dim), np.float32)
    return matrix, len(missing)


def similarities(dataset, records, query, progress=False, groups=()):
    """Cosine similarity of each record's text to the query, as a list of floats."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("similar takes a query: a phrase in plain words")
    matrix, _ = vectors(dataset, records, progress=progress, groups=groups)
    if not len(records):
        return []
    q = encode([query], is_query=True)[0]
    return [float(s) for s in matrix @ q]
