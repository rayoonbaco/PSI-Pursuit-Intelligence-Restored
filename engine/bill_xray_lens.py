from __future__ import annotations

ILGA_PUBLIC_ACT='https://www.ilga.gov/Legislation/PublicActs/PrinterFriendly/103-0491'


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
            'title':'SB 1570 / Public Act 103-0491',
            'status':'SEPARATE AUTHORITY REQUIRED',
            'reason':'This Bill X-Ray lens does not transfer municipal or school authority to other Illinois public owners.',
            'source_url':ILGA_PUBLIC_ACT,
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
        'title':'SB 1570 / Public Act 103-0491',
        'status':'BILL X-RAY LENS ACTIVE',
        'authority':authority,
        'law_change':law_change,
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
        'source_url':ILGA_PUBLIC_ACT,
        'evidence_rule':'Bill X-Ray explains the rule; PSI must still prove the owner-specific facts. This lens is non-scoring and cannot increase confidence by itself.',
        'decision_effect':'CONTEXT / CONSTRAINT — never evidence substitution.'
    }


def attach_bill_xray_lens(records,lens):
    for record in records:
        record['bill_xray_lens']=build_bill_xray_lens(record,lens)
    return records
