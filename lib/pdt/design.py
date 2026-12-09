"""The survey design in dataset.yaml (STANDARD.md §2.1): which design applies, and its weights
and replicate weights as plain column names.

`design` can be set for the dataset, a release or a table; the most specific one applies,
whole (a table's design replaces the release's; they aren't merged).

    effective_design(dataset, "2003-2025", "summary")   -> the design dict, or None
    weight_names(design)                -> ["TUFNWGTP", "TU20FWGT"]
    weight_names(design, wave=2020)     -> ["TUFNWGTP", "TU20FWGT"]   (a plain name applies to every wave)
    weight_names(design, wave=2019)     -> ["TUFNWGTP"]               ({name: TU20FWGT, waves: [2020]})
    replicate_columns(design, columns)  -> ("replicates", ["TUFNWGTP001", ..., "TUFNWGTP160"])
    replicate_sets(design)              -> [("WGTHHCY", {"replicates": ...}), ("V2116", ...)]

A weight is a name or {name, waves[, applies_to, replicates, note]}. Replicates are named by `variables`, or by a
`prefix` and a count `n`; the numbers may be zero-padded (TUFNWGTP001) or not (W_FSTURWT1), so
replicate_columns matches the prefix against the table's actual columns when it has them.
"""

import re


def effective_design(dataset, release_id=None, table_id=None):
    """The design that applies to a table: its own, else its release's, else the dataset's."""
    release = next((r for r in dataset.get("releases", []) if r.get("id") == release_id), None)
    if release is not None and table_id is not None:
        table = next((t for t in release.get("tables", []) if t.get("id") == table_id), None)
        if table is not None and table.get("design") is not None:
            return table["design"]
    if release is not None and release.get("design") is not None:
        return release["design"]
    return dataset.get("design")


def _waves_match(waves, wave):
    return wave is None or any(str(w) == str(wave) for w in waves)


def weight_names(design, wave=None):
    """The weights' names, in order. With `wave`, only those that apply to it."""
    out = []
    for w in (design or {}).get("weights", []):
        if isinstance(w, str):
            out.append(w)
        elif _waves_match(w.get("waves", []), wave):
            out.append(w["name"])
    return out


def replicate_columns(design, columns=None):
    """(table or None, [names]) of the replicate weights.

    `table` is design.replicates.table: None means the same table as the design. With
    `columns` (the names in that table: records or data), prefix + n matches the columns that
    are the prefix followed by a number 1..n, padded or not, in numeric order. Without it, the
    names are generated unpadded (prefix1 ... prefixn)."""
    rep = (design or {}).get("replicates")
    if not rep:
        return None, []
    table = rep.get("table")
    if rep.get("variables"):
        return table, list(rep["variables"])
    prefix, n = rep["prefix"], rep["n"]
    if columns is None:
        return table, [f"{prefix}{i}" for i in range(1, n + 1)]
    pattern = re.compile(re.escape(prefix) + r"(\d+)")
    found = []
    for c in columns:
        m = pattern.fullmatch(c)
        if m and 1 <= int(m.group(1)) <= n:
            found.append((int(m.group(1)), c))
    return table, [c for _, c in sorted(found)]


INHERITED = ("method", "fay_factor", "table", "key")


def replicate_sets(design):
    """[(weight, design-like {"replicates": ...})], one per replicate set: design.replicates, for the
    first weight, and each weight's own `replicates` (NCVS: one set per weight), which takes the
    method, Fay factor, table and key from design.replicates unless it gives its own. Each second
    item can be passed wherever a design is (replicate_columns, replicate_key)."""
    base = (design or {}).get("replicates")
    names = weight_names(design)
    out = [(names[0] if names else None, {"replicates": base})] if base else []
    for w in (design or {}).get("weights") or []:
        if isinstance(w, dict) and w.get("replicates"):
            rep = {**{k: v for k, v in (base or {}).items() if k in INHERITED}, **w["replicates"]}
            out.append((w["name"], {"replicates": rep}))
    return out


def replicate_key(design):
    """design.replicates.key: the columns the replicate table joins on, or []."""
    return list(((design or {}).get("replicates") or {}).get("key") or [])


