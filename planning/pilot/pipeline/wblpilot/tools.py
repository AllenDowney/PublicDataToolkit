"""Tools the research agents call, and the checks behind them.

Every check that can be done in code is done here, not left to the model:
a quote must appear in the archived text of the document it cites, a claim
can't cite a tertiary source or a document that mentions the benchmark, and a
submitted history must be consistent and cite only recorded claims.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from .fetch import FetchError, FetchLayer, normalize

DATE = {"type": ["string", "null"], "description": "YYYY, YYYY-MM or YYYY-MM-DD; null if unknown"}
STATUS = ["restricted", "not_restricted", "no_written_law", "unknown", "disputed"]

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
        "name": "correct_claim",
        "description": (
            "Correct a claim you recorded: give its id and only the fields to change. The corrected "
            "claim is checked again as a whole and keeps its id."
        ),
        "input_schema": {"type": "object", "properties": {"claim_id": {"type": "string"}},
                         "required": ["claim_id"], "additionalProperties": True},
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
                "status_at_start": {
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
                "status_at_end": {"type": "string", "enum": STATUS},
                "notes": {"type": "string", "description": "Minority legal systems, other jurisdictions, borderline readings"},
                "open_questions": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["status_at_start", "changes", "status_at_end", "notes", "open_questions"],
            "additionalProperties": False,
        },
    },
]

CLIENT_TOOLS.append({
    "name": "check_history",
    "description": ("Run every check on a history without submitting it; same input as submit_history. "
                    "Use it to find problems before you submit."),
    "input_schema": next(t for t in CLIENT_TOOLS if t["name"] == "submit_history")["input_schema"],
})

for _t in CLIENT_TOOLS:
    _t["strict"] = _t["name"] != "correct_claim"  # its fields are optional, which strict mode doesn't allow

RESTRICTING = {"husband_veto", "condition_on_wife_only", "disobedience_consequence", "general_bar"}
DATE_FIELDS = ("passage_date", "promulgation_date", "in_force_date")
ERAS = {"明治": 1867, "大正": 1911, "昭和": 1925, "平成": 1988, "令和": 2018}  # era year 1 = base + 1
# Chinese reckonings, with era year 1 = base + 1: Qing reigns, and the Republic of China (民國 1 = 1912).
# A Qing reign year begins near the Gregorian new year, so it can also fall in the next Gregorian year.
CN_ERAS = {"同治": 1861, "光緒": 1874, "光绪": 1874, "宣統": 1908, "宣统": 1908, "民國": 1911, "民国": 1911}


KANJI = {c: i for i, c in enumerate("〇一二三四五六七八九")} | {"零": 0}


def kanji_number(n: str) -> int | None:
    """23, 二十三 or 二三 -> 23."""
    if n.isdigit():
        return int(n)
    if "十" in n:
        a, _, b = n.partition("十")
        tens = KANJI.get(a, 0) if a else 1
        return tens * 10 + (KANJI.get(b, 0) if b else 0)
    if all(c in KANJI for c in n):
        return int("".join(str(KANJI[c]) for c in n))
    return None


def years_shown(text: str) -> set[int]:
    """Years a quote shows: four-digit years in any digit script or in Chinese numerals (一九四九年),
    Japanese era years, Qing reign and Republic of China years (光緒二十九年, 民國19年) and Hijri years.

    A Hijri year is mapped to the two Gregorian years it can overlap. A Hijri year counts only when
    the text marks it (هـ or AH for lunar; ش, ه.ش or SH for solar), so a Gregorian year is not read as Hijri.
    """
    t = "".join(str(unicodedata.digit(ch)) if ch.isdigit() else ch for ch in text)
    t = unicodedata.normalize("NFKC", t)
    years = {int(y) for y in re.findall(r"(?<!\d)(1[6-9]\d\d|20\d\d)(?!\d)", t)}
    for era, base in ERAS.items():
        # 昭和二十三年, 昭和23年, 昭和元年, and the short form in law numbers, 昭二二・一二・二二
        for n in re.findall(f"(?:{era}|{era[0]})" + r"\s*([\d〇一二三四五六七八九十]{1,4}|元)\s*(?:年|・|\.)", t):
            v = 1 if n == "元" else kanji_number(n)
            if v and v <= 64:
                years.add(base + v)
    # Four Chinese numerals before 年: 一九四九年, 一九〇五年
    for n in re.findall(r"([〇零一二三四五六七八九]{4})\s*年", t):
        v = kanji_number(n)
        if v and 1600 <= v <= 2099:
            years.add(v)
    for era, base in CN_ERAS.items():
        for n in re.findall(era + r"\s*([\d〇零一二三四五六七八九十]{1,4}|元)\s*年", t):
            v = 1 if n == "元" else kanji_number(n)
            if v and v <= 100:
                years.add(base + v)
                if era[0] not in "民":
                    years.add(base + v + 1)
    # Solar Hijri (Iran, Afghanistan): marked ش, ه.ش, هـ.ش or SH. Year n begins in March of n+621.
    solar = set()
    for n in re.findall(r"(?<!\d)(1[34]\d\d)(?:[/.-]\d{1,2}[/.-]\d{1,2})?\s*(?:ه\s*\.?\s*ش|هـ\s*\.?\s*ش|ش\b|ش(?=[\s.,،)])|SH\b|S\.H\.)", t):
        solar.add(int(n))
        years |= {int(n) + 621, int(n) + 622}
    for n in re.findall(r"(?<!\d)(1[23]\d\d)(?:[/.-]\d{1,2}[/.-]\d{1,2})?\s*(?:هـ|ه\b|ھ|AH\b|A\.H\.)", t):
        if int(n) in solar:
            continue
        g = int(int(n) * 0.970229 + 621.5643)
        years |= {g, g + 1}
    return years


MONTHS = {}
for _i, _names in enumerate([
        "january enero janvier janeiro januar gennaio januari ocak января ianuarie",
        "february febrero février fevereiro februar febbraio februari şubat subat февраля februarie",
        "march marzo mars março märz marz maret maart mart марта martie",
        "april abril avril aprile nisan апреля aprilie",
        "may mayo mai maio maggio mei mayıs mayis мая",
        "june junio juin junho juni giugno haziran июня iunie",
        "july julio juillet julho juli luglio temmuz июля iulie",
        "august agosto août aout agustus augustus ağustos agustos августа",
        "september septiembre setiembre septembre setembro settembre eylül eylul сентября septembrie",
        "october octubre octobre outubro oktober ottobre oktober ekim октября octombrie",
        "november noviembre novembre novembro november kasım kasim ноября noiembrie",
        "december diciembre décembre decembre dezembro dezember dicembre desember aralık aralik декабря decembrie"], 1):
    for _n in _names.split():
        MONTHS[_n] = _i
_MON = "|".join(sorted(map(re.escape, MONTHS), key=len, reverse=True))


def _explains(note: str | None) -> bool:
    """Whether a date note explains a date, rather than only pointing to another claim ("see C005")."""
    rest = re.sub(r"c\d{3}|\bsee\b|\bdates?\b|in[ _]force|promulgation|passage|[:;,.()\s-]", "", (note or "").lower())
    return len(rest) >= 12


def full_dates_shown(text: str) -> set[str]:
    """Full Gregorian dates a quote shows, as YYYY-MM-DD. Numeric dates are read both day-first and
    month-first; month names are read in the pilot's languages. Solar Hijri and era dates are not read."""
    t = "".join(str(unicodedata.digit(ch)) if ch.isdigit() else ch for ch in text)
    t = unicodedata.normalize("NFKC", t).lower()
    out = set()

    def add(y, m, d):
        y, m, d = int(y), int(m), int(d)
        if 1600 <= y <= 2099 and 1 <= m <= 12 and 1 <= d <= 31:
            out.add(f"{y:04d}-{m:02d}-{d:02d}")
    for y, m, d in re.findall(r"(?<!\d)(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?!\d)", t):
        add(y, m, d)
    for a, b, y in re.findall(r"(?<!\d)(\d{1,2})[-/.]\s?(\d{1,2})[-/.]\s?(\d{4})(?!\d)", t):
        add(y, b, a)
        add(y, a, b)
    for y, m, d in re.findall(r"(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日", t):
        add(y, m, d)
    for d, mon, y in re.findall(rf"(?<!\d)(\d{{1,2}})(?:er|º|°|\.)?\s*(?:de\s+)?({_MON})\.?\s*(?:de\s+|del\s+)?(\d{{4}})", t):
        add(y, MONTHS[mon], d)
    for mon, d, y in re.findall(rf"({_MON})\.?\s+(\d{{1,2}}),?\s+(\d{{4}})", t):
        add(y, MONTHS[mon], d)
    return out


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
    period: tuple = (1970, 2024)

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
        cid = f"C{len(self.claims) + 1:03d}"
        d = self._check_claim(c, own_id=cid)
        self.claims[cid] = {"id": cid, "agent": self.agent, "url": d.final_url, "doc_sha256": d.sha256, **c}
        pending = self._date_error(c, cid)
        if pending:
            return f"Recorded {cid}. Note: {pending[9:]}; its dates are checked again when you submit."
        return f"Recorded {cid}."

    def t_correct_claim(self, claim_id, **changes):
        if claim_id not in self.claims:
            raise ToolError(f"No claim {claim_id}.")
        old = self.claims[claim_id]
        allowed = set(next(t for t in CLIENT_TOOLS if t["name"] == "record_claim")["input_schema"]["properties"])
        bad = sorted(set(changes) - allowed)
        if bad:
            raise ToolError(f"Unknown fields: {', '.join(bad)}.")
        if not changes:
            raise ToolError("Give at least one field to change.")
        c = {k: old[k] for k in allowed} | changes
        d = self._check_claim(c, own_id=claim_id)
        revisions = old.get("revisions", []) + [{k: old[k] for k in changes}]
        self.claims[claim_id] = {"id": claim_id, "agent": self.agent, "url": d.final_url,
                                 "doc_sha256": d.sha256, **c, "revisions": revisions}
        msg = f"Corrected {claim_id}."
        if self.history is not None:
            self.history = None
            msg += " Your submitted history was withdrawn; submit it again."
        return msg

    def _date_error(self, c, own_id=None) -> str | None:
        """A recorded date must be shown: by the claim's quote, or by the quote of a claim named in its date note.

        Returns None if every date is shown, an error if one isn't, or 'pending: ...' if a date could be
        shown by a named claim that hasn't been recorded yet (checked again at submission).
        """
        refs = [r for r in re.findall(r"C\d{3}", c["date_note"] or "") if r != own_id]
        later = [r for r in refs if r not in self.claims]
        shown = years_shown(c["quote"])
        for r in refs:
            if r in self.claims:
                shown |= years_shown(self.claims[r]["quote"])
        for k in DATE_FIELDS:
            if c[k] is not None and int(c[k][:4]) not in shown:
                if later:
                    return f"pending: {k} is to be shown by {', '.join(later)}, not recorded yet"
                return (f"{k} {c[k]}: the year {c[k][:4]} is not in this quote" +
                        (f" or in the quotes of {', '.join(refs)}" if refs else "") +
                        ". Record only dates a quote shows: set it to null, or record a claim whose quote "
                        "shows the date and name it in date_note (for example 'in force date: see C005').")
        # Day and month: a full date must match a full date shown in that year, unless the date note
        # explains how it follows (for example, "in force 30 days after publication on 5 Jan 1977").
        shown_full = full_dates_shown(c["quote"])
        for r in refs:
            if r in self.claims:
                shown_full |= full_dates_shown(self.claims[r]["quote"])
        for k in ("in_force_date", "promulgation_date"):
            v = c[k]
            if v and len(v) == 10 and not _explains(c["date_note"]):
                same_year = {d for d in shown_full if d[:4] == v[:4]}
                if same_year and v not in same_year:
                    return (f"{k} {v}: the quote shows {', '.join(sorted(same_year))} in that year, not {v}. "
                            "Record the date shown, or explain in date_note how the recorded date follows "
                            "(for example, a set number of days after publication).")
        return None

    def _check_claim(self, c, own_id=None):
        """Every check a claim must pass, for record_claim and correct_claim. Returns the document."""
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
        for k in DATE_FIELDS:
            if c[k] is not None and not DATE_RE.match(c[k]):
                raise ToolError(f"{k} must be YYYY, YYYY-MM or YYYY-MM-DD, or null.")
        err = self._date_error(c, own_id)
        if err and not err.startswith("pending"):
            raise ToolError(err)
        # Effect and rule clause must agree.
        if c["effect"] in ("restricts", "creates_restriction") and c["rule_clause"] not in RESTRICTING:
            raise ToolError(f"effect {c['effect']} needs a restricting rule_clause "
                            f"({', '.join(sorted(RESTRICTING))}), not {c['rule_clause']}.")
        if c["effect"] == "does_not_restrict" and c["rule_clause"] in RESTRICTING:
            raise ToolError(f"rule_clause {c['rule_clause']} is a restriction; effect can't be does_not_restrict.")
        return d

    def t_check_history(self, **h):
        errors = self._history_errors(h)
        if errors:
            raise ToolError(" ".join(errors))
        return "The history passes every check. Nothing was submitted; call submit_history to submit it."

    def t_submit_history(self, **h):
        errors = self._history_errors(h)
        if errors:
            raise ToolError(" ".join(errors))
        self.history = h
        return "History accepted. You are done; reply with a one-line summary."

    def _history_errors(self, h) -> list[str]:
        errors = []
        y0, y1 = self.period
        cited = list(h["status_at_start"]["claim_ids"])
        prev, status = "", h["status_at_start"]["status"]
        if status in ("restricted", "not_restricted", "no_written_law") and not h["status_at_start"]["claim_ids"]:
            errors.append(f"The status on 1 January {y0} needs at least one claim, or the status 'unknown'.")
        for i, ch in enumerate(h["changes"]):
            if not DATE_RE.match(ch["in_force_date"]):
                errors.append(f"Change {i + 1}: in_force_date must be YYYY, YYYY-MM or YYYY-MM-DD.")
                continue
            k = date_key(ch["in_force_date"])
            if not (f"{y0}-01-01" <= k <= f"{y1}-12-31"):
                errors.append(f"Change {i + 1}: in force outside {y0}–{y1}; fold earlier law into the {y0} status.")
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
        if h["status_at_end"] != status:
            errors.append(f"status_at_end is {h['status_at_end']} but the changes end in {status}.")
        for cid, c in self.claims.items():
            err = self._date_error(c, cid)
            if err:
                errors.append(f"Claim {cid}: " + (err[9:] + " (the claim it names was never recorded; "
                              "correct the claim)" if err.startswith("pending") else err))
        missing = sorted({c for c in cited if c not in self.claims})
        if missing:
            errors.append(f"Unknown claim ids: {', '.join(missing)}.")
        return errors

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
