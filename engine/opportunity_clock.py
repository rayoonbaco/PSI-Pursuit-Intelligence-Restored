from __future__ import annotations


def _haystack(record):
    parts = [
        record.get('title',''), record.get('buyer',''), record.get('organization',''),
        record.get('need_statement',''), record.get('summary',''), record.get('source_excerpt',''),
        record.get('procurement_stage',''), record.get('competitive_context','')
    ]
    parts += list(record.get('signals',[]) or []) + list(record.get('tags',[]) or [])
    for event in record.get('timeline',[]) or []:
        parts += [event.get('event',''), event.get('date','')]
    return ' '.join(map(str,parts)).lower()


def _hits(text, terms):
    return [t for t in terms if t in text]


def assess_opportunity_clock(record, lens):
    """Evidence-conservative SB 1570 / Article 15A long-horizon maturity view.

    This does not predict procurement dates. It translates already-observed public
    evidence into a research horizon and next human question. Unknowns stay unknown.
    """
    rp = record.get('regulatory_path') or {}
    owner = rp.get('owner_type','Unknown')
    if owner not in {'Municipality','K-12'}:
        return {
            'applicable': False,
            'authority': 'SEPARATE AUTHORITY CHECK',
            'maturity': 'NOT CLASSIFIED',
            'horizon': 'UNKNOWN',
            'action': 'VERIFY AUTHORITY',
            'reason': 'This SB 1570 business-development clock is limited to Illinois municipalities and the parallel school-district authority enacted in Public Act 103-0491.',
            'signals': [], 'unknowns': ['Owner-specific design-build authority'], 'closing_signals': [],
            'rule': 'Authorization is not adoption. No RFP is not proof of an open field.'
        }

    text = _haystack(record)
    need = _hits(text, ['facility assessment','condition assessment','deferred maintenance','aging','capacity','space needs','repair','replacement','modernization','renovation','new facility','public works facility','police station','fire station','village hall','city hall','sewer project','wastewater project','water infrastructure'])
    planning = _hits(text, ['capital improvement plan','capital plan','master plan','feasibility','study','assessment','committee','board discussed','council discussed','authorized a study','authorized an assessment'])
    funding = _hits(text, ['appropriation','bond','referendum','grant','loan','financing','funding','budget','available funds'])
    delivery = _hits(text, ['design-build','design build','delivery method','performance criteria','scope criteria','request for qualifications','rfq'])
    formal = _hits(text, ['notice of intent','request for proposals',' rfp ','solicitation','proposal deadline'])
    adviser = _hits(text, ['architect selected','engineer selected','consultant selected','already engaged','owner advisor','criteria professional','scope professional'])

    funding_state = (record.get('funding_intelligence') or {}).get('state','UNKNOWN')
    if funding_state in {'MONEY COMMITTED','MONEY FORMING','FUNDING PATH IDENTIFIED'}:
        funding.append('funding engine: '+funding_state.lower())
    coverage = (record.get('evidence_sufficiency') or {}).get('dimensions') or {}
    if coverage:
        need = need if coverage.get('need') else []
        planning = planning if coverage.get('timing') else []
        funding = funding if coverage.get('funding') else []
        if coverage.get('need') and not need:
            need.append('decision coverage: owner need')
        if coverage.get('timing') and not planning:
            planning.append('decision coverage: planning/timing')
        if coverage.get('funding') and not funding:
            funding.append('decision coverage: funding movement')

    # Strongest observed stage wins, but every stage remains an analytical horizon.
    if formal:
        level, maturity, horizon, action = 5, 'FORMAL PROCUREMENT', 'PROCUREMENT', 'QUALIFICATION / COMPLIANCE MODE'
    elif delivery or adviser:
        level, maturity, horizon, action = 4, 'PRE-RFP ACTIVE', 'PRE-RFP', 'CONFLICT CHECK + PREPARE'
    elif funding and need and planning:
        level, maturity, horizon, action = 3, 'FUNDING / DELIVERY FORMING', '6–18 MONTH RESEARCH HORIZON', 'VERIFY FUNDING + DELIVERY PATH'
    elif funding and need:
        level, maturity, horizon, action = 2, 'NEED + FUNDING SIGNAL', 'TIMING NOT ESTABLISHED', 'VERIFY PROJECT STATUS + FUNDING OUTCOME'
    elif planning and need:
        level, maturity, horizon, action = 2, 'PROJECT FORMING', '1–3 YEAR RESEARCH HORIZON', 'INVESTIGATE'
    elif need:
        level, maturity, horizon, action = 1, 'NEED FORMING', '3–5 YEAR RESEARCH HORIZON', 'WATCH'
    else:
        level, maturity, horizon, action = 0, 'INSUFFICIENT EVIDENCE', 'UNKNOWN', 'INVESTIGATE'

    observed = []
    for label, vals in [('Need',need),('Planning',planning),('Funding',funding),('Delivery',delivery),('Formal procurement',formal),('Adviser/scope',adviser)]:
        if vals:
            observed.append({'lane':label,'evidence':list(dict.fromkeys(vals))[:4]})

    unknowns=[]
    if not need: unknowns.append('Durable owner need not yet established')
    if not planning: unknowns.append('Project planning / timing not established')
    if not funding: unknowns.append('Execution funding path not established')
    if not delivery: unknowns.append('Design-build intent/delivery choice not established')
    if not adviser: unknowns.append('Scope/criteria adviser status unknown')
    if not formal: unknowns.append('Formal procurement not observed')

    closing=[]
    if adviser: closing.append('Scope/professional-services activity may be advancing; conflict review matters.')
    if delivery: closing.append('Delivery-method activity is visible; the early relationship window may be narrowing.')
    if formal: closing.append('Formal procurement evidence is visible; treat the early-mover window as hardened.')

    authority = 'SB 1570 MUNICIPAL AUTHORITY' if owner == 'Municipality' else 'PUBLIC ACT 103-0491 — SCHOOL ARTICLE 15A'
    next_question = {
        0:'What current public record proves a consequential owner need?',
        1:'Has this need entered an active capital plan, study, or governing-body workstream?',
        2:('Has the funding action been approved, and has this need entered an active project-planning workstream?' if funding else 'Is money forming, and is the delivery method still genuinely open?'),
        3:'Who is defining scope/performance criteria, and could any early involvement create a conflict?',
        4:'Has notice/RFP preparation begun, and is PSI still eligible to compete?',
        5:'Does PSI have complete qualification proof and a clean conflict posture?'
    }[level]

    return {
        'applicable': True, 'authority': authority, 'level': level, 'maturity': maturity,
        'horizon': horizon, 'action': action,
        'reason': 'Classified from observed need, planning, funding, delivery and procurement evidence; this is a research horizon, not a forecast.',
        'signals': observed, 'unknowns': unknowns, 'closing_signals': closing,
        'next_human_question': next_question,
        'golden_window': bool(need and planning and level in {2,3} and not formal and not adviser),
        'rule': 'Authorization is not adoption. Need is not a project. Funding authority is not available money. No RFP is not an open field. Early involvement is not later eligibility.'
    }


def attach_opportunity_clock(records, lens):
    for record in records:
        record['opportunity_clock'] = assess_opportunity_clock(record, lens)
    return records
