"""Status histories: the status on a date, report-year conversion, and comparing two histories."""

from __future__ import annotations

from .tools import date_key


def precision(s: str) -> str:
    return {1: "year", 2: "month", 3: "day"}[len(s.split("-"))]


def status_on(history: dict, day: str) -> tuple[str, bool]:
    """Status on an ISO day. The flag is True when an imprecise change date makes it uncertain."""
    status = history["status_on_1970_01_01"]["status"]
    uncertain = False
    for ch in history["changes"]:
        d = ch["in_force_date"]
        lo = date_key(d)
        hi = {"year": d + "-12-31", "month": d + "-28", "day": d}[precision(d)]
        if lo <= day:
            if day < hi:
                uncertain = True
            status = ch["to_status"]
    return status, uncertain


def report_year_status(history: dict, report_year: int) -> tuple[str, bool]:
    """WBL report year Y describes the law in force on 1 October of year Y-1."""
    return status_on(history, f"{report_year - 1}-10-01")


def report_year_of_change(in_force: str) -> int:
    """The first report year that shows a change in force on this date (1 October cutoff)."""
    k = date_key(in_force)
    year = int(k[:4])
    return year + 1 if k[5:] <= "10-01" else year + 2


def compare(a: dict, b: dict, years=range(1971, 2026)) -> dict:
    """Compare two histories by report year and by change."""
    rows = []
    for y in years:
        sa, ua = report_year_status(a, y)
        sb, ub = report_year_status(b, y)
        rows.append({"report_year": y, "a": sa, "b": sb, "agree": sa == sb, "uncertain": ua or ub})
    spans, cur = [], None
    for r in rows:
        if not r["agree"]:
            if cur and cur["to"] == r["report_year"] - 1 and (cur["a"], cur["b"]) == (r["a"], r["b"]):
                cur["to"] = r["report_year"]
            else:
                cur = {"from": r["report_year"], "to": r["report_year"], "a": r["a"], "b": r["b"]}
                spans.append(cur)
    used, matches, only_a = set(), [], []
    for ca in a["changes"]:
        ya = report_year_of_change(ca["in_force_date"])
        best = None
        for j, cb in enumerate(b["changes"]):
            if j in used or cb["to_status"] != ca["to_status"]:
                continue
            yb = report_year_of_change(cb["in_force_date"])
            if abs(ya - yb) <= 1 and (best is None or abs(ya - yb) < best[1]):
                best = (j, abs(ya - yb))
        if best:
            used.add(best[0])
            matches.append({"a": ca["in_force_date"], "b": b["changes"][best[0]]["in_force_date"],
                            "to_status": ca["to_status"], "report_year_gap": best[1]})
        else:
            only_a.append(ca["in_force_date"] + " → " + ca["to_status"])
    only_b = [cb["in_force_date"] + " → " + cb["to_status"] for j, cb in enumerate(b["changes"]) if j not in used]
    n = len(rows)
    return {"report_years": n, "agree": sum(r["agree"] for r in rows),
            "disagreement_spans": spans, "matched_changes": matches,
            "changes_only_in_a": only_a, "changes_only_in_b": only_b}
