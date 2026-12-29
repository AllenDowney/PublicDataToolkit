"""The fetch layer: every document an agent reads comes through here.

It blocks the benchmark's publisher and known mirrors, archives the text of
every page it returns, logs every URL it is asked for (blocked or not), and
flags documents that mention the benchmark, so claims can't cite them.
"""

from __future__ import annotations

import datetime as dt
import glob
import hashlib
import io
import json
import re
import unicodedata
from dataclasses import dataclass, asdict
from pathlib import Path
from urllib.parse import urlparse

import httpx

# Hosts that publish or republish the benchmark. Subdomains are covered.
BLOCKED_HOSTS = [
    "worldbank.org",
    "banquemondiale.org",
    "bancomundial.org",
    "ourworldindata.org",
    "tradingeconomics.com",
    "theglobaleconomy.com",
    "knoema.com",
    # Terms forbid any use with AI systems (Nomos eLibrary footer, found 2026-12-28).
    "inlibra.com",
    "nomos-elibrary.de",
]

# A document whose text forbids use with AI systems is refused and not archived.
AI_PROHIBITION = [
    r"(KI-Systemen|KI-Modellen|Generativen\s+Sprachmodellen).{0,80}untersagt|untersagt.{0,200}(KI-Systemen|KI-Modellen)",
    r"(prohibit|forbid|not\s+permitted|may\s+not\s+be\s+used).{0,120}(artificial\s+intelligence|AI\s+systems?|machine\s+learning|language\s+models?)",
    r"(artificial\s+intelligence|AI\s+systems?|language\s+models?).{0,80}(is|are)\s+(strictly\s+)?(prohibited|forbidden|not\s+permitted)",
]

# Tertiary sources: leads, never evidence. A claim citing one is refused.
TERTIARY_HOSTS = ["wikipedia.org", "wikiwand.com", "wikidata.org", "britannica.com", "fandom.com"]

# A document containing one of these mentions the benchmark: it is a possible
# copy of it, so claims citing it are refused during a blind run.
BENCHMARK_MARKERS = [
    r"women,?\s+business\s+and\s+the\s+law",
    r"femmes,?\s+entreprises\s+et\s+(le\s+)?droit",
    r"mujeres,?\s+empresas\s+y\s+el\s+derecho",
    r"\bWBL\s?(19|20)\d\d\b",
]

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
MAX_BYTES = 40_000_000


def host_matches(host: str, patterns: list[str]) -> bool:
    host = (host or "").lower().split(":")[0]
    return any(host == p or host.endswith("." + p) for p in patterns)


def normalize(text: str) -> str:
    """The form quotes are compared in: NFKC, no soft hyphens or line-end hyphens, one space, lower case."""
    text = unicodedata.normalize("NFKC", text).replace("­", "")
    # Hyphens inside words are dropped on both sides, so a word broken across a line ("re-\nstriction")
    # matches the joined word and a compound ("re-election") matches either way.
    text = re.sub(r"(\w)[-‐‑]\s*(\w)", r"\1\2", text)
    text = re.sub(r"[‘’‚‛]", "'", text)
    text = re.sub(r"[“”„‟«»]", '"', text)
    text = re.sub(r"[‐-―]", "-", text)
    text = re.sub("[\u00b0\u00ba\u02da]", "o", text)  # degree, ordinal and ring signs, as in "Art. 6.º"
    return re.sub(r"\s+", " ", text).strip().lower()


@dataclass
class Doc:
    doc_id: str
    url: str
    final_url: str
    title: str
    content_type: str
    fetched_at: str
    sha256: str
    chars: int
    flagged_benchmark: bool
    tertiary: bool
    via: str  # "httpx" or "browser"


