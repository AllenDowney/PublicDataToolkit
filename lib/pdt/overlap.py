"""Which releases load may stack (STANDARD.md §8's contract for load): releases whose waves overlap would
repeat respondents. Kept apart from pdt.loader, which needs pandas, so USING.md can use the same rule
when it says whether the current releases stack."""

from .design import effective_design, replicate_columns, replicate_sets, weight_names


class Overlap(ValueError):
    """Releases whose waves overlap, which load refuses to stack."""


def _table_def(ds, rel, tab):
    release = next((r for r in ds.get("releases", []) if r["id"] == rel), {})
    if tab is None:
        return release
    return next((t for t in release.get("tables") or [] if t["id"] == tab), None)


def _waves_held(repo, rel, tab, wave_col):
    """The waves a release's file holds, from its records' availability (a wave column's dataset), limited
    to its `data_waves` when it declares them (pdt-yrbss's sadc-2025 keeps only 2025 from the combined file)."""
    from .check import data_waves
    waves = set()
    for rec in repo.tables[rel].get(tab, []):
        for a in rec.get("availability") or []:
            if a.get("wave") is not None:
                waves.add(str(a["wave"]))
    kept = data_waves(repo, rel, tab)
    return waves if kept is None else waves & kept


def _pick(a, b, holds, supplements):
    """(keep, drop) for two overlapping releases, or None to refuse. The one holding every variable asked
    for that the other holds, and more, is read; when they hold the same ones, the release the other
    `supplements` is read (pdt-yrbss: sex alone comes from yrbs-2025, not from sadc-2025)."""
    if holds[a] > holds[b]:
        return a, b
    if holds[b] > holds[a]:
        return b, a
    if holds[a] == holds[b]:
        if supplements.get(b) == a:
            return a, b
        if supplements.get(a) == b:
            return b, a
    return None


def settle(ds, repo, used, T, resolved, releases, report):
    """Releases whose waves overlap would repeat respondents. With releases="current", a pair is settled
    by reading one release (_pick): the one that holds every variable asked for that the other holds, and
    more, or, when they hold the same ones, the one the other `supplements` (pdt-yrbss: sadc-2025, for the
    2025 transgender item CDC's single-year file lacks, supplements yrbs-2025). Otherwise refused, since
    answers from the two files can't be put in one row. Returns used."""
    wave_col = ((ds.get("dimensions") or {}).get("wave") or {}).get("column")
    if not wave_col or len(used) < 2:
        return used
    held = {r: _waves_held(repo, r, T[r], wave_col) for r in used}
    def holds_(r):
        """The variables asked for that r holds, not counting the columns every file of the dataset has:
        the wave column, the key and the design (weights, strata, PSU, replicate weights)."""
        d = effective_design(ds, r, T[r]) or {}
        names = [x["name"] for x in repo.tables[r].get(T[r]) or []]
        frame_cols = {wave_col, *((_table_def(ds, r, T[r]) or {}).get("key") or []), *weight_names(d),
                      d.get("strata"), d.get("psu"), *replicate_columns(d, names)[1]}
        for _, rep in replicate_sets(d):
            frame_cols.update(replicate_columns(rep, names)[1])
        mine = [(e["name"], m["name"]) for e in resolved for m in e["members"]
                if m["release"] == r and m.get("table") == T[r]]
        return {e for e, m in mine if m not in frame_cols}
    holds = {r: holds_(r) for r in used}
    supplements = {r["id"]: r["supplements"] for r in ds.get("releases", []) if r.get("supplements")}
    dropped = set()
    for i, a in enumerate(used):
        for b in used[i + 1:]:
            if a in dropped or b in dropped:
                continue
            both = held[a] & held[b]
            if not both:
                continue
            pick = _pick(a, b, holds, supplements) if releases == "current" else None
            if pick:
                keep, drop = pick
                dropped.add(drop)
                why = (f"{keep} holds every variable asked for that {drop} holds, and more"
                       if holds[keep] > holds[drop] else f"it supplements {keep}, which holds the same variables asked for")
                report.releases.setdefault("skipped", {})[drop] = (
                    f"holds the same {wave_col} values as {keep}, and {why}")
                continue
            raise Overlap(
                f"releases {a} and {b} both hold {len(both)} of the same {wave_col} values (e.g. "
                f"{sorted(both)[0]}), so stacking them would repeat respondents"
                + (f"; {a} has {', '.join(sorted(holds[a]))} and {b} has {', '.join(sorted(holds[b]))}, so "
                   "load them separately" if holds[a] and holds[b] else "")
                + f". Pick one release, and use waves= to choose {wave_col} values.")
    return [r for r in used if r not in dropped]
