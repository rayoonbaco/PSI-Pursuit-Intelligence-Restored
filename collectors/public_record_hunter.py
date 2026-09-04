from __future__ import annotations

import html
import json
import os
import re
import time
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.request import Request, urlopen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY = os.path.join(ROOT, "data", "signal_sources", "source_registry.json")
CACHE = os.path.join(ROOT, "data", "hunt_cache", "latest_hunt.json")

USER_AGENT = "Mozilla/5.0 (compatible; PSI-Pursuit-Intelligence/0.9; public-record-research)"

THEMES = {
    "public_safety": ["police station", "fire station", "fire headquarters", "public safety facility", "police department facility", "fire department facility"],
    "water": ["wastewater", "water treatment", "sewer", "scada", "water meter", "water infrastructure", "pump station"],
    "hvac": ["hvac", "boiler", "chiller", "mechanical system", "mechanical equipment", "building automation", "controls", "geothermal", "rooftop unit"],
    "facility": ["facility study", "facilities plan", "facility assessment", "space needs", "capital plan", "capital improvement", "building renovation", "facility renovation", "master plan", "strategic facilities plan", "deferred maintenance", "multiple facilities", "mechanical replacement"],
    "energy": ["energy savings", "energy efficiency", "geothermal", "solar", "energy audit", "performance contract"],
    "growth": ["population growth", "growing population", "demographic shift", "capacity pressure", "infrastructure stress", "growth projection"],
}
EARLY_TERMS = [
    "study", "assessment", "feasibility", "planning", "future", "proposed", "discussion", "committee",
    "capital plan", "capital improvement", "budget", "referendum", "bond", "borrowing", "needs assessment",
    "strategic facilities plan", "consider", "evaluate", "reviewed", "upcoming", "five-year", "5-year", "rolling improvement plan", "open meetings act"
]
LATE_TERMS = [
    "request for proposals", "request for qualifications", "rfp", "rfq", "invitation for bid", "sealed bids",
    "bid due", "award a contract", "awarded the contract", "selected firm", "selected architect", "entered into an agreement"
]
COMPETITOR_TERMS = ["architect", "construction manager", "engineering firm", "consultant", "selected firm", "professional services agreement"]
FUNDING_TERMS = ["budget", "bond", "referendum", "borrowing", "financing", "grant", "capital improvement", "appropriation", "funding", "loan program", "debt issuance", "lease financing", "financing agreement", "finance committee", "dedicated funds", "capital funds", "private financing", "third-party financing"]

# RC2 — words that prove a physical public asset/need, not merely an owner program.
# Generic words such as "study", "strategic", "capital" and "planning" are
# deliberately absent. They describe process, not a pursuit.
PHYSICAL_ASSET_TERMS = [
    "wastewater", "water treatment", "sewer", "scada", "pump station", "water meter",
    "water infrastructure", "hvac", "boiler", "chiller", "mechanical system",
    "mechanical equipment", "building automation", "geothermal", "roof", "building envelope",
    "police station", "fire station", "fire headquarters", "public safety facility",
    "public works facility", "treatment facility", "utility plant", "physical plant",
    "deferred maintenance", "space needs", "building renovation", "facility renovation",
]
PHYSICAL_ACTION_TERMS = [
    "replace", "replacement", "renovation", "modernization", "repair", "upgrade",
    "improvement", "construction", "assessment", "feasibility", "design", "expand",
    "expansion", "compliance", "failure", "failed", "obsolete", "capacity",
]


def _asset_theme(assets: list[str]) -> str:
    """Collapse observed assets into the executive story they actually support."""
    joined = " ".join(assets)
    if any(term in joined for term in ("wastewater", "water treatment", "sewer", "scada", "pump station", "water meter", "water infrastructure", "treatment facility", "utility plant")):
        return "water"
    if any(term in joined for term in ("hvac", "boiler", "chiller", "mechanical", "building automation", "geothermal", "rooftop unit", "physical plant")):
        return "hvac"
    if any(term in joined for term in ("police station", "fire station", "fire headquarters", "public safety facility")):
        return "public_safety"
    if any(term in joined for term in ("roof", "building envelope", "public works facility", "building renovation", "facility renovation", "space needs", "deferred maintenance")):
        return "facility"
    return "unknown"


