"""Command-line access to the pilot's tools, for agents running as Claude Code subagents.

    pilot --run dev1 --country Spain --role extractor <command> [args]

Commands (the same tools, and the same checks, as the API pipeline):
    brief                         print the agent's instructions for this country
    fetch_document URL
    read_document DOC_ID OFFSET LENGTH
    find_in_document DOC_ID TERM [TERM ...]
    record_claim                  JSON object on stdin (fields as in the brief)
    correct_claim                 JSON on stdin: claim_id and the fields to change
    check_history                 JSON object on stdin: run every history check without submitting
    submit_history                JSON object on stdin
    log_search QUERY              record a web search the agent ran
    claims                        list the claims recorded so far
    check_pack [PART]             print one agent's claims with their archived context, 5 per part
    record_checks                 JSON {"verdicts": [...]} on stdin, for the other agent's claims
    finalize                      write <Country>/result.json and compare the two histories

Adjudicators (planning/pilot/adjudication.md) give --case instead of --country:
    pilot --run adj1 --case A01 --role adjudicator brief
    record_verdict                JSON on stdin: the verdict for the case (fields as in the brief)

State is kept in runs/<run>/<Country>/<role>/state.json; every command is logged
in tool_log.jsonl next to it. Held-out countries are refused until wblpilot/FROZEN exists.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

import yaml

from .fetch import FetchLayer
from .history import compare
from .history import load_history, report_years
from .run import CONFIG, PKG, PROMPT_VERSION, PROMPTS, RUNS, context_for, entity_for, frozen, held_out, prompt, run_period, run_version
from .tools import Session
from .adjudicate import ADJ_ROLES, MAX_FETCHES, load_cases, validate_verdict

ROLES = ("extractor", "verifier")
OTHER = {"extractor": "verifier", "verifier": "extractor"}


class State:
    def __init__(self, run: str, country: str, role: str, max_fetches: int | None = None):
        self.period = run_period(run)
        self.run_dir = RUNS / run
        self.cdir = self.run_dir / country.replace(" ", "_")
        self.dir = self.cdir / role
        self.dir.mkdir(parents=True, exist_ok=True)
        self.path = self.dir / "state.json"
        self.fetch = FetchLayer(self.run_dir)
        self.session = Session(agent=f"{country}/{role}", fetch=self.fetch, max_fetches=max_fetches or CONFIG["max_fetches"],
                               period=self.period)
        if self.path.exists():
            s = json.loads(self.path.read_text())
            self.session.claims, self.session.history = s["claims"], s["history"]
            self.session.fetches, self.session.refusals = s["fetches"], s["refusals"]

    def save(self):
        s = self.session
        kept = {}
        if self.path.exists():  # operator records, such as withdrawn claims, survive a save
            kept = {k: v for k, v in json.loads(self.path.read_text()).items()
                    if k not in ("claims", "history", "fetches", "refusals")}
        self.path.write_text(json.dumps({"claims": s.claims, "history": s.history, "fetches": s.fetches,
                                         "refusals": s.refusals, **kept}, ensure_ascii=False, indent=1))

    def log(self, **rec):
        rec["time"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        with (self.dir / "tool_log.jsonl").open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def same_as_other(st, h: dict) -> str | None:
    """A history identical to another agent's in the same run was almost surely read from a shared file."""
    mine = json.dumps(h.get("status_at_start"), sort_keys=True)
    for f in st.run_dir.glob("*/*/state.json"):
        if f == st.path:
            continue
        other = json.loads(f.read_text()).get("history")
        if other and json.dumps(other.get("status_at_start"), sort_keys=True) == mine:
            return (f"This history is identical to the one submitted by {f.parent.parent.name}/{f.parent.name}. "
                    "You probably read it from a shared file. Pass your own history inline in a quoted heredoc.")
    return None


