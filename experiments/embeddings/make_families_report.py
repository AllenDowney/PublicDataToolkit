"""Writes families_report.md: groups of near-identical GSS variables that share no battery,
as candidates for pdt-gss (Task 98, after round 7). Run: python make_families_report.py

Candidates come from embeddings (bge-small, template C): pairs with similarity 0.94 or
more whose members share no battery, joined into connected groups. Each pair is then
classified from the metadata alone, by rules fixed before reading the results:

  slot      same name stem, different number, asked in the same waves (a loop or roster)
  version   one name is the other plus a version suffix (v, nv, g, x, y, z), or the same
            numbered stem asked in different waves (income77, income82)
  same text identical question text, neither of the above
  other     anything else

A group's class is its most common pair type. Groups are connected components, so they
can chain: the minimum similarity within a group says how far apart its ends are.
"""

import re
from collections import Counter, defaultdict

import numpy as np

import gssembed as ge

THRESHOLD = 0.94
VERSION_SUFFIXES = ("nv", "v", "g", "x", "y", "z")

recs = ge.load_records()
subjects, batteries, groups = ge.load_groups()
names = [r["name"] for r in recs]
labels = [(r.get("label") or "").replace("|", "/") for r in recs]
qtext = [ge.question(r) for r in recs]
texts = ge.render_all(recs, "C", subjects, batteries, groups)
V = ge.embed_cached(texts, "BAAI/bge-small-en-v1.5", f"C-v{ge.TEMPLATE_VERSION}")
BAT = [set(batteries.get(n, [])) for n in names]
SUB = [set(subjects.get(n, [])) - {"Split Ballots"} for n in names]
WAVES = [frozenset(a["wave"] for a in r.get("availability", []) if "wave" in a) for r in recs]
N = len(names)

S = V @ V.T
np.fill_diagonal(S, -1)
iu, ju = np.where(np.triu(S, 1) >= THRESHOLD)
pairs = [(i, j) for i, j in zip(iu, ju) if not (BAT[i] & BAT[j])]


def numbered(n):
    m = re.match(r"^(.*?[a-z_])(\d+[a-z]?)$", n)
    return (m.group(1), m.group(2)) if m else (n, None)


def pair_type(i, j):
    a, b = names[i], names[j]
    (sa, na), (sb, nb) = numbered(a), numbered(b)
    if na and nb and sa == sb and na != nb:
        return "slot" if WAVES[i] == WAVES[j] else "version"
    short, long_ = sorted((a, b), key=len)
    if long_.startswith(short) and long_[len(short):] in VERSION_SUFFIXES:
        return "version"
    if qtext[i] and qtext[i] == qtext[j]:
        return "same text"
    return "other"


parent = list(range(N))


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


for i, j in pairs:
    parent[find(i)] = find(j)
members = defaultdict(list)
for x in range(N):
    members[find(x)].append(x)
edges = defaultdict(list)
for i, j in pairs:
    edges[find(i)].append(pair_type(i, j))
fams = []
for root, ms in members.items():
    if len(ms) < 2:
        continue
    types = Counter(edges[root])
    cls = types.most_common(1)[0][0]
    sub = S[np.ix_(ms, ms)]
    minsim = float(sub[~np.eye(len(ms), dtype=bool)].min())
    in_battery = sum(1 for m in ms if BAT[m])
    tagged = sum(1 for m in ms if SUB[m])
    waves = sorted(set().union(*(WAVES[m] for m in ms)))
    same_text = len({qtext[m] for m in ms}) == 1 and bool(qtext[ms[0]])
    fams.append(dict(ms=sorted(ms, key=lambda m: names[m]), cls=cls, types=types, minsim=minsim,
                     in_battery=in_battery, tagged=tagged, waves=waves, same_text=same_text))
fams.sort(key=lambda f: (-len(f["ms"]), names[f["ms"][0]]))


