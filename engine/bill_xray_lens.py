from __future__ import annotations

ILGA_FOUNDATION_PUBLIC_ACT='https://www.ilga.gov/Legislation/PublicActs/PrinterFriendly/103-0491'
ILGA_CURRENT_AMENDMENT='https://www.ilga.gov/Legislation/PublicActs/PrinterFriendly/104-0395'
ILGA_PUBLIC_ACT=ILGA_FOUNDATION_PUBLIC_ACT  # Backward-compatible alias.
CURRENT_LAW_AS_OF='2026-09-04'
CURRENT_LAW_TITLE='SB 1570 / P.A. 103-0491, as amended by P.A. 104-0395'
AMENDMENT_SUMMARY=('Effective July 1, 2025, P.A. 104-0395 provides that a municipality receiving one Phase I response may proceed with Phase II for that single respondent if the municipality, in its discretion, finds proceeding to be in its best interest.')

COMMERCIAL_AVENUES={
    'MUNICIPAL_SINGLE_CONTRACT':{
        'label':'MUNICIPAL SINGLE-CONTRACT DESIGN-BUILD',
        'meaning':'A municipality may consider one design-build entity with single-contract responsibility for design and construction.',
        'tom_play':'Find eligible municipal needs while scope, funding and delivery are still forming.'},
    'FUNDING_TO_PROJECT':{
        'label':'FUNDING-TO-PROJECT CONVERSION',
        'meaning':'Visible financing movement can reveal a durable need before an executable project or delivery path is settled.',
        'tom_play':'Connect the money signal to the physical need, decision owner and next governing-body action.'},
    'PROGRAM_PORTFOLIO':{
        'label':'PROGRAM + PORTFOLIO FORMATION',
        'meaning':'Integrated delivery can support a broader program conversation instead of waiting for isolated repair bids.',
        'tom_play':'Test whether multiple assets, facilities or deferred needs can become one coherent capital program.'},
    'PRE_RFP_FORMATION':{
        'label':'PRE-RFP PROJECT FORMATION',
        'meaning':'Need, planning, funding and scope activity may become visible before formal procurement begins.',
        'tom_play':'Identify who controls the next decision and whether the delivery path remains genuinely open.'},
    'QUALIFICATION_FIRST':{
        'label':'QUALIFICATION-FIRST POSITIONING',
        'meaning':'The law exposes the proof a design-build team will eventually need, allowing preparation before formal competition.',
        'tom_play':'Assemble comparable work, personnel, capacity, bonding, insurance and conflict clearance early.'},
    'SCHOOL_PARALLEL_PATH':{
        'label':'SEPARATE K–12 DESIGN-BUILD PATHWAY',
        'meaning':'Public Act 103-0491 created a parallel but separate framework for Illinois school districts.',
        'tom_play':'Hunt district facilities and capital records, then apply school-specific authority rather than municipal rules.'},
    'SEPARATE_AUTHORITY':{
        'label':'SEPARATE AUTHORITY REQUIRED',
        'meaning':'This market remains strategically important, but municipal SB 1570 authority does not transfer to this owner.',
        'tom_play':'Use the owner-specific aviation, transit, park, county or other procurement authority.'},
}


def commercial_avenues(record, owner, level):
    """Map observed evidence to business avenues without changing score or confidence."""
    if owner=='K-12':
        return ['SCHOOL_PARALLEL_PATH','PRE_RFP_FORMATION'] if level and level<5 else ['SCHOOL_PARALLEL_PATH']
    if owner!='Municipality':
        return ['SEPARATE_AUTHORITY']
    avenues=['MUNICIPAL_SINGLE_CONTRACT']
    funding=(record.get('funding_intelligence') or {}).get('state','UNKNOWN')
    if str(funding).upper()!='UNKNOWN': avenues.append('FUNDING_TO_PROJECT')
    text=' '.join(str(record.get(k) or '') for k in ('title','need_statement','summary','signals','tags')).lower()
    if any(term in text for term in ('multiple facilities','portfolio','program','district-wide','multi-year')):
        avenues.append('PROGRAM_PORTFOLIO')
    if 1 <= level < 5: avenues.append('PRE_RFP_FORMATION')
    if level >= 3: avenues.append('QUALIFICATION_FIRST')
    return avenues


