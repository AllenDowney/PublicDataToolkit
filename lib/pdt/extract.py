"""Build an extract from a release in the common format (STANDARD.md §8).

The user names the variables, the waves, and what to do with each missing type;
the extract has no analysis choices of its own. A dataset repo's
`scripts/extract.py` calls `main`; code can call `extract`.

    extract(root, release, variables, table=None, missing=None, unresolved=None,
            waves=None, codes=False, not_asked_from_availability=False,
            exact_text=False, original=False, published_names=False) -> Extract(frame, report)

- Reads `data/processed/<dataset>-<release>[-<table>].parquet` (`make data` writes it)
  and warns if it was built from other records, corrections or code lists.
- Every variable is recoded with `pdt.data.recode`, using the corrected record
  (variables.jsonl with corrections.jsonl applied, as the file was split).
  `missing` maps missing types to replacements ({"dk": "DK", "refused": "DK"});
  a missing value whose types aren't all given stays null. Unresolved codes stay
  null unless `unresolved` is given.
- `waves` keeps the rows whose wave is listed, using the dataset's wave column
  (`dimensions.wave.column` in dataset.yaml: GSS `year`, ANES `VCF0004`). A
  dataset whose waves are its releases (the NSFG) has no wave column; pick the
  release instead.
- `codes=True` keeps each variable's code column (`<name>__code`) beside it.
- Columns are named by the records' names, in the dataset's standard case where it declares one
  (`naming.standard_case`: the NSFG's `CASEID` in every release). `published_names=True` names
  them as the publisher's file does (`CaseID` in 2022-2023), and the report says which changed.
- `original=True` gives each value as the publisher's file has it, missing-value codes included
  (98, not null), rebuilt from the value and code columns with `pdt.data.rebuild`, as `make data`
  checks it. For checking existing code against the extract: `missing`, `unresolved` and
  `not_asked_from_availability` don't apply, and text keeps its spaces. A publisher token such as
  Stata's `.d` comes back as its text.
- A variable stored without its decimal point (`implied_decimals`, a CPS weight of 255212 for
  2552.12) is divided, and the report says so; `original=True` keeps the stored number.
- Text answers lose leading and trailing spaces, which a fixed-width file pads them with
  (the NSFG's 2002 CASEID, declared str12, is "        2298"); the report says which
  variables and how many values. `exact_text=True` keeps them as the file has them. Codes
  and the converted files are never changed.
- `not_asked_from_availability=True` (off by default) splits a missing code whose types
  include not_asked by each variable's availability: not_asked in waves outside it, its
  other types inside (pdt.data.recode). It needs the dataset's wave column. A cumulative
  file such as the YRBSS combined datasets uses one blank for both.

The report says what the extract relied on, and in particular every inferred
correction (STANDARD.md §5.3): a code classified as missing only because of one
(ANES 2024 -1 -> inap), and a code made a valid value by one (ANES VCF0878's
2024 code 2). Warnings from recode go into the report as well as to the caller.
"""

import argparse
import re
import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from . import data
from .check import Repo
from .release import PROCESSED, file_name, records_sha256, variables_path
from .search import apply_corrections


@dataclass
class Extract:
    frame: pd.DataFrame
    report: list = field(default_factory=list)


def _find(records, name):
    """The record for name: exact, or ignoring case when that's unambiguous."""
    if name in records:
        return name
    hits = [n for n in records if n.lower() == name.lower()]
    if len(hits) == 1:
        return hits[0]
    raise KeyError(f"no variable {name!r}" + (f"; did you mean one of {hits}?" if hits else ""))


def _names(records, name, report):
    """The records a name stands for: itself (_find), or, for a pattern with *, ? or [...], every
    record it matches, in the records' order ('TUFNWGTP[0-9]*': ATUS's 160 replicate weights)."""
    if not any(c in name for c in "*?["):
        return [_find(records, name)]
    from fnmatch import fnmatchcase
    hits = [n for n in records if fnmatchcase(n, name)]
    if not hits:
        raise KeyError(f"no variable matches {name!r}")
    report.append(f"{name}: {len(hits):,} variables, {hits[0]} to {hits[-1]}")
    return hits


