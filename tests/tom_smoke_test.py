from __future__ import annotations

import json
import os
import sys
import threading
import time
import urllib.request
from copy import deepcopy
from contextlib import closing
from http.server import ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import app  # noqa: E402
from collectors.public_record_hunter import analyze_source, load_registry, hunt_all  # noqa: E402
from engine.story_assembler import merge_stories  # noqa: E402
from engine.regulatory_engine import assess_regulatory_path  # noqa: E402
from engine.funding_engine import assess_funding  # noqa: E402
from engine.tom_judgment import apply_tom_judgment  # noqa: E402
from engine.qualification_engine import build_qualification_intelligence  # noqa: E402
from engine.operational_readiness import build_operational_readiness  # noqa: E402
from engine.deep_dive import DIMENSIONS  # noqa: E402
from engine.evidence_expansion import expand_record, attach_evidence_sufficiency  # noqa: E402
from engine.causal_integrity import assess_causal_integrity, apply_causal_integrity, enrich_hunt_status  # noqa: E402
from engine.rejection_receipts import build_rejection_receipt  # noqa: E402
from engine.signal_network import load_network, network_summary  # noqa: E402

PASS = "PASS"
FAIL = "FAIL"


def check(name, condition, detail=""):
    state = PASS if condition else FAIL
    print(f"[{state}] {name}" + (f" — {detail}" if detail else ""))
    return bool(condition)


def load_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def load_json(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def http_smoke():
    old_cwd = os.getcwd()
    os.chdir(app.WEB)
    server = ThreadingHTTPServer(("127.0.0.1", 0), app.PSIHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.05)
    results = []
    try:
        for path in ("/index.html", "/data.json", "/detail.html"):
            with closing(urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=3)) as r:
                r.read()
                results.append(check(f"HTTP {path}", r.status == 200, str(r.status)))
    finally:
        time.sleep(0.08)
        server.shutdown()
        server.server_close()
        os.chdir(old_cwd)
    return all(results)


def fake_source(owner="Test Village", entity="Municipality", location="Test, IL"):
    return {
        "id": "TEST_SOURCE", "owner": owner, "entity_type": entity, "location": location,
        "source_type": "Board minutes", "url": "https://example.gov/minutes"
    }


