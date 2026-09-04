from __future__ import annotations
from datetime import date


def _text(record):
    parts = [
        record.get("title", ""), record.get("buyer", ""), record.get("organization", ""),
        record.get("entity_type", ""), record.get("market", ""), record.get("need_statement", ""),
        record.get("procurement_stage", ""), record.get("summary", ""), record.get("source_excerpt", "")
    ]
    parts.extend(record.get("signals", []))
    parts.extend(record.get("tags", []))
    return " ".join(map(str, parts)).lower()


def normalize_owner_type(record):
    raw = " ".join(str(record.get(k, "")) for k in ("entity_type", "level", "market", "buyer")).lower()
    if "park district" in raw:
        return "Park District"
    if any(x in raw for x in ("department of aviation", "o'hare", "midway", "airport", "aviation")):
        return "Aviation"
    if any(x in raw for x in ("pace", "suburban bus", "transit agency", "transit")):
        return "Transit Agency"
    if "library" in raw:
        return "Library"
    if "school" in raw or "k-12" in raw or "community unit" in raw:
        return "K-12"
    if "county" in raw:
        return "County"
    if any(x in raw for x in ("higher education", "university", "college")):
        return "Higher Education"
    if "federal" in raw:
        return "Federal Facility"
    if "state" in raw or "capital development board" in raw:
        return "Illinois State"
    if "water" in raw or "wastewater" in raw:
        # Water utilities are often municipal; retain specialized owner family if explicit municipality is absent.
        if any(x in raw for x in ("village", "city", "municipal")):
            return "Municipality"
        return "Water / Wastewater"
    if any(x in raw for x in ("village", "city", "municipal", "municipality")):
        return "Municipality"
    return record.get("entity_type") or "Unknown"


def _rule_relevance(rule, owner_type, text):
    owner_match = owner_type in rule.get("owner_types", [])
    signal_hits = [x for x in rule.get("decision_signals", []) if x.lower() in text]
    if not owner_match:
        return 0, signal_hits
    base = 4
    if signal_hits:
        base += min(4, len(signal_hits))
    # cross-cutting rules matter even without a perfect keyword hit.
    if rule.get("status") in {"cross_cutting", "official_procedure"}:
        base = max(base, 5)
    return min(10, base), signal_hits


def assess_regulatory_path(record, rules):
    owner_type = normalize_owner_type(record)
    text = _text(record)
    relevant = []
    direct = []
    cautions = []
    today = date.today()
    for rule in rules:
        relevance, hits = _rule_relevance(rule, owner_type, text)
        if relevance <= 0:
            continue
        item = dict(rule)
        item["relevance"] = relevance
        item["matched_signals"] = hits
        sunset = item.get("sunset_date")
        if sunset:
            try:
                days = (date.fromisoformat(sunset) - today).days
                item["days_to_sunset"] = days
                if days <= 180:
                    cautions.append(f"{item['name']} is time-sensitive; current authority is scheduled to change/repeal on {sunset}.")
            except ValueError:
                pass
        relevant.append(item)
        if item.get("status") in {"direct_authority", "temporal_authority"} and hits:
            direct.append(item)

    # Library is an important deliberate guardrail: don't infer design-build authority from capability fit.
    if owner_type == "Library" and any(x in text for x in ("design-build", "design build")):
        cautions.append("Direct library design-build authority is not established by the mapped library bidding rule; verify the specific legal/procurement pathway before recommending design-build.")

    if owner_type == "Aviation":
        pathway_score = 4
        status = "SEPARATE OWNER AUTHORITY — AVIATION PATHWAY"
        summary = "Chicago aviation work follows City/CDA, airport-program, funding, and project-specific procurement rules. Municipal SB 1570 authority is not assumed."
        cautions.append("Verify the exact CDA/City procurement vehicle, funding restrictions, adviser role, and project-specific conflict rules before recommending a delivery path.")
    elif owner_type == "Transit Agency":
        pathway_score = 4
        status = "SEPARATE OWNER AUTHORITY — TRANSIT PATHWAY"
        summary = "Pace work follows transit-agency, RTA, funding, and project-specific procurement rules. Municipal SB 1570 authority is not assumed."
        cautions.append("Verify Pace's governing authority, federal/state funding conditions, procurement method, adviser role, and project-specific conflict rules.")
    elif owner_type == "Federal Facility":
        pathway_score = 4
        status = "FEDERAL PATH — VERIFY"
        summary = "Illinois geography fits Tom's V1, but federal procurement authority and PSI federal registrations must be evaluated under the specific solicitation/agency rules."
    elif direct:
        pathway_score = 9
        status = "PATHWAY SUPPORTED"
        summary = direct[0].get("summary", "A directly relevant Illinois procurement pathway is mapped.")
    elif relevant:
        pathway_score = 6
        status = "PATHWAY NEEDS REVIEW"
        summary = relevant[0].get("summary", "Relevant Illinois procurement rules are mapped, but the preferred delivery path is not yet established.")
    else:
        pathway_score = 3
        status = "PATHWAY UNKNOWN"
        summary = "No sufficiently specific Illinois procurement pathway has been mapped for this owner/need yet. Do not infer authority."
        cautions.append("Procurement pathway requires authoritative verification before PSI treats the delivery model as viable.")

    # If procurement is early, legal-path knowledge is valuable because it identifies what PSI could introduce before the method hardens.
    if record.get("horizon") == "EARLY" and direct:
        pathway_score = min(10, pathway_score + 1)

    return {
        "owner_type": owner_type,
        "status": status,
        "score": pathway_score,
        "summary": summary,
        "rules": sorted(relevant, key=lambda x: x.get("relevance", 0), reverse=True),
        "direct_rules": [x.get("id") for x in direct],
        "cautions": cautions,
        "legal_advice": False,
        "decision_support_note": "Procurement-path intelligence is decision support, not legal advice. Verify current law, owner-specific procedures, and solicitation terms before acting."
    }


def attach_regulatory_path(records, rules):
    for record in records:
        assessment = assess_regulatory_path(record, rules)
        record["regulatory_path"] = assessment
        record.setdefault("factor_inputs", {})["regulatory_pathway"] = assessment["score"]
    return records