def weights_by_wave(design):
    """{wave as text: weight name} when every weight is declared for its own waves and no wave has two
    (ATUS: TUFNWGTP for every year but 2020, TU20FWGT for 2020), so each row's weight follows from its
    wave; else None. Used by load(design=True) with no weight= (pdt-atus #1)."""
    out = {}
    for w in (design or {}).get("weights") or []:
        if isinstance(w, str) or not w.get("waves") or w.get("applies_to"):
            return None
        for wave in w["waves"]:
            key = str(int(wave)) if isinstance(wave, float) and wave.is_integer() else str(wave)
            if key in out:
                return None
            out[key] = w["name"]
    return out if len(set(out.values())) > 1 else None


METHODS = {"sdr": "successive difference replication", "brr": "balanced repeated replication",
           "fay": "Fay's method", "jk1": "the delete-one jackknife (JK1)", "jkn": "the stratified jackknife (JKn)",
           "bootstrap": "the bootstrap"}


def variance_formula(method, n, fay_factor=None):
    """The replicate variance of an estimate, θ from the full weight and θr from replicate r of n, as
    text; None where it depends on more than the method and n (JKn's strata, the bootstrap's scaling)."""
    if method == "fay" and fay_factor:
        k = fay_factor
        scale = 1 / (n * (1 - k) ** 2)
        whole = round(4 / n, 12) == round(scale, 12)
        return (f"Var(θ) = {'4' if whole else f'1/({n}·(1−{k})²)'}"
                + (f"/{n}" if whole else "") + " · Σ (θr − θ)², over the replicates")
    if method == "brr":
        return f"Var(θ) = 1/{n} · Σ (θr − θ)², over the replicates"
    if method == "sdr":
        return f"Var(θ) = 4/{n} · Σ (θr − θ)², over the replicates"
    if method == "jk1":
        return f"Var(θ) = ({n}−1)/{n} · Σ (θr − θ)², over the replicates"
    return None


def replicate_info(d, rel, tab, repo, weight, by_wave_weights):
    """Each replicate set that goes with the weight load uses (pdt-atus #2): its weight, table, key, columns,
    method and variance formula, and the load call that gets it. With weights by wave, the sets of every
    weight used, each saying which weight it is for."""
    out = []
    used = by_wave_weights or [weight]
    for w, rd in replicate_sets(d):
        if w not in used:
            continue
        rep = rd["replicates"]
        rtab = rep.get("table") or tab
        names = [x["name"] for x in (repo.tables.get(rel, {}).get(rtab, []) if repo else [])] or None
        _, cols = replicate_columns(rd, names)
        if not cols:
            continue
        n = len(cols)
        key = list(rep.get("key") or [])
        m = re.fullmatch(r"(.*?)(0*)1", cols[0])
        listed = (f"[f\"{m.group(1)}{{i:0{len(cols[0]) - len(m.group(1))}d}}\" for i in range(1, {n + 1})]"
                  if m and cols[-1] == f"{m.group(1)}{n:0{len(cols[0]) - len(m.group(1))}d}" else repr(cols))
        call = (f"load(repo, {listed}" + (f", table={rtab!r}" if rtab else "") + f", releases={rel!r})")
        others = [x for x in used if x != w]
        out.append({"weight": w, "table": rtab, "key": key, "columns": [cols[0], cols[-1]], "n": n,
                    "method": rep.get("method"), "fay_factor": rep.get("fay_factor"),
                    "formula": variance_formula(rep.get("method"), n, rep.get("fay_factor")),
                    "load": call, "note": " ".join((rep.get("note") or "").split()) or None,
                    "text": f"{cols[0]} to {cols[-1]} ({n}), the replicates of {w}"
                            + (f" only, not {', '.join(others)}" if others else "")
                            + (f", in table {rtab}" if rtab and rtab != tab else "")
                            + (f", joined on {', '.join(key)}" if key and rtab != tab else "")
                            + f"; {METHODS.get(rep.get('method'), rep.get('method') or 'method not declared')}"
                            + (f", factor {rep['fay_factor']}" if rep.get("fay_factor") is not None else "")
                            + (f": {variance_formula(rep.get('method'), n, rep.get('fay_factor'))}"
                               if variance_formula(rep.get("method"), n, rep.get("fay_factor")) else
                               "; the variance formula is in the publisher's guide")
                            + f". Get them with {call}"})
    return out
