import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from engine.bill_xray_lens import build_bill_growth_map, build_bill_xray_lens


checks = []


def ok(name, condition):
    checks.append((name, bool(condition)))
    print(("[PASS] " if condition else "[FAIL] ") + name)


record = {
    "id": "CURRENT-LAW-TEST",
    "buyer": "Test Municipality",
    "title": "Test municipal project",
    "recommendation": "INVESTIGATE",
    "source_url": "https://example.invalid/public-record",
    "regulatory_path": {"owner_type": "Municipality"},
    "opportunity_clock": {"level": 3, "maturity": "PROJECT FORMING", "horizon": "1-3 YEARS"},
    "funding_intelligence": {"state": "UNKNOWN"},
}

lens = build_bill_xray_lens(record, {})
record["bill_xray_lens"] = lens
growth = build_bill_growth_map([record])
regulatory = json.load(open(os.path.join(ROOT, "data", "regulatory", "sb1570_business_development_lens.json"), encoding="utf-8"))

ok("foundation act remains explicit", lens.get("foundation_source_url", "").endswith("103-0491"))
ok("current amendment is explicit", lens.get("current_law_source_url", "").endswith("104-0395"))
ok("current-law verification date is exposed", lens.get("current_law_as_of") == "2026-09-04")
ok("municipal one-response path is accurate", any(t.get("label") == "ONE-RESPONSE PHASE I PATH" and "best interest" in t.get("meaning", "") for t in lens.get("triggers", [])))
ok("amendment remains discretionary", "may" in lens.get("amendment_summary", "") and "best interest" in lens.get("amendment_summary", ""))
ok("amendment cannot inflate scoring", "score" not in lens and lens.get("decision_effect", "").startswith("CONTEXT / CONSTRAINT"))
ok("growth map carries both law sources", growth.get("foundation_source_url", "").endswith("103-0491") and growth.get("current_law_source_url", "").endswith("104-0395"))
ok("regulatory record is current-aware", regulatory.get("scope", {}).get("current_amendment") == "104-0395")
ok("one response requires owner decision verification", any(r.get("id") == "R8" and r.get("then") == "VERIFY_OWNER_BEST_INTEREST_DECISION_BEFORE_TREATING_PHASE_II_AS_AVAILABLE" for r in regulatory.get("hard_rules", [])))
ok("authorization still is not adoption", "AUTHORIZATION_NOT_ADOPTION" in regulatory.get("permanent_red_team", []))
ok("current release identity is active", "Pass 25.3 — Current-Law Amendment Awareness / Tom Release Candidate 4.3.7" in open(os.path.join(ROOT, "app.py"), encoding="utf-8").read())

failed = [name for name, passed in checks if not passed]
print(f"CURRENT-LAW AMENDMENT GATE: {len(checks) - len(failed)}/{len(checks)} PASS")
raise SystemExit(1 if failed else 0)
