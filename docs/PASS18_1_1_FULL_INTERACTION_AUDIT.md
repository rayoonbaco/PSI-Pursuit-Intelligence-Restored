# PASS 18.1.1 — Full Interaction Audit + Detail/Evidence Continuity

This pass treats PSI as a monetized decision-support product, not a prototype.

## Release rules
- Every active board record must render a populated detail page.
- Every detail control must either open useful evidence/decision content or be explicitly unavailable; blank states are release failures.
- JavaScript errors on an active detail route are release failures.
- Every public citation shown as evidence must be a concrete HTTP(S) source.
- PSI capability/qualification support is shown as a two-sided proof chain: the opportunity-specific public record explains **why the proof matters here**, and the PSI source proves the capability/qualification itself.
- Generic company pages may support a capability, but they may not masquerade as opportunity-specific proof.
- UNKNOWN/NOT VERIFIED internal readiness is an honest state, not a failure and not a claim of qualification.
- Deep Dive must immediately provide visible feedback even when deeper research takes time.
- Rejection receipts remain inspectable.
- Human Go/No-Go remains authoritative.

## Production audit classes
WORKING, OPERATIONAL_CONTROL, INTENTIONALLY_UNAVAILABLE, INTERNAL_ONLY, RELIC, BROKEN.
Anything BROKEN blocks release.
