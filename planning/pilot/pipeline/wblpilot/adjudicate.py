"""Blind adjudication of the held-out disagreements (planning/pilot/adjudication.md).

    python -m wblpilot.adjudicate build [--run adj1]       write cases.json and key.json from positions.yaml
    python -m wblpilot.adjudicate classify [--run adj1] [--from ho1]

A run whose positions have no benchmark side (adj-ext1: agent against agent) classes each agent's status
against the verdict; a case's "runs" in positions.yaml says which run's histories cover which report years.

The adjudicators use the CLI (`pilot --run adj1 --case A01 --role adjudicator brief`).
They see cases.json only. `classify` is the only adjudication code that reads the key
and the benchmark.
"""

from __future__ import annotations

import argparse
import json
import random
import sys

import yaml

from .run import PKG, PROMPTS, RUNS, entity_for, prompt, run_version

ADJ_ROLES = ("adjudicator", "adjudicator2")
STATUSES = ("restricted", "not_restricted", "no_written_law", "disputed")
REASONS = ("date", "reading", "missing_text", "unsupported", "unsettled")
LABEL = {"restricted": "restricted", "not_restricted": "not restricted"}
ORDER = ("restricted", "not_restricted", "unknown")  # "unknown": a source that could not settle the status


def load_cases(run: str) -> dict:
    path = RUNS / run / "cases.json"
    if not path.exists():
        sys.exit(f"No case file: run `python -m wblpilot.adjudicate build --run {run}` first.")
    return json.loads(path.read_text())


def build(run: str):
    """Write the public case file and the key. The case file lists the statuses in a fixed order and the
    cited texts in one sorted list, so nothing ties a citation or a wording to a source."""
    src = yaml.safe_load((RUNS / run / "positions.yaml").read_text())
    cases, key = {}, {}
    for cid, c in src.items():
        texts = sorted({t.strip() for p in c["positions"] for t in p["basis"].split(";")})
        statuses = [st for st in ORDER if any(p["status"] == st for p in c["positions"])]
        cases[cid] = {"country": c["country"], "report_years": c["report_years"], "statuses": statuses,
                      "texts": texts}
        key[cid] = {st: sorted({s for p in c["positions"] if p["status"] == st for s in p["sources"]})
                    for st in statuses}
        key[cid]["positions"] = c["positions"]
        if "runs" in c:
            key[cid]["runs"] = c["runs"]
    (RUNS / run / "cases.json").write_text(json.dumps(cases, ensure_ascii=False, indent=1))
    (RUNS / run / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1))
    print(f"Wrote {len(cases)} cases to {RUNS / run / 'cases.json'} and the key to key.json.")


def case_text(case: dict) -> str:
    y0, y1 = case["report_years"]
    years = f"report year {y0}" if y0 == y1 else f"report years {y0} to {y1}"
    dates = (f"1 October {y0 - 1}" if y0 == y1 else f"1 October of each year from {y0 - 1} to {y1 - 1}")
    found = " and ".join(LABEL[s] for s in case["statuses"] if s in LABEL)
    if "unknown" in case["statuses"]:
        some = "between them they found" if len(case["statuses"]) > 2 else "one or more found"
        said = (f"Earlier researchers disagree: {some} {found} for these years, "
                "and one or more could not settle the status from the texts.")
    else:
        said = f"Earlier researchers disagree: between them they found {found} for these years."
    lines = [f"Country: {case['country']}", f"Years in question: {years}, that is, the status on {dates}.", "",
             said,
             "Texts cited by one or more of them, in alphabetical order:"]
    lines += [f"- {t}" for t in case["texts"]]
    return "\n".join(lines)


