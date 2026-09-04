# Pass 18 — Production & Deployment Hardening

## Purpose
Pass 18 turns the tested local PSI product into a deployment-ready review surface for GitHub and Render without changing Tom's decision workflow.

## Production rules
- Runtime host and port are environment-configurable.
- Render binds to `0.0.0.0` and uses the platform `PORT`.
- Browser auto-open is local-only and can be disabled with `PSI_OPEN_BROWSER=0`.
- `/api/health` is a lightweight liveness check.
- `/api/readiness` verifies the core company, qualification, regulatory, source-registry, and UI files exist.
- Only one long-running research operation may run at a time; overlapping Hunt/Cold Start requests return HTTP 409 rather than racing shared state.
- Opportunity and source-learning memory writes to `PSI_RUNTIME_DIR` when supplied. Render's filesystem may reset on redeploy unless a persistent disk is configured; the product must not pretend ephemeral memory is durable.
- Deployment contains only public/review data in the current build. Do not add confidential PSI internal data to a public Render service without authentication and an approved security design.

## GitHub / Render files
- `render.yaml` — Render blueprint.
- `.gitignore` — prevents local environments, caches, logs, and runtime memory from entering source control.
- `RUN_PASS18.bat` — local release-gate launcher.

## Board/source reconciliation doctrine
Source Health is the research audit trail; the Emerging Opportunity Board is the executive decision surface. A source may be CORROBORATED without appearing in the top five when other surviving opportunities outrank it. A board story may be supported by a different source/evidence chain than a similarly named source-well hypothesis. Failed causal hypotheses remain off-board and inspectable only through rejection receipts.

## Deployment boundary
This release is a production-candidate decision-support application, not a claim of enterprise security, SLA, legal advice, or autonomous procurement authority. Human Go/No-Go remains authoritative.
