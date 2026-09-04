from __future__ import annotations

import re
from copy import deepcopy
from urllib.parse import urlparse

# PASS 13.2 — Evidence Relevance & Causal Integrity
# The point of this layer is skepticism: same-owner evidence is not automatically
# same-story evidence. Only causally connected public records may strengthen a
# developing opportunity or its score.

PHYSICAL_NEED_TERMS = (
    'deferred maintenance','hvac','boiler','chiller','mechanical','controls',
    'building automation','roof','envelope','facility','facilities','building',
    'public works','police station','fire station','wastewater','water treatment',
    'water system','sewer','infrastructure','capacity','space needs','renovation',
    'modernization','replacement','replace','failure','failed','obsolete',
    'capital improvement','capital project','construction','geothermal','meter',
)
ACTION_TERMS = (
    'replace','replacement','renovation','modernization','construction','project',
    'program','assessment','study','feasibility','design','procure','procurement',
    'capital improvement','capital plan','capital budget','repair','upgrade',
)
TIMING_TERMS = (
    'future','proposed','planning','plan','committee','review','reviewed','evaluate',
    'evaluating','consider','considering','five-year','5-year','upcoming','phase',
)
FUNDING_TERMS = (
    'appropriation','appropriated','adopted budget','capital budget','bond',
    'referendum','financing','finance committee','grant','loan','capital funds',
    'funding','borrowing','debt issuance','lease financing','financing agreement',
    'private financing','third-party financing','dedicated funds',
)
COMPETITION_TERMS = (
    'architect','engineering firm','engineer','consultant','construction manager',
    'selected firm','professional services agreement','awarded','contract with',
)
PROCUREMENT_TERMS = (
    'design-build','design build','rfq','rfp','request for qualifications',
    'request for proposals','invitation for bid','procurement','delivery method',
)
SERVICE_ONLY_TRAPS = (
    'interlibrary loan','book a meeting room','book a study room','study room',
    'library card','storytime','literacy program','civic engagement','youth outcomes',
    'community connection initiatives','digital literacy','event registration',
)
STOP = {
    'public','owner','district','village','city','county','library','park','board',
    'signal','planning','plan','project','program','illinois','facility','facilities',
    'meeting','minutes','modernization','future','the','and','for','with','from',
}


def _norm(text: str) -> str:
    return re.sub(r'\s+', ' ', str(text or '')).strip().lower()


def _hits(text: str, terms) -> list[str]:
    low = _norm(text)
    return [t for t in terms if t in low]


def _keywords(text: str) -> set[str]:
    return {w.lower() for w in re.findall(r'[A-Za-z][A-Za-z0-9/-]{3,}', str(text or '')) if w.lower() not in STOP}


def _same_domain(a: str, b: str) -> bool:
    ha = urlparse(a or '').netloc.lower().replace('www.', '')
    hb = urlparse(b or '').netloc.lower().replace('www.', '')
    return bool(ha and hb and (ha == hb or ha.endswith('.' + hb) or hb.endswith('.' + ha)))


def hypothesis_profile(record: dict) -> dict:
    hunter = record.get('hunter_terms') or {}
    theme_terms = []
    for vals in (hunter.get('themes') or {}).values():
        theme_terms.extend(vals or [])
    source = ' '.join([
        str(record.get('title', '')), str(record.get('market', '')),
        str(record.get('need_statement', '')), ' '.join(map(str, theme_terms)),
    ])
    physical = set(_hits(source, PHYSICAL_NEED_TERMS))
    anchors = _keywords(record.get('title', '')) | _keywords(record.get('need_statement', ''))
    # Generic navigation words are too weak to define story identity.
    anchors -= {'strategic','capital','support','strong','discussion','discussion'}
    return {'physical_terms': sorted(physical), 'anchors': sorted(anchors)[:30]}


def classify_evidence(record: dict, row: dict, *, primary: bool = False) -> dict:
    out = deepcopy(row)
    text = ' '.join([str(row.get('title', '')), str(row.get('excerpt', ''))])
    low = _norm(text)
    profile = hypothesis_profile(record)
    physical = _hits(text, PHYSICAL_NEED_TERMS)
    action = _hits(text, ACTION_TERMS)
    timing = _hits(text, TIMING_TERMS)
    funding = _hits(text, FUNDING_TERMS)
    competition = _hits(text, COMPETITION_TERMS)
    procurement = _hits(text, PROCUREMENT_TERMS)
    traps = _hits(text, SERVICE_ONLY_TRAPS)
    anchors = set(profile['anchors'])
    overlap = sorted(anchors & _keywords(text))
    same_domain = _same_domain(record.get('source_url', ''), row.get('url', '')) if row.get('url') else primary

    # Physical/capital evidence is mandatory. Same website + generic planning words
    # cannot turn patron services, literacy programs, or unrelated grants into a
    # facilities story.
    if traps and not physical:
        status = 'UNRELATED'
        reason = 'Same-owner material concerns services/programming rather than the physical capital need.'
    elif physical and (action or timing or overlap or primary):
        status = 'CONNECTED'
        reason = 'Evidence refers to the same owner and a compatible physical/capital need or action.'
    elif physical and same_domain:
        status = 'CONTEXT ONLY'
        reason = 'Physical/facility context is present, but the record is not tied tightly enough to the same developing action.'
    elif same_domain and (funding or competition or procurement or timing):
        status = 'CONTEXT ONLY'
        reason = 'Potentially useful owner context, but no causal link to the same physical need was established.'
    else:
        status = 'UNRELATED'
        reason = 'No defensible link to the same physical need and developing capital action.'

    supported = []
    if status == 'CONNECTED':
        if physical: supported.append('need')
        if timing or action: supported.append('timing')
        if funding: supported.append('funding')
        if competition: supported.append('competition')
        if procurement: supported.append('procurement')

    out['causal_status'] = status
    out['causal_reason'] = reason
    out['causal_overlap'] = overlap[:8]
    out['causal_physical_hits'] = physical[:12]
    out['causal_dimensions'] = supported
    # Keep legacy dimensions for transparency, but downstream score/evidence gates
    # must use causal_dimensions, not raw keyword dimensions.
    return out


