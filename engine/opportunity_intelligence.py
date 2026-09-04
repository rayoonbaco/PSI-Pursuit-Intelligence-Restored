import re
from pathlib import Path

CAPABILITY_RULES = {
    "Integrated Design + Engineering + Construction": ["design-build", "renovation", "construction", "single-point", "occupied"],
    "Guaranteed Energy Savings / ESPC": ["guaranteed energy", "performance contracting", "energy conservation measure", "guaranteed savings", "investment-grade audit"],
    "Building Automation & Controls": ["building automation", "bas ", "controls", "pneumatic controls", "connected controls"],
    "Facility Studies": ["facility study", "capital study", "condition assessment", "facilities committee", "deferred maintenance"],
    "Master Planning": ["capital improvement plan", "five-year capital plan", "budget cycle", "capital plan"],
    "Educational Planning & Programming": ["school district", "classroom", "enrollment", "educational"],
    "Water / Wastewater Infrastructure": ["water meter", "ami", "advanced metering", "non-revenue water", "wastewater", "scada"],
    "Renewables & Sustainability": ["solar", "photovoltaic", "geothermal", "utility incentive", "energy reduction"],
    "Performance Assurance": ["measurement and verification", "commissioning", "continuous monitoring", "validation"],
    "Funding & Procurement Enablement": ["financing", "utility incentive", "rebate", "grant", "bond", "procurement method"],
}

RISK_RULES = [
    ("bonding", "Bonding capacity needs internal verification."),
    ("federal past performance", "Federal past performance needs internal verification."),
    ("cybersecurity", "Connected-controls cybersecurity requirements need specialist review."),
    ("federal registrations", "Applicable federal registrations / identifiers need internal verification."),
    ("minority participation", "Participation goals and compliance plan need final solicitation review."),
    ("idot prequalification", "IDOT prequalification is outside the modeled PSI core and must be verified."),
    ("professional engineering", "Exact professional licensure for this procurement must be verified internally."),
]

SIGNAL_RULES = [
    ("deferred", "Deferred maintenance documented"),
    ("rising utility", "Utility-cost pressure"),
    ("obsolete", "Obsolete system condition cited"),
    ("capital improvement plan", "Capital plan identifies need"),
    ("capital study", "Formal capital study exists"),
    ("board minutes", "Board-level discussion detected"),
    ("council minutes", "Council-level discussion detected"),
    ("energy reduction target", "Formal energy-reduction target"),
    ("comfort complaints", "Occupant comfort issue documented"),
]

FIELD_PATTERNS = {
    "source_type": r"DOCUMENT TYPE:\s*(.+)",
    "buyer": r"BUYER:\s*(.+)",
    "level": r"LEVEL:\s*(.+)",
    "market": r"MARKET:\s*(.+)",
    "location": r"LOCATION:\s*(.+)",
    "deadline": r"DEADLINE:\s*(.+)",
    "value_band": r"ESTIMATED VALUE:\s*(.+)",
    "title": r"TITLE:\s*(.+)",
}

def _extract(pattern, text, default="Unknown"):
    m = re.search(pattern, text, flags=re.I)
    return m.group(1).strip() if m else default

def _sentence_chunks(text):
    body = re.sub(r"^[A-Z ]+:.*$", "", text, flags=re.M)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", body) if len(s.strip()) > 20]

def analyze_document(path, capability_graph):
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    lower = text.lower()
    item = {k: _extract(p, text) for k, p in FIELD_PATTERNS.items()}
    if item["deadline"] == "Unknown": item["deadline"] = "Not published"
    if item["value_band"] == "Unknown": item["value_band"] = "Not published"
    item["id"] = path.stem
    item["source"] = f"Synthetic source document: {path.name}"
    item["raw_excerpt"] = " ".join(_sentence_chunks(text)[:2])
    item["horizon"] = "EARLY" if "early signal" in item["source_type"].lower() else "LIVE"

    graph_names = {c["name"] for c in capability_graph}
    tags=[]
    for capability, terms in CAPABILITY_RULES.items():
        if capability in graph_names and any(term in lower for term in terms): tags.append(capability)
    item["tags"] = tags

    chunks = _sentence_chunks(text)
    req=[]
    for sentence in chunks:
        s=sentence.lower()
        if any(word in s for word in ["must ", "requirements include", "respondents must", "bidders must", "mandatory requirements"]):
            req.append(sentence)
    item["requirements"] = req[:5] or ["No mandatory requirement sentence extracted from this synthetic source."]

    item["signals"] = [label for term,label in SIGNAL_RULES if term in lower][:5]
    if not item["signals"]: item["signals"]=["No corroborating need signal extracted"]

    risks=[msg for term,msg in RISK_RULES if term in lower]
    if not tags: risks.insert(0,"Scope has no meaningful match to the modeled PSI capability graph.")
    item["risks"] = risks[:4] or ["No obvious modeled deal-breaker detected; human qualification review still required."]
    item["risk"] = item["risks"][0]

    if item["horizon"] == "EARLY":
        item["summary"] = "Public-record style signal of a likely facility need before a solicitation exists."
    elif tags:
        item["summary"] = f"{len(tags)} PSI capability matches extracted from the source language; qualification gates still require evidence review."
    else:
        item["summary"] = "Low-fit scope intended to demonstrate a disciplined pass decision."
    return item


def analyze_folder(folder, capability_graph):
    return [analyze_document(p, capability_graph) for p in sorted(Path(folder).glob("*.txt"))]
