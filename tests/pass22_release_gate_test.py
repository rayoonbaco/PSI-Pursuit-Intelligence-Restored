from pathlib import Path
import importlib.util

ROOT = Path(__file__).resolve().parents[1]


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def main():
    checks = []

    def ok(name, condition):
        checks.append((name, bool(condition)))

    app_text = text("app.py")
    smoke = text("tests/tom_smoke_test.py")
    audit = text("tests/full_interaction_audit.py")
    launcher = text("RUN_PASS22_1.bat")

    ok("Pass 22.1 label is active", "Pass 22.1 — Ricotta Portability Repair" in app_text)
    ok("Startup banner uses the active pass label", "print('PSI Pursuit Intelligence - '+PASS_LABEL)" in app_text)
    ok("Successor test no longer requires Pass 19 label", 'startswith("Pass 19")' not in smoke)
    ok("Production-hardening test uses numeric successor rule", 'active_pass_number >= 18' in smoke and '"Pass 19" in app18' not in smoke)
    ok("Successor test binds payload to active pass", "repaired_payload.get(\"pass_label\") == app.PASS_LABEL" in smoke)
    ok("Audit covers Opportunity Clock", "buttons.append('#clockBtn')" in audit)
    ok("Audit covers Bill X-Ray lens", "buttons.append('#billXrayBtn')" in audit)
    ok("Audit enforces clock authority boundary", "opportunity-clock-authority-boundary" in audit and "SEPARATE AUTHORITY CHECK" in audit)
    ok("Audit enforces Bill X-Ray authority boundary", "bill-xray-authority-boundary" in audit and "SEPARATE AUTHORITY REQUIRED" in audit)
    init = audit.find("heading=''; bodytxt=''", audit.find("ui_deep_done=True"))
    wait = audit.find("p.wait_for_function", audit.find("ui_deep_done=True"))
    ok("Deep Dive result variables initialize before bounded wait", init != -1 and wait != -1 and init < wait)
    ok("Audit preserves honest INCOMPLETE outcome", "return 1 if bad else (2 if incomplete else 0)" in audit)
    ok("One-click launcher runs regression and browser gates", "tom_smoke_test.py" in launcher and "full_interaction_audit.py" in launcher)
    ok("One-click launcher rejects unexpected audit errors", 'if not "%RC%"=="0" goto :fail' in launcher)

    failed = [name for name, passed in checks if not passed]
    for name, passed in checks:
        print(("[PASS] " if passed else "[FAIL] ") + name)
    print(f"{sum(passed for _, passed in checks)}/{len(checks)} checks passed")
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
