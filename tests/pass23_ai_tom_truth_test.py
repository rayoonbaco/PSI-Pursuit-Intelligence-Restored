import json
import os
import sys
from copy import deepcopy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import app
from engine.decision_truth import apply_decision_truth_gate


def main():
    checks = []

    def ok(name, condition):
        checks.append((name, bool(condition)))

    fixture = "The capital improvement plan includes funding discussion for a proposed facility. The Village facilities committee discussed a future public works facility and authorized a space needs assessment."
    poisoned = [
        {"id": f"P{i}", "buyer": owner, "source_url": f"https://owner{i}.gov/plan", "source_excerpt": fixture,
         "hunter_origin": True, "horizon": "EARLY", "causal_integrity": {"board_eligible": True}}
        for i, owner in enumerate(("Village A", "Village B", "Village C"), 1)
    ]
    rejected = apply_decision_truth_gate(poisoned)
    ok("Cross-owner duplicate source text is rejected", all(not x["causal_integrity"]["board_eligible"] for x in rejected))
    ok("Contamination receipt is explicit", all(x["decision_truth"]["status"] == "SOURCE CONTAMINATION — REJECT" for x in rejected))

    unique = deepcopy(poisoned[0])
    unique["source_excerpt"] = "Village A's adopted facility report documents recurring boiler failures at its named civic center and requests a condition study."
    ok("Unique owner-specific hunter evidence survives the contamination gate", apply_decision_truth_gate([unique])[0]["causal_integrity"]["board_eligible"])

    payload = app.build_payload()
    early = payload["early_signals"]
    ok("Executive board contains five stories", len(early) == 5)
    ok("No generic fixture story reaches the board", all(x.get("title") != "Facility Planning / Modernization Signal" for x in early))
    excerpts = [" ".join((x.get("source_excerpt") or "").lower().split()) for x in early]
    ok("Top-five source excerpts are owner-specific", len(excerpts) == len(set(excerpts)))
    ok("Every story has an explicit integrity state", all((x.get("causal_integrity") or {}).get("status") not in {None, "NOT ASSESSED"} for x in early))
    ok("Verified seeds do not claim automatic corroboration", all((x.get("causal_integrity") or {}).get("status") == "VERIFIED PRIMARY RECORD" for x in early))
    ok("Every story reports traceable source breadth", all((x.get("evidence_sufficiency") or {}).get("source_count", 0) >= 1 for x in early))
    ok("Zero MOVE EARLY stories is allowed", all((x.get("decision_integrity") or {}).get("status") == "CLEAR" for x in early if x.get("recommendation") == "MOVE EARLY"))

    buckley = next(x for x in early if x["id"] == "EARLY-BUCKLEY-SEWER-2026")
    es = buckley["evidence_sufficiency"]
    clock = buckley["opportunity_clock"]
    bill = buckley["bill_xray_lens"]
    ok("Buckley money remains forming, not committed", buckley["funding_intelligence"]["state"] == "MONEY FORMING" and buckley["funding_intelligence"]["commitment_class"] == "PROPOSED_OR_CONDITIONAL")
    ok("Buckley remains investigate and verify-before-call", buckley["recommendation"] == "INVESTIGATE" and buckley["decision_integrity"]["status"] == "VERIFY BEFORE CALL")
    ok("Negative competitor search does not prove openness", not es["dimensions"]["competition"])
    ok("General legal authority does not prove a selected procurement path", not es["dimensions"]["procurement"])
    ok("Buckley clock states need plus funding without invented timing", clock["maturity"] == "NEED + FUNDING SIGNAL" and clock["horizon"] == "TIMING NOT ESTABLISHED")
    ok("Buckley is not called a golden window", not clock["golden_window"])
    ok("Buckley clock preserves planning and delivery unknowns", any("planning / timing" in x.lower() for x in clock["unknowns"]) and any("delivery choice" in x.lower() for x in clock["unknowns"]))
    ok("Bill X-Ray remains non-scoring context", bill["decision_effect"] == "CONTEXT / CONSTRAINT — never evidence substitution." and "non-scoring" in bill["evidence_rule"])
    ok("Bill X-Ray says what the Buckley record does not prove", "timing" in bill["field_meaning"].lower() and "execution money" in bill["field_meaning"].lower())

    app_js = open(os.path.join(ROOT, "web", "app.js"), encoding="utf-8").read()
    detail_js = open(os.path.join(ROOT, "web", "detail.js"), encoding="utf-8").read()
    smoke = open(os.path.join(ROOT, "tests", "tom_smoke_test.py"), encoding="utf-8").read()
    ok("Executive UI names visible public-record status and source count", "PUBLIC RECORD" in app_js and "source_count" in app_js)
    ok("Detail UI explains decision coverage", "Decision Coverage Gate" in detail_js and "SOURCE BREADTH" in detail_js)
    ok("Regression fixture cannot persist into the live cache", "persist_cache=False" in smoke)

    cache_path = os.path.join(ROOT, "data", "hunt_cache", "latest_hunt.json")
    if os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as cache_file:
            cache = json.load(cache_file)
        cache_records = cache.get("records") or []
        clean_cache = all(
            not str(item.get("id", "")).startswith(("TEST-", "FIXTURE-"))
            for item in cache_records
        )
    else:
        # A clean GitHub/Render ZIP intentionally excludes mutable runtime cache.
        clean_cache = True
    ok("Release cache is absent or contains no fixture-generated opportunities", clean_cache)

    for name, passed in checks:
        print(("[PASS] " if passed else "[FAIL] ") + name)
    passed = sum(value for _, value in checks)
    print(f"{passed}/{len(checks)} checks passed")
    raise SystemExit(0 if passed == len(checks) else 1)


if __name__ == "__main__":
    main()