def brief(country: str, info: dict, role: str, cmd: str, period=(1970, 2024), version=None) -> str:
    from .fetch import BLOCKED_HOSTS
    version = version or PROMPT_VERSION
    rule = prompt("rule", version, city=info["city"])
    entity = entity_for(info, period)
    text = prompt(CONFIG[role]["prompt"], version, rule=rule, country=country, entity=entity, start=period[0], end=period[1],
                  languages=", ".join(info["languages"]), max_fetches=CONFIG["max_fetches"],
                  max_searches=CONFIG["max_searches"])
    note = (PROMPTS / f"tools_{version}.md").read_text()
    return text + "\n\n" + note.format(cmd=cmd, blocked=json.dumps(BLOCKED_HOSTS))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True)
    ap.add_argument("--country")
    ap.add_argument("--case")
    ap.add_argument("--period", help="for a new run: the years it codes, such as 1900-1969 (default 1970-2024)")
    ap.add_argument("--role", choices=ROLES + ("checker",) + ADJ_ROLES, required=True)
    ap.add_argument("command")
    ap.add_argument("args", nargs="*")
    a = ap.parse_args(argv)
    period = run_period(a.run, a.period)
    if a.role in ADJ_ROLES:
        return adjudicator(a)
    if not a.country:
        sys.exit("--country is required.")
    cfg = yaml.safe_load((PKG / "countries.yaml").read_text())
    if a.country not in cfg:
        sys.exit(f"Unknown country: {a.country}")
    if held_out(cfg[a.country], period) and not frozen(period):
        sys.exit(f"{a.country} is held out for {period[0]}-{period[1]}: the pipeline must be frozen first.")
    cmd = f"{PKG.parent / 'pilot'} --run {a.run} --country '{a.country}' --role {a.role}"

    if a.command == "brief":
        print(brief(a.country, cfg[a.country], a.role, cmd, period, run_version(a.run)))
        return
    if a.command in ("check_pack", "record_checks"):
        return checks(a)
    if a.command == "finalize":
        return finalize(a)

    st = State(a.run, a.country, a.role)
    run_tool(st, a)


def run_tool(st: State, a, allowed=None):
    if allowed is not None and a.command not in allowed:
        sys.exit(f"Unknown command for this role: {a.command}")
    if a.command == "log_search":
        st.log(command="log_search", query=" ".join(a.args))
        print("Logged.")
        return
    if a.command == "claims":
        for c in st.session.claims.values():
            print(f"{c['id']} {c['in_force_date'] or '-':10} {c['effect']:20} {c['law'][:70]}")
        return
    tools = {"fetch_document": ["url"], "read_document": ["doc_id", "offset", "length"],
             "find_in_document": ["doc_id"]}
    if a.command in ("record_claim", "correct_claim", "check_history", "submit_history"):
        try:
            inp = json.loads(sys.stdin.read())
        except json.JSONDecodeError as e:
            print(f"Error: the JSON on stdin doesn't parse ({e}).")
            sys.exit(1)
        err = validate(a.command, inp) if a.command != "correct_claim" else validate_correction(inp)
        if not err and a.command in ("check_history", "submit_history"):
            err = same_as_other(st, inp)
        if err:
            print(f"Error: {err}")
            st.log(command=a.command, error=err)
            sys.exit(1)
    elif a.command == "find_in_document":
        if len(a.args) < 2:
            sys.exit("Usage: find_in_document DOC_ID TERM [TERM ...]")
        inp = {"doc_id": a.args[0], "terms": a.args[1:]}
    elif a.command in tools:
        names = tools[a.command]
        if len(a.args) != len(names):
            sys.exit(f"Usage: {a.command} {' '.join(n.upper() for n in names)}")
        inp = dict(zip(names, a.args))
        if a.command == "read_document":
            inp["offset"], inp["length"] = int(inp["offset"]), int(inp["length"])
    else:
        sys.exit(f"Unknown command: {a.command}")
    text, is_err = st.session.run(a.command, inp)
    st.save()
    st.log(command=a.command, input=inp if a.command not in ("check_history", "submit_history") else "(history)",
           ok=not is_err, result=text[:300])
    print(text)
    if is_err:
        sys.exit(1)


