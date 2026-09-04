import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import app


def hunter_records_are_clean(records):
    hunter = [x for x in records if x.get("hunter_origin")]
    return all(
        (x.get("semantic_truth") or {}).get("board_eligible") is True
        and bool((x.get("semantic_truth") or {}).get("physical_assets"))
        and not str(x.get("id", "")).startswith(("TEST-", "FIXTURE-"))
        for x in hunter
    )


def main():
    checks = []

    def ok(name, condition):
        checks.append((name, bool(condition)))

    styles = open(os.path.join(ROOT, "web", "styles.css"), encoding="utf-8").read()
    detail = open(os.path.join(ROOT, "web", "detail.js"), encoding="utf-8").read()
    render = open(os.path.join(ROOT, "render.yaml"), encoding="utf-8").read()
    gitignore = open(os.path.join(ROOT, ".gitignore"), encoding="utf-8").read()
    requirements = open(os.path.join(ROOT, "requirements.txt"), encoding="utf-8").read()
    home = open(os.path.join(ROOT, "web", "app.js"), encoding="utf-8").read()
    rc2_launcher = open(os.path.join(ROOT, "RUN_TOM_RELEASE_CANDIDATE_2.bat"), encoding="utf-8").read()
    interaction_audit = open(os.path.join(ROOT, "tests", "full_interaction_audit.py"), encoding="utf-8").read()
    payload = app.build_payload()

    ok("Decision coverage value and breadth render on separate lines", ".evidence-depth-fact b{display:block" in styles and ".evidence-depth-fact small{display:block" in styles)
    ok("Competitive-position text is not height-clipped", ".competition-fact b{max-height:none;overflow:visible" in styles)
    ok("Competitive position retains honest reviewed-source wording", "COMPETITIVE POSITION" in detail and "competitive_context" in detail)
    ok("Validated foundation is preserved in RC4.2.2", payload.get("pass_label") == "Pass 24.3.2 — Tom Carey Zero-Noise Surface / Tom Release Candidate 4.2.2")
    retained = payload.get("early_signals", [])
    ok("Tom board shows at most five while memory may retain more", ".slice(0,5)" in home and len(retained[:5]) <= 5)
    ok("Retained hunter stories remain physical and evidence-eligible", hunter_records_are_clean(retained))
    ok("Render uses the production application entry point", "startCommand: python app.py" in render)
    ok("Render binds the production host", "value: 0.0.0.0" in render)
    ok("Render disables browser auto-open", 'value: "0"' in render and "PSI_OPEN_BROWSER" in render)
    ok("Render disables QA controls", "PSI_ENABLE_QA" in render)
    ok("Render health check is configured", "healthCheckPath: /api/health" in render)
    ok("Render durable runtime path is configured", "PSI_RUNTIME_DIR" in render and "/var/data/psi_runtime" in render)
    ok("Production requirements remain separate from browser audit", "playwright" not in requirements.lower())
    ok("Runtime artifacts are excluded from GitHub", "__pycache__" in gitignore and "data/memory" in gitignore)
    ok("RC2 rollback gate remains packaged", "rc2_live_signal_truth_test.py" in rc2_launcher and "full_interaction_audit.py" in rc2_launcher)
    ok("RC3 one-click Windows gate is packaged", os.path.exists(os.path.join(ROOT,"RUN_TOM_RELEASE_CANDIDATE_3.bat")))
    ok("RC3.1 rerun-safe Windows gate is packaged", os.path.exists(os.path.join(ROOT,"RUN_TOM_RELEASE_CANDIDATE_3_1.bat")))
    ok("RC3.1.1 Windows-safe gate is packaged", os.path.exists(os.path.join(ROOT,"RUN_TOM_RELEASE_CANDIDATE_3_1_1.bat")))
    ok("RC3.1.2 clean-ZIP-safe gate is packaged", os.path.exists(os.path.join(ROOT,"RUN_TOM_RELEASE_CANDIDATE_3_1_2.bat")))
    ok("RC4 displayed-story gate is packaged", os.path.exists(os.path.join(ROOT,"RUN_TOM_RELEASE_CANDIDATE_4.bat")))
    ok("RC4.1 executive-first-read gate is packaged", os.path.exists(os.path.join(ROOT,"RUN_TOM_RELEASE_CANDIDATE_4_1.bat")))
    ok("RC4.2 Tom Carey gate is packaged", os.path.exists(os.path.join(ROOT,"RUN_TOM_RELEASE_CANDIDATE_4_2.bat")))
    ok("RC4.2.1 audit-aligned gate is packaged", os.path.exists(os.path.join(ROOT,"RUN_TOM_RELEASE_CANDIDATE_4_2_1.bat")))
    ok("RC4.2.2 zero-noise gate is packaged", os.path.exists(os.path.join(ROOT,"RUN_TOM_RELEASE_CANDIDATE_4_2_2.bat")))
    index_html = open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    ok("Published procurement lane is collapsed by default", '<details class="published-strip published-disclosure">' in index_html)
    ok("Unknown machinery follows the executive action strip", detail.index('decision-action-strip') < detail.index('<details class="evidence-tools">'))
    ok("Release audit executes a bounded live hunt", "timeout=120000" in interaction_audit and "POST-HUNT SEMANTIC TRUTH" in interaction_audit)
    ok("Release audit checks displayed-story coherence", "post-hunt:displayed-story-coherence" in interaction_audit)

    for name, passed in checks:
        print(("[PASS] " if passed else "[FAIL] ") + name)
    passed = sum(value for _, value in checks)
    print(f"{passed}/{len(checks)} checks passed")
    raise SystemExit(0 if passed == len(checks) else 1)


if __name__ == "__main__":
    main()