def build_bill_xray_lens(record, lens):
    """Translate SB 1570 from statute -> observable field evidence -> human question.

    This is deliberately non-scoring. It may explain or constrain a pursuit decision,
    but it cannot manufacture evidence, raise confidence, or turn authorization into adoption.
    """
    clock=record.get('opportunity_clock') or {}
    rp=record.get('regulatory_path') or {}
    owner=rp.get('owner_type','Unknown')
    if owner not in {'Municipality','K-12'}:
        return {
            'applicable':False,
            'title':CURRENT_LAW_TITLE,
            'status':'SEPARATE AUTHORITY REQUIRED',
            'reason':'This Bill X-Ray lens does not transfer municipal or school authority to other Illinois public owners.',
            'source_url':ILGA_CURRENT_AMENDMENT,
            'foundation_source_url':ILGA_FOUNDATION_PUBLIC_ACT,
            'current_law_source_url':ILGA_CURRENT_AMENDMENT,
            'current_law_as_of':CURRENT_LAW_AS_OF,
            'amendment_summary':AMENDMENT_SUMMARY,
            'commercial_avenues':['SEPARATE_AUTHORITY'],
            'decision_effect':'NONE — verify owner-specific authority first.'
        }

    municipal=owner=='Municipality'
    authority=('Municipal Design-Build Contracts — 65 ILCS 5/Art. 11 Div. 39.2'
               if municipal else 'School district design-build — 105 ILCS 5/Art. 15A')
    law_change=('Illinois municipalities may choose a statutory design-build path in which one design-build entity has single-contract responsibility for design and construction.'
                if municipal else 'Public Act 103-0491 also created a separate design-build framework for Illinois school districts; it must not be treated as municipal authority.')

    level=int(clock.get('level') or 0)
    field_meaning={
        0:'The law creates a possible delivery path, but this record does not yet establish a developing project.',
        1:'A public need is visible. The statute does not make that need a design-build opportunity; PSI should watch for planning and governing-body movement.',
        2:'Need plus planning activity may justify investigation. Delivery choice and execution funding are still unproven.',
        3:'Project and funding/delivery signals are converging. This is where the delivery path and lawful relationship window deserve explicit verification.',
        4:'Procurement or scope-definition activity is visible. The early window may be narrowing and conflict/eligibility review becomes material.',
        5:'Formal procurement evidence is visible. Shift from early discovery to qualification, compliance and conflict posture.'
    }.get(level,'The statute is relevant context, but the evidence does not support a maturity conclusion.')
    if clock.get('maturity') == 'NEED + FUNDING SIGNAL':
        field_meaning='A stated owner need and a funding signal are visible. Project timing, planning status, delivery choice and execution money remain unproven.'

    triggers=[]
    if municipal:
        triggers.append({'label':'NOTICE BEFORE RFP','meaning':'If municipal design-build is selected, notice of intent must be published online at least 14 days before the RFP.','watch_for':'notice of intent · design-build notice · procurement calendar','class':'STATUTORY FACT'})
        triggers.append({'label':'SCOPE / PERFORMANCE CRITERIA','meaning':'The municipality develops project scope and performance criteria with qualified professional assistance.','watch_for':'architect/engineer engagement · scope criteria · performance criteria · professional-services action','class':'STATUTORY FACT'})
        triggers.append({'label':'CONFLICT BOUNDARY','meaning':'A design professional helping prepare scope/performance criteria may not participate in a design-build entity proposal for that project.','watch_for':'who is defining scope · adviser identity · proposed team overlap','class':'STATUTORY FACT'})
        triggers.append({'label':'ONE-RESPONSE PHASE I PATH','meaning':'The ordinary Phase II shortlist remains 2 to 6 entities. If only one Phase I response is received, the municipality may proceed with that single respondent when it finds proceeding to be in its best interest.','watch_for':'Phase I response count · written best-interest determination · decision to proceed to Phase II','class':'CURRENT LAW · P.A. 104-0395'})
    else:
        triggers.append({'label':'SEPARATE SCHOOL FRAMEWORK','meaning':'The school-district pathway is parallel but legally separate from the municipal pathway.','watch_for':'district board action · school capital planning · owner-specific design-build steps','class':'STATUTORY FACT'})

    not_proven=['The owner has adopted design-build for this project.','A real project will reach procurement.','Execution funding is committed or available.','The competitive field is open merely because no RFP was found.','Early owner involvement preserves later proposal eligibility.']
    if level>=5:
        next_move='PREPARE QUALIFICATIONS + VERIFY COMPLIANCE'
    elif level==4:
        next_move='VERIFY DELIVERY PATH + CONFLICT POSTURE'
    elif level==3:
        next_move='VERIFY FUNDING + WHO IS SHAPING SCOPE'
    elif level==2:
        next_move='INVESTIGATE PROJECT FORMATION'
    elif level==1:
        next_move='WATCH FOR PLANNING MOVEMENT'
    else:
        next_move='ESTABLISH A REAL OWNER NEED'

    return {
        'applicable':True,
        'title':CURRENT_LAW_TITLE,
        'status':'BILL X-RAY LENS ACTIVE',
        'authority':authority,
        'law_change':law_change,
        'law_status':'CURRENT LAW CHECKED THROUGH P.A. 104-0395',
        'current_law_as_of':CURRENT_LAW_AS_OF,
        'amendment_summary':AMENDMENT_SUMMARY,
        'field_meaning':field_meaning,
        'maturity':clock.get('maturity','NOT CLASSIFIED'),
        'horizon':clock.get('horizon','UNKNOWN'),
        'triggers':triggers,
        'not_proven':not_proven,
        'before_contact':[
            'Confirm the owner type and the exact authority that applies; municipal authority does not transfer to every public owner.',
            'Separate observed need, project formation, delivery choice, and execution funding. Do not collapse them into one conclusion.',
            'Identify who is defining scope/performance criteria and whether contact could create a conflict or later eligibility problem.',
            'Ask what decision comes next, who controls it, and what public record will confirm the answer.',
        ],
        'next_move':next_move,
        'next_question':clock.get('next_human_question') or 'What public fact would materially change this pursuit decision?',
        'source_url':ILGA_CURRENT_AMENDMENT,
        'foundation_source_url':ILGA_FOUNDATION_PUBLIC_ACT,
        'current_law_source_url':ILGA_CURRENT_AMENDMENT,
        'commercial_avenues':commercial_avenues(record,owner,level),
        'evidence_rule':'Bill X-Ray explains the rule; PSI must still prove the owner-specific facts. This lens is non-scoring and cannot increase confidence by itself.',
        'decision_effect':'CONTEXT / CONSTRAINT — never evidence substitution.'
    }


