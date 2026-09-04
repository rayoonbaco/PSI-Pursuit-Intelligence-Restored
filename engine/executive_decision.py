from __future__ import annotations

"""PASS 16 — Executive Decision Engine.

Compress the deep PSI stack into one bounded question: should Tom spend time on
this now?  The six executive factors are transparent derivatives of evidence
already produced elsewhere.  This module never creates evidence.
"""

WEIGHTS = {
    'need': .22,
    'money': .22,
    'capability': .18,
    'qualification': .10,
    'openness': .18,
    'worth_time': .10,
}

QUALIFICATION_VALUES = {
    'STRONG PUBLIC PROOF': 9.5,
    'PUBLICLY SUPPORTED': 8.0,
    'PARTIALLY VERIFIED': 6.5,
    'NOT YET ASSESSED': 5.0,
    'QUALIFICATION GAP': 2.0,
}


def _clamp(v):
    try:
        return max(0.0, min(10.0, float(v)))
    except (TypeError, ValueError):
        return 0.0


def _qualification(item):
    qi = item.get('qualification_intelligence') or {}
    return QUALIFICATION_VALUES.get(qi.get('status'), 5.0)


def apply_executive_decision(item):
    f = item.get('factor_inputs') or {}
    funding = item.get('funding_intelligence') or {}
    ci = item.get('causal_integrity') or {}
    es = item.get('evidence_sufficiency') or {}
    di = item.get('decision_integrity') or {}

    factors = {
        'need': _clamp(f.get('need_strength', 0)),
        'money': _clamp(funding.get('score', f.get('funding_movement', 0))),
        'capability': _clamp(f.get('psi_fit', 0)),
        'qualification': _qualification(item),
        'openness': round((_clamp(f.get('timing_openness', 0)) + _clamp(f.get('competitive_openness', 0)) + _clamp(f.get('regulatory_pathway', 5))) / 3, 1),
        'worth_time': round((_clamp(f.get('owner_fit', 0)) + _clamp(f.get('commercial_scale', 0))) / 2, 1),
    }
    score = round(sum(factors[k] * WEIGHTS[k] for k in WEIGHTS), 1)

    # Evidence truth outranks executive arithmetic.
    cap = ci.get('score_cap')
    if cap is not None:
        score = min(score, float(cap))
    if ci.get('recommendation_cap') == 'REMOVE' or ci.get('board_eligible') is False:
        score = 0.0

    blockers = []
    if factors['need'] < 7: blockers.append('Need is not strong enough yet')
    if factors['money'] < 7.5: blockers.append('Execution money is not strong enough yet')
    if factors['capability'] < 7: blockers.append('PSI capability fit needs more proof')
    if factors['openness'] < 5.5: blockers.append('The field may already be too shaped')
    qi = item.get('qualification_intelligence') or {}
    if qi.get('status') == 'QUALIFICATION GAP': blockers.append('A qualification gap is visible')
    elif qi.get('internal_count', 0): blockers.append('PSI must verify internal qualification gates')
    if es.get('deep_dive_recommended'): blockers.append('A decision-critical public unknown remains')

    call_ready = (
        score >= 8.0 and factors['need'] >= 7 and factors['money'] >= 7.5 and
        factors['capability'] >= 7 and factors['openness'] >= 5.5 and
        qi.get('status') != 'QUALIFICATION GAP' and ci.get('recommendation_cap') != 'WATCH MAX' and
        di.get('decision_cap') != 'INVESTIGATE' and not es.get('deep_dive_recommended')
    )
    if di.get('decision_cap') == 'INVESTIGATE':
        score = min(score, 7.9)

    if di.get('decision_cap') == 'INVESTIGATE' and score >= 7.2:
        decision = 'INVESTIGATE'
        answer = 'INVESTIGATE NOW — VERIFY THE OPEN QUESTION'
    elif call_ready:
        decision = 'MOVE EARLY'
        answer = 'MOVE EARLY — SPEND TIME NOW'
    elif score >= 7.2 and ci.get('recommendation_cap') != 'WATCH MAX':
        decision = 'INVESTIGATE'
        answer = 'INVESTIGATE NOW — VERIFY THE OPEN QUESTION'
    elif score >= 5.5:
        decision = 'WATCH'
        answer = 'WATCH — WAIT FOR THE TRIGGER'
    else:
        decision = 'PASS'
        answer = 'PASS — DO NOT SPEND TIME NOW'

    strongest = sorted(factors.items(), key=lambda kv: kv[1], reverse=True)[:2]
    weakest = sorted(factors.items(), key=lambda kv: kv[1])[:2]
    labels = {'need':'need','money':'money','capability':'PSI fit','qualification':'qualification proof','openness':'open field','worth_time':'commercial value'}
    why = 'Strongest: ' + ' + '.join(labels[k] for k, _ in strongest) + '.'
    if blockers:
        why += ' Constraint: ' + blockers[0] + '.'

    item['executive_decision'] = {
        'question': 'Should Tom spend time on this now?',
        'answer': answer,
        'decision': decision,
        'score': score,
        'factors': factors,
        'weights': WEIGHTS,
        'blockers': blockers[:4],
        'why': why,
        'weakest_factors': [labels[k] for k, _ in weakest],
        'rule': 'Evidence truth outranks score. No downstream conclusion may be more certain than its evidence. Unknown is not failure. Human Go/No-Go remains authoritative.',
        'decision_integrity': di.get('status', 'NOT ASSESSED'),
    }
    item['real_opportunity_score'] = score
    item['score'] = round(score * 10)
    item['recommendation'] = decision
    return item


def attach_executive_decisions(items):
    out = [apply_executive_decision(x) for x in items]
    return sorted(out, key=lambda x: x.get('real_opportunity_score', 0), reverse=True)
