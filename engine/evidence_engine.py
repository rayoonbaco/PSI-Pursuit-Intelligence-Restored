from collections import defaultdict


def _opportunity_basis(opportunity, capability):
    parts = [opportunity.get("title", ""), opportunity.get("need_statement", ""), opportunity.get("summary", "")]
    parts += list(opportunity.get("signals", []) or [])[:2]
    context = " ".join(str(x).strip() for x in parts if x).strip()
    if not context:
        context = f"{opportunity.get('buyer','This owner')} has a public record under review."
    return f"The public opportunity record describes {context[:260]}; PSI's {capability} capability is being matched to that specific documented need, not to the owner generically."



def build_evidence_chain(opportunity, matched_capabilities, public_evidence, qualifications):
    """Build a compact, explainable evidence chain without asserting unverified qualifications."""
    matched_names = [c["name"] for c in matched_capabilities]
    evidence_by_cap = defaultdict(list)
    for record in public_evidence:
        for capability in record.get("capabilities", []):
            if capability in matched_names:
                evidence_by_cap[capability].append(record)

    chains = []
    for capability in matched_names[:4]:
        candidates = evidence_by_cap.get(capability, [])
        service = next((x for x in candidates if x.get("kind") == "service"), None)
        market = next((x for x in candidates if x.get("kind") == "market"), None)
        projects = [x for x in candidates if x.get("kind") == "project"]

        # Prefer market/geography-relevant projects, then any public comparable.
        opp_market = opportunity.get("market")
        projects.sort(key=lambda p: (
            0 if opp_market in p.get("markets", []) else 1,
            0 if p.get("geography") == "Illinois" and opportunity.get("level", "").startswith("Illinois") else 1,
            p.get("title", "")
        ))
        chosen_project = projects[0] if projects else None
        primary = service or market or chosen_project
        if not primary:
            continue
        chains.append({
            "capability": capability,
            "support": primary,
            "comparable_project": chosen_project if chosen_project and chosen_project.get("id") != primary.get("id") else None,
            "status": "PUBLIC EVIDENCE",
            "match_basis": _opportunity_basis(opportunity, capability),
            "opportunity_source_url": opportunity.get("source_url"),
        })

    awaiting = []
    risk_text = " ".join(opportunity.get("risks", [])).lower()
    for q in qualifications:
        if q.get("status") != "awaiting_tom":
            continue
        name = q.get("name", "")
        n = name.lower()
        include = False
        if "federal" in opportunity.get("level", "").lower() and any(k in n for k in ["federal", "bonding", "license"]): include = True
        if "bond" in risk_text and "bond" in n: include = True
        if "licens" in risk_text and "license" in n: include = True
        if "participation" in risk_text and any(k in n for k in ["bep", "dbE".lower(), "participation"]): include = True
        if include:
            awaiting.append({"name": name, "note": q.get("note", "Internal verification required.")})

    confidence = "STRONG PUBLIC SUPPORT" if len(chains) >= 2 else "PARTIAL PUBLIC SUPPORT" if chains else "LOW SUPPORT"
    if awaiting:
        confidence = "PUBLIC FIT / INTERNAL GAPS"
    return {
        "chains": chains,
        "awaiting_internal": awaiting[:4],
        "support_label": confidence,
        "source_count": len({c["support"]["id"] for c in chains}) + len({c["comparable_project"]["id"] for c in chains if c.get("comparable_project")}),
    }
