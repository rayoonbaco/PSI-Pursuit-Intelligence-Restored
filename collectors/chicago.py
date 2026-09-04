from __future__ import annotations

import re

from .common import RowLinkParser, absolute, fetch_text, relevance_score, source_error, utc_now_iso
from .normalizer import normalize_raw

SOLICITATIONS = "https://webapps1.chicago.gov/vcsearch/solicitations"

ROW_RE = re.compile(
    r"^CITY\s+(BID|RFP|RFQ|IFB|OTHER)\s+(\S+)\s+(.*?)\s+(ACTIVE|OPEN)\s+(.*?)\s+(\d{2}/\d{2}/\d{4})(?:\s|$)",
    re.I,
)


def collect(max_items=18):
    status = {
        "id": "chicago",
        "name": "City of Chicago",
        "url": SOLICITATIONS,
        "checked_at": utc_now_iso(),
        "items": 0,
        "state": "checking",
        "message": "",
    }
    try:
        markup, final = fetch_text(SOLICITATIONS, timeout=16)
        parser = RowLinkParser()
        parser.feed(markup)
        by_spec = {}
        for row in parser.rows:
            text = row["text"]
            match = ROW_RE.search(text)
            if not match:
                continue
            procurement_type, spec, title, status_word, category, due = match.groups()
            combined = f"{title} {category} {procurement_type}"
            if relevance_score(combined) < 1:
                continue
            detail_url = final
            if row["links"]:
                detail_url = absolute(final, row["links"][-1])
            current = by_spec.get(spec)
            # Duplicate table rows are common; keep the more descriptive title.
            if current and len(current["title"]) >= len(title):
                continue
            by_spec[spec] = {
                "id": f"CHICAGO-{spec}",
                "solicitation_number": spec,
                "title": title,
                "buyer": "City of Chicago",
                "organization": "City of Chicago",
                "level": "Illinois Municipal",
                "location": "Chicago, IL",
                "deadline": due,
                "description": f"City of Chicago {procurement_type} {spec}: {title}. Status: {status_word}. Category: {category}.",
                "type": procurement_type,
                "source_name": "City of Chicago Solicitation Search",
                "source_url": detail_url,
                "source_live": True,
                "source_retrieved_at": utc_now_iso(),
            }
        items = [normalize_raw(raw) for raw in by_spec.values()]
        items = items[:max_items]
        status.update(
            state="live",
            items=len(items),
            message=f"Official active-solicitation page reached; {len(items)} PSI-relevant City records normalized.",
        )
        return items, status
    except Exception as exc:
        status.update(state="error", message=source_error(exc))
        return [], status