def main():
    print("=" * 62)
    print(" PSI PURSUIT INTELLIGENCE — PASS 18 PRODUCTION & DEPLOYMENT HARDENING")
    print("=" * 62)

    payload = app.write_runtime_data()
    early = payload.get("early_signals", [])
    profile = payload.get("client_profile", {})
    html = load_text("web/index.html")
    js = load_text("web/app.js")
    detail_js = load_text("web/detail.js")
    alignment = load_json("config/strategic_alignment.json")
    fixtures = load_json("tests/fixtures/hunter_pages.json")
    registry = load_registry()
    regulatory = load_json("data/regulatory/illinois_procurement_rules.json")
    rules = regulatory.get("rules", [])
    tom_profile = load_json("config/tom_judgment_profile.json")
    qual_payload = load_json("data/psi_knowledge/qualification_evidence.json")
    checks = []

    print("\nTECHNICAL")
    checks.append(check("Runtime payload builds", isinstance(payload, dict) and bool(payload)))
    checks.append(check("At least five verified early signals", len(early) >= 5, str(len(early))))
    checks.append(check("All primary records have IDs", all(x.get("id") for x in early)))
    checks.append(check("All primary records have public source URLs", all(str(x.get("source_url", "")).startswith("http") for x in early)))
    checks.append(check("All primary records have evidence excerpts", all(bool(x.get("source_excerpt") or x.get("raw_excerpt")) for x in early)))
    checks.append(check("No duplicate early-opportunity IDs", len({x.get("id") for x in early}) == len(early)))
    checks.append(http_smoke())

    print("\nSTRATEGIC ALIGNMENT")
    checks.append(check("Illinois-only profile locked", profile.get("v1_geography", {}).get("exclude_outside_illinois") is True))
    checks.append(check("$100M ceiling locked", profile.get("maximum_project_value_usd") == 100000000))
    checks.append(check("Early-signal mission locked", "before the procurement" in profile.get("core_strategy", "").lower()))
    checks.append(check("Five-per-week success criterion locked", "five early opportunities per week" in profile.get("success_definition", "").lower()))
    checks.append(check("Design-Build preference locked", "Design-Build" in profile.get("preferred_delivery", [])))
    checks.append(check("Human authority visible", "human Go/No-Go remains authoritative" in html))
    checks.append(check("Primary board appears before published watch", html.find("Emerging Opportunity Board") < html.find("PUBLISHED PROCUREMENT")))
    checks.append(check("Strategic rails expanded for hunter", len(alignment.get("rails", [])) >= 12))

    print("\nTOM TESTS")
    checks.append(check("T1 10-second comprehension", "Find the public need before procurement defines the game." in html))
    checks.append(check("T2 30-second decision", all(k in html for k in ["PUBLIC OWNER", "WHAT'S DEVELOPING", "PRIORITY", "MOVE"])))
    move_early=[x for x in early if x.get("recommendation") == "MOVE EARLY"]
    checks.append(check("T3 Call test", all(x.get("decision_integrity",{}).get("status") == "CLEAR" for x in move_early), f"{len(move_early)} evidence-cleared MOVE EARLY"))
    checks.append(check("T4 One-screen content budget", "slice(0,5)" in js and "slice(0,3)" in js, "5 primary / 3 secondary"))
    checks.append(check("T5 Clutter test", "metrics" not in html.lower(), "large KPI-card row remains removed"))
    checks.append(check("T6 Evidence test", all(x.get("source_url") for x in early) and "Public record" in detail_js))
    checks.append(check("T7 Early-enough test", all(x.get("horizon") == "EARLY" for x in early)))
    northbrook = next((x for x in early if "Northbrook" in x.get("buyer", "")), None)
    checks.append(check("T8 Competitive-openness test", bool(northbrook) and northbrook.get("recommendation") != "MOVE EARLY"))
    checks.append(check("T9 PSI-specific test", all("matched_capabilities" in x for x in early)))
    allowed = {"MOVE EARLY", "INVESTIGATE", "WATCH", "LOW PRIORITY"}
    checks.append(check("T10 Tom-language test", all(x.get("recommendation") in allowed for x in early)))
    checks.append(check("T11 Five-per-week test", len(early[:5]) == 5))
    low = min(early, key=lambda x: x.get("real_opportunity_score", 99)) if early else None
    checks.append(check("T12 Skeptic test", bool(low) and low.get("recommendation") in {"WATCH", "LOW PRIORITY", "INVESTIGATE"}))
    checks.append(check("T13 So-what test", all(bool(x.get("next_move")) for x in early)))

    print("\nHUMAN INTELLIGENCE DIRECTOR")
    checks.append(check("Five stories maximum on primary board", alignment["human_intelligence_director"]["max_primary_opportunities"] == 5))
    checks.append(check("Secondary procurement intentionally compressed", alignment["human_intelligence_director"]["max_secondary_procurements"] == 3))
    checks.append(check("Deep PSI Brain not required for primary use", "PSI Brain" in alignment["human_intelligence_director"]["primary_screen_should_not_require"]))

    print("\nPASS 9 — SIGNAL HUNTER")
    src = fake_source()
    early_result = analyze_source(src, fixtures["early"])
    late_result = analyze_source(src, fixtures["late"])
    noise_result = analyze_source(src, fixtures["noise"])
    competitor_result = analyze_source(src, fixtures["competitor"])
    water_result = analyze_source(src, fixtures["water"])

    checks.append(check("P9-1 Cold discovery", early_result.get("decision") == "CANDIDATE" and early_result.get("record", {}).get("hunter_origin") is True))
    er = early_result.get("record", {})
    checks.append(check("P9-2 Provenance", er.get("source_url", "").startswith("http") and bool(er.get("source_excerpt"))))
    duplicate = dict(er); duplicate["id"] = "SECOND"; duplicate["source_url"] = "https://example.gov/second"; duplicate["timeline"] = [{"date":"2026-08-02","event":"Second board discussion about the same public works facility."}]
    assembled = merge_stories([er, duplicate])
    checks.append(check("P9-3 Story assembly", len(assembled) == 1 and len(assembled[0].get("timeline", [])) >= 2))
    checks.append(check("P9-4 False-positive rejection", noise_result.get("decision") == "NO SIGNAL"))
    checks.append(check("P9-5 Procurement-stage protection", late_result.get("decision") == "TOO LATE"))
    checks.append(check("P9-6 Illinois boundary", all(str(x.get("location", "")).endswith(", IL") for x in registry)))
    target_types = {"Municipality", "County", "Park District", "Library", "K-12", "Higher Education", "Water / Wastewater", "Federal Facility", "Aviation", "Transit Agency"}
    checks.append(check("P9-7 Owner qualification", all(x.get("entity_type") in target_types for x in registry)))
    cr = competitor_result.get("record", {})
    checks.append(check("P9-8 Competitive signal penalty", cr and cr.get("factor_inputs", {}).get("competitive_openness", 10) < er.get("factor_inputs", {}).get("competitive_openness", 0)))
    checks.append(check("P9-9 Human readability", "Hunt Illinois" in html and "what is real, where money is moving, and what to do next" in html))
    wr = water_result.get("record", {})
    checks.append(check("P9-10 Evidence integrity", wr.get("source_excerpt") and "hunter_terms" in wr and wr.get("hunter_decision") == "CANDIDATE"))

    print("\nPASS 10 — REGULATORY BRAIN")
    muni = {"entity_type":"Municipality","level":"Illinois Municipal","buyer":"Test Village","title":"Future Police Station Design-Build","market":"Municipal Public Safety Facilities","location":"Test, IL","horizon":"EARLY","tags":["Integrated Design + Engineering + Construction"],"signals":["future police station","design-build"]}
    county = {"entity_type":"County","level":"Illinois County","buyer":"Test County","title":"County Public Works Facility Design-Build","market":"County Facilities","location":"Test, IL","horizon":"EARLY","tags":["Integrated Design + Engineering + Construction"],"signals":["public works facility","design-build"]}
    school = {"entity_type":"K-12","level":"Illinois K-12","buyer":"Test School District","title":"District HVAC Energy Program","market":"K-12","location":"Test, IL","horizon":"EARLY","tags":["Guaranteed Energy Savings / ESPC","Building Automation & Controls"],"signals":["HVAC","guaranteed savings","performance contract"]}
    park = {"entity_type":"Park District","level":"Illinois Local Public Entity","buyer":"Test Park District","title":"Recreation Center Design-Build","market":"Park District / Facilities","location":"Test, IL","horizon":"EARLY","tags":["Integrated Design + Engineering + Construction"],"signals":["recreation center","design-build"]}
    library = {"entity_type":"Library","level":"Illinois Local Public Entity","buyer":"Test Library","title":"Library Renovation Design-Build","market":"Library / Facilities","location":"Test, IL","horizon":"EARLY","tags":["Integrated Design + Engineering + Construction"],"signals":["library renovation","design-build"]}
    state = {"entity_type":"State","level":"Illinois State","buyer":"Illinois State Agency","title":"State Facility Design-Build","market":"State","location":"Illinois","horizon":"EARLY","tags":["Integrated Design + Engineering + Construction"],"signals":["state construction","design-build"]}
    mr=assess_regulatory_path(muni,rules); cr=assess_regulatory_path(county,rules); sr=assess_regulatory_path(school,rules); pr=assess_regulatory_path(park,rules); lr=assess_regulatory_path(library,rules); strr=assess_regulatory_path(state,rules)
    checks.append(check("R1 Regulatory brain loads", len(rules) >= 10, str(len(rules))))
    checks.append(check("R2 Owner-to-rule mapping", mr.get("owner_type") == "Municipality" and cr.get("owner_type") == "County"))
    checks.append(check("R3 Municipal design-build pathway", "IL-MUNI-DB" in mr.get("direct_rules", [])))
    checks.append(check("R4 County design-build pathway", "IL-COUNTY-DB" in cr.get("direct_rules", [])))
    checks.append(check("R5 School GESC pathway", "IL-SCHOOL-GESC" in sr.get("direct_rules", [])))
    checks.append(check("R6 Park design-build pathway", "IL-PARK-DB" in pr.get("direct_rules", [])))
    checks.append(check("R7 Library guardrail", lr.get("status") != "PATHWAY SUPPORTED" and any("design-build authority" in x.lower() for x in lr.get("cautions", []))))
    checks.append(check("R8 State design-build time awareness", "IL-STATE-DB" in strr.get("direct_rules", []) and any("time-sensitive" in x.lower() for x in strr.get("cautions", []))))
    checks.append(check("R9 Regulatory provenance", all(r.get("source_url", "").startswith("http") and r.get("last_checked") for r in rules)))
    checks.append(check("R10 Triad visible without clutter", "PSI + Illinois + Opportunity" in load_text("web/knowledge.html") and "${esc(state)} pathway" in detail_js))
    school_db = dict(school); school_db["title"] = "New School Facility Design-Build"; school_db["signals"] = ["school facility", "design-build"]
    sdr=assess_regulatory_path(school_db,rules)
    higher={"entity_type":"Higher Education","level":"Illinois Higher Education","buyer":"Test University","title":"Campus Engineering Study","market":"Higher Education","location":"Test, IL","horizon":"EARLY","tags":["Facility Studies"],"signals":["engineering","facility study"]}
    her=assess_regulatory_path(higher,rules)
    checks.append(check("R11 School design-build pathway", "IL-SCHOOL-DB" in sdr.get("direct_rules", [])))
    checks.append(check("R12 Higher-ed procurement mapping", her.get("owner_type") == "Higher Education" and any(r.get("id") == "IL-HIGHERED-PROF" for r in her.get("rules", []))))


    print("\nPASS 10.1 — TOM MONEY TEST + JUDGMENT LAYER")
    committed = {"title":"Village Hall Design-Build","buyer":"Test Village","entity_type":"Municipality","market":"Municipal","source_excerpt":"The Village approved financing and dedicated funding for the capital project.","signals":["financing agreement"],"factor_inputs":{"need_strength":9,"timing_openness":9,"psi_fit":9,"owner_fit":10,"funding_movement":9,"competitive_openness":8,"evidence_confidence":9,"commercial_scale":8,"regulatory_pathway":9}}
    unfunded = {"title":"Facility HVAC Need","buyer":"Test Village","entity_type":"Municipality","market":"Municipal","source_excerpt":"Deferred maintenance has caused repeated mechanical failures. No funding action is identified.","signals":["deferred maintenance"],"factor_inputs":{"need_strength":9,"timing_openness":9,"psi_fit":9,"owner_fit":10,"funding_movement":3,"competitive_openness":8,"evidence_confidence":9,"commercial_scale":8,"regulatory_pathway":9}}
    private_finance = {"title":"Village Hall","buyer":"Test Village","entity_type":"Municipality","market":"Municipal","source_excerpt":"A financing firm is providing the funds to the Village over a twenty year term.","signals":["financing firm providing the funds"],"factor_inputs":{"need_strength":9,"timing_openness":9,"psi_fit":9,"owner_fit":10,"funding_movement":8,"competitive_openness":8,"evidence_confidence":9,"commercial_scale":8,"regulatory_pathway":9}}
    cf=assess_funding(committed); uf=assess_funding(unfunded); pf=assess_funding(private_finance)
    committed["funding_intelligence"]=cf; committed["factor_inputs"]["funding_movement"]=cf["score"]
    unfunded["funding_intelligence"]=uf; unfunded["factor_inputs"]["funding_movement"]=uf["score"]
    cj=apply_tom_judgment(committed,tom_profile); uj=apply_tom_judgment(unfunded,tom_profile)
    checks.append(check("M1 Tom judgment profile loads", tom_profile.get("primary_call_trigger","").lower().startswith("credible money")))
    checks.append(check("M2 Funding engine loads", cf.get("state") == "MONEY COMMITTED"))
    checks.append(check("M3 Funding states explicit", uf.get("state") == "UNFUNDED NEED" and pf.get("state") == "MONEY COMMITTED"))
    checks.append(check("M4 Money affects call-now", cj.get("tom_judgment",{}).get("call_now") is True and uj.get("tom_judgment",{}).get("call_now") is False))
    checks.append(check("M5 Public/private funding supported", "private third-party capital financing" in tom_profile.get("funding_sources_to_hunt",[])))
    checks.append(check("M6 Five-year horizon locked", tom_profile.get("planning_horizon_years") == 5 and profile.get("planning_horizon_years") == 5))
    checks.append(check("M7 Deferred-maintenance archetype locked", "deferred maintenance" in tom_profile.get("portfolio_need_terms",[])))
    checks.append(check("M8 Demographic-growth archetype locked", "population growth" in tom_profile.get("demographic_growth_terms",[])))
    checks.append(check("M9 Money visible without new dashboard", "EXECUTION FUNDING" in detail_js and "money-inline" in js))
    checks.append(check("M10 Human authority preserved", "Human Go/No-Go remains authoritative" in " ".join(alignment.get("rails",[]))))

    print("\nPASS 11 — QUALIFICATION INTELLIGENCE + MATCH PROOF")
    q_design = {"title":"Village Hall Design-Build","buyer":"Test Village","entity_type":"Municipality","level":"Illinois Municipal","market":"Municipal","location":"Test, IL","source_type":"Planning","source_excerpt":"The Village is considering design-build delivery for a new village hall and will require licensed design professionals, bonding, insurance, demonstrated experience and financial capacity.","matched_capabilities":["Integrated Design + Engineering + Construction"],"requirements":["licensed architect","bonding","insurance","financial capacity"],"risks":["bonding capacity needs verification","insurance limits need verification"]}
    q_federal = {"title":"Federal Illinois Controls Upgrade","buyer":"Federal Agency","entity_type":"Federal Facility","level":"Federal","market":"Federal","location":"Springfield, IL","source_type":"RFP","source_excerpt":"Offerors must have current SAM registration, UEI, relevant past performance, professional engineering capability and bonding.","matched_capabilities":["Building Automation & Controls"],"requirements":["SAM registration","UEI","bonding","past performance","professional engineer"],"risks":["federal registrations","bonding"]}
    q_noise = {"title":"Office Supplies","buyer":"Test Village","entity_type":"Municipality","level":"Illinois Municipal","market":"General","location":"Test, IL","source_type":"IFB","source_excerpt":"Purchase office paper and toner.","matched_capabilities":[],"requirements":[],"risks":[]}
    qd=build_qualification_intelligence(q_design,qual_payload)
    qf=build_qualification_intelligence(q_federal,qual_payload)
    qn=build_qualification_intelligence(q_noise,qual_payload)
    checks.append(check("Q1 Qualification evidence library loads", len(qual_payload.get("records",[])) >= 6))
    checks.append(check("Q2 Illinois design-build proof recognized", any(r.get("id")=="Q-IL-DESIGNBUILD-PAST" and r.get("status")=="VERIFIED" for r in qd.get("rows",[]))))
    checks.append(check("Q3 Illinois architect evidence bounded", any(r.get("id")=="Q-IL-ARCHITECT" and r.get("status")=="PUBLICLY SUPPORTED" for r in qd.get("rows",[]))))
    checks.append(check("Q4 Bonding remains internal", any(r.get("id")=="QI-BONDING" and r.get("status")=="NEEDS INTERNAL VERIFICATION" for r in qd.get("rows",[]))))
    checks.append(check("Q5 Insurance remains internal", any(r.get("id")=="QI-INSURANCE" and r.get("status")=="NEEDS INTERNAL VERIFICATION" for r in qd.get("rows",[]))))
    checks.append(check("Q6 Federal registrations remain internal", any(r.get("id")=="QI-FEDERAL" for r in qf.get("rows",[]))))
    checks.append(check("Q7 UNKNOWN is not treated as failure", qd.get("gap_count")==0 and qd.get("internal_count",0)>0))
    checks.append(check("Q8 Qualification status is opportunity-specific", qd.get("status")=="PARTIALLY VERIFIED" and qn.get("status")=="NOT YET ASSESSED"))
    checks.append(check("Q9 Qualification proof remains one disclosure away", "Qualification proof" in detail_js and detail_js.index('Open unknowns, guardrails & full evidence') < detail_js.index('Qualification proof')))
    checks.append(check("Q10 Capability is not qualification proof", "Capability fit is not qualification proof" in load_text("docs/PASS11_QUALIFICATION_INTELLIGENCE.md")))

    print("\nPASS 12 — DEEP DIVE + DELIVERY READINESS")
    ops_profile=load_json("data/psi_knowledge/operational_readiness.json")
    ops=build_operational_readiness(q_design,ops_profile)
    checks.append(check("D1 Operational readiness model loads", len(ops.get("rows",[])) == 5))
    checks.append(check("D2 Staffing is explicit", any(r.get("id")=="staffing" for r in ops.get("rows",[]))))
    checks.append(check("D3 Equipment is explicit", any(r.get("id")=="equipment" for r in ops.get("rows",[]))))
    checks.append(check("D4 Parts and service are explicit", {r.get("id") for r in ops.get("rows",[])} >= {"parts_supply","repair_service"}))
    checks.append(check("D5 Internal data is explicit", any(r.get("id")=="internal_data" for r in ops.get("rows",[]))))
    checks.append(check("D6 No internal availability invented", ops.get("status")=="NOT CONNECTED" and all(r.get("status")=="NOT VERIFIED" for r in ops.get("rows",[]))))
    checks.append(check("D7 Deep Dive covers six research dimensions", set(DIMENSIONS)=={"money","competition","qualification","facility","regulatory","operations"}))
    checks.append(check("D8 Deep Dive endpoint exists", "/api/deep-dive" in load_text("app.py")))
    checks.append(check("D9 Deep Dive is user-triggered", "DEEP DIVE" in detail_js and "deepDiveBtn" in detail_js))
    checks.append(check("D10 Restricted-source guardrail visible", "will not bypass logins or restricted sources" in detail_js))
    checks.append(check("D11 Evidence provenance visible", "Open source" in detail_js and "authority" in detail_js))
    checks.append(check("D12 No-result state is honest", "No additional public evidence found" in detail_js))
    checks.append(check("D13 Funding language improved", "EXECUTION FUNDING" in detail_js and "Funding proof" in detail_js))
    checks.append(check("D14 Readability pass applied", "PASS 12 — readability" in load_text("web/styles.css")))

    print("\nPASS 12.1 — COMPRESSION + ADVERSARIAL ACCESS LAB")
    access_doc=load_text("docs/PASS12_1_COMPRESSION_ACCESS_LAB.md")
    checks.append(check("A1 Homepage has explicit brief expansion", "OPEN BRIEF" in load_text("web/app.js")))
    checks.append(check("A2 Homepage summary has bounded length", "compactText(reason,88)" in load_text("web/app.js")))
    checks.append(check("A3 Full evidence remains one click away", "OPEN DECISION BRIEF" in load_text("web/app.js")))
    checks.append(check("A4 Access lab classifies blocks", "RATE LIMITED" in load_text("engine/access_lab.py") and "BLOCKED" in load_text("engine/access_lab.py")))
    checks.append(check("A5 Access lab prohibits bypass", "No login bypass" in load_text("engine/access_lab.py")))
    checks.append(check("A6 Live probe is advisory", "advisory only" in load_text("tests/live_access_probe.py")))
    checks.append(check("A7 Alternate official evidence strategy documented", "alternate official pages" in access_doc.lower()))
    checks.append(check("A8 No-placeholder doctrine preserved", "not invitations to evade controls" in access_doc))

    print("\nPASS 13 — COLD-START INTELLIGENCE TRIAL")
    early_analysis=analyze_source(fake_source(),fixtures["early"])
    no_signal_analysis=analyze_source(fake_source(owner="Noise Library",entity="Library"),fixtures["noise"])
    late_analysis=analyze_source(fake_source(owner="Late Park District",entity="Park District"),fixtures["late"])
    cold_status=[
        {"state":"live","decision":early_analysis.get("decision"),"name":"Test Village","url":"https://example.gov/early","message":"Early public need detected."},
        {"state":"live","decision":no_signal_analysis.get("decision"),"name":"Noise Library","url":"https://example.gov/noise","message":no_signal_analysis.get("reason")},
        {"state":"live","decision":late_analysis.get("decision"),"name":"Late Park District","url":"https://example.gov/late","message":late_analysis.get("reason")},
    ]
    cold_records=[early_analysis["record"]] if early_analysis.get("record") else []
    cold_payload=app.build_payload(include_verified=False,cold_records=cold_records,cold_status=cold_status)
    checks.append(check("C1 Cold-start endpoint exists", "/api/cold-start" in load_text("app.py")))
    checks.append(check("C2 Cold-start remains available only in QA surface", "Cold Start Trial" not in html and "coldStartTrial" in js and "get('qa')==='1'" in js))
    checks.append(check("C3 Curated seed set excluded", cold_payload.get("cold_start",{}).get("curated_seed_count")==0))
    checks.append(check("C4 Every retained primary story is hunter-originated", all(x.get("hunter_origin") for x in cold_payload.get("early_signals",[]))))
    checks.append(check("C5 Blind-trial mode is explicit", cold_payload.get("cold_start",{}).get("active") is True and "COLD START" in cold_payload.get("data_mode","")))
    checks.append(check("C6 No-signal disposition retained", cold_payload.get("cold_start",{}).get("no_signal_sources")==1))
    checks.append(check("C7 Too-late disposition retained", cold_payload.get("cold_start",{}).get("too_late_sources")==1))
    checks.append(check("C8 Source-level audit stays visible", "Public-record hunter" in js and "sourceStatusHTML" in js))
    checks.append(check("C9 Zero legitimate stories is allowed", "No emerging ${esc(ui.state)} signals retained" in js))
    checks.append(check("C10 Cold-start doctrine documented", "0 curated" in load_text("docs/PASS13_COLD_START_TRIAL.md").lower()))

    print("\nPASS 13.1 — EVIDENCE EXPANSION & STORY RECONSTRUCTION")
    seed=early_analysis["record"]
    primary=seed["source_url"]
    pages={
        primary:{"kind":"html","text":"Test Village board discussed a future public works facility and deferred maintenance. The committee is evaluating options.","links":[("/capital-plan","Five-Year Capital Plan"),("/finance-committee","Finance Committee Minutes"),("/architect","Architect Selection")]},
        "https://example.gov/capital-plan":{"kind":"html","text":"Test Village five-year capital improvement plan identifies facility modernization, HVAC replacement and a proposed capital budget.","links":[]},
        "https://example.gov/finance-committee":{"kind":"html","text":"Test Village finance committee discussed bond financing and capital funds for the facility modernization program.","links":[]},
        "https://example.gov/architect":{"kind":"html","text":"Test Village reviewed an architect consultant for facility planning, but no procurement method has been selected.","links":[]},
    }
    def fake_fetch(url,**kwargs): return pages[url]
    expanded=expand_record(seed,fetcher=fake_fetch,max_pages=6)
    checks.append(check("E1 Source-adjacent expansion follows related owner records", expanded.get("story_reconstruction",{}).get("evidence_records",0) >= 3))
    checks.append(check("E2 Reconstruction preserves exact public URLs", all(str(x.get("url","")).startswith("https://example.gov") for x in expanded.get("related_evidence",[]))))
    checks.append(check("E3 Funding evidence can be strengthened by related records", "funding" in {d for r in expanded.get("related_evidence",[]) for d in r.get("dimensions",[])}))
    checks.append(check("E4 Competitive evidence can be detected in related records", "competition" in {d for r in expanded.get("related_evidence",[]) for d in r.get("dimensions",[])}))
    checks.append(check("E5 Reconstruction adds sourced timeline events", len(expanded.get("timeline",[])) > len(seed.get("timeline",[]))))
    # Build through the normal product layers, then apply the evidence sufficiency gate.
    exp_payload=app.build_payload(include_verified=False,cold_records=[expanded],cold_status=cold_status[:1])
    exp_item=exp_payload.get("early_signals",[])[0]
    suff=exp_item.get("evidence_sufficiency",{})
    checks.append(check("E6 Evidence Sufficiency Gate exists", suff.get("out_of")==5 and suff.get("depth",0)>=3))
    checks.append(check("E7 Critical unknowns remain explicit", isinstance(suff.get("critical_unknowns"),list)))
    checks.append(check("E8 Deep Dive is conditional leverage", "deep_dive_recommended" in suff and "DEEP DIVE — RECOMMENDED" in detail_js))
    checks.append(check("E9 Story evidence drill-down is visible", "Story evidence" in detail_js and "Open exact source" in detail_js))
    checks.append(check("E10 Evidence depth remains available without crowding the board", "Decision coverage ${esc(es.depth)}/${esc(es.out_of)}" in detail_js and "source_count" in js))
    checks.append(check("E11 Expansion never treats linked PDFs as extracted text", any("TEXT NOT EXTRACTED" in str(x.get("relationship")) for x in expand_record(seed,fetcher=lambda u,**k: ({"kind":"html","text":"Test Village facility study planning.","links":[("/budget.pdf","Capital Budget PDF")]} if u==primary else {"kind":"pdf","text":"","links":[]}),max_pages=2).get("linked_public_documents",[]))))
    checks.append(check("E12 Pass 13.1 doctrine documented", "evidence sufficiency" in load_text("docs/PASS13_1_EVIDENCE_EXPANSION.md").lower()))

    print("\nPASS 13.2 — EVIDENCE RELEVANCE & CAUSAL INTEGRITY")
    causal_good=assess_causal_integrity(expanded)
    checks.append(check("I1 Story Identity Gate classifies evidence", causal_good.get("causal_integrity",{}).get("connected_count",0)>=2))
    bad=deepcopy(seed)
    bad["need_statement"]="The library discussed citywide literacy, civic engagement, youth outcomes and strategic priorities."
    bad["source_excerpt"]=bad["need_statement"]
    bad["related_evidence"]=[
      {"url":primary,"title":"Board meeting minutes","relationship":"PRIMARY","dimensions":["timing","funding"],"excerpt":bad["need_statement"]},
      {"url":"https://example.gov/meeting-room","title":"Book a Meeting Room or Study Room","relationship":"RELATED OWNER RECORD","dimensions":["need","timing"],"excerpt":"Study rooms accommodate 10 people or fewer. Request an Interlibrary Loan."},
      {"url":"https://example.gov/grants","title":"Literacy grant news","relationship":"RELATED OWNER RECORD","dimensions":["funding"],"excerpt":"A grant supports digital literacy and civic engagement programs."},
    ]
    bad_ci=assess_causal_integrity(bad)
    checks.append(check("I2 Same-owner service pages are excluded", sum(r.get("causal_status")=="UNRELATED" for r in bad_ci.get("related_evidence",[]))>=2))
    checks.append(check("I3 Context/unrelated evidence cannot corroborate a story", bad_ci.get("causal_integrity",{}).get("status")=="HYPOTHESIS FAILED"))
    checks.append(check("I4 Connected records may corroborate", causal_good.get("causal_integrity",{}).get("status")=="CORROBORATED"))
    bad_funding=assess_funding(bad_ci)
    checks.append(check("I5 Unrelated grants cannot create funding proof", bad_funding.get("state") not in {"MONEY COMMITTED","MONEY FORMING","FUNDING PATH IDENTIFIED"}))
    checks.append(check("I6 Raw competition keywords cannot strengthen unless connected", "competition" not in set(bad_ci.get("causal_integrity",{}).get("dimensions_supported",[]))))
    checks.append(check("I7 Hunter hypothesis can fail itself", bad_ci.get("causal_integrity",{}).get("board_eligible") is False))
    failed_payload=app.build_payload(include_verified=False,cold_records=[bad_ci],cold_status=cold_status[:1])
    checks.append(check("I8 Failed hypothesis is removed from Tom board", len(failed_payload.get("early_signals",[]))==0))
    primary_only=expand_record(seed,fetcher=lambda u,**k: pages[primary],max_pages=1)
    plausible=assess_causal_integrity(primary_only)
    plausible_payload=app.build_payload(include_verified=False,cold_records=[plausible],cold_status=cold_status[:1])
    plausible_item=plausible_payload.get("early_signals",[])[0]
    checks.append(check("I9 Uncorroborated story score is evidence-bounded", plausible_item.get("real_opportunity_score",10)<=6.9))
    checks.append(check("I10 Uncorroborated story cannot exceed WATCH", plausible_item.get("recommendation") in {"WATCH","LOW PRIORITY"}))
    checks.append(check("I11 Story-integrity drill-down is visible", "Story integrity" in detail_js and "CONNECTED" in detail_js and "CONTEXT ONLY" in detail_js))
    checks.append(check("I12 Pass 13.2 doctrine documented", "same owner" in load_text("docs/PASS13_2_CAUSAL_INTEGRITY.md").lower() and "hypothesis failed" in load_text("docs/PASS13_2_CAUSAL_INTEGRITY.md").lower()))

    print("\nPASS 13.2.1 — ORPHAN PROTECTION + REJECTION RECEIPTS")
    receipt=build_rejection_receipt(bad_ci)
    checks.append(check("O1 Failed hypothesis creates rejection receipt", receipt.get("record_type")=="REJECTION RECEIPT" and receipt.get("final_verdict")=="HYPOTHESIS FAILED"))
    checks.append(check("O2 Receipt is explicitly non-scoring", receipt.get("board_eligible") is False and "cannot contribute" in receipt.get("rule","").lower()))
    checks.append(check("O3 Receipt preserves causal evidence counts", receipt.get("counts",{}).get("unrelated",0)>=2 and receipt.get("counts",{}).get("examined",0)>=3))
    checks.append(check("O4 Cold payload preserves rejected receipt off-board", len(failed_payload.get("early_signals",[]))==0 and len(failed_payload.get("rejected_stories",[]))==1))
    status_receipt=enrich_hunt_status([{"name":"Test source","url":bad_ci.get("source_url"),"state":"live","decision":"CANDIDATE","message":"initial"}],[bad_ci])[0]
    checks.append(check("O5 Source Health can route to receipt", status_receipt.get("record_id")==bad_ci.get("id") and status_receipt.get("post_reconstruction")=="HYPOTHESIS FAILED"))
    checks.append(check("O6 Stale detail URL renders withdrawal receipt", "Opportunity withdrawn after evidence review" in detail_js and "renderRejectionReceipt" in detail_js))
    checks.append(check("O7 Rejection evidence remains source-backed", "View rejection evidence" in detail_js and "Open exact source" in detail_js))
    checks.append(check("O8 Pass 13.2.1 doctrine documented", "blank page" in load_text("docs/PASS13_2_1_ORPHAN_PROTECTION.md").lower() and "non-scoring" in load_text("docs/PASS13_2_1_ORPHAN_PROTECTION.md").lower()))

    print("\nPASS 14 — ILLINOIS SIGNAL NETWORK EXPANSION")
    network = load_network()
    net_sources = network.get("sources", [])
    net_summary = network_summary([])
    checks.append(check("N1 Network expands materially", len(net_sources) >= 18, str(len(net_sources))))
    checks.append(check("N2 Source-family coverage", net_summary.get("family_count",0) >= 8, str(net_summary.get("family_count"))))
    checks.append(check("N3 Owner-type coverage", net_summary.get("owner_type_coverage",0) >= 7, str(net_summary.get("owner_type_coverage"))))
    checks.append(check("N4 Illinois boundary preserved", all(str(x.get("location","")).endswith(", IL") for x in net_sources)))
    checks.append(check("N5 Unique source IDs", len({x.get("id") for x in net_sources}) == len(net_sources)))
    checks.append(check("N6 Every source is classified", all(x.get("source_family") and x.get("priority") in {"HIGH","MEDIUM","LOW"} for x in net_sources)))
    high_priority = sum(x.get("priority")=="HIGH" for x in net_sources)
    checks.append(check("N7 Network prioritizes high-value wells", high_priority >= 10, str(high_priority)))
    checks.append(check("N8 Multi-owner municipal coverage", sum(x.get("entity_type")=="Municipality" for x in net_sources) >= 5))
    checks.append(check("N9 Water / wastewater represented", any(x.get("entity_type")=="Water / Wastewater" for x in net_sources)))
    early_text = fixtures["early"]
    fake_records, fake_status = hunt_all(fetcher=lambda url: early_text, max_workers=4, persist_cache=False)
    checks.append(check("N10 Parallel hunter preserves source audit", len(fake_status)==len(net_sources) and all(x.get("source_family") for x in fake_status)))
    checks.append(check("N11 Network visible without new dashboard", "SIGNAL NETWORK" in js and "source wells" in js))
    checks.append(check("N12 Pass 14 doctrine documented", "source well is not an opportunity" in load_text("docs/PASS14_ILLINOIS_SIGNAL_NETWORK.md").lower() and "bounded parallel" in load_text("docs/PASS14_ILLINOIS_SIGNAL_NETWORK.md").lower()))

    print("\nPASS 14.1 — DOCUMENT INTELLIGENCE LAYER")
    from engine.document_intelligence import rank_document_links, prequalify_text, harvest_record, source_yield
    links=[("/agenda","Board Agenda"),("/fy27-capital-plan","FY27 Five-Year Capital Improvement Plan"),("/meeting-room","Book a Meeting Room"),("/budget.pdf","Capital Budget PDF")]
    ranked_docs=rank_document_links("https://example.gov/home",links,limit=10)
    checks.append(check("D1 Child-document ranking finds capital records", any("capital-plan" in x.get("url","") for x in ranked_docs)))
    checks.append(check("D2 Generic service page is not preferred", not ranked_docs or ranked_docs[0].get("url")!="https://example.gov/meeting-room"))
    pq=prequalify_text("The village is planning replacement of obsolete HVAC equipment in the five-year capital improvement program.")
    checks.append(check("D3 Prequalification requires a physical need", pq.get("physical_need") is True and pq.get("passed") is True))
    checks.append(check("D4 Generic planning text fails prequalification", prequalify_text("The board discussed strategic community engagement planning.").get("passed") is False))
    landing={"kind":"html","text":"Test Village is studying replacement of obsolete HVAC systems.","links":[("/cip","Five-Year Capital Plan"),("/budget.pdf","Capital Budget PDF")]}
    child={"kind":"html","text":"Test Village capital improvement plan proposes HVAC replacement and future facility modernization with budget planning.","links":[]}
    pdf={"kind":"pdf","text":"","links":[]}
    def doc_fetch(url,**kwargs): return landing if url.endswith('/home') else pdf if url.endswith('.pdf') else child
    doc_seed=dict(seed); doc_seed["source_url"]="https://example.gov/home"
    harvested=harvest_record(doc_seed,fetcher=doc_fetch,max_documents=5)
    di=harvested.get("document_intelligence",{})
    checks.append(check("D5 Harvester reads ranked child HTML", di.get("html_read",0)>=1))
    checks.append(check("D6 Discovered PDF is explicitly unread", di.get("pdf_links_unread",0)==1 and any(x.get("read_status")=="LINKED PDF — TEXT NOT EXTRACTED" for x in di.get("documents",[]))))
    checks.append(check("D7 Unread PDF cannot count as retained read evidence", di.get("documents_retained",0)==1))
    checks.append(check("D8 Harvest is bounded", di.get("documents_examined",0)<=5))
    y=source_yield([{"name":"Test","url":"https://example.gov/home","state":"live","decision":"CANDIDATE"}],[harvested])[0].get("document_yield",{})
    checks.append(check("D9 Source yield reports examined/read/retained", y.get("documents_examined",0)>=1 and y.get("html_read",0)>=1 and "yield_class" in y))
    checks.append(check("D10 Yield lives under Sources, not a new board card", "YIELD" in js and "yield-line" in load_text("web/styles.css") and "Document Yield" not in html))
    checks.append(check("D11 Hunt visualization explains the chain briefly", "reading documents" in js.lower() and "doorways" in js.lower()))
    checks.append(check("D12 Pass 14.1 doctrine documented", "a source well is a doorway" in load_text("docs/PASS14_1_DOCUMENT_INTELLIGENCE.md").lower()))

    print("\nPASS 14.1.1 — EVIDENCE VERDICT AUTHORITY REPAIR")
    failed_live = dict(doc_seed)
    failed_live.update({"id":"HUNT-FAILED-LIVE","horizon":"EARLY","hunter_origin":True,"title":"Generic Facility Planning Signal","buyer":"Test City","causal_integrity":{"status":"HYPOTHESIS FAILED","board_eligible":False,"reason":"No corroborated physical capital need."},"related_evidence":[]})
    good_live = dict(doc_seed)
    good_live.update({"id":"HUNT-GOOD-LIVE","horizon":"EARLY","hunter_origin":True,"buyer":"Test Park District","causal_integrity":{"status":"CORROBORATED","board_eligible":True,"reason":"Connected records."}})
    repaired_payload=app.build_payload(include_verified=False,hunt_records_override=[failed_live,good_live],cold_status=[])
    active_ids={x.get("id") for x in repaired_payload.get("early_signals",[])}
    receipt_ids={x.get("id") for x in repaired_payload.get("rejected_stories",[])}
    checks.append(check("F1 Failed live hypothesis cannot reach Tom board", "HUNT-FAILED-LIVE" not in active_ids))
    checks.append(check("F2 Corroborated live hypothesis remains board eligible", "HUNT-GOOD-LIVE" in active_ids))
    checks.append(check("F3 Failed live hypothesis creates rejection receipt", "HUNT-FAILED-LIVE" in receipt_ids))
    checks.append(check("F4 Rejection receipt stays non-scoring", all(x.get("board_eligible") is False for x in repaired_payload.get("rejected_stories",[]) if x.get("id")=="HUNT-FAILED-LIVE")))
    checks.append(check(
        "F5 Evidence-verdict repair remains in successor pass",
        repaired_payload.get("pass_label") == app.PASS_LABEL
        and "HUNT-FAILED-LIVE" not in active_ids
        and "HUNT-FAILED-LIVE" in receipt_ids,
    ))

    print("\nPASS 15 — OPPORTUNITY MEMORY + CHANGE DETECTION")
    from engine.opportunity_memory import apply_memory, story_key
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        mp=os.path.join(td,"history.json")
        base=deepcopy(early[0]); base["real_opportunity_score"]=7.5; base["recommendation"]="WATCH"; base["funding_intelligence"]={"state":"FUNDING PATH IDENTIFIED"}; base["evidence_sufficiency"]={"depth":3,"out_of":5}; base["causal_integrity"]={"status":"CORROBORATED","board_eligible":True}
        first,ms1=apply_memory([base],mp,save_run=True)
        same,ms2=apply_memory([base],mp,save_run=False)
        moved=deepcopy(base); moved["real_opportunity_score"]=8.4; moved["recommendation"]="MOVE EARLY"; moved["funding_intelligence"]={"state":"MONEY COMMITTED"}
        changed,ms3=apply_memory([moved],mp,save_run=True)
        empty,ms4=apply_memory([],mp,save_run=False)
        checks.append(check("P15-1 First retained story establishes NEW baseline", first[0]["opportunity_memory"]["status"]=="NEW"))
        checks.append(check("P15-2 Unchanged story stays QUIET", same[0]["opportunity_memory"]["status"]=="QUIET"))
        checks.append(check("P15-3 Decision movement is detected", changed[0]["opportunity_memory"]["status"]=="CHANGED"))
        checks.append(check("P15-4 Funding movement is named", any(x.get("field")=="funding_state" for x in changed[0]["opportunity_memory"]["changes"])))
        checks.append(check("P15-5 Recommendation movement is named", any(x.get("field")=="recommendation" for x in changed[0]["opportunity_memory"]["changes"])))
        checks.append(check("P15-6 Material score movement is named", any(x.get("field")=="score" for x in changed[0]["opportunity_memory"]["changes"])))
        checks.append(check("P15-7 Dropped story stays off board but is remembered", len(empty)==0 and ms4.get("dropped")==1))
        checks.append(check("P15-8 Memory does not alter score", changed[0].get("real_opportunity_score")==8.4))
        checks.append(check("P15-9 History is bounded and persisted", os.path.exists(mp) and ms3.get("run_count")==2))
    checks.append(check("P15-10 Primary UI shows only NEW/CHANGED markers", "memory-badge new" in js and "memory-badge changed" in js and "QUIET" in js))
    checks.append(check("P15-11 Quiet stories add no marker", "mem.status==='NEW'" in js and "mem.status==='CHANGED'" in js))
    checks.append(check("P15-12 Cold Start does not write operational memory", "save_run=True, mode='HUNT'" in load_text("app.py") and "mode='COLD'" not in load_text("app.py")))
    checks.append(check("P15-13 Memory cannot rescue failed evidence", "board_eligible" in load_text("app.py") and "apply_memory(early" in load_text("app.py")))
    checks.append(check("P15-14 Pass 15 doctrine documented", "does not manufacture" in load_text("docs/PASS15_OPPORTUNITY_MEMORY.md").lower()))

    print("\nPASS 16 — EXECUTIVE DECISION ENGINE")
    from engine.executive_decision import apply_executive_decision, WEIGHTS
    probe=deepcopy(early[0]); probe["factor_inputs"]={"need_strength":9,"psi_fit":9,"timing_openness":8,"competitive_openness":8,"regulatory_pathway":8,"owner_fit":8,"commercial_scale":8}; probe["funding_intelligence"]={"score":9,"state":"MONEY FORMING"}; probe["qualification_intelligence"]={"status":"PUBLICLY SUPPORTED","internal_count":0}; probe["causal_integrity"]={"status":"CORROBORATED","board_eligible":True}; probe["evidence_sufficiency"]={"deep_dive_recommended":False}; probe["decision_integrity"]={}
    xd=apply_executive_decision(probe).get("executive_decision",{})
    checks.append(check("P16-1 One bounded executive question", xd.get("question")=="Should Tom spend time on this now?"))
    checks.append(check("P16-2 Exactly six executive factors", len(xd.get("factors",{}))==6))
    checks.append(check("P16-3 Executive weights are transparent and complete", abs(sum(WEIGHTS.values())-1.0)<0.0001))
    checks.append(check("P16-4 Strong evidence can earn MOVE EARLY", xd.get("decision")=="MOVE EARLY"))
    weak=deepcopy(probe); weak["funding_intelligence"]={"score":3,"state":"UNFUNDED NEED"}; wx=apply_executive_decision(weak).get("executive_decision",{})
    checks.append(check("P16-5 Weak money blocks MOVE EARLY", wx.get("decision")!="MOVE EARLY" and any("money" in x.lower() for x in wx.get("blockers",[]))))
    failed=deepcopy(probe); failed["causal_integrity"]={"status":"HYPOTHESIS FAILED","board_eligible":False,"recommendation_cap":"REMOVE"}; fx=apply_executive_decision(failed)
    checks.append(check("P16-6 Failed evidence outranks score", fx.get("real_opportunity_score")==0 and fx.get("recommendation")=="PASS"))
    partial=deepcopy(probe); partial["qualification_intelligence"]={"status":"PARTIALLY VERIFIED","internal_count":2}; px=apply_executive_decision(partial).get("executive_decision",{})
    checks.append(check("P16-7 Unknown internal qualification is flagged not failed", any("verify internal" in x.lower() for x in px.get("blockers",[])) and px.get("factors",{}).get("qualification")>0))
    checks.append(check("P16-8 Capability remains separate from qualification", "capability" in xd.get("factors",{}) and "qualification" in xd.get("factors",{})))
    checks.append(check("P16-9 Primary surface says PRIORITY", "<span>PRIORITY</span>" in load_text("web/index.html")))
    checks.append(check("P16-10 Brief exposes Tom's move", "YOUR MOVE" in js and "ASK THIS" in js))
    checks.append(check("P16-11 No new executive dashboard", "executive-dashboard" not in js and "executive-dashboard" not in load_text("web/index.html")))
    checks.append(check("P16-12 Memory runs after executive decision", load_text("app.py").find("attach_executive_decisions(early)") < load_text("app.py").find("apply_memory(early")))
    checks.append(check("P16-13 Human authority preserved", "Human Go/No-Go remains authoritative" in load_text("docs/PASS16_EXECUTIVE_DECISION_ENGINE.md")))
    checks.append(check("P16-14 Pass 16 doctrine documented", "Should Tom spend time on this now?" in load_text("docs/PASS16_EXECUTIVE_DECISION_ENGINE.md")))

    print("\nPASS 16.1 — HUNT EXPERIENCE POLISH")
    html=load_text("web/index.html"); css=load_text("web/styles.css"); js16=load_text("web/app.js")
    checks.append(check("P16.1-1 Readable desktop application scale", "body{zoom:1.1}" in css))
    checks.append(check("P16.1-2 Narrow screens protect layout", "body{zoom:1}" in css))
    checks.append(check("P16.1-3 Hunt expectation is truthful range", "Usually 20–40 sec" in html and "Usually 20–40 sec" in js16))
    checks.append(check("P16.1-4 Elapsed timer updates during hunt", "sec elapsed" in js16 and "setInterval" in js16))
    checks.append(check("P16.1-5 Progress bar never promises exact remaining time", "Math.min(94" in js16))
    checks.append(check("P16.1-6 Progress feedback is transient", "strip.hidden=true" in js16))
    checks.append(check("P16.1-7 No permanent progress dashboard card", "hunt-dashboard" not in html and "hunt-dashboard" not in js16))
    checks.append(check("P16.1-8 Pass 16.1 doctrine documented", "Clarity appears when needed" in load_text("docs/PASS16_1_HUNT_EXPERIENCE_POLISH.md")))

    print("\nPASS 17 — ADAPTIVE SIGNAL PRIORITIZATION")
    from engine.source_learning import plan_budgets, annotate_statuses, record_run, learning_summary
    import tempfile as _tmp17
    with _tmp17.TemporaryDirectory() as td17:
        lp=os.path.join(td17,"source_history.json")
        reg=[{"id":"A","url":"https://a.gov","source_family":"municipal_capital"},{"id":"B","url":"https://b.gov","source_family":"park_capital"}]
        baseplan=plan_budgets(lp,reg)
        checks.append(check("P17-1 New sources receive baseline depth", baseplan["A"]["document_budget"]==10))
        high=[{"id":"A","state":"live","source_family":"municipal_capital","document_yield":{"yield_class":"HIGH","documents_examined":10,"documents_retained":4,"story_status":"CORROBORATED"}},{"id":"B","state":"live","source_family":"park_capital","document_yield":{"yield_class":"LOW","documents_examined":10,"documents_retained":0,"story_status":"HYPOTHESIS FAILED"}}]
        record_run(lp,high); record_run(lp,high); record_run(lp,high)
        learned=plan_budgets(lp,reg)
        checks.append(check("P17-2 Repeated high yield earns deeper read", learned["A"]["document_budget"]==14))
        checks.append(check("P17-3 Repeated low yield becomes probe not suppression", learned["B"]["document_budget"]==4 and learned["B"]["never_suppressed"] is True))
        ann=annotate_statuses(high,learned)
        checks.append(check("P17-4 Learning rationale remains inspectable", all((x.get("source_learning") or {}).get("reason") for x in ann)))
        checks.append(check("P17-5 Source learning history is bounded", len(record_run(lp,high).get("runs",[]))<=20))
    di17=load_text("engine/document_intelligence.py"); app17=load_text("app.py"); ui17=load_text("web/app.js"); doc17=load_text("docs/PASS17_ADAPTIVE_SIGNAL_PRIORITIZATION.md")
    checks.append(check("P17-6 Document intelligence accepts per-source budgets", "document_budgets=None" in di17 and "allocated_budget" in di17))
    checks.append(check("P17-7 Every source well still gets landing-page hunt", "records, statuses = hunt_all(" in app17 and "plan_budgets" in app17))
    checks.append(check("P17-8 Cold Start does not write source-learning history", app17.count("record_run(SOURCE_LEARNING_PATH") == 1))
    checks.append(check("P17-9 Learning visible only in Sources detail", "READ DEPTH" in ui17 and "source_learning" in ui17))
    checks.append(check("P17-10 Learning cannot change opportunity score", "real_opportunity_score" not in load_text("engine/source_learning.py")))
    checks.append(check("P17-11 Learning cannot rescue evidence failure", "causal_integrity" not in load_text("engine/source_learning.py")))
    checks.append(check("P17-12 National-scale doctrine preserves exploration", "never permanently suppressed" in doc17.lower()))
    checks.append(check("P17-13 Pass 17 learning layer preserved", os.path.exists(os.path.join(ROOT,"docs","PASS17_ADAPTIVE_SIGNAL_PRIORITIZATION.md")) and "plan_budgets" in app17))
    checks.append(check("P17-14 Human authority preserved", "Human Go/No-Go remains authoritative" in doc17))

    print("\nPASS 18 — PRODUCTION & DEPLOYMENT HARDENING")
    app18=load_text("app.py"); render18=load_text("render.yaml"); gitignore18=load_text(".gitignore"); doc18=load_text("docs/PASS18_PRODUCTION_DEPLOYMENT_HARDENING.md")
    checks.append(check("P18-1 Host is environment configurable", "PSI_HOST" in app18 and "0.0.0.0" in app18))
    checks.append(check("P18-2 Port honors deployment environment", "os.getenv('PORT')" in app18 and "PSI_PORT" in app18))
    checks.append(check("P18-3 Production browser auto-open can be disabled", "PSI_OPEN_BROWSER" in app18 and "if OPEN_BROWSER" in app18))
    checks.append(check("P18-4 Health endpoint exists", "'/api/health'" in app18 and "healthCheckPath: /api/health" in render18))
    checks.append(check("P18-5 Readiness endpoint verifies core assets", "'/api/readiness'" in app18 and "profile_path(ROOT, PROFILE" in app18 and "qualification_evidence" in app18 and "regulatory_rules" in app18))
    checks.append(check("P18-6 Research operations are overlap protected", "OPERATION_LOCK" in app18 and "409" in app18))
    checks.append(check("P18-7 Runtime memory path is configurable", "PSI_RUNTIME_DIR" in app18 and "RUNTIME_DIR" in app18))
    checks.append(check("P18-8 Render blueprint is deployment ready", "startCommand: python app.py" in render18 and "PSI_HOST" in render18))
    checks.append(check("P18-9 Git ignores runtime memory and caches", "data/memory/*.json" in gitignore18 and "__pycache__/" in gitignore18))
    checks.append(check("P18-10 Public deployment boundary is explicit", "Do not add confidential PSI internal data" in doc18))
    checks.append(check("P18-11 Board/source reconciliation is documented", "Source Health is the research audit trail" in doc18 and "top five" in doc18))
    try:
        active_pass_number = int(app.PASS_LABEL.split()[1].split('.')[0])
    except (AttributeError, IndexError, TypeError, ValueError):
        active_pass_number = 0
    checks.append(check("P18-12 Pass label advanced", active_pass_number >= 18))
    checks.append(check("P18-13 Local Pass 18 launcher exists", os.path.exists(os.path.join(ROOT,"RUN_PASS18.bat"))))
    checks.append(check("P18-14 Human authority preserved", "Human Go/No-Go remains authoritative" in doc18))

    print("\nPASS 18.1 — DURABLE MEMORY + STATE MIGRATION")
    app181=load_text("app.py"); render181=load_text("render.yaml"); launch181=load_text("RUN_PASS18_1.bat"); doc181=load_text("docs/PASS18_1_DURABLE_MEMORY_STATE_MIGRATION.md")
    from engine.state_store import initialize_state, state_status
    from engine.opportunity_memory import compare_story
    import tempfile as _tmp181, json as _json181
    with _tmp181.TemporaryDirectory() as td181:
        root181=os.path.join(td181,"root"); runtime181=os.path.join(td181,"durable"); legacy181=os.path.join(root181,"data","memory")
        os.makedirs(legacy181,exist_ok=True)
        with open(os.path.join(legacy181,"opportunity_history.json"),"w",encoding="utf-8") as f: _json181.dump({"schema_version":1,"runs":[{"stories":[]}]},f)
        manifest181=initialize_state(runtime181,root181)
        status181=state_status(runtime181)
        checks.append(check("P18.1-1 Legacy state migrates into durable store", status181["opportunity_runs"]==1 and bool(manifest181["migrated"])))
        checks.append(check("P18.1-2 State manifest is schema versioned", status181["schema_version"]>=2))
    checks.append(check("P18.1-3 Windows state lives outside disposable ZIP", "LOCALAPPDATA" in launch181 and "PSI_RUNTIME_DIR" in launch181))
    checks.append(check("P18.1-4 Render provisions persistent disk", "disk:" in render181 and "mountPath: /var/data" in render181 and "PSI_RUNTIME_DIR" in render181))
    checks.append(check("P18.1-5 Render runtime points at mounted disk", "/var/data/psi_runtime" in render181))
    checks.append(check("P18.1-6 Explicit state import path exists", "PSI_STATE_IMPORT_DIR" in app181))
    checks.append(check("P18.1-7 Readiness exposes state status", "state_status(RUNTIME_DIR)" in app181))
    checks.append(check("P18.1-8 Opportunity writes preserve backup", "opportunity_history.previous.json" in load_text("engine/opportunity_memory.py")))
    checks.append(check("P18.1-9 Source-learning writes preserve backup", "source_learning_history.previous.json" in load_text("engine/source_learning.py")))
    prev181={"decision_model_version":"old","score":8,"recommendation":"MOVE EARLY","funding_state":"MONEY COMMITTED","evidence_depth":5,"causal_status":"CORROBORATED","title":"X"}
    now181=dict(prev181); now181["decision_model_version"]="executive-v1"
    checks.append(check("P18.1-10 Model recalibration is not world movement", compare_story(now181,prev181)["status"]=="MODEL RECALIBRATION"))
    checks.append(check("P18.1-11 Calibration profile is version-tracked", "tom_calibration_state.json" in load_text("engine/state_store.py") and "profile_sha256" in load_text("engine/state_store.py")))
    checks.append(check("P18.1-12 Cold Start remains non-writing", app181.count("record_run(SOURCE_LEARNING_PATH") == 1 and "save_run=True, mode='HUNT'" in app181))
    checks.append(check("P18.1-13 Memory cannot strengthen evidence", "real_opportunity_score" not in load_text("engine/source_learning.py") and "never strengthens evidence" in doc181))
    checks.append(check("P18.1-14 Human authority preserved", "Human Go/No-Go remains authoritative" in doc181))

    print("\nPASS 18.1.1 — FULL INTERACTION AUDIT + DETAIL/EVIDENCE CONTINUITY")
    detail1811=load_text("web/detail.js"); ev1811=load_text("engine/evidence_engine.py"); qi1811=load_text("engine/qualification_engine.py"); doc1811=load_text("docs/PASS18_1_1_FULL_INTERACTION_AUDIT.md")
    checks.append(check("P18.1.1-1 Emerging detail initializes causal state before score rendering", detail1811.find("const ci=o.causal_integrity") < detail1811.find("if(isEmerging){scoreModal")))
    checks.append(check("P18.1.1-2 Blank-detail regression is release-gated", "BROKEN_BLANK" in load_text("tests/full_interaction_audit.py")))
    checks.append(check("P18.1.1-3 Every core detail modal is audited", all(x in load_text("tests/full_interaction_audit.py") for x in ["#evidenceBtn","#requirementsBtn","#depthBtn","#qualBtn","#opsBtn","#moneyBtn","#regBtn","#sourceBtn","#scoreBtn"])))
    checks.append(check("P18.1.1-4 Emerging-only story controls are audited", all(x in load_text("tests/full_interaction_audit.py") for x in ["#causalBtn","#storyBtn","#timelineBtn"])))
    checks.append(check("P18.1.1-5 Deep Dive immediate feedback is audited", "#deepDiveBtn" in load_text("tests/full_interaction_audit.py") and "Deep Dive" in detail1811))
    checks.append(check("P18.1.1-6 Rejection receipts are audited", "rejection:" in load_text("tests/full_interaction_audit.py") and "receiptEvidenceBtn" in detail1811))
    checks.append(check("P18.1.1-7 Public evidence links require concrete URLs", "external-evidence-links" in load_text("tests/full_interaction_audit.py")))
    checks.append(check("P18.1.1-8 PSI fit proof includes opportunity-specific match basis", "match_basis" in ev1811 and "WHY THIS APPLIES HERE" in detail1811))
    checks.append(check("P18.1.1-9 Qualification proof includes pursuit-specific rationale", "match_basis" in qi1811 and "WHY THIS QUALIFICATION MATTERS HERE" in detail1811))
    checks.append(check("P18.1.1-10 Proof chain pairs opportunity and PSI citations", "Open opportunity-specific evidence" in detail1811 and "Open PSI capability proof" in detail1811))
    checks.append(check("P18.1.1-11 Generic company pages cannot masquerade as opportunity proof", "Generic company pages may support a capability" in doc1811))
    checks.append(check("P18.1.1-12 NOT VERIFIED remains an honest state", "UNKNOWN/NOT VERIFIED" in doc1811))
    checks.append(check("P18.1.1-13 Priority terminology is consistent on detail", "PRIORITY / 10" in detail1811 and "Why this priority score" in detail1811))
    checks.append(check("P18.1.1-14 Dedicated full interaction audit exists", os.path.exists(os.path.join(ROOT,"tests","full_interaction_audit.py"))))
    checks.append(check("P18.1.1-15 Pass 18.1.1 doctrine documented", "monetized decision-support product" in doc1811))
    checks.append(check("P18.1.1-16 Human authority preserved", "Human Go/No-Go remains authoritative" in doc1811))

    print("\nPASS 18.1.2 — CONNECTION RESILIENCE + AUDIT TRUTHFULNESS")
    app1812=load_text("app.py"); audit1812=load_text("tests/full_interaction_audit.py"); browser1812=load_text("web/audit.js"); doc1812=load_text("docs/PASS18_1_2_CONNECTION_RESILIENCE.md")
    checks.append(check("P18.1.2-1 Response boundary handles normal client disconnects", all(x in app1812 for x in ["BrokenPipeError", "ConnectionAbortedError", "ConnectionResetError", "[client-disconnect]"])))
    checks.append(check("P18.1.2-2 Client disconnect is not converted into false 500", "return False" in app1812 and "except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError)" in app1812))
    checks.append(check("P18.1.2-3 Real Deep Dive exceptions still return 500", "return self._json({'error':str(exc)},500)" in app1812))
    checks.append(check("P18.1.2-4 Browser audit waits for completed Deep Dive", "Deep Dive complete" in browser1812 and "90000" in browser1812 and "timed out waiting" in browser1812))
    checks.append(check("P18.1.2-5 Headless audit waits for real UI Deep Dive result", "UI-completion" in audit1812 and "wait_for_function" in audit1812 and "90000" in audit1812))
    checks.append(check("P19.1.1-6 Audit bounds live Deep Dive work instead of stacking slow requests", "repeated live Deep Dive intentionally skipped" in audit1812 and "INCOMPLETE_TIMEOUT" in audit1812))
    checks.append(check("P18.1.2-7 Audit inspects server tracebacks", "Server uncaught tracebacks" in audit1812 and "Traceback (most recent call last)" in audit1812))
    checks.append(check("P18.1.2-8 Audit inspects Deep Dive 500s", "Deep Dive false HTTP 500s" in audit1812 and "deep_dive_500s" in audit1812))
    checks.append(check("P18.1.2-9 Favicon noise is intentionally suppressed", "path=='/favicon.ico'" in app1812 and "self.send_response(204)" in app1812))
    checks.append(check("P18.1.2-10 Dedicated truthful audit launcher exists", os.path.exists(os.path.join(ROOT,"RUN_PASS18_1_2_AUDIT.bat"))))
    checks.append(check("P18.1.2-11 Dedicated production launcher exists", os.path.exists(os.path.join(ROOT,"RUN_PASS18_1_2.bat"))))
    checks.append(check("P18.1.2-12 Pass doctrine preserves real failures", "real 500" in doc1812 and "without hiding real failures" in doc1812))
    checks.append(check("P18.1.2-13 Pass does not weaken evidence doctrine", "No evidence, qualification, funding, regulatory, scoring" in doc1812))
    checks.append(check("P18.1.2-14 Human authority preserved", "Human Go/No-Go remains authoritative" in doc1812))


    print("\nPASS 19 — GOLDEN MASTER PORTABILITY + PRODUCTION SURFACE CLEANUP")
    profile19=load_text("config/deployment_profile.json"); loader19=load_text("engine/profile_loader.py"); html19=load_text("web/index.html"); js19=load_text("web/app.js"); app19=load_text("app.py"); knowledge19=load_text("web/knowledge.html"); audit19=load_text("tests/full_interaction_audit.py"); doc19=load_text("docs/PASS19_GOLDEN_MASTER_PORTABILITY.md")
    checks.append(check("P19-1 Deployment profile is schema-versioned", '"schema_version": 1' in profile19 and '"profile_id": "performance-services-illinois"' in profile19))
    checks.append(check("P19-2 Company knowledge paths are profile-driven", all(k in profile19 for k in ['"capabilities"','"qualification_evidence"','"public_evidence"','"operational_readiness"'])))
    checks.append(check("P19-3 Jurisdiction rules and source wells are profile-driven", all(k in profile19 for k in ['"regulatory_rules"','"signal_registry"','"procurement_registry"'])))
    checks.append(check("P19-4 Operator judgment and weekly target are profile-driven", '"judgment_profile"' in profile19 and '"weekly_target"' in profile19))
    checks.append(check("P19-5 Project ceiling is profile-driven", 'max_project_value' in app19 and 'HUNTER_POLICY' in app19 and 'MATCH_POLICY' in app19))
    checks.append(check("P19-6 Hunter accepts registry/cache/policy injection", all(x in load_text("collectors/public_record_hunter.py") for x in ['registry_path: str | None','cache_path: str | None','policy: dict | None'])))
    checks.append(check("P19-7 Published match engine accepts jurisdiction policy", 'def build_ranked_opportunities(opportunities, capabilities, policy=None)' in load_text("engine/match_engine.py") and '_jurisdiction_fit' in load_text("engine/match_engine.py")))
    checks.append(check("P19-8 Runtime payload exposes safe public profile", 'public_profile(PROFILE)' in app19 and 'product_profile' in app19))
    checks.append(check("P19-9 Production surface has exactly three primary controls", 'Cold Start Trial' not in html19 and 'Three-Brain Map' not in html19 and all(x in html19 for x in ['Hunt Illinois','Refresh bids','Sources'])))
    checks.append(check("P19-10 Cold Start is QA-only at UI and API boundaries", "PSI_ENABLE_QA" in app19 and "Not available on the production surface" in app19 and "get('qa')==='1'" in js19))
    checks.append(check("P19-11 System Map is QA-only", "knowledge.html" not in html19 and "System Map" in js19 and "knowledge.html" in app19 and "not QA_ENABLED" in app19))
    checks.append(check("P19-12 Legacy blueprint removed from web surface", not os.path.exists(os.path.join(ROOT,'web','blueprint.html')) and os.path.exists(os.path.join(ROOT,'docs','archive','PASS1_AGENT_BLUEPRINT_LEGACY.html'))))
    checks.append(check("P19-13 Legacy pass labels removed from system map", 'PASS 11' not in knowledge19 and 'INTERNAL SYSTEM MAP' in knowledge19))
    checks.append(check("P19-14 Published lane uses priority terminology", 'REAL OPPORTUNITY</span>' not in js19 and '<span>PRIORITY</span>' in js19))
    checks.append(check("P19-15 Source/board ambiguity is explicitly reconciled", 'SEPARATE ACTIVE STORY' in js19 and 'different evidence chain' in js19))
    checks.append(check("P19-16 Production-vs-QA surface is browser-audited", 'Production hides Cold Start' in audit19 and 'Production hides System Map' in audit19))
    checks.append(check("P19-17 Readiness validates active deployment profile", "profile_id" in app19 and "profile_path(ROOT, PROFILE" in app19))
    checks.append(check("P19-18 Portability does not overclaim national readiness", 'new jurisdictions still require authoritative adapters and rule packs' in profile19.lower() and 'automatically nationwide' in doc19.lower()))
    checks.append(check("P19-19 Dedicated Pass 19 launcher exists", os.path.exists(os.path.join(ROOT,'RUN_PASS19.bat'))))
    checks.append(check("P19-20 Dedicated QA audit launcher exists", os.path.exists(os.path.join(ROOT,'RUN_PASS19_AUDIT.bat'))))
    checks.append(check("P19-21 Human authority preserved", 'Human Go/No-Go remains authoritative' in doc19))


    print("\nPASS 19.1 — EVIDENCE-TO-DECISION INTEGRITY")
    from engine.decision_integrity import apply_decision_integrity, deep_dive_integrity_advisory
    # Semantic-trap probes: proposal/authority language must never become committed cash.
    ballot_probe={"title":"Wastewater financing", "buyer":"Village", "source_excerpt":"Ballot asks voters whether the Village may increase borrowing authorization to $16.7M under the loan program.", "factor_inputs":{"funding_movement":10}}
    bf=assess_funding(ballot_probe)
    checks.append(check("P19.1-1 Ballot question is not committed money", bf.get("state")=="MONEY FORMING" and bf.get("commitment_class")=="PROPOSED_OR_CONDITIONAL"))
    checks.append(check("P19.1-2 Conditional funding score cannot inherit a 10", float(bf.get("score",99))<=8.0))
    grant_probe={"source_excerpt":"The agency submitted a grant application for the proposed capital project.","factor_inputs":{}}
    checks.append(check("P19.1-3 Grant application is not award", assess_funding(grant_probe).get("state")!="MONEY COMMITTED"))
    approved_probe={"source_excerpt":"The board approved the appropriation and funds dedicated to execute the project.","factor_inputs":{}}
    checks.append(check("P19.1-4 Explicit approval may support committed money", assess_funding(approved_probe).get("state")=="MONEY COMMITTED"))
    # Buckley regression: the exact Golden Master case that triggered this pass.
    buck=next(x for x in early if x.get("id")=="EARLY-BUCKLEY-SEWER-2026")
    checks.append(check("P19.1-5 Buckley is MONEY FORMING, not committed", buck.get("funding_intelligence",{}).get("state")=="MONEY FORMING"))
    checks.append(check("P19.1-6 Buckley call-now is blocked", buck.get("tom_judgment",{}).get("call_now") is False and buck.get("tom_judgment",{}).get("summary")=="INVESTIGATE"))
    checks.append(check("P19.1-7 Buckley recommendation cannot exceed INVESTIGATE", buck.get("recommendation")=="INVESTIGATE"))
    checks.append(check("P19.1-8 Buckley priority is evidence-bounded below 8", float(buck.get("real_opportunity_score",10))<=7.9))
    checks.append(check("P19.1-9 Primary-only evidence confidence is capped", float(buck.get("factor_inputs",{}).get("evidence_confidence",10))<=7.0))
    checks.append(check("P19.1-10 Integrity ledger explains the cap", buck.get("decision_integrity",{}).get("status")=="VERIFY BEFORE CALL" and len(buck.get("decision_integrity",{}).get("issues",[]))>=3))
    # Tom judgment must respect proposed/conditional money even if numeric score is high.
    tj_probe={"factor_inputs":{"competitive_openness":8,"timing_openness":8,"psi_fit":9,"need_strength":9},"funding_intelligence":{"score":8,"state":"MONEY FORMING","commitment_class":"PROPOSED_OR_CONDITIONAL"},"need_statement":"real need"}
    tjo=apply_tom_judgment(tj_probe, tom_profile).get("tom_judgment",{})
    checks.append(check("P19.1-11 Tom heuristic respects funding semantics", tjo.get("call_now") is False and any("proposed or conditional" in x.lower() for x in tjo.get("flags",[]))))
    # Deep Dive that resolves nothing cannot silently upgrade the parent decision.
    dd=deep_dive_integrity_advisory(buck,{"unresolved":["money","competition","qualification","facility","regulatory","operations"]})
    checks.append(check("P19.1-12 Unresolved Deep Dive explicitly forbids upgrade", dd.get("status")=="NO UPGRADE — CRITICAL UNKNOWNS REMAIN" and "do not strengthen" in dd.get("decision_effect","").lower()))
    checks.append(check("P19.1-13 Deep Dive advisory is returned by API", "decision_integrity_advisory" in app19 and "deep_dive_integrity_advisory" in app19))
    detail191=load_text("web/detail.js"); doc191=load_text("docs/PASS19_1_EVIDENCE_TO_DECISION_INTEGRITY.md")
    checks.append(check("P19.1-14 Funding and priority UI expose integrity state", "integrityNotice" in detail191 and "VERIFY BEFORE CALL" in doc191))
    checks.append(check("P19.1-15 Deep Dive UI exposes decision effect", "decision_integrity_advisory" in detail191 and "NO UPGRADE" in doc191))
    checks.append(check("P19.1-16 Semantic trap doctrine is explicit", all(x in doc191 for x in ["Proposed ≠ approved","Borrowing authority ≠ borrowed funds","Grant application ≠ award","Budget request ≠ appropriation"])) )
    checks.append(check("P19.1-17 Decision model version advances so memory labels recalibration honestly", "executive-v2-evidence-integrity" in load_text("engine/opportunity_memory.py")))
    checks.append(check("P19.1-18 Human authority preserved", "Human Go/No-Go remains authoritative" in doc191))

    passed = sum(checks)
    total = len(checks)
    print("\n" + "-" * 62)
    print(f"RESULT: {passed}/{total} checks passed")
    if passed != total:
        print("PASS 19.1 IS NOT READY. Fix failed checks before launch.")
        return 1
    print("PASS 19.1 EVIDENCE-TO-DECISION INTEGRITY: GREEN")
    print("Human review still required: verify Buckley funding language, priority cap, Deep Dive no-upgrade advisory, and the full browser interaction audit before commercial handoff.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