def corrected(repo, release, table):
    """{name: corrected record}, and {name: [applied corrections]} with id, field and confidence."""
    records, applied = {}, {}
    for r in repo.tables[release][table]:
        records[r["name"]], applied[r["name"]] = apply_corrections(r, release, table, repo.corrections)
    return records, applied


def inferred_codes(record, applied):
    """{code text: [correction ids]} for codes whose entry in `values` an inferred correction set."""
    out = {}
    for a in applied:
        m = re.fullmatch(r"/values/(\d+)(?:/.*)?", a["field"])
        if a["confidence"] == "inferred" and m and int(m.group(1)) < len(record.get("values", [])):
            text = data.code_text(record["values"][int(m.group(1))]["code"])
            out.setdefault(text, []).append(a["id"])
    return out


def _typed(series, like):
    """Back to the value column's dtype when the recoded column holds only nulls and numbers
    (a text replacement, such as "DK", keeps it as objects)."""
    present = [x for x in series.tolist() if not data.is_null(x)]
    if not all(data.is_number(x) for x in present):
        return series
    try:
        if str(like.dtype) in {"Int64", "int64"}:
            whole = all(data.as_float(x).is_integer() for x in present)
            return series.astype("Int64" if whole else "Float64")
        if str(like.dtype) in {"Float64", "float64"}:
            return series.astype("Float64")
        return series.astype(like.dtype)
    except (TypeError, ValueError):
        return series


def _strip_text(series, values, keep=frozenset()):
    """series with its text answers stripped of surrounding spaces, how many changed, and how many
    were kept because they are listed codes. Only cells whose value column holds an answer are
    touched, so a replacement for a missing type stays as given. A cell equal to one of `keep` (the
    record's valid codes, as text) stays as it is: HINTS 7 codes Non-Appalachia as " ", and
    stripping it would leave an empty cell that CSV readers take as missing."""
    if series.dtype != object:
        return series, 0, 0
    answer = values.reset_index(drop=True).map(lambda x: isinstance(x, str)).to_numpy()
    out, n, kept = series.copy(), 0, 0
    for i, (x, is_answer) in enumerate(zip(series.tolist(), answer)):
        if is_answer and isinstance(x, str) and x != x.strip():
            if x in keep:
                kept += 1
                continue
            out.iloc[i] = x.strip()
            n += 1
    return out, n, kept


