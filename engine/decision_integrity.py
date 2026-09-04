from __future__ import annotations

"""PASS 19.1 — Evidence-to-Decision Integrity.

This layer does not discover evidence. It prevents downstream labels, scores and
recommendations from becoming more certain than the evidence state permits.
"""

PROPOSAL_MARKERS = (
    "under consideration", "proposed", "proposal", "asks voters", "ask voters",
    "ballot asks", "referendum", "subject to approval", "pending approval",
    "may raise", "may increase", "seeking authority", "seeks authority",
    "authorization under consideration", "budget request", "grant application",
)

COMPLETION_MARKERS = (
    "voters approved", "referendum passed", "approved by voters", "ordinance approved",
    "resolution approved", "loan approved", "grant awarded", "appropriation approved",
    "appropriated", "adopted budget", "bond issued", "bonds issued",
    "financing agreement executed", "funds allocated", "funds dedicated",
)

SEMANTIC_RULES = [
    "Proposed is not approved.",
    "A ballot question is not a passed referendum.",
    "Borrowing authority is not borrowed or available cash.",
    "A grant application is not a grant award.",
    "A budget request is not an appropriation.",
    "A capital plan is not committed execution funding.",
    "A consultant not found is not proof that no consultant exists.",
    "A delivery method not found is not proof that the field is open.",
    "One authoritative record is not a corroborated story.",
]


def _text(item):
    parts = [
        item.get("title", ""), item.get("need_statement", ""), item.get("source_excerpt", ""),
        item.get("value_band", ""), item.get("procurement_stage", ""),
        item.get("competitive_context", ""), " ".join(map(str, item.get("signals", []) or [])),
    ]
    for row in item.get("timeline", []) or []:
        if isinstance(row, dict):
            parts.append(row.get("event", ""))
    return " ".join(str(x) for x in parts if x).lower()


def _support_count(item):
    urls = set()
    if item.get("source_url"):
        urls.add(item["source_url"])
    for row in item.get("additional_sources", []) or []:
        if isinstance(row, dict) and row.get("url"):
            urls.add(row["url"])
    for row in item.get("related_evidence", []) or []:
        if not isinstance(row, dict) or not row.get("url"):
            continue
        # Context-only material does not count as corroboration.
        if row.get("causal_status") in {"CONTEXT ONLY", "UNRELATED"}:
            continue
        urls.add(row["url"])
    return len(urls)


def apply_decision_integrity(item):
    text = _text(item)
    funding = item.get("funding_intelligence") or {}
    es = item.get("evidence_sufficiency") or {}
    sr = item.get("story_reconstruction") or {}
    factors = item.setdefault("factor_inputs", {})

    proposal_hits = [x for x in PROPOSAL_MARKERS if x in text]
    completion_hits = [x for x in COMPLETION_MARKERS if x in text]
    sources = _support_count(item)
    es["source_count"] = sources
    es["breadth"] = "PRIMARY SOURCE ONLY" if sources == 1 else (f"{sources} SOURCES" if sources > 1 else "NO TRACEABLE SOURCE")

    issues = []
    caps = {}
    decision_cap = None

    # Funding certainty gate: proposal/authorization language cannot become committed money
    # unless a separate completion fact is actually present.
    if proposal_hits and not completion_hits:
        if funding.get("state") == "MONEY COMMITTED":
            funding["state"] = "MONEY FORMING"
            funding["score"] = min(float(funding.get("score", 8) or 8), 8.0)
            funding["reason"] = "Public evidence shows financing or borrowing authority moving, but approval/availability for execution is not yet verified."
            funding["commitment_class"] = "PROPOSED_OR_CONDITIONAL"
            factors["funding_movement"] = funding["score"]
        elif funding:
            funding["commitment_class"] = "PROPOSED_OR_CONDITIONAL"
        issues.append("Funding is proposed/conditional; do not describe it as committed execution money.")
        decision_cap = "INVESTIGATE"
    elif funding.get("state") == "MONEY COMMITTED":
        funding["commitment_class"] = "VERIFIED_COMMITMENT"
    elif funding:
        funding.setdefault("commitment_class", "CREDIBLY_MOVING" if funding.get("state") == "MONEY FORMING" else "UNVERIFIED")

    # Breadth gate for the visible evidence-confidence factor. An authoritative primary
    # source can be strong evidence of one fact, but it is not corroboration by itself.
    existing_conf = float(factors.get("evidence_confidence", 0) or 0)
    if sources <= 1:
        cap = 7.0 if item.get("source_url") else 4.0
        if existing_conf > cap:
            factors["evidence_confidence"] = cap
            caps["evidence_confidence"] = cap
        issues.append("Evidence breadth is primary-source-only; confidence is capped below corroborated-story territory.")
    elif sources == 2 and existing_conf > 8.0:
        factors["evidence_confidence"] = 8.0
        caps["evidence_confidence"] = 8.0

    # Reconstruction truth gate. A record that has not actually expanded cannot imply
    # multi-document reconstruction merely because the seed itself is verified.
    docs = int(sr.get("documents_examined", 0) or 0)
    retained = int(sr.get("evidence_records", 0) or 0)
    if str(sr.get("status", "NOT EXPANDED")).upper() == "NOT EXPANDED" or (docs == 0 and retained == 0):
        issues.append("Story reconstruction has not added a second evidentiary record.")

    # Deep Dive recommendation is itself a sign that a decision-critical public unknown
    # remains. It may justify investigation, but not an unconditional call-now label.
    if es.get("deep_dive_recommended"):
        decision_cap = "INVESTIGATE"
        issues.append("A decision-critical public unknown remains; Deep Dive is recommended before escalation.")

    item["decision_integrity"] = {
        "status": "VERIFY BEFORE CALL" if decision_cap == "INVESTIGATE" else ("EVIDENCE-BOUNDED" if issues else "CLEAR"),
        "decision_cap": decision_cap,
        "issues": issues,
        "score_caps": caps,
        "source_count": sources,
        "proposal_markers": proposal_hits,
        "completion_markers": completion_hits,
        "rules": SEMANTIC_RULES,
        "rule": "No downstream conclusion may be more certain than the evidence supporting it.",
    }
    return item


def attach_decision_integrity(items):
    return [apply_decision_integrity(x) for x in items]


def deep_dive_integrity_advisory(item, result):
    unresolved = set(result.get("unresolved") or [])
    critical = [x for x in ("money", "competition", "facility", "regulatory") if x in unresolved]
    if critical:
        return {
            "status": "NO UPGRADE — CRITICAL UNKNOWNS REMAIN",
            "decision_effect": "Preserve or increase uncertainty; do not strengthen CALL NOW / MOVE EARLY from this Deep Dive.",
            "critical_unresolved": critical,
            "rule": "An unsuccessful search is not negative evidence, but it cannot be converted into positive certainty.",
        }
    return {
        "status": "NEW EVIDENCE AVAILABLE — HUMAN REVIEW REQUIRED",
        "decision_effect": "Review the new sources before changing priority or recommendation.",
        "critical_unresolved": [],
        "rule": "Deep Dive findings are leads/evidence, not automatic decision upgrades.",
    }
