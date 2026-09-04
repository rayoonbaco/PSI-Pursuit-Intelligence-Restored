from __future__ import annotations

import re
from datetime import datetime

CAPABILITY_RULES = [
    ("Guaranteed Energy Savings / ESPC", ("energy savings", "performance contract", "espc", "esco", "guaranteed savings")),
    ("Building Automation & Controls", ("building automation", " bas ", "controls", "hvac", "chiller", "boiler", "air handler", "mechanical")),
    ("Water / Wastewater Infrastructure", ("water", "wastewater", "ami", "smart meter", "meter replacement", "scada")),
    ("Integrated Design + Engineering + Construction", ("design-build", "design build", "architecture", "architect", "engineering", "renovation", "construction", "facility improvement", "building improvement")),
    ("Facility Studies", ("facility study", "facility assessment", "condition assessment", "assessment", "existing systems")),
    ("Master Planning", ("master plan", "capital plan", "capital improvement", "long-range plan")),
    ("Renewables & Sustainability", ("solar", "photovoltaic", "renewable", "geothermal", "sustainability", "ev charging", "electric vehicle charging", "charging station")),
    ("Performance Assurance", ("commissioning", "measurement and verification", "m&v", "performance assurance", "startup and testing")),
]

RISK_RULES = [
    ("Set-aside eligibility requires verification.", ("set-aside", "sdvosb", "veteran-owned", "small disadvantaged business", "small business set aside")),
    ("Bonding capacity needs internal verification.", ("performance bond", "payment bond", "bonding", "bonds are required")),
    ("Professional licensure / prequalification may be mandatory.", ("professional engineer", "licensed engineer", "prequalification", "qbs")),
    ("Participation goals or supplier-diversity obligations require review.", ("bep", "vbp", "participation goal", "mbe", "wbe", "veteran business")),
    ("Mandatory site visit / pre-bid timing requires immediate review.", ("mandatory pre-bid", "mandatory pre bid", "mandatory site visit", "mandatory walk")),
    ("Cybersecurity / connected-controls requirements need specialist review.", ("cybersecurity", "nist", "cmmc", "connected controls")),
    ("Federal past performance / registrations need internal verification.", ("federal past performance", "sam registration", "uei", "federal registration")),
]


def _low(text):
    return " " + re.sub(r"\s+", " ", (text or "").lower()) + " "


def infer_tags(text):
    low = _low(text)
    # Security/ITS/road scopes should not inherit a false engineering fit merely because the buyer department contains 'engineering'.
    if any(x in low for x in ('cctv camera', 'surveillance camera', 'pavement repair', 'roadway resurfacing', 'asphalt')) and not any(x in low for x in ('hvac','building automation','energy','water','wastewater','facility renovation')):
        return []
    tags=[]
    for name, terms in CAPABILITY_RULES:
        if any(term in low for term in terms):
            tags.append(name)
    return tags


def infer_market(text, level=""):
    low=_low(text)
    if "school district" in low or "k-12" in low or "elementary school" in low or "high school" in low:
        return "K-12"
    if "university" in low or "college" in low or "higher education" in low:
        return "Higher Education"
    if level == "Federal" or "federal" in low or "u.s." in low or "department of veterans affairs" in low:
        return "Federal"
    if any(x in low for x in ("city of ", "village of ", "county", "municipal")):
        return "Municipal"
    return "State" if "Illinois" in level or "state of illinois" in low else "Municipal"


def infer_risks(text):
    low=_low(text)
    risks=[]
    for message, terms in RISK_RULES:
        if any(term in low for term in terms):
            risks.append(message)
    return risks[:5]


def infer_horizon(text, explicit="LIVE"):
    low=_low(text)
    if any(x in low for x in ("not a bidding opportunity", "not an open solicitation", "emergency notice", "future solicitation", "potential upcoming", "sources sought", "presolicitation")):
        return "EARLY"
    return explicit


def source_type(text, fallback="Notice"):
    low=_low(text)
    if "request for proposal" in low or " rfp " in low: return "RFP"
    if "request for quote" in low or " rfq " in low: return "RFQ"
    if "invitation for bid" in low or " ifb " in low: return "IFB"
    if "sources sought" in low: return "Sources Sought"
    if "presolicitation" in low: return "Presolicitation"
    if "emergency" in low: return "Emergency Notice"
    return fallback


def normalize_raw(raw):
    body=" ".join(str(raw.get(k,"")) for k in ("title","description","buyer","organization","type","requirements","notes"))
    level=raw.get("level") or "Illinois State"
    tags=infer_tags(body)
    horizon=infer_horizon(body, raw.get("horizon","LIVE"))
    risks=list(raw.get("risks") or []) + infer_risks(body)
    seen=[]
    risks=[x for x in risks if not (x in seen or seen.append(x))]
    requirements=raw.get("requirements") or []
    if not requirements:
        requirements=[x for x in risks[:3]]
    signals=raw.get("signals") or []
    if horizon=="EARLY" and not signals:
        signals=["Public record indicates a facility or procurement need worth monitoring."]
    return {
        "id": raw.get("id") or raw.get("notice_id") or raw.get("solicitation_number") or raw.get("title","untitled")[:80],
        "title": raw.get("title") or "Untitled public opportunity",
        "buyer": raw.get("buyer") or raw.get("organization") or "Public owner",
        "level": level,
        "market": raw.get("market") or infer_market(body, level),
        "location": raw.get("location") or "Illinois",
        "deadline": raw.get("deadline") or "See source",
        "value_band": raw.get("value_band") or raw.get("estimated_total") or "Not published",
        "source": raw.get("source_name") or raw.get("source") or "Public procurement source",
        "source_url": raw.get("source_url") or "",
        "source_type": raw.get("source_type") or source_type(body),
        "source_live": bool(raw.get("source_live", True)),
        "source_retrieved_at": raw.get("source_retrieved_at"),
        "tags": tags,
        "requirements": requirements,
        "signals": signals,
        "risks": risks,
        "summary": raw.get("summary") or (raw.get("description") or "")[:360],
        "source_excerpt": (raw.get("description") or raw.get("summary") or body)[:650],
        "horizon": horizon,
        "raw_source": raw,
    }
