"""Helpers for the Task 98 embedding experiments: load pdt-gss records, render
the text templates, and embed them with a cache.

Templates (planning/embeddings_design.md, Implementation):

    A   question text only
    B   label and question text
    C   label, question text and value labels
    Cs  C without generic response scales (value-label sets shared by many variables)
    D   C plus the names of the variable's subjects and batteries

Vectors are cached in cache/ (git ignores it): they're derived from NORC's text,
and whether to publish them is deferred to Stage 4.
"""

import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
GSS = HERE.parents[2] / "pdt-gss"
RELEASE = "7224r3a"
CACHE = HERE / "cache"

TEMPLATE_VERSION = "0.1"
TEMPLATES = ["A", "B", "C", "Cs", "D"]

# Stage 1 holds these topics out of Stage 0 (embeddings_design.md, Plan). Don't
# query them, pick examples from them, or colour maps by these subjects here.
HELD_OUT_SUBJECTS = {
    "Women", "Sex", "Gender", "Work", "Job", "Employment", "Unemployment",
    "Income", "Inequality, Income", "Poverty", "Economy", "Hours Worked",
    "Weeks Worked", "Financial Institutions And Banks",
}


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f]


def load_records(gss=GSS, release=RELEASE):
    """The release's records, with corrections applied to question text, in file order."""
    recs = read_jsonl(gss / "metadata" / "releases" / release / "variables.jsonl")
    code_lists = {c["id"]: c for c in read_jsonl(gss / "metadata" / "code_lists.jsonl")}
    by_name = {r["name"]: r for r in recs}
    for c in read_jsonl(gss / "metadata" / "corrections.jsonl"):
        t = c["target"]
        if t.get("release") not in (None, release) or t["name"] not in by_name:
            continue
        if t["field"] != "/questions/0/text":
            raise ValueError(f"correction {c['id']}: field {t['field']} not handled")
        by_name[t["name"]]["questions"][0]["text"] = c["corrected"]
    for r in recs:
        if "values" not in r and r.get("code_list") in code_lists:
            r["values"] = code_lists[r["code_list"]]["codes"]
    return recs


def load_groups(gss=GSS):
    """name -> list of subject labels, and name -> list of battery ids; plus the group records."""
    groups = read_jsonl(gss / "metadata" / "groups.jsonl")
    subjects, batteries = {}, {}
    for g in groups:
        label = g.get("label") or g["id"]
        for m in g["members"]:
            if g["kind"] == "subject":
                subjects.setdefault(m["name"], []).append(label)
            elif g["kind"] == "battery":
                batteries.setdefault(m["name"], []).append(g["id"])
    return subjects, batteries, groups


def question(r):
    return " ".join(q.get("text", "") for q in r.get("questions", [])).strip()


def valid_labels(r):
    return [v["label"] for v in r.get("values", []) if v.get("kind") == "valid" and v.get("label")]


def generic_scales(recs, min_count=20):
    """Value-label sets shared by at least min_count variables: response scales such as
    agree-disagree, which say how a question is answered but not what it's about."""
    counts = Counter(tuple(valid_labels(r)) for r in recs)
    return {k for k, n in counts.items() if n >= min_count and k}


def render(r, template, subjects=None, batteries=None, generic=None, battery_stems=None):
    label = (r.get("label") or "").strip()
    q = question(r)
    parts = []
    if template == "A":
        parts = [q or label]          # 14 records have no question text; fall back to the label
    else:
        parts = [label, q]
    if template in ("C", "Cs", "D"):
        labels = valid_labels(r)
        if template == "Cs" and tuple(labels) in (generic or set()):
            labels = []
        if labels:
            parts.append("Answers: " + "; ".join(labels))
    if template == "D":
        subs = (subjects or {}).get(r["name"], [])
        if subs:
            parts.append("Subjects: " + ", ".join(subs))
        bats = (batteries or {}).get(r["name"], [])
        if bats and battery_stems:
            parts.append("Battery: " + " / ".join(battery_stems[b][:200] for b in bats))
    return "\n".join(p for p in parts if p)


