CAPABILITIES = [{'id': 'integrated-delivery', 'name': 'Integrated Design + Engineering + Construction', 'markets': ['K-12', 'Higher Education', 'Municipal', 'State'], 'evidence': 'Performance Services public service positioning', 'strength': 0.93}, {'id': 'gesc-espc', 'name': 'Guaranteed Energy Savings / ESPC', 'markets': ['K-12', 'Higher Education', 'Municipal', 'State', 'Federal'], 'evidence': 'Performance Services Energy Savings Solutions', 'strength': 0.93}, {'id': 'controls', 'name': 'Building Automation & Controls', 'markets': ['K-12', 'Higher Education', 'Municipal', 'State', 'Federal'], 'evidence': 'Performance Services Building Automation Controls', 'strength': 0.93}, {'id': 'facility-studies', 'name': 'Facility Studies', 'markets': ['K-12', 'Higher Education', 'Municipal', 'State'], 'evidence': 'Performance Services Facility Studies', 'strength': 0.93}, {'id': 'master-planning', 'name': 'Master Planning', 'markets': ['K-12', 'Higher Education', 'Municipal', 'State'], 'evidence': 'Performance Services Master Planning', 'strength': 0.93}, {'id': 'education-planning', 'name': 'Educational Planning & Programming', 'markets': ['K-12'], 'evidence': 'Performance Services Educational Planning', 'strength': 0.93}, {'id': 'water', 'name': 'Water / Wastewater Infrastructure', 'markets': ['Municipal', 'State'], 'evidence': 'Performance Services Water Infrastructure Solutions', 'strength': 0.93}, {'id': 'renewables', 'name': 'Renewables & Sustainability', 'markets': ['K-12', 'Higher Education', 'Municipal', 'State', 'Federal'], 'evidence': 'Performance Services public solutions and sustainability materials', 'strength': 0.93}, {'id': 'performance-assurance', 'name': 'Performance Assurance', 'markets': ['K-12', 'Higher Education', 'Municipal', 'State', 'Federal'], 'evidence': 'Performance Services Performance Assurance', 'strength': 0.93}, {'id': 'funding', 'name': 'Funding & Procurement Enablement', 'markets': ['K-12', 'Higher Education', 'Municipal', 'State'], 'evidence': 'Performance Services public energy/funding materials', 'strength': 0.93}]

OPPORTUNITIES = [
    {
        "id":"IL-26-0417","title":"District-Wide Guaranteed Energy Savings Program","buyer":"North Prairie Community Unit School District (synthetic)","level":"Illinois Local","market":"K-12","location":"Northern Illinois","deadline":"Sep 18, 2026","value_band":"$8M–$18M","source":"Synthetic RFQ modeled on Illinois public-school ESPC procurement","source_type":"RFQ","tags":["Guaranteed Energy Savings / ESPC","Building Automation & Controls","Facility Studies"],
        "requirements":["Demonstrated Illinois public-school energy savings experience","Investment-grade audit capability","Measurement and verification plan","Single-point project accountability"],
        "signals":["Multi-building deferred maintenance","Utility-cost pressure","Board-approved capital study"],
        "risk":"Qualification package and exact statutory procurement language require human verification.",
        "summary":"High-fit synthetic RFQ combining energy savings, controls, facility planning and public-school delivery."
    },
    {
        "id":"IL-26-0582","title":"Municipal Water Meter & AMI Modernization","buyer":"City of Fox River Bend (synthetic)","level":"Illinois Municipal","market":"Municipal","location":"Chicago collar counties","deadline":"Oct 02, 2026","value_band":"$4M–$9M","source":"Synthetic municipal RFP modeled on AMI modernization needs","source_type":"RFP","tags":["Water / Wastewater Infrastructure","Integrated Design + Engineering + Construction"],
        "requirements":["AMI deployment experience","Public-owner implementation plan","Meter replacement program","Phased schedule with resident communication"],
        "signals":["Aging meter population","Non-revenue water concern","Capital improvement plan reference"],
        "risk":"Past-project evidence for comparable AMI scale is not yet loaded.",
        "summary":"Strong municipal infrastructure fit with a meaningful evidence gap to resolve before pursuit."
    },
    {
        "id":"FED-26-1190","title":"Federal Facility HVAC Controls Upgrade","buyer":"U.S. civilian agency — Illinois facility (synthetic)","level":"Federal","market":"Federal","location":"Illinois","deadline":"Sep 29, 2026","value_band":"$2M–$5M","source":"Synthetic SAM.gov-style solicitation","source_type":"RFP","tags":["Building Automation & Controls"],
        "requirements":["Federal past performance","Cybersecurity requirements for connected controls","Commissioning plan","Bonding capacity"],
        "signals":["Obsolete controls","Energy-reduction target"],
        "risk":"Federal past performance and cyber requirements are unknown placeholders.",
        "summary":"Technically relevant but strategically uncertain until federal qualifications are confirmed."
    },
    {
        "id":"IL-26-0639","title":"Civic Center Renovation & Energy Modernization","buyer":"Village of Lake Orchard (synthetic)","level":"Illinois Municipal","market":"Municipal","location":"Northeastern Illinois","deadline":"Oct 16, 2026","value_band":"$12M–$24M","source":"Synthetic design-build RFQ","source_type":"RFQ","tags":["Integrated Design + Engineering + Construction","Guaranteed Energy Savings / ESPC","Building Automation & Controls","Facility Studies"],
        "requirements":["Design-build public-sector experience","Open-book pricing approach","Energy conservation measures","Occupied-facility phasing"],
        "signals":["Deferred maintenance backlog","Council facility study","Potential utility incentives"],
        "risk":"Funding structure and owner procurement authority require verification.",
        "summary":"Excellent cross-capability fit and a good demonstration of why a PSI-specific model can outperform keyword search."
    },
    {
        "id":"IL-26-0714","title":"Standalone Roadway Resurfacing Program","buyer":"County of South Ridge (synthetic)","level":"Illinois Local","market":"Municipal","location":"Central Illinois","deadline":"Sep 11, 2026","value_band":"$6M–$10M","source":"Synthetic invitation for bid","source_type":"IFB","tags":[],
        "requirements":["Heavy highway paving experience","IDOT prequalification","Unit-price asphalt schedule"],
        "signals":["Annual resurfacing program"],
        "risk":"Scope appears outside the modeled core capability set.",
        "summary":"A useful negative-control case: the system should confidently recommend passing."
    }
]

