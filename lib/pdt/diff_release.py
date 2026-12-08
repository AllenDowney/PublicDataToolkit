"""What a new release's codebook changes for this repository's slice, before its records are built:
`pdt diff-release REPO OLD NEW [--table T] [--slice FILE]` (alpha round 2, §2.7; green 4, yellow 7).

OLD and NEW are each a release id in REPO (its records, metadata/releases/<id>/...) or a JSONL file of
codebook entries in the record format, as the repository's own parser writes them for a whole codebook.
The parser is the repository's; the comparison is shared.

The slice is the names this repository keeps: by default the old release's records (OLD a release id),
or one name per line in --slice. Names match ignoring case. It reports:

- absent: slice names the new codebook doesn't have (dropped, or renamed: look for them in `new`);
- changed: slice names in both whose documentation differs, with the relations the records show
  (pdt.diff.relations) and what differs; `same_item` ones are counted, not listed;
- new: names in the new codebook that the old one didn't have (candidates to add, or a rename's other half);
- parse: entries, and the share of entries with no label, question or values, on each side. A new codebook
  that parsed incompletely shows as fewer entries or many more empty fields (yellow 7: BRFSS 2025's PDF
  converted to HTML, and 2024's U+FFFD).

It reads and prints; it writes nothing.
"""

import argparse
import json
import sys
from pathlib import Path

from .check import Repo, read_jsonl
from .diff import compare_pair, relations

FIELDS = (("label", lambda r: r.get("label")), ("question", lambda r: (r.get("questions") or [{}])[0].get("text")),
          ("values", lambda r: r.get("values")))
EMPTIER = 0.10          # a field empty in this much more of the new entries than the old is flagged
FEWER = 0.80            # fewer than this share of the old entries is flagged, when both sides are whole codebooks


def entries(repo, side, table):
    """(records, whole): a release's records in the repo (the slice, not a whole codebook), or a JSONL file's."""
    if repo is not None and side in repo.tables:
        if table not in repo.tables[side]:
            raise SystemExit(f"release {side} has no table {table!r}; tables: {[t for t in repo.tables[side] if t]}")
        return list(repo.tables[side][table]), False
    path = Path(side)
    if not path.exists():
        raise SystemExit(f"{side} is neither a release in the repo nor a file")
    return read_jsonl(path), True


def parse_counts(recs):
    n = len(recs)
    return {"entries": n, **{f"no_{name}": (sum(not get(r) for r in recs) / n if n else 0.0) for name, get in FIELDS}}


def diff_release(old, new, slice_names=None, old_whole=False, new_whole=True):
    """The comparison, as a dict (see the module docstring)."""
    by_old = {r["name"].upper(): r for r in old}
    by_new = {r["name"].upper(): r for r in new}
    names = [n.upper() for n in (slice_names or [r["name"] for r in old])]
    absent = [by_old.get(n, {}).get("name", n) for n in names if n not in by_new]
    changed, same = [], 0
    for n in names:
        if n in by_old and n in by_new:
            c = compare_pair(by_old[n], by_new[n])
            rel = relations(c)
            if rel == ["same_item"]:
                same += 1
            else:
                changed.append({"name": by_new[n]["name"], "relations": rel,
                                "what": sorted(k for k in c if k != "question_number")})
    new_names = [r["name"] for k, r in by_new.items() if k not in by_old]
    pa, pb = parse_counts(old), parse_counts(new)
    flags = []
    for name, _ in FIELDS:
        if pb[f"no_{name}"] > pa[f"no_{name}"] + EMPTIER:
            flags.append(f"{pb[f'no_{name}']:.0%} of the new entries have no {name}, against {pa[f'no_{name}']:.0%} "
                         "of the old: check the parse")
    if old_whole and new_whole and pa["entries"] and pb["entries"] < FEWER * pa["entries"]:
        flags.append(f"the new codebook has {pb['entries']:,} entries, against {pa['entries']:,}: check the parse")
    return {"absent": absent, "changed": changed, "same": same, "new": new_names,
            "parse": {"old": pa, "new": pb, "flags": flags, "old_is_slice": not old_whole}}


def text(result, shown=30):
    lines = [f"absent from the new codebook: {len(result['absent'])}"]
    lines += [f"  {n}" for n in result["absent"]]
    lines.append(f"changed: {len(result['changed'])} (and {result['same']} the same)")
    lines += [f"  {c['name']}: {', '.join(c['relations'])} ({', '.join(c['what'])})" for c in result["changed"]]
    lines.append(f"new in the codebook: {len(result['new'])}")
    lines += [f"  {n}" for n in result["new"][:shown]]
    if len(result["new"]) > shown:
        lines.append(f"  ... and {len(result['new']) - shown} more")
    p = result["parse"]
    lines.append("parse: " + "; ".join(
        f"{side} {p[side]['entries']:,} entries, " + ", ".join(f"{p[side]['no_' + f]:.0%} no {f}" for f, _ in FIELDS)
        for side in ("old", "new")) + (" (old is this repository's slice, not a whole codebook)"
                                        if p["old_is_slice"] else ""))
    lines += [f"  warning: {f}" for f in p["flags"]]
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(prog="pdt diff-release",
                                description="What a new release's codebook changes for this repository's slice.")
    p.add_argument("repo", help="the dataset repo")
    p.add_argument("old", help="a release id in the repo, or a JSONL file of parsed codebook entries")
    p.add_argument("new", help="a release id in the repo, or a JSONL file of parsed codebook entries")
    p.add_argument("--table", help="the table, for releases with tables")
    p.add_argument("--slice", help="the names to follow, one per line (default: the old release's records)")
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    args = p.parse_args(argv)
    repo = Repo.load(args.repo)
    old, old_whole = entries(repo, args.old, args.table)
    new, new_whole = entries(repo, args.new, args.table)
    names = Path(args.slice).read_text().split() if args.slice else None
    result = diff_release(old, new, names, old_whole, new_whole)
    print(json.dumps(result, indent=1) if args.json else text(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