def render_all(recs, template, subjects=None, batteries=None, groups=None):
    generic = generic_scales(recs) if template == "Cs" else None
    stems = {g["id"]: g.get("stem", "") for g in groups or []}
    return [render(r, template, subjects, batteries, generic, stems) for r in recs]


def text_hash(texts):
    h = hashlib.sha256()
    for t in texts:
        h.update(t.encode())
        h.update(b"\0")
    return h.hexdigest()


_models = {}


# Prefixes each model expects on documents and on queries. BGE's query prefix is
# optional in v1.5; nomic's prefixes are required.
DOC_PREFIX = {"nomic-ai/nomic-embed-text-v1.5": "search_document: "}
QUERY_PREFIX = {"nomic-ai/nomic-embed-text-v1.5": "search_query: "}
MAX_SEQ = {"nomic-ai/nomic-embed-text-v1.5": 512}   # its limit is 8192; 512 keeps the CPU run short


def _restore_extended_mask(st_model):
    """nomic's remote code calls get_extended_attention_mask, which transformers 5
    removed. Put back the old method: an additive mask, 0 for tokens and a large
    negative number for padding, shaped (batch, 1, 1, seq)."""
    import torch
    inner = st_model[0].auto_model
    cls = type(inner)
    if hasattr(cls, "get_extended_attention_mask"):
        return

    def get_extended_attention_mask(self, attention_mask, input_shape, device=None, dtype=None):
        dtype = dtype or next(self.parameters()).dtype
        ext = attention_mask[:, None, None, :].to(dtype)
        return (1.0 - ext) * torch.finfo(dtype).min

    cls.get_extended_attention_mask = get_extended_attention_mask


def get_model(model_name):
    from sentence_transformers import SentenceTransformer
    if model_name not in _models:
        m = SentenceTransformer(model_name, device="cpu", trust_remote_code="nomic" in model_name)
        if model_name in MAX_SEQ:
            m.max_seq_length = MAX_SEQ[model_name]
        _restore_extended_mask(m)
        _models[model_name] = m
    return _models[model_name]


def embed(texts, model_name, batch_size=64, prefix=None):
    """Unit-length float32 vectors, one row per text. Documents get the model's
    document prefix unless prefix is given."""
    model = get_model(model_name)
    if prefix is None:
        prefix = DOC_PREFIX.get(model_name, "")
    texts = [prefix + t for t in texts]
    v = model.encode(texts, batch_size=batch_size, normalize_embeddings=True,
                     convert_to_numpy=True, show_progress_bar=False)
    return v.astype(np.float32)


def embed_cached(texts, model_name, tag):
    """Embed texts, reusing cache/<model>_<tag>.npz if the texts haven't changed."""
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"{model_name.replace('/', '__')}_{tag}.npz"
    h = text_hash(texts)
    if path.exists():
        z = np.load(path)
        if str(z["hash"]) == h:
            return z["vectors"]
    v = embed(texts, model_name)
    np.savez(path, vectors=v, hash=h)
    return v


BGE_QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


def embed_query(text, model_name, prefix=None):
    if prefix is None:
        prefix = QUERY_PREFIX.get(model_name, BGE_QUERY_PREFIX if "bge" in model_name.lower() else "")
    return embed([text], model_name, prefix=prefix)[0]


def truncation_report(texts, model_name):
    """How many texts exceed the model's input limit, and the longest."""
    model = get_model(model_name)
    tok = model.tokenizer
    limit = model.max_seq_length
    lens = np.array([len(tok(t, add_special_tokens=True)["input_ids"]) for t in texts])
    return {"limit": limit, "over": int((lens > limit).sum()), "max": int(lens.max()),
            "median": float(np.median(lens)), "lengths": lens}