def _focus_on_asset(sentence: str, assets: list[str], limit: int = 480) -> str:
    """Keep the physical need visible instead of leading with an unrelated agenda item."""
    low = sentence.lower()
    positions = [low.find(term) for term in assets if low.find(term) >= 0]
    anchor = min(positions) if positions else 0
    start = 0
    if anchor > 140:
        nearby = sentence[max(0, anchor - 180):anchor]
        boundaries = [nearby.rfind(mark) for mark in (";", ":", " — ", " – ")]
        boundary = max(boundaries)
        start = max(0, anchor - 180) + boundary + 1 if boundary >= 0 else max(0, anchor - 90)
    focused = sentence[start:].strip(" -–—:;,\t")
    if start:
        focused = "… " + focused
    return focused[:limit].strip()


class _VisibleTextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag.lower() in {"script", "style", "noscript", "svg"}:
            self.skip += 1
        elif tag.lower() in {"p", "li", "div", "section", "article", "br", "h1", "h2", "h3", "h4", "td", "tr"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag.lower() in {"script", "style", "noscript", "svg"} and self.skip:
            self.skip -= 1
        elif tag.lower() in {"p", "li", "div", "section", "article", "h1", "h2", "h3", "h4", "td", "tr"}:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)

    def text(self):
        raw = html.unescape(" ".join(self.parts))
        raw = re.sub(r"[\t\r ]+", " ", raw)
        raw = re.sub(r"\n\s*\n+", "\n", raw)
        return raw.strip()


def fetch_text(url: str, timeout: int = 14) -> str:
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"})
    with urlopen(req, timeout=timeout) as response:
        ctype = (response.headers.get("Content-Type") or "").lower()
        data = response.read(2_000_000)
    if "pdf" in ctype or data[:4] == b"%PDF":
        raise ValueError("PDF source requires a document extractor; skipped in Pass 9 hunter")
    text = data.decode("utf-8", errors="replace")
    parser = _VisibleTextParser()
    parser.feed(text)
    return parser.text()


def _sentences(text: str):
    chunks = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [re.sub(r"\s+", " ", x).strip() for x in chunks if len(x.strip()) >= 24]


def _hits(text_lower: str, terms):
    return [term for term in terms if term in text_lower]


def _theme_hits(text_lower: str):
    return {theme: _hits(text_lower, terms) for theme, terms in THEMES.items()}


def _best_excerpt(text: str, signal_terms: list[str], limit: int = 480):
    scored = []
    for sentence in _sentences(text):
        low = sentence.lower()
        score = sum(2 for term in signal_terms if term in low) + sum(1 for term in EARLY_TERMS if term in low)
        if score:
            scored.append((score, sentence))
    scored.sort(key=lambda x: (-x[0], len(x[1])))
    chosen = " ".join(x[1] for x in scored[:2]) if scored else text[:limit]
    return chosen[:limit].strip()