def assess_causal_integrity(record: dict) -> dict:
    item = deepcopy(record)
    rows = list(item.get('related_evidence') or [])
    classified = []
    for idx, row in enumerate(rows):
        classified.append(classify_evidence(item, row, primary=(idx == 0 or row.get('relationship') == 'PRIMARY')))
    item['related_evidence'] = classified

    connected = [r for r in classified if r.get('causal_status') == 'CONNECTED']
    context = [r for r in classified if r.get('causal_status') == 'CONTEXT ONLY']
    unrelated = [r for r in classified if r.get('causal_status') == 'UNRELATED']
    primary = next((r for r in classified if r.get('relationship') == 'PRIMARY'), None)
    primary_connected = bool(primary and primary.get('causal_status') == 'CONNECTED')

    dims = {d for r in connected for d in r.get('causal_dimensions', [])}
    has_need = 'need' in dims
    has_action = any('timing' in (r.get('causal_dimensions') or []) for r in connected)

    if not connected or not has_need:
        status = 'HYPOTHESIS FAILED'
        board_eligible = False
        score_cap = 0.0
        rec_cap = 'REMOVE'
        reason = 'Reconstruction did not corroborate a physical/capital need tied to this opportunity hypothesis.'
    elif primary_connected and len(connected) >= 2 and has_action:
        status = 'CORROBORATED'
        board_eligible = True
        score_cap = 10.0
        rec_cap = 'NORMAL'
        reason = 'Multiple causally connected public records support the same physical need/developing action.'
    else:
        status = 'PLAUSIBLE — NOT YET CORROBORATED'
        board_eligible = True
        score_cap = 6.9
        rec_cap = 'WATCH MAX'
        reason = 'A relevant physical need exists, but the reconstructed story is not yet strong enough for INVESTIGATE/MOVE EARLY.'

    # Rebuild expanded context/timeline from CONNECTED evidence only. Context-only
    # records remain visible in Story Evidence but cannot strengthen the story.
    connected_related = [r for r in connected if r.get('relationship') != 'PRIMARY']
    item['expanded_public_context'] = ' '.join(r.get('excerpt', '') for r in connected_related[:3])[:1800]
    original_timeline = [t for t in item.get('timeline', []) if str(t.get('date', '')).lower() != 'related public record']
    for r in connected_related[:3]:
        if r.get('excerpt'):
            original_timeline.append({'date': 'connected public record', 'event': r['excerpt'], 'source_url': r.get('url')})
    item['timeline'] = original_timeline

    factors = item.setdefault('factor_inputs', {})
    factors['evidence_confidence'] = min(float(factors.get('evidence_confidence', 8) or 8), 9 if status == 'CORROBORATED' else 5 if board_eligible else 2)
    if 'funding' not in dims:
        factors['funding_movement'] = min(float(factors.get('funding_movement', 4) or 4), 4)
    if 'competition' not in dims and 'Potential embedded professional-service signal detected.' not in str(item.get('competitive_context', '')):
        factors['competitive_openness'] = max(float(factors.get('competitive_openness', 5) or 5), 7)
    if not board_eligible:
        factors['need_strength'] = min(float(factors.get('need_strength', 5) or 5), 2)
        factors['timing_openness'] = min(float(factors.get('timing_openness', 5) or 5), 3)

    item['causal_integrity'] = {
        'status': status,
        'board_eligible': board_eligible,
        'score_cap': score_cap,
        'recommendation_cap': rec_cap,
        'reason': reason,
        'connected_count': len(connected),
        'context_count': len(context),
        'unrelated_count': len(unrelated),
        'primary_connected': primary_connected,
        'dimensions_supported': sorted(dims),
        'rule': 'Only evidence tied to the same owner + physical need/asset + developing action may strengthen the story. Same-owner context alone cannot raise evidence depth or score.',
    }
    sr = item.setdefault('story_reconstruction', {})
    sr['connected_records'] = len(connected)
    sr['context_records'] = len(context)
    sr['unrelated_records'] = len(unrelated)
    sr['causal_status'] = status
    sr['note'] = 'Evidence was classified as CONNECTED, CONTEXT ONLY, or UNRELATED before it was allowed to influence the story.'
    return item


def apply_causal_integrity(records: list[dict]) -> list[dict]:
    return [assess_causal_integrity(r) for r in records]


def enrich_hunt_status(statuses: list[dict], records: list[dict]) -> list[dict]:
    by_url = {r.get('source_url'): r for r in records if r.get('source_url')}
    out = []
    for raw in statuses:
        s = deepcopy(raw)
        rec = by_url.get(s.get('url'))
        ci = (rec or {}).get('causal_integrity') or {}
        if ci:
            s['record_id'] = rec.get('id')
            s['post_reconstruction'] = ci.get('status')
            if not ci.get('board_eligible'):
                s['message'] = 'Rejected after reconstruction: ' + ci.get('reason', '')
            elif ci.get('status') != 'CORROBORATED':
                s['message'] = 'Retained cautiously: ' + ci.get('reason', '')
            else:
                s['message'] = 'Corroborated after reconstruction: ' + ci.get('reason', '')
        out.append(s)
    return out