def brief(run: str, case_id: str, role: str, cmd: str) -> str:
    from .fetch import BLOCKED_HOSTS
    cases = load_cases(run)
    case = cases[case_id]
    cfg = yaml.safe_load((PKG / "countries.yaml").read_text())[case["country"]]
    meta = _meta(run)
    rule = prompt("rule", version=run_version(run), city=cfg["city"])
    y0, y1 = case["report_years"]
    entity = entity_for(cfg, (y0 - 1, y1 - 1))
    av = meta.get("adjudicator_version", "v1")
    text = (PROMPTS / f"adjudicator_{av}.md").read_text()
    for k, v in {"rule": rule, "case": case_text(case), "entity": entity,
                 "languages": ", ".join(cfg["languages"]), "max_fetches": MAX_FETCHES,
                 "max_searches": MAX_SEARCHES, "y0": case["report_years"][0],
                 "y1": case["report_years"][1]}.items():
        text = text.replace("{" + k + "}", str(v))
    note = (PROMPTS / f"tools_adjudicator_{av}.md").read_text()
    return text + "\n\n" + note.format(cmd=cmd, blocked=json.dumps(BLOCKED_HOSTS))


def _meta(run: str) -> dict:
    path = RUNS / run / "run.json"
    return json.loads(path.read_text()) if path.exists() else {}


MAX_FETCHES = 40
MAX_SEARCHES = 40


def validate_verdict(v: dict, case: dict, claims: dict) -> str | None:
    if not isinstance(v, dict) or not isinstance(v.get("spans"), list) or not v["spans"]:
        return 'the verdict needs "spans", a non-empty list'
    extra = set(v) - {"spans", "notes"}
    if extra:
        return f"unknown fields: {', '.join(sorted(extra))}"
    y0, y1 = case["report_years"]
    expect = y0
    for i, s in enumerate(v["spans"]):
        need = {"from_report_year", "to_report_year", "status", "claim_ids", "reason_type", "reason"}
        if not isinstance(s, dict) or set(s) != need:
            return f"span {i + 1} needs exactly these fields: {', '.join(sorted(need))}"
        if s["from_report_year"] != expect:
            return f"span {i + 1} should start at report year {expect}; spans must cover {y0}-{y1} in order with no gaps"
        if not isinstance(s["to_report_year"], int) or not (s["from_report_year"] <= s["to_report_year"] <= y1):
            return f"span {i + 1} has a bad to_report_year"
        expect = s["to_report_year"] + 1
        if s["status"] not in STATUSES:
            return f"span {i + 1}: status must be one of {', '.join(STATUSES)}"
        if s["reason_type"] not in REASONS:
            return f"span {i + 1}: reason_type must be one of {', '.join(REASONS)}"
        if not isinstance(s["claim_ids"], list) or (s["status"] != "disputed" and not s["claim_ids"]):
            return f"span {i + 1}: claim_ids must list the claims it rests on"
        missing = [c for c in s["claim_ids"] if c not in claims]
        if missing:
            return f"span {i + 1}: no such claims: {', '.join(missing)}"
        if not isinstance(s["reason"], str) or len(s["reason"]) < 20:
            return f"span {i + 1}: give the reason in a sentence or more"
    if expect != y1 + 1:
        return f"the spans must run to report year {y1}"
    return None


def _years(spans_or_status, y0, y1):
    return {y: s["status"] for s in spans_or_status for y in range(s["from_report_year"], s["to_report_year"] + 1)}


def _verdicts(run, cid, y0, y1):
    verdicts = {}
    for role in ADJ_ROLES:
        p = RUNS / run / cid / role / "verdict.json"
        if p.exists():
            v = json.loads(p.read_text())
            verdicts[role] = {"years": _years(v["spans"], y0, y1),
                              "reasons": {y: s["reason_type"] for s in v["spans"]
                                          for y in range(s["from_report_year"], s["to_report_year"] + 1)}}
    return verdicts


def _final(verdicts, y):
    adj = [verdicts[r]["years"][y] for r in verdicts]
    if not adj:
        return None, adj
    if len(set(adj)) > 1 or adj[0] == "disputed":
        return "ambiguous", adj
    return adj[0], adj


