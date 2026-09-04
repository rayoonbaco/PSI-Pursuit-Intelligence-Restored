from __future__ import annotations


def apply_tom_judgment(record, profile):
    funding = record.get("funding_intelligence", {})
    factors = record.get("factor_inputs", {})
    competitive = float(factors.get("competitive_openness", 5) or 0)
    timing = float(factors.get("timing_openness", 0) or 0)
    psi_fit = float(factors.get("psi_fit", 0) or 0)
    need = float(factors.get("need_strength", 0) or 0)
    money_score = float(funding.get("score", 4) or 0)

    flags = []
    call_now = True

    if funding.get("commitment_class") == "PROPOSED_OR_CONDITIONAL":
        call_now = False
        flags.append("Funding authority is proposed or conditional; approval/execution availability is not yet verified.")
    if money_score < profile.get("call_now_min_funding_score", 7.5):
        call_now = False
        flags.append("Money is not yet strong enough for Tom's call-now test.")
    if timing < profile.get("call_now_min_timing_score", 6):
        call_now = False
        flags.append("The procurement path may be too mature to influence.")
    if competitive < profile.get("call_now_min_competitive_openness", 5):
        call_now = False
        flags.append("An outside architect/engineer/CM may already control the path.")
    if psi_fit < profile.get("call_now_min_psi_fit", 7):
        call_now = False
        flags.append("PSI fit is not yet strong enough.")
    if need < profile.get("call_now_min_need_score", 7):
        call_now = False
        flags.append("The public need is not yet strong enough.")

    text = " ".join([
        str(record.get("need_statement", "")), str(record.get("source_excerpt", "")),
        str(record.get("expanded_public_context", "")),
        " ".join(map(str, record.get("signals", [])))
    ]).lower()
    portfolio_hit = any(term in text for term in profile.get("portfolio_need_terms", []))
    growth_hit = any(term in text for term in profile.get("demographic_growth_terms", []))

    record["tom_judgment"] = {
        "call_now": call_now,
        "flags": flags,
        "money_test": funding.get("state", "UNKNOWN"),
        "portfolio_signal": portfolio_hit,
        "demographic_growth_signal": growth_hit,
        "planning_horizon_years": profile.get("planning_horizon_years", 5),
        "summary": "CALL NOW" if call_now else ("WATCH THE MONEY" if money_score < profile.get("call_now_min_funding_score", 7.5) else "INVESTIGATE"),
    }
    return record


def attach_tom_judgment(records, profile):
    return [apply_tom_judgment(record, profile) for record in records]
