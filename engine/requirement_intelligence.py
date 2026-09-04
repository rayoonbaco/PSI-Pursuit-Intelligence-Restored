from __future__ import annotations
import re

RULES = [
    ("Set-aside / eligibility", ("sdvosb", "set-aside", "small business", "veteran-owned", "mbe", "wbe", "bep", "vbp"), "GATE"),
    ("Bonding / financial capacity", ("performance bond", "payment bond", "bonding", "financial capability"), "GATE"),
    ("Professional license / prequalification", ("prequalified", "prequalification", "licensed engineer", "professional engineer", "qbs", "architect/engineer"), "GATE"),
    ("Relevant experience / past performance", ("relevant experience", "past performance", "similar projects", "project experience"), "PROOF"),
    ("Technical approach / key personnel", ("technical approach", "key personnel", "project team", "schedule"), "PROOF"),
    ("Site visit / pre-bid", ("site visit", "pre-bid", "pre bid", "walkthrough"), "ACTION"),
    ("Cybersecurity / connected systems", ("cybersecurity", "nist", "cmmc", "security controls"), "GATE"),
    ("Supplier diversity / participation", ("participation goal", "bep", "vbp", "mbe", "wbe"), "GATE"),
]

CAPABILITY_TERMS = {
    "Building Automation & Controls": ("building automation", "bas", "controls", "hvac", "chiller", "boiler", "mechanical"),
    "Water / Wastewater Infrastructure": ("water", "wastewater", "scada", "meter", "force main"),
    "Guaranteed Energy Savings / ESPC": ("energy savings", "performance contract", "espc", "esco"),
    "Integrated Design + Engineering + Construction": ("design-build", "construction", "renovation", "architect", "engineering"),
    "Facility Studies": ("facility assessment", "condition assessment", "facility study"),
    "Renewables & Sustainability": ("solar", "renewable", "ev charging", "charging station", "geothermal"),
    "Performance Assurance": ("commissioning", "measurement and verification", "m&v", "startup and testing"),
}


def _clean(text):
    return re.sub(r"\s+", " ", str(text or "")).strip()


def _sentences(text):
    text=_clean(text)
    if not text: return []
    return [s.strip(" -•\t") for s in re.split(r"(?<=[.!?;])\s+|\n+", text) if len(s.strip()) > 18]


def _find_sentence(sentences, terms):
    for s in sentences:
        low=f" {s.lower()} "
        if any(t in low for t in terms): return s[:300]
    return ""


def build_requirement_intelligence(item, evidence_intelligence):
    raw=item.get("raw_source") or {}
    blob=" ".join([
        item.get("title", ""), item.get("summary", ""), item.get("source_excerpt", ""),
        raw.get("description", ""), str(raw.get("requirements", "")), str(raw.get("notes", "")),
        " ".join(item.get("requirements", []) or []), " ".join(item.get("risks", []) or []),
    ])
    sentences=_sentences(blob)
    low=f" {_clean(blob).lower()} "
    chains=evidence_intelligence.get("chains", []) if evidence_intelligence else []
    supported_caps={c.get("capability") for c in chains if c.get("support")}
    requirements=[]

    for label,terms,kind in RULES:
        if any(t in low for t in terms):
            quote=_find_sentence(sentences, terms)
            status="VERIFY"
            if kind=="PROOF" and supported_caps: status="PARTIAL"
            if kind=="ACTION": status="ACTION"
            requirements.append({"label":label,"kind":kind,"status":status,"evidence":quote or "Requirement signal detected in public notice; open source for exact language."})

    for cap,terms in CAPABILITY_TERMS.items():
        if any(t in low for t in terms):
            quote=_find_sentence(sentences,terms)
            status="SUPPORTED" if cap in supported_caps else "REVIEW"
            requirements.append({"label":cap,"kind":"SCOPE","status":status,"evidence":quote or "Technical scope signal detected in public notice.","capability":cap})

    # Preserve explicit modeled requirements even when the public excerpt is short.
    existing={r["label"] for r in requirements}
    for req in item.get("requirements", []) or []:
        label=_clean(req)
        if label and label not in existing:
            requirements.append({"label":label,"kind":"GATE","status":"VERIFY","evidence":"Modeled from the public opportunity record; exact solicitation language should be checked."})

    priority={"GATE":0,"ACTION":1,"PROOF":2,"SCOPE":3}
    requirements=sorted(requirements,key=lambda r:(priority.get(r["kind"],9),r["label"]))[:12]
    gates=[r for r in requirements if r["kind"] in ("GATE","ACTION")]
    supported=sum(r["status"]=="SUPPORTED" for r in requirements)
    verify=sum(r["status"] in ("VERIFY","REVIEW","PARTIAL") for r in requirements)
    return {
        "requirements":requirements,
        "gate_count":len(gates),
        "verify_count":verify,
        "supported_count":supported,
        "headline": (f"{len(gates)} deal gate{'s' if len(gates)!=1 else ''} need review" if gates else "No hard gate detected in the public excerpt"),
        "note":"Machine-extracted triage from accessible public text. Human review of the complete solicitation and attachments remains required."
    }