def extract(root, release, variables, table=None, missing=None, unresolved=None, waves=None, codes=False,
            not_asked_from_availability=False, exact_text=False, original=False, published_names=False):
    """The extract asked for, and a report of what it relied on (see the module docstring)."""
    root = Path(root)
    repo = Repo.load(root)
    if release not in repo.tables:
        raise KeyError(f"no release {release!r}; releases: {list(repo.tables)}")
    if table not in repo.tables[release]:
        raise KeyError(f"release {release} has tables {[t for t in repo.tables[release] if t]}; name one with table=")
    missing = dict(missing or {})
    report = []
    path = root / PROCESSED / file_name(repo.dataset["id"], release, table)
    if not path.exists():
        raise FileNotFoundError(f"{path} doesn't exist; run `make data` in {root}")

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        ident = data.check_identity(path, repo.dataset["id"], release,
                                    records_sha256(root, release, table))
        corr = root / "metadata" / "corrections.jsonl"
        if ident and ident.get("corrections_sha256") != (data.metadata_sha256(corr) if corr.exists() else None):
            warnings.warn(f"{path.name} was built with other corrections; rebuild it with `make data`",
                          data.MetadataMismatch)
        lists = root / "metadata" / "code_lists.jsonl"
        if ident and "code_lists_sha256" in ident and ident["code_lists_sha256"] != (
                data.metadata_sha256(lists) if lists.exists() else None):
            warnings.warn(f"{path.name} was built with other code lists; rebuild it with `make data`",
                          data.MetadataMismatch)

        records, applied = corrected(repo, release, table)
        names = list(dict.fromkeys(n for v in variables for n in _names(records, v, report)))
        wave_col = (repo.dataset.get("dimensions", {}).get("wave") or {}).get("column")
        if (waves is not None or not_asked_from_availability) and not wave_col:
            raise ValueError(f"{repo.dataset['id']} has no wave column; its waves are its releases")
        wave_name = _find(records, wave_col) if waves is not None or not_asked_from_availability else None
        cols = list(dict.fromkeys(names + ([wave_name] if wave_name else [])))
        read_cols = [c for n in cols for c in (n, n + data.CODE_SUFFIX)]
        available = set(pq.read_schema(path).names)
        frame = data.read(path, columns=[c for c in read_cols if c in available])
        missing_cols = [n for n in cols if n not in available]
        if missing_cols:
            raise KeyError(f"{path.name} has no column(s) {missing_cols}; rebuild it with `make data`")

        if waves is not None:
            wanted = {float(w) for w in waves}
            keep = frame[wave_name].map(lambda w: not data.is_null(w) and float(w) in wanted)
            frame = frame[keep.astype(bool)]
            present = sorted({data.as_float(w) for w in frame[wave_name] if not data.is_null(w)})
            shown = ", ".join(str(int(w)) if w.is_integer() else str(w) for w in present)
            report.append(f"waves: {len(frame):,} rows, {wave_name} in {len(present)} of the {len(set(waves))} "
                          f"asked for: {shown}")

        if original and (missing or unresolved is not None or not_asked_from_availability):
            raise ValueError("original=True gives the publisher's codes; it doesn't take missing, unresolved "
                             "or not_asked_from_availability")
        out = {}
        for name in names:
            rec, done = records[name], applied[name]
            if original:
                raw = data.rebuild(frame[[c for c in (name, name + data.CODE_SUFFIX) if c in frame]],
                                   {name: rec}, (ident or {}).get("tokens", frame.attrs.get("pdt_tokens", {})))
                series = raw[name].map(lambda x: str(x) if isinstance(x, data.Code) else x)
                out[name] = _typed(series, frame[name])
                if codes and name + data.CODE_SUFFIX in frame:
                    out[name + data.CODE_SUFFIX] = frame[name + data.CODE_SUFFIX]
                continue
            series = data.recode(frame, rec, unresolved=unresolved, inferred=inferred_codes(rec, done),
                                 not_asked_from_availability=not_asked_from_availability,
                                 waves=wave_name if not_asked_from_availability else None, **missing)
            split = series.attrs.get("not_asked_split")
            if split and (split["not_asked"] or split["other"]):
                report.append(f"{name}: not_asked from availability: {split['not_asked']:,} missing values in waves "
                              f"outside its availability read as not_asked, {split['other']:,} inside it as "
                              "their other types")
            out[name] = _typed(series, frame[name])
            places = rec.get("implied_decimals")
            if places:
                out[name] = pd.to_numeric(out[name], errors="coerce") / 10 ** places
                report.append(f"{name}: divided by {10 ** places:,}, its {places} implied decimal place"
                              f"{'s' if places > 1 else ''} (original=True, or --original, keeps the stored number)")
            if not exact_text:
                listed = {v["code"] for v in rec.get("values", []) if v.get("kind") == "valid"
                          and isinstance(v.get("code"), str)}
                out[name], n, kept = _strip_text(out[name], frame[name], listed)
                if n:
                    report.append(f"{name}: leading and trailing spaces removed from {n:,} text values "
                                  "(exact_text=True, or --exact-text, keeps them)")
                if kept:
                    shown = ", ".join(repr(c) for c in sorted(c for c in listed if c != c.strip()))
                    report.append(f"{name}: {kept:,} values kept with their spaces, because they are listed "
                                  f"codes ({shown}); a CSV reader may still read a blank one as missing")
            if codes and name + data.CODE_SUFFIX in frame:
                out[name + data.CODE_SUFFIX] = frame[name + data.CODE_SUFFIX]
            for a in done:
                if a["confidence"] == "inferred" and not re.fullmatch(r"/values/\d+(?:/.*)?", a["field"]):
                    report.append(f"{name}: {a['field']} comes from inferred correction {a['id']}")
            for a in done:
                m = re.fullmatch(r"/values/(\d+)", a["field"])
                if a["confidence"] == "inferred" and m:
                    v = rec["values"][int(m.group(1))]
                    if v["kind"] == "valid":
                        n = int((frame[name].map(lambda x, c=v["code"]: not data.is_null(x) and x == c)).sum())
                        report.append(f"{name}: value {data.code_text(v['code'])} ({n} values) is valid, "
                                      f"labeled {v.get('label')!r}, only because of inferred correction {a['id']}")
    for w in caught:
        report.append(f"{w.category.__name__}: {w.message}")
        warnings.warn_explicit(w.message, w.category, w.filename, w.lineno)

    result = pd.DataFrame(out, index=frame.index).reset_index(drop=True)
    if published_names:
        spelled = {n: records[n]["published_name"] for n in names if records[n].get("published_name")}
        if spelled:
            result = result.rename(columns={**spelled, **{n + data.CODE_SUFFIX: p + data.CODE_SUFFIX
                                                          for n, p in spelled.items()}})
            report.append("named as the publisher's file names them: "
                          + ", ".join(f"{n} as {p}" for n, p in spelled.items()))
    report.insert(0, f"{repo.dataset['id']} {release}" + (f"/{table}" if table else "")
                  + f": {len(result):,} rows, {len(names)} variables, from {path.name}")
    if original:
        report.insert(1, "every value as the publisher's file has it, missing-value codes included")
    elif missing:
        report.insert(1, "missing types replaced: " + ", ".join(f"{k}={v!r}" for k, v in missing.items())
                      + "; every other missing value is null")
    else:
        report.insert(1, "every missing value is null")
    return Extract(result, report)


