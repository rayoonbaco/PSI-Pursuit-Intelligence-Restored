import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import app


def main():
    checks = []

    def ok(name, condition):
        checks.append((name, bool(condition)))

    payload = app.build_payload()
    early = payload["early_signals"]
    metrics = payload["metrics"]

    ok("Pass 23.1 first-use discipline remains active in successor", payload["pass_label"] == "Pass 24.3.2 — Tom Carey Zero-Noise Surface / Tom Release Candidate 4.2.2")
    ok("Move Early metric matches board decisions", metrics["move_early"] == sum(x["recommendation"] == "MOVE EARLY" for x in early))
    ok("Investigate Now metric matches board decisions", metrics["investigate_now"] == sum(x["recommendation"] == "INVESTIGATE" for x in early))
    ok("Time-allocation metric uses explicit decisions", metrics["spend_time_now"] == metrics["move_early"] + metrics["investigate_now"])
    ok("Every expanded answer begins with its board decision", all((x["executive_decision"]["answer"]).startswith(x["recommendation"]) for x in early))

    buckley = next(x for x in early if x["id"] == "EARLY-BUCKLEY-SEWER-2026")
    ok("Buckley board and brief both say investigate", buckley["recommendation"] == "INVESTIGATE" and buckley["executive_decision"]["answer"].startswith("INVESTIGATE NOW"))
    ok("Buckley does not use a generic yes", not buckley["executive_decision"]["answer"].startswith("YES"))

    app_js = open(os.path.join(ROOT, "web", "app.js"), encoding="utf-8").read()
    ok("Header distinguishes Move Early from Investigate Now", "MOVE EARLY" in app_js and "INVESTIGATE NOW" in app_js)
    ok("Contradictory headline phrase is removed", "worth moving on now" not in app_js)
    ok("First-use network state says hunt not run", "Hunt not run yet" in app_js)
    ok("First-use network state does not render read zero-over-zero", "read ${esc(hm.live||0)}/${esc(hm.sources||0)}" in app_js and "Number(hm.sources||0)===0" in app_js)
    ok("Five-story executive limit remains intact", len(early) == 5)
    ok("Bill X-Ray remains non-scoring", all(not x.get("bill_xray_lens", {}).get("applicable") or "non-scoring" in x["bill_xray_lens"]["evidence_rule"] for x in early))

    for name, passed in checks:
        print(("[PASS] " if passed else "[FAIL] ") + name)
    passed = sum(value for _, value in checks)
    print(f"{passed}/{len(checks)} checks passed")
    raise SystemExit(0 if passed == len(checks) else 1)


if __name__ == "__main__":
    main()
