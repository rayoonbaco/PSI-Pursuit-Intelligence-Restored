# PASS 22 — Ricotta Release-Gate Repair

## Purpose
Pass 21 added the SB 1570 Opportunity Clock and Bill X-Ray pursuit lens, but its successor smoke test still required a `Pass 19` label. The Ricotta browser audit also did not click the two new controls and could reference unassigned Deep Dive result variables after a successful completion.

## Repairs
- The evidence-verdict successor check now tests preserved behavior instead of a historical pass-name prefix.
- The interaction audit clicks every applicable Opportunity Clock and Bill X-Ray lens control and requires a non-empty modal.
- Non-applicable records must hide those controls and retain explicit separate-authority states.
- Deep Dive result variables are initialized before the bounded wait and populated after successful completion.
- The audit remains bounded and returns PASS, FAIL, or INCOMPLETE honestly.
- A focused Pass 22 test guards the repaired successor assertion, new modal coverage, authority boundaries, bounded Deep Dive initialization and one-click release sequence.

## Boundaries
This pass does not change opportunity scoring, evidence interpretation, funding logic, qualification logic, SB 1570 applicability, executive prioritization, or the production user interface.

Human Go/No-Go remains authoritative.

## Build-environment validation
- Pass 22 focused release-gate checks: 12/12 PASS.
- Pass 20 Opportunity Clock checks: 8/8 PASS.
- Pass 21 Bill X-Ray pairing checks: 8/8 PASS.
- Complete PSI regression suite: 313/313 PASS.
- Python compile check: PASS.
- JavaScript syntax checks: 3/3 PASS.
- JSON parse checks: 21/21 PASS.
- Health, readiness and runtime-data API checks: 3/3 returned HTTP 200; readiness was true.
- Full Playwright/Ricotta browser execution: NOT TESTED in the build environment because the Chromium dependency download exhausted its bounded network retries. `RUN_PASS22.bat` performs this remaining gate on Ray's Windows machine and will not launch PSI unless the audit returns PASS.
