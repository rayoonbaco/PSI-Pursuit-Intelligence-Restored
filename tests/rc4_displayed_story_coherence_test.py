import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import app
from collectors.public_record_hunter import analyze_source
from engine.decision_truth import apply_decision_truth_gate, displayed_story_is_coherent


checks = []


def ok(name, condition):
    checks.append(bool(condition))
    print(f"[{'PASS' if condition else 'FAIL'}] {name}")


source = {
    "id": "HIGHLAND_PARK_TEST",
    "owner": "Park District of Highland Park",
    "entity_type": "Park District",
    "location": "Highland Park, IL",
    "source_type": "Board meeting minutes",
    "url": "https://example.gov/board-minutes",
}

mixed = (
    "Staff reviewed the terms and conditions of the Janet Bernstein Community Gardens donor agreement. "
    "The District is evaluating replacement of failed HVAC equipment and two obsolete boilers at the recreation center."
)
record = analyze_source(source, mixed)["record"]
ok("Generated title names the observed HVAC need", record["title"] == "HVAC / Mechanical Modernization Signal")
ok("Why now leads with the HVAC evidence", "hvac" in record["why_now"].lower() and "donor" not in record["why_now"].lower())
ok("Unrelated agenda sentence is not fused into the pursuit", "community gardens" not in record["source_excerpt"].lower())
ok("Semantic record declares display coherence", record["semantic_truth"].get("display_coherent") is True)

buried = (
    "Staff reviewed the terms and conditions of the Janet Bernstein Community Gardens donor agreement and several administrative matters; "
    "the facilities director then proposed replacement of failed HVAC equipment and obsolete boilers at the recreation center."
)
buried_record = analyze_source(source, buried)["record"]
ok("Buried physical need is moved into the visible evidence window", "hvac" in buried_record["why_now"].lower()[:120])

bad = dict(record)
bad["why_now"] = "Staff reviewed a community-garden donor agreement and unrelated administrative terms. " * 5 + record["why_now"]
bad["source_excerpt"] = bad["why_now"]
bad["need_statement"] = bad["why_now"]
ok("Mismatched executive story fails the coherence predicate", not displayed_story_is_coherent(bad))
rejected = apply_decision_truth_gate([bad])[0]
ok("Mismatched executive story is removed before scoring", rejected["causal_integrity"]["board_eligible"] is False)
ok("Mismatch rejection is explicit and auditable", rejected["decision_truth"]["status"] == "DISPLAYED STORY MISMATCH — REJECT")
ok("Coherent live story remains eligible", apply_decision_truth_gate([record])[0].get("causal_integrity", {}).get("board_eligible", True) is not False)

payload = app.build_payload()
ok("RC4.2.2 pass identity is active", payload.get("pass_label") == "Pass 24.3.2 — Tom Carey Zero-Noise Surface / Tom Release Candidate 4.2.2")

detail_js = open(os.path.join(ROOT, "web", "detail.js"), encoding="utf-8").read()
ok("Executive first read leads with supported facts", "What the record supports" in detail_js)
ok("Unknowns and guardrails are collapsed at the end", "<details class=\"evidence-tools\"><summary>Open unknowns, guardrails & full evidence</summary>" in detail_js)
ok("Resolve-unknowns control remains available inside disclosure", detail_js.index("Open unknowns, guardrails & full evidence") < detail_js.index('id="resolveBtn"'))
ok("Diagnostic fact band is buried inside the disclosure", detail_js.index("Open unknowns, guardrails & full evidence") < detail_js.index('<section class="bottom-band'))
ok("Qualification caveat is absent from the first-read fit panel", '<div class="brief-meta">Capability:' not in detail_js)
home_html = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
ok("Published procurements are closed by default", '<details class="published-strip published-disclosure">' in home_html)
ok("Homepage states Tom's operating questions", "what is real, where money is moving, and what to do next" in home_html)

print(f"\nRC4 DISPLAYED STORY COHERENCE: {sum(checks)}/{len(checks)} PASS")
raise SystemExit(0 if all(checks) else 1)
