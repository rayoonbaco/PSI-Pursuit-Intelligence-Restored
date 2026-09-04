from __future__ import annotations

"""Turn honest uncertainty into a bounded human investigation plan.

This layer is deliberately non-scoring.  It never upgrades public evidence from a
conversation, a pasted note, a failed search, or legal authority alone.
"""


def _remedy(text: str, owner_type: str) -> dict:
    low = text.lower()
    base = {
        "question": text,
        "status": "OPEN",
        "why_it_matters": "This missing fact could change whether the opportunity deserves relationship time.",
        "public_check": "Search the owner's next agenda packet, minutes, budget, capital plan, and procurement calendar.",
        "human_check": "Ask the owner-side capital or facilities lead what is decided, what is still open, and who owns the next decision.",
        "internal_check": "Check PSI CRM, SharePoint, proposal files, and relationship owners for prior contact or qualification constraints.",
        "proof_rule": "Treat what you learn as HUMAN INTELLIGENCE until a source or authorized owner statement verifies it. It cannot raise public-evidence confidence by itself.",
    }
    if any(x in low for x in ("fund", "money", "budget", "appropriat", "bond")):
        base.update(
            why_it_matters="Funding formation is not execution money; Tom's call-now test depends on the distinction.",
            public_check="Find the adopted budget, appropriation, executed financing, grant award, bond result, or authorized capital amendment—not merely a request or plan.",
            human_check="Ask: What money is actually authorized and available, for which scope, and what approval still remains?",
        )
    elif any(x in low for x in ("engineer", "consultant", "architect", "compet", "incumbent", "shaping")):
        base.update(
            why_it_matters="An incumbent or scope adviser may mean the field is shaped, the timing is late, or participation could create a conflict.",
            public_check="Review professional-services awards, invoices, board approvals, RFQ results, design contracts, and scope/performance-criteria actions.",
            human_check="Ask: Who is defining scope and performance criteria, what is their contract, and could our involvement affect later eligibility?",
        )
    elif any(x in low for x in ("procurement", "delivery", "design-build", "method", "pathway")):
        base.update(
            why_it_matters="Legal permission does not prove owner adoption, and the selected delivery path can determine whether PSI still has a viable role.",
            public_check="Find owner-specific procurement rules, resolutions, notices of intent, adviser appointments, RFQs/RFPs, and the current procurement calendar.",
            human_check="Ask: Has a delivery method been selected, who selected it, and what decision or notice comes next?",
        )
    elif any(x in low for x in ("timing", "window", "schedule", "project status", "planning")):
        base.update(
            why_it_matters="A real need may still be years away—or the influence window may already be closing.",
            public_check="Trace dated governing-body actions, studies, capital-plan years, consultant milestones, and procurement notices.",
            human_check="Ask: What must happen next, who controls it, and when will the owner make that decision?",
        )
    elif any(x in low for x in ("scope", "facility", "asset", "bundle", "value")):
        base.update(
            why_it_matters="Without a physical scope, PSI cannot reliably judge fit, value, bundling potential, or delivery readiness.",
            public_check="Find facility-condition assessments, asset lists, study scopes, capital-project sheets, estimates, and governing-body exhibits.",
            human_check="Ask: Which assets and facilities are actually in play, what problem is being solved, and is the owner considering a program or one repair?",
        )
    elif "qualification" in low or "capacity" in low:
        base.update(
            why_it_matters="Capability is not opportunity-specific qualification proof, and available delivery capacity is not yet connected.",
            public_check="Keep public project and capability evidence separate from the owner's eventual qualification requirements.",
            human_check="Ask the PSI pursuit owner to verify licenses, bonding, insurance, comparable projects, team availability, and delivery capacity for this pursuit.",
            internal_check="Confirm opportunity-specific proof with the authorized PSI owner; do not infer it from the public website alone.",
        )
    if owner_type in {"Aviation", "Transit Agency"} and any(x in low for x in ("procurement", "delivery", "design-build", "pathway")):
        base["public_check"] = "Use the owner's own procurement materials and governing authority. SB 1570 municipal authority must not be transferred to this owner type."
    return base


def build_unknown_resolution(record: dict) -> dict:
    es = record.get("evidence_sufficiency") or {}
    rp = record.get("regulatory_path") or {}
    raw = list(record.get("unknowns") or []) + list(es.get("critical_unknowns") or [])
    seen, remedies = set(), []
    for item in raw:
        text = str(item).strip()
        key = text.lower()
        if not text or key in seen:
            continue
        seen.add(key)
        remedy = _remedy(text, rp.get("owner_type", "Unknown"))
        remedy["id"] = f"unknown-{len(remedies)+1}"
        remedies.append(remedy)

    di = record.get("decision_integrity") or {}
    action = record.get("recommendation") or "WATCH"
    blocked = di.get("status") in {"VERIFY BEFORE CALL", "NOT ASSESSED"} or bool(remedies)
    fastest = remedies[0] if remedies else None
    return {
        "status": "VERIFY BEFORE CALL" if blocked else "READY FOR HUMAN JUDGMENT",
        "can_decide_now": False if blocked else True,
        "current_move": action,
        "do_not_decide_yet": [x for x in (di.get("issues") or [])[:3]],
        "missing_evidence": remedies,
        "fastest_confidence_upgrade": fastest,
        "note_classes": [
            "HUMAN INTELLIGENCE", "INVESTIGATIVE LEAD", "INTERNAL PSI EVIDENCE",
            "CONTRADICTION", "LEGAL / CONFLICT QUESTION"
        ],
        "human_note_rule": "Private browser notes may redirect, constrain, or stop a pursuit. They never become PUBLIC EVIDENCE or raise the automated score unless separately verified and ingested as evidence.",
        "decision_rule": "Unknown is a legitimate answer, but it must not be a dead end. Resolve the highest-consequence uncertainty first.",
    }


def attach_unknown_resolution(records):
    for record in records:
        record["unknown_resolution"] = build_unknown_resolution(record)
    return records