def attach_bill_xray_lens(records,lens):
    for record in records:
        record['bill_xray_lens']=build_bill_xray_lens(record,lens)
    return records


def build_bill_growth_map(records):
    """Public, non-scoring map from enacted authority to current evidence-backed pursuits."""
    avenues=[]
    for key, definition in COMMERCIAL_AVENUES.items():
        matches=[]
        for record in records:
            bx=record.get('bill_xray_lens') or {}
            if key in (bx.get('commercial_avenues') or []):
                matches.append({'id':record.get('id'),'buyer':record.get('buyer'),'title':record.get('title'),'recommendation':record.get('recommendation'),'source_url':record.get('source_url')})
        avenues.append({'id':key,**definition,'matches':matches})
    return {
        'title':'What the Bill Opened Up',
        'thesis':'SB 1570 created municipal and school design-build authority. P.A. 104-0395 later updated the municipal selection path; PSI applies the current-law lens to owner-specific opportunities, timing signals and next moves.',
        'source_url':ILGA_CURRENT_AMENDMENT,
        'foundation_source_url':ILGA_FOUNDATION_PUBLIC_ACT,
        'current_law_source_url':ILGA_CURRENT_AMENDMENT,
        'current_law_as_of':CURRENT_LAW_AS_OF,
        'law_status':'CURRENT LAW CHECKED THROUGH P.A. 104-0395',
        'amendment_summary':AMENDMENT_SUMMARY,
        'avenues':avenues,
        'decision_effect':'NON-SCORING STRATEGY MAP — current opportunity evidence remains controlling.'
    }
