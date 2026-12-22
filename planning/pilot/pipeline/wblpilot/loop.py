"""The agent loop: a manual loop on the Messages API.

A manual loop, not Managed Agents or the tool runner, because the pilot needs
control of the fetch layer (blocking and logging every URL, archiving every
page), a record of every call's tokens and cost, and append-only transcripts
that can be re-scored.
"""

from __future__ import annotations

import datetime as dt
import json
import time
from pathlib import Path

import anthropic

from .tools import CLIENT_TOOLS, Session

# $ per million tokens, from the Anthropic price list cached 2026-11-03.
# (input, output, cache read). Cache writes are 1.25 x input for 5-minute TTL.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00, 0.20),
    "claude-sonnet-5-5": (2.00, 10.00, 0.10),
    "claude-opus-4-8": (5.00, 25.00, 0.50),
    "claude-sonnet-5": (2.00, 10.00, 0.20),
}
WEB_SEARCH_PER_1000 = 10.00  # $; to confirm against the current price list

BETAS = ["server-side-fallback-2026-07-01"]


def web_search_tool(blocked: list[str], max_uses: int) -> dict:
    return {"type": "web_search_20260318", "name": "web_search", "max_uses": max_uses,
            "blocked_domains": blocked}


def call_cost(model: str, u) -> float:
    p = PRICES.get(model, PRICES["claude-opus-5-5"])
    inp = (u.input_tokens or 0) * p[0] + (u.cache_creation_input_tokens or 0) * p[0] * 1.25
    inp += (u.cache_read_input_tokens or 0) * p[2]
    out = (u.output_tokens or 0) * p[1]
    searches = getattr(getattr(u, "server_tool_use", None), "web_search_requests", 0) or 0
    return (inp + out) / 1e6 + searches * WEB_SEARCH_PER_1000 / 1000


def run_agent(*, client: anthropic.Anthropic, model: str, effort: str, system: str, task: str,
              session: Session, blocked_hosts: list[str], out_dir: Path,
              max_turns: int = 90, max_searches: int = 60) -> dict:
    """Run one research agent to completion. Writes calls.jsonl, searches.jsonl, transcript.json."""
    out_dir.mkdir(parents=True, exist_ok=True)
    tools = [web_search_tool(blocked_hosts, max_uses=max_searches)] + CLIENT_TOOLS
    messages: list = [{"role": "user", "content": task}]
    container = None
    totals = {"calls": 0, "input": 0, "output": 0, "cache_read": 0, "cache_write": 0,
              "searches": 0, "cost_usd": 0.0, "models": set()}
    warned_turns = warned_search = False
    nudges = 0
    t0 = time.time()
    calls_f = (out_dir / "calls.jsonl").open("a")
    search_f = (out_dir / "searches.jsonl").open("a")
    stop = "max_turns"
    try:
        for turn in range(max_turns):
            kw = dict(model=model, max_tokens=64000, system=system, tools=tools, messages=messages,
                      thinking={"type": "adaptive"}, output_config={"effort": effort},
                      cache_control={"type": "ephemeral"}, betas=BETAS, fallbacks="default")
            if container:
                kw["container"] = container
            with client.beta.messages.stream(**kw) as stream:
                resp = stream.get_final_message()
            if getattr(resp, "container", None):
                container = resp.container.id
            u = resp.usage
            cost = call_cost(resp.model, u)
            n_search = getattr(getattr(u, "server_tool_use", None), "web_search_requests", 0) or 0
            totals["calls"] += 1
            totals["input"] += u.input_tokens or 0
            totals["output"] += u.output_tokens or 0
            totals["cache_read"] += u.cache_read_input_tokens or 0
            totals["cache_write"] += u.cache_creation_input_tokens or 0
            totals["searches"] += n_search
            totals["cost_usd"] += cost
            totals["models"].add(resp.model)
            calls_f.write(json.dumps({
                "turn": turn, "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "model": resp.model, "request_id": resp._request_id, "stop_reason": resp.stop_reason,
                "input": u.input_tokens, "output": u.output_tokens,
                "cache_read": u.cache_read_input_tokens, "cache_write": u.cache_creation_input_tokens,
                "searches": n_search, "cost_usd": round(cost, 5)}) + "\n")
            calls_f.flush()
            for b in resp.content:
                if b.type == "server_tool_use" and b.name == "web_search":
                    search_f.write(json.dumps({"turn": turn, "query": b.input.get("query")}, ensure_ascii=False) + "\n")
                elif b.type == "web_search_tool_result" and isinstance(b.content, list):
                    search_f.write(json.dumps({"turn": turn, "results": [r.url for r in b.content]}) + "\n")
            search_f.flush()

            messages.append({"role": "assistant", "content": [b.to_dict() for b in resp.content]})

            if resp.stop_reason == "refusal":
                stop = "refusal"
                break
            if resp.stop_reason == "pause_turn":
                continue
            uses = [b for b in resp.content if b.type == "tool_use"]
            if not uses:
                if session.history is not None:
                    stop = "done"
                    break
                nudges += 1
                if nudges > 2:
                    stop = "no_submission"
                    break
                messages.append({"role": "user", "content":
                                 "Continue the research, then record claims and call submit_history."})
                continue
            results = []
            for b in uses:
                text, is_err = session.run(b.name, b.input)
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": text, "is_error": is_err})
            messages.append({"role": "user", "content": results})
            if session.history is not None:
                stop = "done"
                break
            if not warned_turns and turn >= max_turns - 12:
                warned_turns = True
                messages.append({"role": "system", "content":
                                 "About ten turns remain. Record the claims you still need and call submit_history."})
            if not warned_search and totals["searches"] >= max_searches - 5:
                warned_search = True
                messages.append({"role": "system", "content":
                                 "The search budget is almost used up. Work from the documents you have."})
    finally:
        calls_f.close()
        search_f.close()
        (out_dir / "transcript.json").write_text(json.dumps(messages, ensure_ascii=False, indent=1, default=str))
    totals["models"] = sorted(totals["models"])
    totals["cost_usd"] = round(totals["cost_usd"], 4)
    totals.update(stop=stop, wall_seconds=round(time.time() - t0), fetches=session.fetches,
                  claims=len(session.claims), refusals=len(session.refusals))
    return totals
