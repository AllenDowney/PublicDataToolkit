"""Tools the research agents call, and the checks behind them.

Every check that can be done in code is done here, not left to the model:
a quote must appear in the archived text of the document it cites, a claim
can't cite a tertiary source or a document that mentions the benchmark, and a
submitted history must be consistent and cite only recorded claims.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .fetch import FetchError, FetchLayer, normalize

DATE = {"type": ["string", "null"], "description": "YYYY, YYYY-MM or YYYY-MM-DD; null if unknown"}
STATUS = ["restricted", "not_restricted", "unknown", "disputed"]

CLIENT_TOOLS = [
    {
        "name": "fetch_document",
        "description": (
            "Fetch a web page or PDF by URL and archive it. Returns a document id, the title, "
            "the length, and the first part of the text. Some sites are blocked for this task."
        ),
        "input_schema": {
            "type": "object",
            "properties": {"url": {"type": "string"}},
            "required": ["url"],
            "additionalProperties": False,
        },
    },
    {
        "name": "read_document",
        "description": "Read part of a fetched document, by character offset (up to 12000 characters).",
        "input_schema": {
            "type": "object",
            "properties": {
                "doc_id": {"type": "string"},
                "offset": {"type": "integer"},
                "length": {"type": "integer"},
            },
            "required": ["doc_id", "offset", "length"],
            "additionalProperties": False,
        },
    },
    {
        "name": "find_in_document",
        "description": (
            "Search a fetched document for words or phrases (case-insensitive). Returns up to 12 "
            "passages with their offsets. Use it to find an article in a long code."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "doc_id": {"type": "string"},
                "terms": {"type": "array", "items": {"type": "string"},
                          "description": "Any of these may match"},
            },
            "required": ["doc_id", "terms"],
            "additionalProperties": False,
        },
    },
    {
        "name": "record_claim",
        "description": (
            "Record one fact with its evidence: a verbatim quote from a fetched document. The quote "
            "is checked against the archived text and refused if it isn't there. Use '...' between "
            "parts of a quote that are not contiguous. Returns a claim id to cite in submit_history."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "doc_id": {"type": "string"},
                "quote": {"type": "string", "description": "Verbatim, in the document's language"},
                "translation": {"type": ["string", "null"], "description": "English translation, or null if the quote is in English"},
                "claim_type": {"type": "string", "enum": [
                    "provision_in_force", "enactment", "amendment_or_repeal",
                    "comprehensive_statement", "dating_evidence", "context"]},
                "law": {"type": "string", "description": "The law and article, e.g. 'Civil Code, Art. 57, as amended by Law 14/1975'"},
                "effect": {"type": "string", "enum": [
                    "restricts", "does_not_restrict", "removes_restriction", "creates_restriction", "none"]},
                "rule_clause": {"type": "string", "enum": [
                    "husband_veto", "condition_on_wife_only", "disobedience_consequence", "general_bar",
                    "same_for_both_spouses", "obedience_clause_no_effect", "occupation_specific",
                    "other", "not_applicable"]},
                "passage_date": DATE,
                "promulgation_date": DATE,
                "in_force_date": DATE,
                "date_note": {"type": ["string", "null"]},
                "source_type": {"type": "string", "enum": [
                    "statute_text", "official_gazette", "court_decision", "government_publication",
                    "scholarly", "international_or_ngo_report", "news", "other"]},
                "supports": {"type": "string", "description": "One sentence: what this quote establishes"},
            },
            "required": ["doc_id", "quote", "translation", "claim_type", "law", "effect", "rule_clause",
                         "passage_date", "promulgation_date", "in_force_date", "date_note",
                         "source_type", "supports"],
            "additionalProperties": False,
        },
    },
    {
        "name": "submit_history",
        "description": (
            "Submit the finished history. Call once, at the end. It is checked; if it is refused, "
            "fix what the error says and submit again."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "status_on_1970_01_01": {
                    "type": "object",
                    "properties": {
                        "status": {"type": "string", "enum": STATUS},
                        "claim_ids": {"type": "array", "items": {"type": "string"}},
                        "explanation": {"type": "string"},
                    },
                    "required": ["status", "claim_ids", "explanation"],
                    "additionalProperties": False,
                },
                "changes": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "in_force_date": {"type": "string", "description": "YYYY, YYYY-MM or YYYY-MM-DD"},
                            "passage_date": DATE,
                            "to_status": {"type": "string", "enum": STATUS},
                            "law": {"type": "string"},
                            "claim_ids": {"type": "array", "items": {"type": "string"}},
                            "explanation": {"type": "string"},
                            "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
                        },
                        "required": ["in_force_date", "passage_date", "to_status", "law", "claim_ids",
                                     "explanation", "confidence"],
                        "additionalProperties": False,
                    },
                },
                "status_on_2024_12_31": {"type": "string", "enum": STATUS},
                "notes": {"type": "string", "description": "Minority legal systems, other jurisdictions, borderline readings"},
                "open_questions": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["status_on_1970_01_01", "changes", "status_on_2024_12_31", "notes", "open_questions"],
            "additionalProperties": False,
        },
    },
]

for _t in CLIENT_TOOLS:
    _t["strict"] = True


def date_key(s: str) -> str:
    """Earliest possible day for a YYYY, YYYY-MM or YYYY-MM-DD string."""
    parts = s.split("-")
    return "-".join([parts[0], parts[1] if len(parts) > 1 else "01", parts[2] if len(parts) > 2 else "01"])


DATE_RE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")


@dataclass
class Session:
    """State for one agent's work on one country."""
    agent: str
    fetch: FetchLayer
    max_fetches: int
    claims: dict = field(default_factory=dict)
    history: dict | None = None
    fetches: int = 0
    refusals: list = field(default_factory=list)

    def run(self, name: str, inp: dict) -> tuple[str, bool]:
        """Run a tool. Returns (result text, is_error)."""
        try:
            return getattr(self, "t_" + name)(**inp), False
        except ToolError as e:
            self.refusals.append({"tool": name, "reason": str(e)})
            return f"Error: {e}", True

    # -- tools ---------------------------------------------------------------
    def t_fetch_document(self, url):
        if self.fetches >= self.max_fetches:
            raise ToolError("Fetch budget used up. Record any remaining claims and submit the history.")
        self.fetches += 1
        try:
            d = self.fetch.fetch(url, self.agent)
        except FetchError as e:
            raise ToolError(str(e)) from e
        warn = ""
        if d.flagged_benchmark:
            warn = "\nNote: this document can't be cited for this task (claims citing it will be refused)."
        elif d.tertiary:
            warn = "\nNote: this is a tertiary source. Use it as a lead to primary or scholarly sources; it can't be cited."
        head = self.fetch.text(d.doc_id)[:6000]
        return (f"doc_id: {d.doc_id}\ntitle: {d.title}\nurl: {d.final_url}\nlength: {d.chars} characters{warn}\n"
                f"--- text from offset 0 ---\n{head}")

    def t_read_document(self, doc_id, offset, length):
        text = self._text(doc_id)
        length = max(1, min(length, 12000))
        offset = max(0, offset)
        return f"[{doc_id} {offset}–{min(offset + length, len(text))} of {len(text)}]\n{text[offset:offset + length]}"

    def t_find_in_document(self, doc_id, terms):
        text = self._text(doc_id)
        low = text.lower()
        hits = []
        for term in terms:
            t = term.lower().strip()
            if not t:
                continue
            start = 0
            while len(hits) < 40:
                i = low.find(t, start)
                if i < 0:
                    break
                hits.append(i)
                start = i + len(t)
        if not hits:
            return "No matches."
        hits = sorted(set(hits))
        out, last_end = [], -1
        for i in hits:
            if i < last_end:
                continue
            a, b = max(0, i - 350), min(len(text), i + 650)
            out.append(f"--- offset {a} ---\n{text[a:b]}")
            last_end = b
            if len(out) >= 12:
                break
        return f"{len(hits)} matches; showing {len(out)} passages.\n" + "\n".join(out)

    def t_record_claim(self, **c):
        d = self._doc(c["doc_id"])
        if d.tertiary:
            raise ToolError("Tertiary sources (encyclopedias, wikis) can't be cited. Find the source they rely on.")
        if d.flagged_benchmark:
            raise ToolError("This document can't be cited for this task. Find another source.")
        quote = c["quote"].strip()
        if len(quote) < 15:
            raise ToolError("The quote is too short to check. Quote the sentence that supports the claim.")
        if len(quote) > 2500:
            raise ToolError("The quote is too long. Quote only the passage that supports the claim.")
        hay = normalize(self.fetch.text(d.doc_id))
        pos = 0
        for part in [p for p in re.split(r"\s*(?:\.\.\.|…|\[\.\.\.\])\s*", quote) if p.strip()]:
            i = hay.find(normalize(part), pos)
            if i < 0:
                raise ToolError("The quote is not in the archived text of this document. Copy it exactly "
                                f"(the part not found begins: {part[:80]!r}).")
            pos = i + len(normalize(part))
        for k in ("passage_date", "promulgation_date", "in_force_date"):
            if c[k] is not None and not DATE_RE.match(c[k]):
                raise ToolError(f"{k} must be YYYY, YYYY-MM or YYYY-MM-DD, or null.")
        cid = f"C{len(self.claims) + 1:03d}"
        self.claims[cid] = {"id": cid, "agent": self.agent, "url": d.final_url, "doc_sha256": d.sha256, **c}
        return f"Recorded {cid}."

    def t_submit_history(self, **h):
        errors = []
        cited = list(h["status_on_1970_01_01"]["claim_ids"])
        prev, status = "", h["status_on_1970_01_01"]["status"]
        if status in ("restricted", "not_restricted") and not h["status_on_1970_01_01"]["claim_ids"]:
            errors.append("The status on 1 January 1970 needs at least one claim, or the status 'unknown'.")
        for i, ch in enumerate(h["changes"]):
            if not DATE_RE.match(ch["in_force_date"]):
                errors.append(f"Change {i + 1}: in_force_date must be YYYY, YYYY-MM or YYYY-MM-DD.")
                continue
            k = date_key(ch["in_force_date"])
            if not ("1970-01-01" <= k <= "2024-12-31"):
                errors.append(f"Change {i + 1}: in force outside 1970–2024; fold earlier law into the 1970 status.")
            if k < prev:
                errors.append(f"Change {i + 1}: changes must be in date order.")
            if ch["to_status"] == status:
                errors.append(f"Change {i + 1}: the status is already {status}; list only changes of status "
                              "(mention amendments that keep the status in the explanation or notes).")
            if not ch["claim_ids"]:
                errors.append(f"Change {i + 1}: needs at least one claim.")
            elif not any(self.claims.get(c, {}).get("in_force_date") == ch["in_force_date"] for c in ch["claim_ids"]):
                errors.append(f"Change {i + 1}: cite at least one claim whose quote shows the in-force date "
                              f"{ch['in_force_date']} (and records it as in_force_date).")
            prev, status = k, ch["to_status"]
            cited += ch["claim_ids"]
        if h["status_on_2024_12_31"] != status:
            errors.append(f"status_on_2024_12_31 is {h['status_on_2024_12_31']} but the changes end in {status}.")
        missing = sorted({c for c in cited if c not in self.claims})
        if missing:
            errors.append(f"Unknown claim ids: {', '.join(missing)}.")
        if errors:
            raise ToolError(" ".join(errors))
        self.history = h
        return "History accepted. You are done; reply with a one-line summary."

    # -- helpers ---------------------------------------------------------------
    def _doc(self, doc_id):
        if doc_id not in self.fetch.docs:
            raise ToolError(f"No document {doc_id}. Fetch it first.")
        return self.fetch.docs[doc_id]

    def _text(self, doc_id):
        self._doc(doc_id)
        return self.fetch.text(doc_id)


class ToolError(Exception):
    pass