METRICS = {
    "strong": 2,
    "review": 2,
    "pass": 1,
    "early": 3,
    "headline":"Today's pursuit surface",
    "subhead":"Synthetic Pass One data — designed to be replaced by Tom's answers and real Performance Services evidence."
}

TOM_QUESTIONS = [
    (1,"Priority opportunity types","Placeholder: ESPC, design-build, municipal infrastructure, K-12, higher ed, water/AMI, controls"),
    (2,"Immediate exclusions","Placeholder: heavy civil roadway-only work, unsupported geographies, mandatory credentials not held"),
    (3,"V1 geography","Placeholder: Illinois local/state + federal opportunities located in Illinois"),
    (4,"Strong-fit signals","Placeholder: public-owner market, repeatable PSI capability, relevant past performance, favorable delivery method"),
    (5,"Deal-breakers","Placeholder: missing mandatory license/bonding/certification, unsupported delivery scope, impossible schedule"),
    (6,"Internal evidence available","Placeholder: project sheets, SOQs, resumes, licenses, certifications, boilerplate, case studies"),
    (7,"Where evidence lives","Placeholder: SharePoint / network folders / CRM / proposal library"),
    (8,"Who decides pursue/pass","Placeholder: BD lead + regional leadership + technical reviewer"),
    (9,"Current opportunity sources","Placeholder: BidBuy, SAM.gov, municipal portals, email alerts, subscription sources"),
    (10,"Pain today","Placeholder: fragmented sources, manual qualification review, low-value pursuit noise"),
    (11,"Desired output","Placeholder: ranked opportunity, evidence-backed score, gaps, risks, next action"),
    (12,"Evidence expectations","Placeholder: every material conclusion cites solicitation + internal PSI evidence"),
    (13,"How early to hunt","Placeholder: published bids first; capital plans / board minutes / budgets later"),
    (14,"Competitor intelligence","Placeholder: future lane, not required for Pass One"),
    (15,"Proposal assistance","Placeholder: capture packet later; no autonomous proposal submission"),
    (16,"Definition of success","Placeholder: top recommendations align with expert judgment and surface at least one missed opportunity"),
    (17,"Historical test set","Placeholder: 3 liked/pursued + 2–3 passed opportunities for back-testing"),
    (18,"Expert reviewer","Placeholder: Tom + one regular pursuit decision-maker"),
    (19,"Security / legal constraints","Placeholder: no confidential upload until rules and hosting are approved"),
    (20,"First-screen priority","Placeholder: Strong Pursuits / Review / Pass / Early Signals with reasons visible immediately"),
]