def _physical_truth(text: str) -> dict:
    """Return the strongest observed sentence-level physical-need evidence.

    A match must exist in the same sentence PSI will show to Tom. This prevents
    navigation text or unrelated institutional programs elsewhere on a long page
    from manufacturing a facility story.
    """
    candidates = []
    for sentence in _sentences(text):
        low = sentence.lower()
        assets = _hits(low, PHYSICAL_ASSET_TERMS)
        actions = _hits(low, PHYSICAL_ACTION_TERMS)
        # A named, specific asset plus an early/funding/action signal is enough.
        developing = actions or _hits(low, EARLY_TERMS) or _hits(low, FUNDING_TERMS)
        if assets and developing:
            score = len(set(assets)) * 4 + len(set(actions)) * 2 + len(_hits(low, FUNDING_TERMS))
            first_asset = min(low.find(term) for term in assets if low.find(term) >= 0)
            # Prefer evidence that states the physical need plainly. Long agenda
            # sentences with a buried asset are still usable, but cannot lead Tom.
            visibility_penalty = min(8, first_asset // 80)
            candidates.append((score - visibility_penalty, len(sentence), sentence, assets, actions, _asset_theme(assets)))
    candidates.sort(key=lambda row: (-row[0], row[1]))
    if not candidates:
        return {
            "passed": False,
            "excerpt": "",
            "assets": [],
            "actions": [],
            "reason": "No source sentence established a physical facility, infrastructure, energy, water, transportation, or construction need tied to a developing action.",
        }
    anchor = candidates[0]
    anchor_theme = anchor[5]
    # A second sentence may support the story only when it names the same asset
    # family. Two unrelated agenda items must never be fused into one pursuit.
    top = [row for row in candidates if row[5] == anchor_theme][:2]
    focused = [_focus_on_asset(row[2], row[3]) for row in top]
    return {
        "passed": True,
        "excerpt": " ".join(focused)[:480].strip(),
        "assets": list(dict.fromkeys(term for row in top for term in row[3])),
        "actions": list(dict.fromkeys(term for row in top for term in row[4])),
        "theme": anchor_theme,
        "reason": "The displayed source evidence visibly names one coherent physical public asset/need and a developing action. Unrelated agenda items cannot be fused into the story.",
    }


def _money_values(text: str):
    values = []
    for raw, suffix in re.findall(r"\$\s*([0-9]+(?:\.[0-9]+)?)\s*(million|billion|m|b)?", text, flags=re.I):
        val = float(raw)
        s = (suffix or "").lower()
        if s in {"million", "m"}: val *= 1_000_000
        elif s in {"billion", "b"}: val *= 1_000_000_000
        values.append(val)
    return values


def _title_for(themes: dict[str, list[str]], text_lower: str):
    if themes["public_safety"]:
        return "Public Safety Facility Planning Signal"
    if themes["water"]:
        if "wastewater treatment" in text_lower or "treatment facility" in text_lower:
            return "Wastewater Treatment Facility Improvements"
        return "Water / Wastewater Infrastructure Need"
    if "geothermal" in text_lower:
        return "Facilities + Geothermal Planning Signal"
    if themes["hvac"]:
        return "HVAC / Mechanical Modernization Signal"
    if themes["facility"]:
        return "Facility Planning / Modernization Signal"
    if themes["energy"]:
        return "Energy Modernization Signal"
    if themes.get("growth"):
        return "Growth-Driven Capital Need Signal"
    return "Public Facility Need Signal"


def _tags_for(themes: dict[str, list[str]]):
    tags = []
    if themes["public_safety"] or themes["facility"]:
        tags += ["Integrated Design + Engineering + Construction", "Facility Studies", "Master Planning"]
    if themes["water"]:
        tags += ["Water / Wastewater Infrastructure", "Integrated Design + Engineering + Construction"]
    if themes["hvac"]:
        tags += ["Guaranteed Energy Savings / ESPC", "Building Automation & Controls", "Facility Studies", "Performance Assurance"]
    if themes["energy"]:
        tags += ["Renewables & Sustainability", "Guaranteed Energy Savings / ESPC"]
    if themes.get("growth"):
        tags += ["Master Planning", "Integrated Design + Engineering + Construction"]
    out = []
    for t in tags:
        if t not in out:
            out.append(t)
    return out


def analyze_source(source: dict, text: str, policy: dict | None = None) -> dict:
    policy = policy or {}
    max_project_value = int(policy.get("max_project_value") or 100_000_000)
    operator_name = str(policy.get("operator_name") or "Tom")
    jurisdiction_name = str(policy.get("jurisdiction_name") or "Illinois")
    low = text.lower()
    themes = _theme_hits(low)
    theme_terms = [t for hits in themes.values() for t in hits]
    early_hits = _hits(low, EARLY_TERMS)
    late_hits = _hits(low, LATE_TERMS)
    funding_hits = _hits(low, FUNDING_TERMS)
    competitor_hits = _hits(low, COMPETITOR_TERMS)
    money = _money_values(text)

    relevant = bool(theme_terms)
    if not relevant:
        return {"decision": "NO SIGNAL", "reason": "No PSI-relevant facility/infrastructure theme detected."}

    physical_truth = _physical_truth(text)

    too_large = bool(money and max(money) > max_project_value)
    hardened = len(late_hits) >= 2 or any(term in low for term in ["awarded the contract", "selected architect", "sealed bids"])

    need_strength = min(10, 4 + len(set(theme_terms)) + min(3, len(early_hits)))
    timing = 9 if early_hits and not late_hits else 6 if early_hits and len(late_hits) <= 1 else 3
    if hardened: timing = 2
    psi_fit = min(10, 5 + sum(bool(v) for v in themes.values()))
    owner_fit = 10
    funding = min(10, 2 + len(set(funding_hits)) * 2)
    openness = 8 - min(5, len(set(competitor_hits)))
    if hardened: openness = min(openness, 2)
    evidence = 8
    scale = 6
    if money:
        max_money = max(money)
        if 2_000_000 <= max_money <= max_project_value: scale = 8
        elif max_money < 500_000: scale = 3
        elif max_money > max_project_value: scale = 1

    decision = "CANDIDATE"
    reason = "Early public need detected."
    if not physical_truth["passed"]:
        decision = "REJECT"
        reason = physical_truth["reason"]
    elif too_large:
        decision = "REJECT"
        reason = f"Known value exceeds {operator_name}'s configured project ceiling."
    elif hardened:
        decision = "TOO LATE"
        reason = "Procurement/delivery appears materially hardened."
    elif timing <= 3:
        decision = "WATCH"
        reason = "Relevant need found, but timing appears late or unclear."

    excerpt = physical_truth["excerpt"] or _best_excerpt(text, theme_terms + early_hits + funding_hits)
    ongoing_program = any(term in low for term in ["through 20", "until 20", "continuing", "continue until", "multi-year program"])
    source_id = source.get("id", "SOURCE")
    theme_key = max(themes, key=lambda k: len(themes[k])) if any(themes.values()) else "facility"
    record_id = f"HUNT-{source_id}-{theme_key}".upper().replace(" ", "-")
    observed_themes = _theme_hits(excerpt.lower())
    title = _title_for(observed_themes, excerpt.lower())
    values = {
        "need_strength": need_strength,
        "timing_openness": timing,
        "psi_fit": psi_fit,
        "owner_fit": owner_fit,
        "funding_movement": funding,
        "competitive_openness": max(1, openness),
        "evidence_confidence": evidence,
        "commercial_scale": scale,
    }
    next_move = "Confirm the owner, stage and incumbent relationships before spending pursuit time."
    if decision == "CANDIDATE":
        next_move = "Identify the owner-side decision maker and confirm whether the delivery path is still open before procurement is defined."
        if ongoing_program:
            next_move = "Identify the owner-side decision maker and verify what work remains uncommitted, who is shaping it, and whether any delivery path is still open."
    elif decision == "TOO LATE":
        next_move = "Do not chase blindly; determine who shaped the procurement and whether any meaningful role remains open."

    return {
        "decision": decision,
        "reason": reason,
        "record": {
            "id": record_id,
            "title": title,
            "buyer": source["owner"],
            "organization": source["owner"],
            "entity_type": source["entity_type"],
            "level": f"{jurisdiction_name} Public Owner",
            "market": theme_key.replace("_", " ").title(),
            "location": source["location"],
            "horizon": "EARLY" if decision in {"CANDIDATE", "WATCH"} else "HISTORICAL",
            "source_type": source["source_type"],
            "value_band": "Public record value signals: " + (", ".join(f"${v:,.0f}" for v in sorted(set(money))[-3:]) if money else "not established"),
            "deadline": "No procurement deadline established by hunter" if decision == "CANDIDATE" else "Review source timing",
            "tags": _tags_for(themes),
            "signals": list(dict.fromkeys((early_hits[:3] + theme_terms[:3] + funding_hits[:2]))) or ["Relevant public facility need detected"],
            "timeline": [{"date": time.strftime("%Y-%m-%d"), "event": excerpt}],
            "need_statement": excerpt,
            "why_now": excerpt,
            "procurement_stage": "Early public-record signal" if decision == "CANDIDATE" else reason,
            "competitive_context": "Potential embedded professional-service signal detected." if competitor_hits else "No embedded architect/engineer/CM signal detected in the fetched page text.",
            "next_move": next_move,
            "unknowns": ["Exact project scope", "Current consultant/architect/engineer relationship", "Procurement method and budget"] + (["Whether the continuing program has any uncommitted work or influenceable delivery decisions remaining"] if ongoing_program else []),
            "timing_caution": "An ongoing multi-year program proves activity, not that remaining procurement or delivery decisions are still open." if ongoing_program else "",
            "source_name": source["source_type"],
            "source_url": source["url"],
            "source_excerpt": excerpt,
            "source_live": True,
            "hunter_origin": True,
            "source_id": source.get("id"),
            "hunter_decision": decision,
            "hunter_terms": {"themes": themes, "early": early_hits[:8], "late": late_hits[:8], "funding": funding_hits[:8]},
            "semantic_truth": {
                "status": "PHYSICAL NEED OBSERVED" if physical_truth["passed"] else "NON-PHYSICAL NEED — REJECT",
                "board_eligible": bool(physical_truth["passed"]),
                "reason": physical_truth["reason"],
                "physical_assets": physical_truth["assets"],
                "developing_actions": physical_truth["actions"],
                "display_theme": physical_truth.get("theme", "unknown"),
                "display_coherent": bool(physical_truth["passed"] and physical_truth["assets"] and any(asset in excerpt.lower() for asset in physical_truth["assets"])),
                "rule": "A live hunter story must show source evidence naming a physical public asset/need and a developing action. Institutional strategy or programming language alone cannot become a pursuit.",
            },
            "factor_inputs": values,
        }
    }


def load_registry(registry_path: str | None = None):
    with open(registry_path or REGISTRY, encoding="utf-8") as f:
        return json.load(f).get("sources", [])


def _hunt_one(source: dict, fetcher: Callable[[str], str], policy: dict | None = None):
    started = time.time()
    try:
        text = fetcher(source["url"])
        analysis = analyze_source(source, text, policy=policy)
        status = {
            "id": source["id"], "name": source["owner"], "url": source["url"],
            "state": "live", "decision": analysis.get("decision"),
            "message": analysis.get("reason", "Source analyzed."),
            "seconds": round(time.time() - started, 2),
            "source_family": source.get("source_family"),
            "entity_type": source.get("entity_type"),
            "priority": source.get("priority"),
        }
        return analysis.get("record"), status
    except Exception as exc:
        return None, {
            "id": source["id"], "name": source["owner"], "url": source["url"],
            "state": "error", "decision": "UNREAD", "message": str(exc)[:240],
            "seconds": round(time.time() - started, 2),
            "source_family": source.get("source_family"),
            "entity_type": source.get("entity_type"),
            "priority": source.get("priority"),
        }


def save_hunt_cache(records: list[dict], statuses: list[dict], cache_path: str | None = None):
    target_cache = cache_path or CACHE
    payload = {
        "as_of": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "network_source_count": len(statuses),
        "records": records,
        "status": statuses,
    }
    os.makedirs(os.path.dirname(target_cache), exist_ok=True)
    with open(target_cache, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def hunt_all(fetcher: Callable[[str], str] | None = None, max_workers: int = 6, registry_path: str | None = None, cache_path: str | None = None, policy: dict | None = None, persist_cache: bool = True):
    """Scan the configured public-record signal network in bounded parallel.

    Pass 14 expands breadth, but does not weaken evidence gates. A source well can
    yield a lead, WATCH, rejection, no-signal, or an explicit error.
    """
    fetcher = fetcher or fetch_text
    sources = load_registry(registry_path)
    discoveries = []
    by_id = {}
    workers = max(1, min(int(max_workers or 1), 8, len(sources) or 1))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(_hunt_one, source, fetcher, policy): source for source in sources}
        for fut in as_completed(futures):
            source = futures[fut]
            try:
                record, status = fut.result()
            except Exception as exc:
                record, status = None, {
                    "id": source["id"], "name": source["owner"], "url": source["url"],
                    "state": "error", "decision": "UNREAD", "message": str(exc)[:240],
                    "seconds": 0, "source_family": source.get("source_family"),
                    "entity_type": source.get("entity_type"), "priority": source.get("priority"),
                }
            by_id[source["id"]] = status
            if record:
                record["source_family"] = source.get("source_family")
                record["source_priority"] = source.get("priority")
                discoveries.append(record)
    statuses = [by_id[s["id"]] for s in sources if s["id"] in by_id]
    payload = {
        "as_of": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "network_source_count": len(sources),
        "records": discoveries,
        "status": statuses,
    }
    if persist_cache:
        save_hunt_cache(discoveries, statuses, cache_path)
    return discoveries, statuses


def load_cached_hunt(cache_path: str | None = None):
    target_cache = cache_path or CACHE
    if not os.path.exists(target_cache):
        return [], []
    try:
        with open(target_cache, encoding="utf-8") as f:
            payload = json.load(f)
        return payload.get("records", []), payload.get("status", [])
    except Exception:
        return [], []