class FetchLayer:
    def __init__(self, run_dir: Path):
        self.run_dir = run_dir
        self.snap_dir = run_dir / "snapshots"
        self.snap_dir.mkdir(parents=True, exist_ok=True)
        self.log_path = run_dir / "fetch_log.jsonl"
        self.index_path = run_dir / "documents.jsonl"
        self.docs: dict[str, Doc] = {}
        if self.index_path.exists():
            for line in self.index_path.read_text().splitlines():
                d = Doc(**json.loads(line))
                self.docs[d.doc_id] = d

    # -- logging ---------------------------------------------------------
    def _log(self, **rec):
        rec["time"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        with self.log_path.open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # -- public ------------------------------------------------------------
    def text(self, doc_id: str) -> str:
        return (self.snap_dir / f"{self.docs[doc_id].sha256}.txt").read_text()

    def fetch(self, url: str, agent: str) -> Doc:
        """Fetch, archive and index a URL. Raises FetchError with a reason."""
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            self._log(agent=agent, url=url, outcome="refused", reason="not http(s)")
            raise FetchError("Only http and https URLs can be fetched.")
        if host_matches(parsed.hostname, BLOCKED_HOSTS):
            self._log(agent=agent, url=url, outcome="blocked")
            raise FetchError("This site is blocked for this task. Use other sources.")
        try:
            body, ctype, final_url, via = self._get(url)
        except FetchError as e:
            self._log(agent=agent, url=url, outcome="error", reason=str(e))
            raise
        if host_matches(urlparse(final_url).hostname, BLOCKED_HOSTS):
            self._log(agent=agent, url=url, final_url=final_url, outcome="blocked")
            raise FetchError("This site is blocked for this task. Use other sources.")
        title, text = extract_text(body, ctype)
        if len(text.strip()) < 200 and via == "httpx" and "pdf" not in ctype.lower():
            try:  # the page may build its text with JavaScript
                body, ctype, final_url, via = self._browser_get(url, "page needs JavaScript")
                title, text = extract_text(body, ctype)
            except FetchError:
                pass
        if len(text.strip()) < 200:
            self._log(agent=agent, url=url, final_url=final_url, outcome="empty", content_type=ctype)
            raise FetchError("The page has almost no extractable text (it may need JavaScript, or be a scanned image).")
        if any(re.search(pat, text, re.I | re.S) for pat in AI_PROHIBITION):
            self._log(agent=agent, url=url, final_url=final_url, outcome="refused_terms")
            raise FetchError("This document's terms forbid its use with AI systems, so it can't be used. "
                             "Don't rely on what you read in it; find another source.")
        sha = hashlib.sha256(text.encode()).hexdigest()
        doc_id = "D" + sha[:10]
        snap = self.snap_dir / f"{sha}.txt"
        if not snap.exists():
            snap.write_text(text)
            raw = self.snap_dir / "raw"
            raw.mkdir(exist_ok=True)
            (raw / sha).write_bytes(body)
        flagged = any(re.search(p, text, re.I) for p in BENCHMARK_MARKERS)
        doc = Doc(
            doc_id=doc_id, url=url, final_url=final_url, title=title[:300], content_type=ctype,
            fetched_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            sha256=sha, chars=len(text), flagged_benchmark=flagged,
            tertiary=host_matches(urlparse(final_url).hostname, TERTIARY_HOSTS), via=via,
        )
        if doc_id not in self.docs:
            self.docs[doc_id] = doc
            with self.index_path.open("a") as f:
                f.write(json.dumps(asdict(doc), ensure_ascii=False) + "\n")
        self._log(agent=agent, url=url, final_url=final_url, outcome="ok", doc_id=doc_id,
                  chars=len(text), flagged_benchmark=flagged, via=via)
        return self.docs[doc_id]

    # -- internals -----------------------------------------------------------
    def _get(self, url: str) -> tuple[bytes, str, str, str]:
        try:
            with httpx.Client(follow_redirects=True, timeout=45, headers={"User-Agent": UA}) as c:
                r = c.get(url)
            if r.status_code in (401, 403, 429, 503):
                return self._browser_get(url, f"HTTP {r.status_code}")
            if r.status_code >= 400:
                raise FetchError(f"HTTP {r.status_code}")
            if len(r.content) > MAX_BYTES:
                raise FetchError("Document too large.")
            return r.content, r.headers.get("content-type", ""), str(r.url), "httpx"
        except httpx.HTTPError as e:
            raise FetchError(f"Network error: {type(e).__name__}") from e

    def _browser_get(self, url: str, why: str) -> tuple[bytes, str, str, str]:
        """Retry with a headless browser. Stops at bot challenges; never solves them."""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError as e:
            raise FetchError(why) from e
        exe = glob.glob(str(Path.home() / ".cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell"))
        try:
            with sync_playwright() as p:
                b = p.chromium.launch(executable_path=exe[0] if exe else None)
                pg = b.new_page(user_agent=UA)
                resp = pg.goto(url, timeout=60000, wait_until="domcontentloaded")
                pg.wait_for_timeout(3000)
                html = pg.content()
                final = pg.url
                status = resp.status if resp else 0
                b.close()
        except Exception as e:  # browser failures are reported, not raised further
            raise FetchError(f"{why}; browser retry failed ({type(e).__name__})") from e
        if status >= 400 or re.search(r"(captcha|are you a robot|cf-challenge|verify you are human)", html, re.I):
            raise FetchError(f"{why}; the site requires a human check")
        return html.encode(), "text/html", final, "browser"


class FetchError(Exception):
    pass


def extract_text(body: bytes, ctype: str) -> tuple[str, str]:
    ctype = (ctype or "").lower()
    if "pdf" in ctype or body[:5] == b"%PDF-":
        from pypdf import PdfReader
        try:
            reader = PdfReader(io.BytesIO(body))
            pages = []
            for i, page in enumerate(reader.pages, 1):
                pages.append(f"[page {i}]\n{page.extract_text() or ''}")
            title = (reader.metadata.title if reader.metadata and reader.metadata.title else "") or ""
            return str(title), "\n".join(pages)
        except Exception as e:
            raise FetchError(f"Could not read the PDF ({type(e).__name__})") from e
    if "html" in ctype or "xml" in ctype or body.lstrip()[:1] == b"<":
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(body, "html.parser")
        for t in soup(["script", "style", "noscript", "nav", "footer", "header", "form"]):
            t.decompose()
        title = soup.title.get_text(strip=True) if soup.title else ""
        text = soup.get_text("\n")
        text = re.sub(r"\n\s*\n+", "\n\n", text)
        return title, text
    if ctype.startswith("text/") or not ctype:
        return "", body.decode("utf-8", errors="replace")
    raise FetchError(f"Unsupported content type: {ctype}")
