"""Score a run against the benchmark. With adjudicate.py classify, the only code that reads the benchmark.

    uv run --project planning/pilot/pipeline python -m wblpilot.score --run-id dev1

For each country and agent: report-year agreement for 1971–2024 (raw, before
any adjudication; years the agent coded unknown or disputed are counted apart from wrong ones), and benchmark changes found in the same report year or
within one, after the 1 October conversion in coding_rule.md.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .history import report_year_of_change, report_year_status
from .run import RUNS

BENCH = Path(__file__).parents[2] / "wbl_get_a_job_24.json"
WBL_TO_STATUS = {"Yes": "not_restricted", "No": "restricted"}


def bench_status(spans, y):
    for s in spans:
        if s["from_report_year"] <= y <= s["to_report_year"]:
            return WBL_TO_STATUS[s["value"]]


def bench_changes(spans):
    return [(cur["from_report_year"], WBL_TO_STATUS[cur["value"]])
            for prev, cur in zip(spans, spans[1:]) if cur["value"] != prev["value"]]


BENCH_YEARS = range(1971, 2025)  # the report years the benchmark covers


def score_history(history, spans):
    years = BENCH_YEARS
    rows = []
    for y in years:
        s, unc = report_year_status(history, y)
        rows.append((y, s, bench_status(spans, y), unc))
    agree = sum(s == b for _, s, b, _ in rows)
    unknown = sum(s in ("unknown", "disputed", "no_written_law") for _, s, b, _ in rows)
    found = []
    agent_changes = [(report_year_of_change(c["in_force_date"]), c["to_status"], c["in_force_date"], c["law"])
                     for c in history["changes"]]
    used = set()
    for by, bs in bench_changes(spans):
        hit = None
        for j, (ay, as_, d, law) in enumerate(agent_changes):
            if j not in used and as_ == bs and abs(ay - by) <= 1 and (hit is None or abs(ay - by) < hit[1]):
                hit = (j, abs(ay - by))
        if hit:
            used.add(hit[0])
        found.append({"benchmark_report_year": by, "to_status": bs,
                      "agent": agent_changes[hit[0]][2] if hit else None,
                      "gap": hit[1] if hit else None})
    extra = [{"in_force": d, "report_year": ay, "to_status": s, "law": law}
             for j, (ay, s, d, law) in enumerate(agent_changes) if j not in used]
    mism = [{"report_year": y, "agent": s, "benchmark": b, "uncertain_date": u} for y, s, b, u in rows if s != b]
    return {"report_years": len(rows), "agree": agree, "unknown_or_disputed": unknown,
            "wrong": len(rows) - agree - unknown,
            "benchmark_changes": found,
            "found_same_year": sum(f["gap"] == 0 for f in found),
            "found_within_one": sum(f["gap"] is not None for f in found),
            "extra_changes": extra, "mismatched_years": mism}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    args = ap.parse_args(argv)
    bench = {c["country"]: c["spans"] for c in json.loads(BENCH.read_text())["countries"]}
    run_dir = RUNS / args.run_id
    out = {}
    for f in sorted(run_dir.glob("*/result.json")):
        r = json.loads(f.read_text())
        c = r["country"]
        out[c] = {}
        for role, ag in r["agents"].items():
            if ag.get("history"):
                s = score_history(ag["history"], bench[c])
                out[c][role] = s
                print(f"{c:12} {role:9} years right {s['agree']}, unknown {s['unknown_or_disputed']}, "
                      f"wrong {s['wrong']} of {s['report_years']};  changes same year "
                      f"{s['found_same_year']}/{len(s['benchmark_changes'])}, within one "
                      f"{s['found_within_one']}/{len(s['benchmark_changes'])}, extra {len(s['extra_changes'])}")
            else:
                print(f"{c:12} {role:9} no history ({ag['totals']['stop']})")
    (run_dir / "score.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
