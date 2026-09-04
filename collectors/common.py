from __future__ import annotations

import html
import re
import socket
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser

USER_AGENT = "PSI-Pursuit-Intelligence/0.5 (+local prototype; public procurement research)"

PSI_TERMS = (
    "hvac", "building automation", "bas ", "controls", "energy", "esco", "espc",
    "facility", "facilities", "renovation", "modernization", "mechanical", "electrical",
    "water", "wastewater", "meter", "ami", "solar", "renewable", "engineering",
    "architect", "design-build", "design build", "commissioning", "chiller", "boiler",
    "geothermal", "infrastructure", "capital plan", "master plan", "energy savings"
)

NEGATIVE_TERMS = (
    "printing", "toner", "office supplies", "food service", "landscaping", "pavement repair",
    "roadway resurfacing", "asphalt", "janitorial", "security guard", "vehicle parts"
)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def fetch_text(url: str, timeout: int = 12) -> tuple[str, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/json;q=0.9,*/*;q=0.8"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read()
        charset = response.headers.get_content_charset() or "utf-8"
        return raw.decode(charset, errors="replace"), response.geturl()


def source_error(exc: Exception) -> str:
    if isinstance(exc, urllib.error.HTTPError):
        return f"HTTP {exc.code}"
    if isinstance(exc, urllib.error.URLError):
        return f"Network: {getattr(exc, 'reason', exc)}"
    if isinstance(exc, socket.timeout):
        return "Timed out"
    return f"{type(exc).__name__}: {exc}"


def clean_text(value: str) -> str:
    value = html.unescape(value or "")
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def relevance_score(text: str) -> int:
    low = f" {clean_text(text).lower()} "
    positive = sum(2 if term in ("energy", "esco", "espc", "building automation", "design-build", "water", "wastewater", "ami") else 1 for term in PSI_TERMS if term in low)
    negative = sum(2 for term in NEGATIVE_TERMS if term in low)
    return positive - negative


class RowLinkParser(HTMLParser):
    """Collects table rows as flattened text plus links; resilient to messy public bulletin HTML."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self._in_row = False
        self._text = []
        self._links = []
        self._current_href = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag.lower() == "tr":
            self._in_row = True
            self._text = []
            self._links = []
        if self._in_row and tag.lower() == "a":
            self._current_href = attrs.get("href")

    def handle_data(self, data):
        if self._in_row:
            self._text.append(data)

    def handle_endtag(self, tag):
        if self._in_row and tag.lower() == "a":
            if self._current_href:
                self._links.append(self._current_href)
            self._current_href = None
        if tag.lower() == "tr" and self._in_row:
            text = clean_text(" ".join(self._text))
            if text:
                self.rows.append({"text": text, "links": list(self._links)})
            self._in_row = False


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self._href = None
        self._text = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            self._href = dict(attrs).get("href")
            self._text = []

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag.lower() == "a" and self._href is not None:
            self.links.append({"href": self._href, "text": clean_text(" ".join(self._text))})
            self._href = None
            self._text = []


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts=[]
    def handle_data(self,data):
        if data and data.strip():
            self.parts.append(data)

def html_to_text(markup: str) -> str:
    parser=TextExtractor();parser.feed(markup or "")
    return clean_text(" ".join(parser.parts))


def absolute(base: str, href: str) -> str:
    return urllib.parse.urljoin(base, href)