def adjudicator(a):
    """An adjudicator works on one case, with the same tools and checks as the agents."""
    if not a.case:
        sys.exit("--case is required for an adjudicator.")
    cases = load_cases(a.run)
    if a.case not in cases:
        sys.exit(f"Unknown case: {a.case}")
    cmd = f"{PKG.parent / 'pilot'} --run {a.run} --case {a.case} --role {a.role}"
    if a.command == "brief":
        from .adjudicate import brief as adj_brief
        print(adj_brief(a.run, a.case, a.role, cmd))
        return
    st = State(a.run, a.case, a.role, max_fetches=MAX_FETCHES)
    st.session.agent = f"{a.case}/{a.role}"
    if a.command == "record_verdict":
        try:
            v = json.loads(sys.stdin.read())
        except json.JSONDecodeError as e:
            sys.exit(f"Error: the JSON on stdin doesn't parse ({e}).")
        pending = [c["id"] for c in st.session.claims.values()
                   if st.session._date_error(c, c["id"])]
        err = validate_verdict(v, cases[a.case], st.session.claims)
        if not err and pending:
            err = f"these claims have dates their quotes don't show; correct them first: {', '.join(pending)}"
        if err:
            st.log(command="record_verdict", error=err)
            print(f"Error: {err}")
            sys.exit(1)
        (st.dir / "verdict.json").write_text(json.dumps(v, ensure_ascii=False, indent=1))
        st.log(command="record_verdict", ok=True)
        print("Verdict recorded. You can replace it by recording it again.")
        return
    run_tool(st, a, allowed={"fetch_document", "read_document", "find_in_document", "record_claim",
                             "correct_claim", "log_search", "claims"})


def validate(command: str, inp: dict) -> str | None:
    """Check the JSON against the tool's schema (the API checked this with strict tools)."""
    from .tools import CLIENT_TOOLS
    schema = next(t for t in CLIENT_TOOLS if t["name"] == command)["input_schema"]
    return _check(inp, schema, "")


def validate_correction(inp: dict) -> str | None:
    from .tools import CLIENT_TOOLS
    if not isinstance(inp, dict) or not isinstance(inp.get("claim_id"), str):
        return "the JSON needs claim_id"
    props = next(t for t in CLIENT_TOOLS if t["name"] == "record_claim")["input_schema"]["properties"]
    for k, v in inp.items():
        if k == "claim_id":
            continue
        if k not in props:
            return f"unknown field: {k}"
        e = _check(v, props[k], k)
        if e:
            return e
    return None


def _check(v, s, path) -> str | None:
    t = s.get("type")
    types = t if isinstance(t, list) else [t]
    pymap = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool, "null": type(None)}
    if t and not any(isinstance(v, pymap[x]) for x in types):
        return f"{path or 'input'} should be {' or '.join(types)}"
    if "enum" in s and v not in s["enum"]:
        return f"{path} must be one of {', '.join(s['enum'])}"
    if isinstance(v, dict) and "properties" in s:
        missing = [k for k in s.get("required", []) if k not in v]
        if missing:
            return f"{path or 'input'} is missing {', '.join(missing)}"
        extra = [k for k in v if k not in s["properties"]]
        if extra:
            return f"{path or 'input'} has unknown fields: {', '.join(extra)}"
        for k, sub in s["properties"].items():
            if k in v:
                e = _check(v[k], sub, f"{path}.{k}" if path else k)
                if e:
                    return e
    if isinstance(v, list) and "items" in s:
        for i, x in enumerate(v):
            e = _check(x, s["items"], f"{path}[{i}]")
            if e:
                return e
    return None


