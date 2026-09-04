import os
import sys
from copy import deepcopy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from collectors.public_record_hunter import analyze_source
from engine.decision_truth import apply_decision_truth_gate


checks = []


def ok(name, condition, detail=""):
    passed = bool(condition)
    checks.append(passed)
    print(f"[{'PASS' if passed else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))


def source(owner="Chicago Public Library", entity="Library"):
    return {
        "id": "RC2-TEST",
        "owner": owner,
        "entity_type": entity,
        "location": "Chicago, IL",
        "source_type": "Board meeting minutes",
        "url": "https://example.gov/board",
    }


program_text = """
The board reviewed its strategic facilities plan and capital planning efforts.
The discussion highlighted strong support for citywide literacy, civic engagement,
community connection initiatives, early literacy and youth outcomes.
"""
program = analyze_source(source(), program_text)
ok("Programmatic strategy is not a physical pursuit", program.get("decision") == "REJECT")
ok("Rejected program retains an auditable hypothesis record", bool(program.get("record")))
semantic = (program.get("record") or {}).get("semantic_truth") or {}
ok("Semantic verdict is explicit", semantic.get("status") == "NON-PHYSICAL NEED — REJECT")
ok("Generic planning words cannot satisfy physical truth", semantic.get("board_eligible") is False)

adjudicated = apply_decision_truth_gate([deepcopy(program["record"])])[0]
ok("Downstream context cannot resurrect rejected source semantics", adjudicated["causal_integrity"]["board_eligible"] is False)
ok("Rejected source becomes a failed hypothesis", adjudicated["causal_integrity"]["status"] == "HYPOTHESIS FAILED")

physical_text = """
The City is continuing the largest capital improvement project in its history through 2030.
Funding supports improvements at the Springbrook wastewater treatment facility to maintain
compliance with treatment requirements. The City is studying the next phase and budget.
"""
physical = analyze_source(source("City of Naperville", "Municipality"), physical_text)
record = physical.get("record") or {}
ok("Named wastewater asset survives the semantic gate", physical.get("decision") == "CANDIDATE")
ok("Physical evidence is sentence-level and visible", "wastewater treatment facility" in record.get("need_statement", "").lower())
ok("Live title describes observed evidence", record.get("title") == "Wastewater Treatment Facility Improvements")
ok("Why-now is a meaningful source-backed statement", len(record.get("why_now", "")) >= 40 and record.get("why_now") == record.get("need_statement"))
ok("Physical semantic evidence names the asset", "wastewater" in " ".join(record.get("semantic_truth", {}).get("physical_assets", [])))
ok("Ongoing work does not prove remaining commercial openness", "not that remaining procurement" in record.get("timing_caution", ""))

js = open(os.path.join(ROOT, "web", "app.js"), encoding="utf-8").read()
audit = open(os.path.join(ROOT, "tests", "full_interaction_audit.py"), encoding="utf-8").read()
ok("Homepage prefers evidence-backed why-now", "o.why_now||o.need_statement" in js)
ok("Board count shows Tom the five-item operating surface", "storyLabel=`${shown} OPPORTUNITIES`" in js and ".slice(0,5)" in js)
ok("Release audit runs the live hunt", "POST-HUNT SEMANTIC TRUTH" in audit and "#hunt-illinois" in audit)
ok("Post-hunt audit checks physical truth", "semantic_truth" in audit and "physical-need-source-evidence" in audit)

print(f"\nRC2 LIVE SIGNAL TRUTH: {sum(checks)}/{len(checks)} PASS")
raise SystemExit(0 if all(checks) else 1)
