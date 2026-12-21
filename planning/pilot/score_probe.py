"""Score a closed-book probe against the Women, Business and the Law benchmark.

Usage: python score_probe.py wbl_get_a_job_24.json probe_sonnet.json [probe_opus.json ...]

Report year Y describes the law as of the previous calendar year, so a change
between report years Y-1 and Y happened in calendar year Y-2 or Y-1. A probe
change matches if it has the same direction and its year is in [Y-2, Y-1];
it is near if its year is in [Y-3, Y].
"""

import json
import sys

DEV = {"Spain", "Germany", "Senegal", "France", "Japan", "Egypt"}
WBL_TO_STATUS = {"Yes": "not_restricted", "No": "restricted"}


def bench_events(spans):
    """Return the benchmark's value changes as (report_year, new_status)."""
    events = []
    for prev, cur in zip(spans, spans[1:]):
        if cur["value"] != prev["value"]:
            events.append((cur["from_report_year"], WBL_TO_STATUS[cur["value"]]))
    return events


def bench_status(spans, year):
    """Benchmark status in calendar year `year` (report year year+1)."""
    for s in spans:
        if s["from_report_year"] <= year + 1 <= s["to_report_year"]:
            return WBL_TO_STATUS[s["value"]]
    return None


def probe_status(answer, year):
    status = answer.get("status_1900", "unknown")
    for ch in sorted(answer.get("changes", []), key=lambda c: c["year"]):
        if ch["year"] <= year:
            status = ch["to"]
    return status


def score(bench, probe):
    answers = {a["country"]: a for a in probe}
    rows = []
    for c in bench["countries"]:
        name, spans = c["country"], c["spans"]
        a = answers.get(name, {"changes": []})
        changes = a.get("changes", [])
        events = bench_events(spans)
        matched = near = 0
        used = set()
        for y, to in events:
            hit = None
            for i, ch in enumerate(changes):
                if i not in used and ch["to"] == to and y - 2 <= ch["year"] <= y - 1:
                    hit = ("match", i)
                    break
            if hit is None:
                for i, ch in enumerate(changes):
                    if i not in used and ch["to"] == to and y - 3 <= ch["year"] <= y:
                        hit = ("near", i)
                        break
            if hit:
                used.add(hit[1])
                matched += hit[0] == "match"
                near += 1
        extra = [ch for i, ch in enumerate(changes)
                 if i not in used and 1970 <= ch["year"] <= 2023]
        years = range(1970, 2024)
        agree = sum(bench_status(spans, t) == probe_status(a, t) for t in years)
        rows.append({
            "country": name,
            "set": "dev" if name in DEV else "held out",
            "bench_events": events,
            "probe_changes_1970_2023": [(ch["year"], ch["to"], ch.get("confidence"))
                                        for ch in changes if 1970 <= ch["year"] <= 2023],
            "matched": matched,
            "near": near,
            "extra": len(extra),
            "agree_years": agree,
            "n_years": len(years),
        })
    return rows


def summarize(rows, label):
    for subset in ("all", "held out"):
        rs = [r for r in rows if subset == "all" or r["set"] == subset]
        ev = sum(len(r["bench_events"]) for r in rs)
        m = sum(r["matched"] for r in rs)
        n = sum(r["near"] for r in rs)
        x = sum(r["extra"] for r in rs)
        ag = sum(r["agree_years"] for r in rs)
        ny = sum(r["n_years"] for r in rs)
        print(f"{label} [{subset}]: changes found {m}/{ev} in window, {n}/{ev} within a year; "
              f"extra changes 1970-2023: {x}; country-years agreeing {ag}/{ny} = {ag / ny:.1%}")


def main():
    bench = json.load(open(sys.argv[1]))
    for path in sys.argv[2:]:
        rows = score(bench, json.load(open(path)))
        print(f"\n## {path}")
        for r in rows:
            print(f"{r['country']:15} {r['set']:8} bench {r['bench_events']} "
                  f"probe {r['probe_changes_1970_2023']} -> matched {r['matched']}, "
                  f"near {r['near']}, extra {r['extra']}, years {r['agree_years']}/{r['n_years']}")
        summarize(rows, path)


if __name__ == "__main__":
    main()