def pattern(ms):
    """Compact names: stems with their numbers collapsed (sbrel1-9), others listed."""
    by_stem = defaultdict(list)
    for m in ms:
        s, n = numbered(names[m])
        by_stem[s if n else names[m]].append(n)
    parts = []
    for s, ns in sorted(by_stem.items()):
        nums = [n for n in ns if n]
        if len(nums) >= 3:
            parts.append(f"{s}* ({len(nums)})")
        elif nums:
            parts += [s + n for n in sorted(nums)]
        else:
            parts.append(s)
    out = ", ".join(f"`{p}`" for p in parts[:8])
    return out + (f", and {len(parts) - 8} more" if len(parts) > 8 else "")


def span(w):
    return "?" if not w else (str(w[0]) if w[0] == w[-1] else f"{w[0]}-{w[-1]}")


CLASSES = ["slot", "version", "same text", "other"]
DESC = {
    "slot": "Loops and rosters: the same question about person 1 to n, each country, each group. "
            "A battery-like group the rule misses because the question has no lettered item.",
    "version": "Versions of one question: with and without a volunteered answer, the web grid "
               "version, ballot versions, brackets of different years. Candidates for a "
               "versions relation, not for batteries.",
    "same text": "Identical question text under names with no common pattern: often follow-ups "
                 "or items whose differences are only in the label.",
    "other": "Different names and different text: related items, or chains through a "
             "near-duplicate. Read these before trusting them.",
}

lines = [
    "# Question families outside any battery (GSS 7224r3a)",
    "",
    "Generated by [`make_families_report.py`](make_families_report.py) for Task 98; don't edit by hand. "
    "A list of candidates for pdt-gss, not a set of decisions: whether to change the battery rule, "
    "or to record versions, is a build question for pdt-gss.",
    "",
    "## How the list was made",
    "",
    f"- Pairs of variables whose text embeddings (bge-small-en-v1.5; label, question text and answer "
    f"labels) have similarity {THRESHOLD} or more, and which share no battery: {len(pairs):,} pairs.",
    f"- Joined into connected groups: {len(fams)} groups covering {sum(len(f['ms']) for f in fams):,} "
    "variables. A group can chain (A near B, B near C, A not near C); the minimum similarity within "
    "each group is shown.",
    "- Each pair classified from the metadata, by rules fixed before reading the results: `slot` (same "
    "name stem, different number, same waves), `version` (a version suffix, or the same numbered stem in "
    "different waves), `same text` (identical question text), `other`. A group's class is its most "
    "common pair type.",
    "- pdt-gss's battery rule (`battery_from_shared_stem`, `build/build_records.py`) groups variables whose "
    "question text ends in a lettered item (\"A. ...\") after an identical stem. Families whose questions "
    "have no lettered item fall outside it by construction.",
    "",
    "## Summary",
    "",
    "| Class | Groups | Variables | Groups of 3 or more | Variables with no subject | All one question text |",
    "|---|---|---|---|---|---|",
]
for c in CLASSES:
    fs = [f for f in fams if f["cls"] == c]
    nv = sum(len(f["ms"]) for f in fs)
    lines.append(f"| {c} | {len(fs)} | {nv:,} | {sum(len(f['ms']) >= 3 for f in fs)} | "
                 f"{sum(len(f['ms']) - f['tagged'] for f in fs):,} | {sum(f['same_text'] for f in fs)} |")
lines.append("")
for c in CLASSES:
    fs = [f for f in fams if f["cls"] == c]
    lines += [f"## {c[0].upper() + c[1:]} ({len(fs)} groups)", "", DESC[c], "",
              "| Variables | Names | Waves | Min similarity | Pair types | Example label |",
              "|---|---|---|---|---|---|"]
    for f in fs:
        t = ", ".join(f"{k} {v}" for k, v in f["types"].most_common())
        lines.append(f"| {len(f['ms'])} | {pattern(f['ms'])} | {span(f['waves'])} | {f['minsim']:.2f} | "
                     f"{t} | {labels[f['ms'][0]][:60]} |")
    lines.append("")

open("families_report.md", "w").write("\n".join(lines))
print(f"wrote families_report.md: {len(fams)} groups")
for c in CLASSES:
    print(c, sum(f["cls"] == c for f in fams))
