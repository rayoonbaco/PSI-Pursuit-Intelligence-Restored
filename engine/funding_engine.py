from __future__ import annotations

from copy import deepcopy

STATE_SCORES = {
    "MONEY COMMITTED": 10,
    "MONEY FORMING": 8,
    "FUNDING PATH IDENTIFIED": 6,
    "UNFUNDED NEED": 3,
    "UNKNOWN": 4,
}

COMMITTED_TERMS = [
    "appropriation approved", "appropriated", "adopted budget", "bond issued", "bonds issued",
    "grant awarded", "loan approved", "financing agreement", "financing approved", "funds dedicated",
    "dedicated funding", "authorized borrowing", "borrowing authorization", "capital funds allocated",
    "funds available", "funding secured", "financing firm providing the funds", "financing firm",
]
FORMING_TERMS = [
    "under consideration", "referendum", "finance committee", "financing alternatives", "budget proposal",
    "proposed budget", "capital improvement plan", "capital plan", "borrowing authority", "loan program",
    "grant application", "bond program", "bond discussion", "funding movement", "financing authority is moving",
]
PATH_TERMS = [
    "grant", "bond", "loan", "financing", "capital plan", "capital improvement", "five-year", "5-year",
    "rolling improvement plan", "iepa", "water pollution loan program", "public financing",
]
NEED_TERMS = [
    "deferred maintenance", "aging", "replacement", "failure", "obsolete", "capacity", "facility need",
    "mechanical", "hvac", "boiler", "public works", "police station", "fire station", "wastewater",
]


def _flatten(record):
    causal = record.get("causal_integrity") or {}
    if causal:
        parts = [record.get("title", ""), record.get("buyer", ""), record.get("market", ""), record.get("value_band", "")]
        connected = [r for r in record.get("related_evidence", []) if isinstance(r, dict) and r.get("causal_status") == "CONNECTED"]
        for row in connected:
            parts.append(row.get("excerpt", ""))
        # Only use the primary excerpt directly if the Story Identity Gate accepted it.
        primary = next((r for r in record.get("related_evidence", []) if isinstance(r, dict) and r.get("relationship") == "PRIMARY"), None)
        if primary and primary.get("causal_status") == "CONNECTED":
            parts.extend([record.get("need_statement", ""), record.get("source_excerpt", ""), record.get("raw_excerpt", "")])
        for t in record.get("timeline", []):
            if isinstance(t, dict) and str(t.get("date", "")).lower() in {"connected public record"}:
                parts.append(t.get("event", ""))
        return " ".join(map(str, parts)).lower()
    parts = [
        record.get("title", ""), record.get("buyer", ""), record.get("market", ""),
        record.get("value_band", ""), record.get("need_statement", ""), record.get("procurement_stage", ""),
        record.get("competitive_context", ""), record.get("source_excerpt", ""), record.get("raw_excerpt", ""),
        record.get("expanded_public_context", ""),
    ]
    for row in record.get("related_evidence", []):
        if isinstance(row, dict): parts.append(row.get("excerpt", ""))
    parts.extend(record.get("signals", []))
    for t in record.get("timeline", []):
        if isinstance(t, dict): parts.append(t.get("event", ""))
    return " ".join(map(str, parts)).lower()


def _hits(text, terms):
    return [term for term in terms if term in text]


def assess_funding(record):
    text = _flatten(record)
    committed = _hits(text, COMMITTED_TERMS)
    forming = _hits(text, FORMING_TERMS)
    path = _hits(text, PATH_TERMS)
    need = _hits(text, NEED_TERMS)

    conditional_terms = [
        "under consideration", "asks voters", "ask voters", "ballot asks", "referendum",
        "proposed", "subject to approval", "pending approval", "may raise", "may increase",
        "seeking authority", "seeks authority", "grant application", "budget request",
    ]
    completion_terms = [
        "voters approved", "referendum passed", "approved by voters", "loan approved",
        "grant awarded", "appropriation approved", "appropriated", "adopted budget",
        "bond issued", "bonds issued", "funds allocated", "funds dedicated",
    ]
    conditional = _hits(text, conditional_terms)
    completed = _hits(text, completion_terms)

    # PASS 19.1: proposed/conditional authority cannot be promoted to committed money
    # merely because the same sentence contains words such as borrowing authorization.
    if committed and conditional and not completed:
        state = "MONEY FORMING"
        score = 8
        reason = "Funding or borrowing authority is visibly moving, but approval/availability for execution is not yet verified."
    elif committed:
        state = "MONEY COMMITTED"
        score = 10
        reason = "Public evidence indicates execution money has been authorized, allocated, secured, or paired with a concrete financing vehicle."
    elif forming:
        state = "MONEY FORMING"
        score = 8
        reason = "Funding or financing activity is visibly moving, but the execution package is not yet fully locked."
    elif path:
        state = "FUNDING PATH IDENTIFIED"
        score = 6
        reason = "A plausible funding mechanism is visible, but commitment to execute is not yet proven."
    elif need:
        state = "UNFUNDED NEED"
        score = 3
        reason = "The need appears real, but no credible execution funding signal is evident in the reviewed record."
    else:
        state = "UNKNOWN"
        score = 4
        reason = "The reviewed record does not establish whether money is available to execute the project."

    existing = record.get("factor_inputs", {}).get("funding_movement")
    if existing is not None:
        # Preserve prior researched judgment while preventing a high legacy number from masquerading as proof of committed money.
        score = round((score * 0.7) + (max(0, min(10, float(existing))) * 0.3), 1)
        # Legacy researched scores may add context, but may never exceed the semantic
        # ceiling of the current evidence state.
        score = min(score, float(STATE_SCORES.get(state, score)))

    return {
        "state": state,
        "score": score,
        "reason": reason,
        "evidence_hits": committed + forming + path,
        "conditional_hits": conditional if 'conditional' in locals() else [],
        "completion_hits": completed if 'completed' in locals() else [],
        "commitment_class": ("PROPOSED_OR_CONDITIONAL" if ('conditional' in locals() and conditional and not completed) else ("VERIFIED_COMMITMENT" if state == "MONEY COMMITTED" else "CREDIBLY_MOVING" if state == "MONEY FORMING" else "UNVERIFIED")),
        "source_backed": bool(committed or forming or path),
        "tom_money_test": state in {"MONEY COMMITTED", "MONEY FORMING"},
        "question": "Do they have the money dedicated or credibly moving to execute the project?",
    }


def attach_funding_intelligence(records):
    output = []
    for raw in records:
        record = raw
        funding = assess_funding(record)
        record["funding_intelligence"] = funding
        record.setdefault("factor_inputs", {})["funding_movement"] = funding["score"]
        output.append(record)
    return output