# ------------------------------------------------------------------- CLI


def _value(text):
    """A replacement from the command line: null, a number, or text."""
    if text.lower() in {"null", "none", "na", "nan"}:
        return None
    try:
        number = float(text)
        return int(number) if number.is_integer() else number
    except ValueError:
        return text


def _waves(text):
    out = []
    for part in text.split(","):
        if re.fullmatch(r"\d+-\d+", part.strip()):
            lo, hi = map(int, part.split("-"))
            out += list(range(lo, hi + 1))
        else:
            out.append(_value(part.strip()))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="extract.py",
        description="Write an extract from a release in the common format (run `make data` first).")
    p.add_argument("root", help="the dataset repo")
    p.add_argument("--release", required=True)
    p.add_argument("--table", help="the table, for a release with several")
    p.add_argument("--vars", required=True, help="comma-separated variable names, or @file with one per line; "
                   "a name with * or [0-9] matches several (quote it in the shell)")
    p.add_argument("--missing", nargs="*", default=[], metavar="TYPE=VALUE",
                   help="replace a missing type, e.g. dk=DK refused=DK inap=null; others become null")
    p.add_argument("--unresolved", help="a value for unresolved and undocumented codes (default: null)")
    p.add_argument("--waves", help="e.g. 2000-2024 or 1972,1974; uses the dataset's wave column")
    p.add_argument("--codes", action="store_true", help="keep each variable's code column")
    p.add_argument("--original", action="store_true",
                   help="every value as the publisher's file has it, missing-value codes included "
                        "(to check existing code against the extract)")
    p.add_argument("--not-asked-from-availability", action="store_true",
                   help="read a code whose types include not_asked as not_asked outside the variable's "
                        "availability and as its other types inside it")
    p.add_argument("--exact-text", action="store_true",
                   help="keep the spaces around text answers, as the file has them")
    p.add_argument("--published-names", action="store_true",
                   help="name the columns as the publisher's file does (e.g. CaseID), not in the "
                        "dataset's standard case (CASEID)")
    p.add_argument("--out", required=True, help="output file: .parquet or .csv")
    args = p.parse_args(argv)

    names = (Path(args.vars[1:]).read_text().split() if args.vars.startswith("@")
             else [n.strip() for n in args.vars.split(",") if n.strip()])
    missing = {}
    for item in args.missing:
        key, _, value = item.partition("=")
        missing[key.strip()] = _value(value)
    result = extract(args.root, args.release, names, table=args.table, missing=missing,
                     unresolved=_value(args.unresolved) if args.unresolved is not None else None,
                     waves=_waves(args.waves) if args.waves else None, codes=args.codes,
                     not_asked_from_availability=args.not_asked_from_availability,
                     exact_text=args.exact_text, original=args.original,
                     published_names=args.published_names)
    out = Path(args.out)
    if out.suffix == ".csv":
        result.frame.to_csv(out, index=False)
    else:
        result.frame.to_parquet(out, index=False)
    for line in result.report:
        print(line, file=sys.stderr)
    print(f"wrote {out}", file=sys.stderr)
    return 0