def classify_agents(run: str, source_run: str, cases: dict, key: dict):
    """Cases with no benchmark side: class each agent's status in each report year against the verdict."""
    from .history import report_year_status
    out = {}
    for cid, case in cases.items():
        y0, y1 = case["report_years"]
        verdicts = _verdicts(run, cid, y0, y1)
        runs = key[cid].get("runs", {source_run: [y0, y1]})
        results = {r: json.loads((RUNS / r / case["country"].replace(" ", "_") / "result.json").read_text())
                   for r in runs}
        rows = []
        for y in range(y0, y1 + 1):
            final, adj = _final(verdicts, y)
            reason = verdicts.get("adjudicator", {}).get("reasons", {}).get(y)
            run_y = next(r for r, (a0, a1) in runs.items() if a0 <= y <= a1)
            for agent in ("extractor", "verifier"):
                a = report_year_status(results[run_y]["agents"][agent]["history"], y)[0]
                if final is None:
                    cls = "pending"
                elif final == "ambiguous":
                    cls = "ambiguous"
                elif a == final:
                    cls = "right"
                elif a in ("unknown", "disputed", "no_written_law") and final not in ("no_written_law",):
                    cls = "agent unknown"
                else:
                    cls = "wrong"
                rows.append({"report_year": y, "run": run_y, "agent": agent, "agent_status": a, "adjudicated": final,
                             "adjudicators": dict(zip(verdicts, adj)), "class": cls, "reason_type": reason})
        out[cid] = {"country": case["country"], "key": key[cid], "rows": rows}
    return out


def classify(run: str, source_run: str):
    """Unblind: classify each report year for each agent, and print the table."""
    from .history import report_year_status
    cases = load_cases(run)
    key = json.loads((RUNS / run / "key.json").read_text())
    if not any("benchmark" in p["sources"] for k in key.values() for p in k["positions"]):
        _report(run, classify_agents(run, source_run, cases, key))
        return
    from .score import BENCH, bench_status  # the benchmark
    spans_by = {c["country"]: c["spans"] for c in json.loads(BENCH.read_text())["countries"]}
    out = {}
    for cid, case in cases.items():
        y0, y1 = case["report_years"]
        verdicts = _verdicts(run, cid, y0, y1)
        bench = {y: bench_status(spans_by[case["country"]], y) for y in range(y0, y1 + 1)}
        result = json.loads((RUNS / source_run / case["country"].replace(" ", "_") / "result.json").read_text())
        rows = []
        for y in range(y0, y1 + 1):
            final, adj = _final(verdicts, y)
            reason = verdicts.get("adjudicator", {}).get("reasons", {}).get(y)
            for agent in ("extractor", "verifier"):
                a = report_year_status(result["agents"][agent]["history"], y)[0]
                b = bench.get(y)
                if a == b:
                    continue
                if final is None:
                    cls = "pending"
                elif final == "ambiguous":
                    cls = "ambiguous"
                elif a in ("unknown", "disputed", "no_written_law"):
                    cls = "agent unknown"
                elif final == a:
                    cls = "benchmark wrong"
                elif final == b:
                    cls = "agent wrong"
                else:
                    cls = "both wrong"
                rows.append({"report_year": y, "agent": agent, "agent_status": a, "benchmark": b,
                             "adjudicated": final, "adjudicators": dict(zip(verdicts, adj)),
                             "class": cls, "reason_type": reason})
        out[cid] = {"country": case["country"], "key": key[cid], "rows": rows}
    _report(run, out)


def _report(run: str, out: dict):
    (RUNS / run / "classification.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for cid, c in out.items():
        counts = {}
        for r in c["rows"]:
            k = (r["agent"], r["class"], r["reason_type"])
            counts[k] = counts.get(k, 0) + 1
        print(cid, c["country"], "; ".join(f"{a}: {cl} ({rt}) x{n}" for (a, cl, rt), n in counts.items()))
    print(f"Wrote {RUNS / run / 'classification.json'}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["build", "classify"])
    ap.add_argument("--run", default="adj1")
    ap.add_argument("--from", dest="source", default="ho1")
    a = ap.parse_args(argv)
    if a.command == "build":
        build(a.run)
    else:
        classify(a.run, a.source)


if __name__ == "__main__":
    main()
