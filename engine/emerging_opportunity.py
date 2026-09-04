from copy import deepcopy

WEIGHTS = {
    "need_strength": 0.16,
    "timing_openness": 0.15,
    "psi_fit": 0.16,
    "owner_fit": 0.08,
    "funding_movement": 0.16,
    "competitive_openness": 0.09,
    "evidence_confidence": 0.05,
    "commercial_scale": 0.04,
    "regulatory_pathway": 0.11,
}

LABELS = {
    "need_strength": "Need",
    "timing_openness": "Early enough",
    "psi_fit": "PSI fit",
    "owner_fit": "Owner fit",
    "funding_movement": "Funding movement",
    "competitive_openness": "Open field",
    "evidence_confidence": "Evidence",
    "commercial_scale": "Scale",
    "regulatory_pathway": "Procurement path",
}


def score_signal(record):
    values = record.get("factor_inputs", {})
    raw = sum(max(0, min(10, float(values.get(k, 0)))) * w for k, w in WEIGHTS.items())
    return round(raw, 1)


def recommendation(score, competitive_openness=5, funding_score=4, tom_call_now=False):
    if tom_call_now and score >= 8.0 and competitive_openness >= 5 and funding_score >= 7.5:
        return "MOVE EARLY"
    if score >= 7.2 and funding_score >= 6:
        return "INVESTIGATE"
    if score >= 5.5:
        return "WATCH"
    return "LOW PRIORITY"


def build_emerging_opportunities(records, capabilities):
    lookup = {c["name"]: c for c in capabilities}
    output = []
    for raw in records:
        item = deepcopy(raw)
        score = score_signal(item)
        inputs = item.get("factor_inputs", {})
        ci = item.get("causal_integrity") or {}
        cap = ci.get("score_cap")
        if cap is not None:
            score = round(min(score, float(cap)), 1)
        rec = recommendation(score, inputs.get("competitive_openness", 5), inputs.get("funding_movement", 4), item.get("tom_judgment", {}).get("call_now", False))
        if ci.get("recommendation_cap") == "WATCH MAX" and rec in {"MOVE EARLY", "INVESTIGATE"}:
            rec = "WATCH"
        if ci.get("recommendation_cap") == "REMOVE":
            rec = "REMOVE"
        item["score"] = round(score * 10)
        item["real_opportunity_score"] = score
        item["recommendation"] = rec
        item["stage_label"] = item.get("procurement_stage", "EARLY / INFLUENCEABLE")
        item["matched_capabilities"] = [x for x in item.get("tags", []) if x in lookup]
        item["why"] = [lookup[x] for x in item["matched_capabilities"]]
        item["killers"] = list(item.get("unknowns", []))[:3]
        item["risks"] = list(item.get("unknowns", []))[:4]
        item["requirements"] = []
        item["summary"] = item.get("need_statement", "Emerging public need requires review.")
        item["raw_excerpt"] = item.get("source_excerpt", "")
        item["factors"] = {LABELS[k]: values for k, values in inputs.items() if k in LABELS}
        item["emerging_factors"] = [
            {"key": k, "label": LABELS[k], "value": inputs.get(k, 0), "weight": WEIGHTS[k]}
            for k in WEIGHTS
        ]
        output.append(item)
    return sorted(output, key=lambda x: x.get("real_opportunity_score", 0), reverse=True)
