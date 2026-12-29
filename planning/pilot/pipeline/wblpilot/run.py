"""Run the pipeline on one or more countries.

    uv run --project planning/pilot/pipeline python -m wblpilot.run --run-id dev1 Spain

For each country:
1. the extractor (Opus 5.5) reconstructs the history from any good sources;
2. the verifier (Sonnet 5.5), blind to the extractor, reconstructs it from primary texts;
3. each agent's claims are checked against their archived context by the other model;
4. the two histories are compared; disagreements are escalations for a person.

The benchmark is never read here. Held-out countries are refused until the
pipeline is frozen (a FROZEN file next to this package naming the commit).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import anthropic
import yaml

from .fetch import BLOCKED_HOSTS, FetchLayer
from .history import compare
from .loop import BETAS, call_cost, run_agent
from .tools import Session

PKG = Path(__file__).parent
PROMPTS = PKG / "prompts"
RUNS = PKG.parent / "runs"
PROMPT_VERSION = "v4.1"

CONFIG = {
    "extractor": {"model": "claude-opus-5-5", "effort": "high", "prompt": "extractor"},
    "verifier": {"model": "claude-sonnet-5-5", "effort": "high", "prompt": "verifier"},
    "max_fetches": 45,
    "max_searches": 50,
    "max_turns": 90,
}

CHECK_SCHEMA = {
    "type": "object",
    "properties": {
        "verdicts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "claim_id": {"type": "string"},
                    "supports": {"type": "string", "enum": ["yes", "partly", "no"]},
                    "effect_correct": {"type": "boolean"},
                    "dates_supported": {"type": "string", "enum": ["yes", "no", "none_recorded"]},
                    "translation_ok": {"type": "string", "enum": ["yes", "no", "n/a"]},
                    "reason": {"type": "string"},
                },
                "required": ["claim_id", "supports", "effect_correct", "dates_supported", "translation_ok", "reason"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["verdicts"],
    "additionalProperties": False,
}


def run_period(run: str, requested: str | None = None) -> tuple[int, int]:
    """The run's period, kept in runs/<run>/run.json. The first command that names one sets it."""
    path = RUNS / run / "run.json"
    meta = json.loads(path.read_text()) if path.exists() else {}
    if requested:
        m = re.fullmatch(r"(\d{4})-(\d{4})", requested)
        if not m or int(m[1]) > int(m[2]):
            sys.exit("--period must look like 1900-1969.")
        want = [int(m[1]), int(m[2])]
        if meta.get("period") and meta["period"] != want:
            sys.exit(f"Run {run} already has the period {meta['period'][0]}-{meta['period'][1]}.")
        if not meta.get("period"):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({**meta, "period": want, "prompt_version": PROMPT_VERSION}, indent=1))
            return tuple(want)
    return tuple(meta.get("period", (1970, 2024)))


def run_version(run: str) -> str:
    """The prompt version a run uses: the one recorded in runs/<run>/run.json, else the current one."""
    path = RUNS / run / "run.json"
    return json.loads(path.read_text()).get("prompt_version", PROMPT_VERSION) if path.exists() else PROMPT_VERSION


def entity_for(info: dict, period) -> str:
    """The country's entity note for a period: `entity_early` for periods ending before 1970, else `entity`."""
    text = info.get("entity_early" if period[1] < 1970 else "entity") or ""
    return ("\n\n" + text) if text else ""


def held_out(info: dict, period) -> bool:
    """Whether a country is held out for this period. Phase 4 (before 1970) has its own dev set."""
    return info.get("set_early" if period[1] < 1970 else "set", info["set"]) == "held_out"


def frozen(period) -> bool:
    return (PKG / ("FROZEN_EARLY" if period[1] < 1970 else "FROZEN")).exists()


def prompt(name: str, version: str | None = None, **kw) -> str:
    text = (PROMPTS / f"{name}_{version or PROMPT_VERSION}.md").read_text()
    for k, v in kw.items():
        text = text.replace("{" + k + "}", str(v))
    return text


def countries() -> dict:
    return yaml.safe_load((PKG / "countries.yaml").read_text())


def context_for(text: str, quote: str, width: int = 1500) -> str:
    first = re.split(r"\s*(?:\.\.\.|…)\s*", quote.strip())[0]
    words = re.findall(r"\w+", first)[:10]
    m = re.search(r"\W+".join(map(re.escape, words)), text, re.I) if words else None
    if not m:
        return "(context not located; the quote matched only after normalization)\n" + quote
    a, b = max(0, m.start() - width), min(len(text), m.end() + width + len(first))
    return text[a:b]


