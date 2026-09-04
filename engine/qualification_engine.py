import re
from copy import deepcopy

STATUS_WEIGHT = {
    "VERIFIED": 1.0,
    "PUBLICLY SUPPORTED": 0.75,
    "NEEDS INTERNAL VERIFICATION": 0.35,
    "GAP": 0.0,
}


def _blob(item):
    pieces = [
        item.get("title", ""), item.get("buyer", ""), item.get("level", ""),
        item.get("market", ""), item.get("source_type", ""), item.get("source_excerpt", ""),
        item.get("raw_excerpt", ""), item.get("summary", ""), item.get("competitive_context", ""),
        " ".join(item.get("signals", []) or []), " ".join(item.get("requirements", []) or []),
        " ".join(item.get("risks", []) or []), " ".join(item.get("killers", []) or []),
        " ".join(item.get("matched_capabilities", []) or []),
    ]
    ri = item.get("requirement_intelligence") or {}
    for row in ri.get("requirements", []) or []:
        pieces.extend([row.get("label", ""), row.get("kind", ""), row.get("evidence", "")])
    return " ".join(str(x) for x in pieces).lower()


def _has(blob, terms):
    return any(str(t).lower() in blob for t in terms)


def _evidence_row(rec, status=None, reason=None, match_basis=None):
    return {
        "id": rec.get("id"),
        "category": rec.get("category"),
        "label": rec.get("label"),
        "status": status or ("VERIFIED" if rec.get("status") == "verified_public" else "PUBLICLY SUPPORTED"),
        "reason": reason or rec.get("summary", ""),
        "source_url": rec.get("source_url"),
        "source_name": rec.get("source_name"),
        "limitations": rec.get("limitations", ""),
        "match_basis": match_basis,
    }


