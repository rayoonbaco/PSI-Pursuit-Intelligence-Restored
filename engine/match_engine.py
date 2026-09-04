from copy import deepcopy
import re

WEIGHTS = {"capability":30,"client":15,"stage":20,"delivery":15,"evidence":10,"friction":10}

TARGET_CLIENT_TERMS = [
    "village", "city of", "county", "municipal", "park district", "library",
    "school district", "community unit school", "university", "college",
    "water", "wastewater", "illinois department", "state of illinois", "illinois facility"
]
TARGET_SCOPE_TERMS = [
    "design-build", "design build", "village hall", "police station", "fire station",
    "public works", "facility", "building", "guaranteed energy", "performance contracting",
    "energy savings", "modernization", "renovation", "controls", "building automation",
    "hvac", "water", "wastewater", "scada", "engineering"
]
EARLY_TERMS = [
    "early signal", "committee", "board minutes", "council minutes", "capital improvement plan",
    "capital plan", "budget", "bond", "facility assessment", "planning document",
    "deferred maintenance", "known need", "study", "presolicitation", "pre-solicitation"
]
PREFERRED_DELIVERY_TERMS = ["design-build", "design build", "guaranteed energy", "performance contract", "espc", "gesc"]


def _lookup(capabilities):
    return {c["name"]: c for c in capabilities}

def _all_text(opp):
    return " ".join(str(opp.get(k, "")) for k in ["title","buyer","level","market","location","source_type","summary","raw_excerpt","source_excerpt"] + []).lower() + " " + " ".join(opp.get("signals", [])).lower() + " " + " ".join(opp.get("requirements", [])).lower()

def _parse_money_upper(value_band):
    if not value_band:
        return None
    text=str(value_band).lower().replace(',', '')
    nums=re.findall(r'\$?\s*(\d+(?:\.\d+)?)\s*([mk]?)', text)
    vals=[]
    for n,suffix in nums:
        v=float(n)
        if suffix=='m': v*=1_000_000
        elif suffix=='k': v*=1_000
        vals.append(v)
    return max(vals) if vals else None

def _jurisdiction_fit(opp, policy=None):
    policy=policy or {}
    name=str(policy.get("jurisdiction_name") or "Illinois").lower()
    code=str(policy.get("jurisdiction_code") or "IL").lower()
    text=_all_text(opp)
    loc=str(opp.get("location", "")).lower()
    level=str(opp.get("level", "")).lower()
    tokens={name, code}
    if name=="illinois": tokens.update({"chicago","cook county","dupage","lake county","will county"})
    return any(t and (t in loc or t in level or t in text) for t in tokens)

def _client_fit(opp):
    text=_all_text(opp)
    return 15 if any(t in text for t in TARGET_CLIENT_TERMS) else 4

def _stage_fit(opp):
    text=_all_text(opp)
    if opp.get("horizon") == "EARLY" or any(t in text for t in EARLY_TERMS):
        return 20
    st=str(opp.get("source_type", "")).lower()
    if "rfp" in st or "ifb" in st or "bid" in st:
        return 5
    if "rfq" in st:
        return 9
    return 10

def _delivery_fit(opp):
    text=_all_text(opp)
    if any(t in text for t in PREFERRED_DELIVERY_TERMS):
        return 15
    if any(t in text for t in TARGET_SCOPE_TERMS):
        return 8
    return 3

def _friction(opp):
    risk_text=" ".join(opp.get("risks", [])).lower()
    penalty=0
    for term in ["bonding", "insurance", "prequalification", "licensure", "set-aside", "cyber", "federal registrations", "participation"]:
        if term in risk_text:
            penalty += 2
    return max(2, 10-penalty)

def score_opportunity(opp, capabilities, policy=None):
    policy=policy or {}
    operator=str(policy.get("operator_name") or "Tom")
    jurisdiction=str(policy.get("jurisdiction_name") or "Illinois")
    max_project_value=float(policy.get("max_project_value") or 100_000_000)
    lookup=_lookup(capabilities)
    matched=[lookup[t] for t in opp.get("tags", []) if t in lookup]
    if not _jurisdiction_fit(opp, policy):
        return 0,{"capability":0,"client":0,"stage":0,"delivery":0,"evidence":0,"friction":0},matched,[f"Outside {operator}'s configured {jurisdiction} geography"]

    max_value=_parse_money_upper(opp.get("value_band"))
    hard_flags=[]
    if max_value is not None and max_value > max_project_value:
        hard_flags.append(f"Above {operator}'s configured project ceiling")

    cap=0 if not matched else min(30, 12 + len(matched)*5)
    client=_client_fit(opp)
    stage=_stage_fit(opp)
    delivery=_delivery_fit(opp)
    evidence=min(10, 2 + sum(2 for c in matched if c.get("confidence", "verified_public") == "verified_public"))
    friction=_friction(opp)
    score=cap+client+stage+delivery+evidence+friction
    if hard_flags:
        score=min(score, 35)
    return min(98,score),{"capability":cap,"client":client,"stage":stage,"delivery":delivery,"evidence":evidence,"friction":friction},matched,hard_flags

def recommendation(score,horizon='LIVE'):
    if score <= 0:
        return 'PASS'
    if horizon=='EARLY':
        if score>=80:return 'WATCH EARLY'
        if score>=62:return 'MONITOR'
        return 'LOW SIGNAL'
    if score>=85:return 'GO AFTER IT'
    if score>=60:return 'GET MORE INFO'
    return 'PASS'

def next_move(item):
    rec=item['recommendation']
    if rec=='GO AFTER IT': return 'Get in front of the owner now; verify deal gates before spending pursuit dollars.'
    if rec=='GET MORE INFO': return 'Determine whether the procurement is still influenceable and close the missing qualification gaps.'
    if rec=='PASS': return 'Protect pursuit time unless new facts materially change the fit.'
    if rec=='WATCH EARLY': return 'Engage before the procurement path hardens; learn the need and introduce the right delivery model.'
    if rec=='MONITOR': return 'Keep it on the weekly watch list and look for stronger need or procurement movement.'
    return 'No active pursuit yet.'

def build_ranked_opportunities(opportunities, capabilities, policy=None):
    out=[]
    for opp in opportunities:
        item=deepcopy(opp)
        score,factors,matched,hard_flags=score_opportunity(item,capabilities,policy=policy)
        item['score']=score
        item['real_opportunity_score']=0 if score<=0 else max(1,min(10,round(score/10)))
        item['recommendation']=recommendation(score,item.get('horizon','LIVE'))
        item['factors']=factors
        item['matched_capabilities']=[m['name'] for m in matched]
        item['why']=matched[:4]
        item['tom_hard_flags']=hard_flags
        item['next_move']=next_move(item)
        killers=list(hard_flags)+list(item.get('risks',[]))
        item['killers']=killers[:3]
        item['stage_label']='EARLY / INFLUENCEABLE' if item.get('horizon')=='EARLY' or factors.get('stage',0)>=18 else 'PROCUREMENT PUBLISHED'
        out.append(item)
    return sorted(out,key=lambda x:(x.get('horizon')=='EARLY',x['score']),reverse=True)
