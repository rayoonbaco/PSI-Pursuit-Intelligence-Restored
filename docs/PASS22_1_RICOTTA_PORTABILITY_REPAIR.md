# PASS 22.1 — Ricotta Portability Repair

## Trigger
Ray's clean Windows run correctly stopped at 312/313 because the inherited Pass 18 regression gate searched `app.py` for the literal words `Pass 19`. The build-environment run had passed only because a stale Pass 19.1 console banner still supplied those words before that banner was repaired.

## Repair
The gate now reads the active `PASS_LABEL`, parses its major pass number, and requires that number to be 18 or later. This tests the intended production-hardening succession rule instead of depending on unrelated historical wording.

The focused release-gate suite now explicitly rejects a return to the old literal-text assertion.

## Boundaries
No opportunity data, evidence logic, scoring, prioritization, regulatory interpretation, qualification logic, funding logic, Deep Dive logic or executive UI was changed.

Human Go/No-Go remains authoritative.

## Build-environment validation
- Pass 22.1 focused release-gate checks: 13/13 PASS.
- Pass 20 Opportunity Clock checks: 8/8 PASS.
- Pass 21 Bill X-Ray pairing checks: 8/8 PASS.
- Complete PSI regression suite: 313/313 PASS.
- Python compile check: PASS.
- Full Ricotta browser execution remains pending Ray's Windows run.