def build_qualification_intelligence(item, qualification_payload, public_evidence=None):
    """Build solicitation/opportunity-specific qualification proof without turning public facts into internal assertions."""
    payload = qualification_payload or {}
    records = payload.get("records", [])
    internal = payload.get("internal_required", [])
    blob = _blob(item)
    rows = []

    # Past-performance and delivery-method proof.
    if _has(blob, ["design-build", "design build", "integrated design + engineering + construction"]):
        rec = next((r for r in records if r.get("id") == "Q-IL-DESIGNBUILD-PAST"), None)
        if rec:
            rows.append(_evidence_row(rec, "VERIFIED", "Public Illinois design-build past-performance evidence exists.", "The opportunity record indicates design-build/integrated delivery relevance, so Illinois design-build past performance is directly material to qualification review."))
        staff = next((r for r in records if r.get("id") == "Q-INTEGRATED-STAFF"), None)
        if staff:
            rows.append(_evidence_row(staff, "PUBLICLY SUPPORTED", "Integrated delivery capability is publicly supported; project staffing remains to be confirmed.", "The opportunity calls for or may benefit from integrated architecture, engineering, construction, controls, or project delivery; this proof addresses that specific delivery need."))

    if _has(blob, ["energy", "gesc", "espc", "performance contract", "guaranteed savings", "hvac", "controls"]):
        rec = next((r for r in records if r.get("id") == "Q-ENERGYSTAR-LEED"), None)
        if rec:
            rows.append(_evidence_row(rec, "PUBLICLY SUPPORTED", "Public energy-performance credentials support fit; exact solicitation credentials still govern.", "The opportunity record contains energy/HVAC/controls/performance-contracting signals, making these credentials relevant to this specific pursuit."))

    # Illinois professional-personnel plausibility, deliberately not treated as full solicitation qualification.
    if _has(blob, ["architect", "architecture", "design-build", "design build"]):
        rec = next((r for r in records if r.get("id") == "Q-IL-ARCHITECT"), None)
        if rec:
            rows.append(_evidence_row(rec, "PUBLICLY SUPPORTED", "An Illinois-licensed architect is publicly identified; verify assignment and entity requirements.", "The opportunity record contains architecture/design-build scope, so Illinois architectural licensure is a pursuit-specific qualification check."))
    if _has(blob, ["engineer", "engineering", "hvac", "energy", "controls", "mechanical"]):
        rec = next((r for r in records if r.get("id") == "Q-IL-PE"), None)
        if rec:
            rows.append(_evidence_row(rec, "PUBLICLY SUPPORTED", "Illinois PE leadership is publicly identified; verify required discipline and project assignment.", "The opportunity record contains engineering/HVAC/controls/mechanical scope, so Illinois professional-engineering capability is directly relevant."))

    # Illinois public-sector portfolio evidence for target public owners.
    target_scope = _has(blob, ["design-build", "design build", "energy", "hvac", "controls", "facility", "building", "water", "wastewater", "architecture", "engineering", "construction", "renovation", "solar", "geothermal"])
    if target_scope and (str(item.get("location", "")).endswith(", IL") or "illinois" in str(item.get("level", "")).lower()):
        rec = next((r for r in records if r.get("id") == "Q-PROJECT-PORTFOLIO-IL"), None)
        if rec:
            rows.append(_evidence_row(rec, "PUBLICLY SUPPORTED", "Illinois public-owner project evidence exists; comparable-project thresholds remain solicitation-specific.", "This is an Illinois public-owner pursuit; the portfolio evidence is used only as public-sector comparability support and does not prove every solicitation-specific threshold."))

    # Internal-only gates are included when triggered by text/risk, or always for bonding/insurance on substantial construction work.
    is_construction = _has(blob, ["construction", "design-build", "renovation", "facility", "building", "hvac", "water", "wastewater"])
    for gate in internal:
        terms = gate.get("trigger_terms", [])
        triggered = _has(blob, terms)
        if gate.get("id") in {"QI-BONDING", "QI-INSURANCE"} and is_construction:
            triggered = True
        if gate.get("id") == "QI-FEDERAL" and "federal" in str(item.get("level", "")).lower():
            triggered = True
        if gate.get("id") == "QI-LICENSE-ASSIGNMENT" and _has(blob, ["design-build", "architecture", "engineering", "engineer", "architect"]):
            triggered = True
        if triggered:
            rows.append({
                "id": gate.get("id"), "category": gate.get("category"), "label": gate.get("label"),
                "status": "NEEDS INTERNAL VERIFICATION", "reason": gate.get("note", "Internal verification required."),
                "source_url": None, "source_name": "PSI internal evidence required", "limitations": "Unknown is not failure. Do not convert this to GAP without contradictory evidence."
            })

    # De-duplicate by id while preserving order.
    unique = []
    seen = set()
    for row in rows:
        if row.get("id") in seen:
            continue
        seen.add(row.get("id")); unique.append(row)
    rows = unique[:12]

    if not rows:
        return {
            "status": "NOT YET ASSESSED", "score": 0, "rows": [], "verified_count": 0,
            "supported_count": 0, "internal_count": 0, "gap_count": 0,
            "headline": "No qualification proof assembled yet.",
            "blocking_unknowns": [],
            "note": "Capability fit is not qualification proof. Human review remains authoritative."
        }

    score = round(sum(STATUS_WEIGHT.get(r.get("status"), 0) for r in rows) / len(rows) * 100)
    verified = sum(r.get("status") == "VERIFIED" for r in rows)
    supported = sum(r.get("status") == "PUBLICLY SUPPORTED" for r in rows)
    internal_count = sum(r.get("status") == "NEEDS INTERNAL VERIFICATION" for r in rows)
    gaps = sum(r.get("status") == "GAP" for r in rows)
    blocking = [r.get("label") for r in rows if r.get("status") in {"NEEDS INTERNAL VERIFICATION", "GAP"}][:4]

    if gaps:
        status = "QUALIFICATION GAP"
    elif internal_count:
        status = "PARTIALLY VERIFIED"
    elif verified + supported:
        status = "PUBLICLY SUPPORTED"
    else:
        status = "NOT YET ASSESSED"
    if verified >= 2 and not internal_count and not gaps:
        status = "STRONG PUBLIC PROOF"

    return {
        "status": status,
        "score": score,
        "rows": rows,
        "verified_count": verified,
        "supported_count": supported,
        "internal_count": internal_count,
        "gap_count": gaps,
        "headline": (f"{len(blocking)} qualification item{'s' if len(blocking) != 1 else ''} still need PSI confirmation" if blocking else "Public qualification evidence supports this opportunity"),
        "blocking_unknowns": blocking,
        "note": "Qualification score is evidence completeness, not probability of award. UNKNOWN is never treated as a failure."
    }
