from __future__ import annotations
from copy import deepcopy


def build_rejection_receipt(record: dict) -> dict:
    """Create a non-scoring audit object for a hunter hypothesis withdrawn after reconstruction."""
    item = deepcopy(record)
    ci = item.get('causal_integrity') or {}
    evidence = list(item.get('related_evidence') or [])
    connected = [r for r in evidence if r.get('causal_status') == 'CONNECTED']
    context = [r for r in evidence if r.get('causal_status') == 'CONTEXT ONLY']
    unrelated = [r for r in evidence if r.get('causal_status') == 'UNRELATED']
    primary = next((r for r in evidence if r.get('relationship') == 'PRIMARY'), None)

    return {
        'id': item.get('id'),
        'record_type': 'REJECTION RECEIPT',
        'title': item.get('title') or 'Withdrawn opportunity hypothesis',
        'buyer': item.get('buyer') or item.get('source_name') or 'Public owner',
        'location': item.get('location') or '',
        'source_url': item.get('source_url') or (primary or {}).get('url'),
        'source_excerpt': item.get('source_excerpt') or (primary or {}).get('excerpt') or '',
        'hunter_origin': bool(item.get('hunter_origin')),
        'horizon': item.get('horizon', 'EARLY'),
        'final_verdict': 'HYPOTHESIS FAILED',
        'board_eligible': False,
        'semantic_truth': item.get('semantic_truth') or {},
        'decision_truth': item.get('decision_truth') or {},
        'reason': ci.get('reason') or 'The developing opportunity hypothesis did not survive evidence reconstruction.',
        'initial_hypothesis': item.get('need_statement') or item.get('summary') or item.get('title') or '',
        'counts': {
            'connected': len(connected),
            'context_only': len(context),
            'unrelated': len(unrelated),
            'examined': len(evidence),
        },
        'evidence': evidence,
        'connected_evidence': connected,
        'context_evidence': context,
        'excluded_evidence': unrelated,
        'rule': 'Rejected stories are preserved as audit receipts only. They cannot contribute to funding, competition, qualification, evidence depth, recommendation, or REAL OPPORTUNITY scoring.',
    }


def build_rejection_receipts(records: list[dict]) -> list[dict]:
    out = []
    seen = set()
    for record in records or []:
        ci = record.get('causal_integrity') or {}
        if ci.get('board_eligible', True):
            continue
        key = record.get('id') or record.get('source_url')
        if key in seen:
            continue
        seen.add(key)
        out.append(build_rejection_receipt(record))
    return out
