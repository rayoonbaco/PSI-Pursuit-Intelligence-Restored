"""Operational capacity is distinct from capability and qualification."""
def build_operational_readiness(item, profile):
    rows=[]
    for d in profile.get('dimensions',[]):
        rows.append({'id':d['id'],'label':d['label'],'status':'NOT VERIFIED','reason':d['question'],'evidence_required':d.get('evidence_required',[]),'source':'PSI internal systems required'})
    return {'status':'NOT CONNECTED','headline':'Delivery readiness requires current PSI internal operating data.','rows':rows,'decision_rule':'Do not infer staffing, equipment, parts, repair capacity, or internal-data availability from public capability evidence.','score':None}