def checks(a):
    """check_pack prints one agent's claims for the checker; record_checks stores the verdicts.

    --role names the agent whose claims are being checked.
    """
    if a.role not in ROLES:
        sys.exit("--role must name the agent whose claims are checked (extractor or verifier).")
    st = State(a.run, a.country, a.role)
    if a.command == "check_pack":
        claims = list(st.session.claims.values())
        size = 5
        parts = max(1, -(-len(claims) // size))
        part = int(a.args[0]) if a.args else 1
        if part == 1:
            v = run_version(a.run)
            rule = prompt("rule", v, city=yaml.safe_load((PKG / "countries.yaml").read_text())[a.country]["city"])
            print(prompt("check", v, rule=rule))
            print('\nStore verdicts by piping JSON to record_checks: {"verdicts": [{"claim_id": "C001", '
                  '"supports": "yes|partly|no", "effect_correct": true, "dates_supported": "yes|no|none_recorded", '
                  '"translation_ok": "yes|no|n/a", "reason": "..."}, ...]}. You can store each part as you finish it.\n')
        print(f"# Part {part} of {parts} ({len(claims)} claims in all; read every part with check_pack N)\n")
        for c in claims[(part - 1) * size: part * size]:
            fields = {k: c[k] for k in ("law", "claim_type", "effect", "rule_clause", "passage_date",
                                        "promulgation_date", "in_force_date", "date_note", "supports", "translation")}
            print(f"## Claim {c['id']}\nSource: {c['url']}\nClaim: {json.dumps(fields, ensure_ascii=False)}\n"
                  f"Quote: {c['quote']}\nContext:\n<<<\n{context_for(st.fetch.text(c['doc_id']), c['quote'], 1000)}\n>>>")
            for ref in sorted(set(re.findall(r"C\d{3}", c.get("date_note") or "")) - {c["id"]}):
                if ref in st.session.claims:
                    r = st.session.claims[ref]
                    print(f"Dating claim {ref} (named in the date note): in force {r['in_force_date']}, "
                          f"passed {r['passage_date']}\nIts quote: {r['quote'][:600]}")
            print()
        return
    data = json.loads(sys.stdin.read())
    path = st.dir / "checks.json"
    verdicts = json.loads(path.read_text()) if path.exists() else {}
    verdicts.update({v["claim_id"]: {k: v[k] for k in v if k != "claim_id"} for v in data["verdicts"]})
    missing = [c for c in st.session.claims if c not in verdicts]
    path.write_text(json.dumps(verdicts, ensure_ascii=False, indent=1))
    print(f"Stored {len(verdicts)} verdicts." + (f" Missing: {', '.join(missing)}" if missing else ""))


def finalize(a):
    cdir = RUNS / a.run / a.country.replace(" ", "_")
    result = {"country": a.country, "prompt_version": run_version(a.run), "config": CONFIG,
              "harness": "claude-code-subagents", "agents": {}}
    for role in ROLES:
        st = State(a.run, a.country, role)
        s = st.session
        chk = st.dir / "checks.json"
        usage = st.dir / "usage.json"
        result["agents"][role] = {
            "model": CONFIG[role]["model"], "history": s.history, "claims": s.claims, "refusals": s.refusals,
            "check": {"verdicts": json.loads(chk.read_text())} if chk.exists() else None,
            "totals": {**(json.loads(usage.read_text()) if usage.exists() else {}),
                       "fetches": s.fetches, "claims": len(s.claims), "refusals": len(s.refusals),
                       "stop": "done" if s.history else "no_submission"},
        }
    h = [result["agents"][r]["history"] for r in ROLES]
    if all(h):
        result["comparison"] = compare(*h, years=report_years(run_period(a.run)))
        c = result["comparison"]
        print(f"{a.country}: extractor and verifier agree on {c['agree']}/{c['report_years']} report years; "
              f"spans of disagreement: {c['disagreement_spans']}")
    (cdir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))
    print(f"Wrote {cdir / 'result.json'}")


if __name__ == "__main__":
    main()
