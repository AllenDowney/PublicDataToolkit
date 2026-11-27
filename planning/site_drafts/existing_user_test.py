"""Task 80 existing-user test: replace MarriageNSFG's file reading with pdt-nsfg, keep its recodes.

Reads MarriageNSFG's code and raw files; writes nothing there. For each female release, runs
MarriageNSFG's reader twice:
  orig  as written (its own file reading and missing-code handling);
  pdt   with only the file-reading call (read_resp, pd.read_fwf, pyreadstat.read_sas7bdat) replaced by
        pdt.extract.extract on pdt-nsfg's converted files.
Mode A ("drop-in"): pdt's values with NCHS's codes put back, so the reader's own code runs on the same
input. Mode B ("pdt missing"): missing codes are empty, as an extract gives them by default.
"""
import sys, json, warnings
from pathlib import Path

sys.path.insert(0, str(Path.home() / "MarriageNSFG"))
sys.path.insert(0, str(Path.home() / "PublicDataToolkit" / "lib"))
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import pyreadstat
from nsfg import marriage
from pdt.extract import extract

NSFG = Path.home() / "pdt-nsfg"
RELEASE = {1982: "1982", 1988: "1988", 1995: "1995", 2002: "2002", 2010: "2006-2010", 2013: "2011-2013",
           2015: "2013-2015", 2017: "2015-2017", 2019: "2017-2019", 2023: "2022-2023"}
STATE = {"release": None, "mode": None, "log": []}


def pdt_names(release):
    return [json.loads(l)["name"] for l in open(NSFG / f"metadata/releases/{release}/female/variables.jsonl")]


def pdt_frame(release, wanted):
    """wanted: {pdt name: MarriageNSFG column}. Returns the frame with MarriageNSFG's columns."""
    ex = extract(NSFG, release, list(wanted), table="female", codes=(STATE["mode"] == "A"))
    f = ex.frame
    out = pd.DataFrame(index=f.index)
    lower = {c.upper(): c for c in f.columns}
    for name, col in wanted.items():
        s = f[lower[name.upper()]]
        if STATE["mode"] == "A":
            code = f.get(lower[name.upper()] + "__code")
            if code is not None:
                s = s.astype("float64").where(s.notna(), pd.to_numeric(code, errors="coerce"))
        out[col] = pd.to_numeric(s, errors="coerce").astype("float64") if s.dtype != object else s
    STATE["log"].append(ex.report)
    return out


def fake_read_resp(dct, dat, usecols=None, **kw):
    have = {n.upper(): n for n in pdt_names(STATE["release"])}
    missing = [c for c in usecols if c.upper() not in have]
    if missing:
        raise KeyError(f"pdt-nsfg {STATE['release']} has no {missing}")
    return pdt_frame(STATE["release"], {have[c.upper()]: c for c in usecols})


def fake_read_fwf(path, colspecs=None, names=None, **kw):
    pdt = [n for n in pdt_names(STATE["release"]) if n != "CASEID"]
    assert len(pdt) == len(names), (STATE["release"], pdt, names)
    return pdt_frame(STATE["release"], dict(zip(pdt, names)))


def fake_read_sas(path, usecols=None, **kw):
    have = {n.upper(): n for n in pdt_names(STATE["release"])}
    missing = [c for c in usecols if c.upper() not in have]
    if missing:
        raise KeyError(f"pdt-nsfg {STATE['release']} has no {missing}")
    return pdt_frame(STATE["release"], {have[c.upper()]: c for c in usecols}), None


def run(year, mode):
    real = (marriage.read_resp, pd.read_fwf, pyreadstat.read_sas7bdat)
    if mode:
        STATE.update(release=RELEASE[year], mode=mode)
        marriage.read_resp, pd.read_fwf, pyreadstat.read_sas7bdat = fake_read_resp, fake_read_fwf, fake_read_sas
    try:
        return getattr(marriage, f"read_fem_resp_{year}")()
    finally:
        marriage.read_resp, pd.read_fwf, pyreadstat.read_sas7bdat = real


def same(a, b):
    a = a.reset_index(drop=True); b = b.reset_index(drop=True)
    if a.dtype == bool or b.dtype == bool or a.dtype == object or b.dtype == object:
        aa, bb = a.astype(object).where(a.notna(), None), b.astype(object).where(b.notna(), None)
        return pd.Series([x == y or (x is None and y is None) for x, y in zip(aa, bb)])
    a, b = pd.to_numeric(a, errors="coerce"), pd.to_numeric(b, errors="coerce")
    return (np.isclose(a, b, equal_nan=True, rtol=1e-9, atol=1e-6))


def compare(year, orig, new):
    rows = []
    if len(orig) != len(new):
        rows.append(("ROWS", f"{len(orig)} vs {len(new)}"))
        return rows
    for col in orig.columns:
        if col not in new.columns:
            rows.append((col, "missing in pdt version"))
            continue
        eq = pd.Series(same(orig[col], new[col]))
        bad = (~eq).sum()
        if bad:
            i = np.flatnonzero(~eq.values)[:4]
            ex = [(orig[col].iloc[j], new[col].iloc[j]) for j in i]
            rows.append((col, f"{bad} rows differ, e.g. (orig, pdt) {ex}"))
    return rows


if __name__ == "__main__":
    years = [int(y) for y in sys.argv[1:]] or list(RELEASE)
    for year in years:
        orig = run(year, None)
        for mode in ("A", "B"):
            try:
                new = run(year, mode)
            except Exception as e:
                print(f"{year} {mode}: ERROR {type(e).__name__}: {e}")
                continue
            diffs = compare(year, orig, new)
            print(f"{year} {mode}: {len(orig)} rows, {len(orig.columns)} columns, "
                  f"{'identical' if not diffs else str(len(diffs)) + ' columns differ'}")
            for col, msg in diffs:
                print(f"    {col}: {msg}")
        sys.stdout.flush()