def check_claims(client, model: str, rule: str, claims: dict, fetch: FetchLayer, out: Path) -> dict:
    """Cross-check claims against their archived context with structured output."""
    verdicts, cost = {}, 0.0
    items = list(claims.values())
    for i in range(0, len(items), 10):
        batch = items[i:i + 10]
        parts = []
        for c in batch:
            ctx = context_for(fetch.text(c["doc_id"]), c["quote"])
            fields = {k: c[k] for k in ("law", "claim_type", "effect", "rule_clause", "passage_date",
                                        "promulgation_date", "in_force_date", "date_note", "supports",
                                        "translation")}
            parts.append(f"## Claim {c['id']}\nSource: {c['url']}\nClaim: {json.dumps(fields, ensure_ascii=False)}\n"
                         f"Quote: {c['quote']}\nContext:\n<<<\n{ctx}\n>>>")
        resp = client.beta.messages.create(
            model=model, max_tokens=16000, system=prompt("check", rule=rule),
            messages=[{"role": "user", "content": "\n\n".join(parts)}],
            output_config={"effort": "medium", "format": {"type": "json_schema", "schema": CHECK_SCHEMA}},
            betas=BETAS, fallbacks="default")
        cost += call_cost(resp.model, resp.usage)
        if resp.stop_reason != "end_turn":
            for c in batch:
                verdicts[c["id"]] = {"error": f"check stopped: {resp.stop_reason}"}
            continue
        text = next(b.text for b in resp.content if b.type == "text")
        for v in json.loads(text)["verdicts"]:
            verdicts[v.pop("claim_id")] = v
    (out / "checks.json").write_text(json.dumps(verdicts, ensure_ascii=False, indent=1))
    return {"verdicts": verdicts, "cost_usd": round(cost, 4), "model": model}


def run_country(client, run_dir: Path, country: str, info: dict, roles=("extractor", "verifier"),
                period=(1970, 2024)) -> dict:
    fetch = FetchLayer(run_dir)
    cdir = run_dir / country.replace(" ", "_")
    cdir.mkdir(parents=True, exist_ok=True)
    rule = prompt("rule", city=info["city"])
    entity = entity_for(info, period)
    result = {"country": country, "prompt_version": PROMPT_VERSION, "config": CONFIG, "agents": {}}
    sessions = {}
    for role in roles:
        cfg = CONFIG[role]
        session = Session(agent=f"{country}/{role}", fetch=fetch, max_fetches=CONFIG["max_fetches"], period=period)
        system = prompt(cfg["prompt"], rule=rule, country=country, entity=entity,
                        languages=", ".join(info["languages"]), max_fetches=CONFIG["max_fetches"],
                        max_searches=CONFIG["max_searches"], start=period[0], end=period[1])
        task = f"Reconstruct the history for {country}, {period[0]}–{period[1]}, and submit it with submit_history."
        print(f"[{country}] {role} ({cfg['model']}) ...", flush=True)
        totals = run_agent(client=client, model=cfg["model"], effort=cfg["effort"], system=system, task=task,
                           session=session, blocked_hosts=BLOCKED_HOSTS, out_dir=cdir / role,
                           max_turns=CONFIG["max_turns"], max_searches=CONFIG["max_searches"])
        print(f"[{country}] {role}: {totals['stop']}, {totals['claims']} claims, {totals['fetches']} fetches, "
              f"{totals['searches']} searches, ${totals['cost_usd']}, {totals['wall_seconds']}s", flush=True)
        sessions[role] = session
        result["agents"][role] = {"model": cfg["model"], "totals": totals, "history": session.history,
                                  "claims": session.claims, "refusals": session.refusals}
    # Cross-check: each agent's claims are checked by the other agent's model.
    other = {"extractor": CONFIG["verifier"]["model"], "verifier": CONFIG["extractor"]["model"]}
    for role, s in sessions.items():
        if s.claims:
            chk = check_claims(client, other[role], rule, s.claims, fetch, cdir / role)
            result["agents"][role]["check"] = chk
    a, b = (result["agents"].get(r, {}).get("history") for r in ("extractor", "verifier"))
    if a and b:
        result["comparison"] = compare(a, b)
    result["cost_usd"] = round(sum(ag["totals"]["cost_usd"] + ag.get("check", {}).get("cost_usd", 0)
                                   for ag in result["agents"].values()), 4)
    (cdir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("countries", nargs="+")
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--roles", default="extractor,verifier")
    args = ap.parse_args(argv)
    cfg = countries()
    for c in args.countries:
        if c not in cfg:
            sys.exit(f"Unknown country: {c}")
        if held_out(cfg[c], (1970, 2024)) and not frozen((1970, 2024)):
            sys.exit(f"{c} is held out: freeze the pipeline first (write wblpilot/FROZEN with the commit).")
    run_dir = RUNS / args.run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    client = anthropic.Anthropic()
    for c in args.countries:
        r = run_country(client, run_dir, c, cfg[c], roles=tuple(args.roles.split(",")))
        comp = r.get("comparison")
        if comp:
            print(f"[{c}] extractor and verifier agree on {comp['agree']}/{comp['report_years']} report years; "
                  f"cost ${r['cost_usd']}")


if __name__ == "__main__":
    main()
