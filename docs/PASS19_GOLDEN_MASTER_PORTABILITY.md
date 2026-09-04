# Pass 19 — Golden Master Portability + Production Surface Cleanup

## Purpose
Freeze the proven PSI decision engine into a clean deployment boundary: the reusable core stays stable while company knowledge, qualification proof, operator judgment, jurisdiction rules, source registries, and jurisdiction-specific adapters become explicit deployment inputs.

This pass also removes build-room archaeology from the production surface. Tom sees the product, not the history of how it was built.

## Production surface
The normal homepage exposes only three operating controls:
- **Hunt Illinois** — primary early-signal research action.
- **Refresh bids** — secondary published-procurement watch.
- **Sources** — evidence/source-health audit trail.

Cold Start Trial and the System Map remain available only when `PSI_ENABLE_QA=1` and the homepage is opened with `?qa=1`. They are not part of the customer-facing workflow.

The legacy Pass-One Agent Blueprint has been removed from `/web` and archived under `/docs/archive` for project history only.

## Golden Master boundary
`config/deployment_profile.json` is the deployment manifest. It identifies:
- product name and mission;
- company identity;
- jurisdiction identity;
- operator judgment profile and weekly target;
- commercial project ceiling;
- company capability/qualification/public-evidence paths;
- jurisdiction regulatory pack;
- early-signal and procurement source registries;
- verified baseline evidence and hunt cache paths;
- production and QA surface rules.

`engine/profile_loader.py` validates the manifest before the app starts. Missing deployment inputs are startup failures rather than silent fallback behavior.

## What is genuinely portable now
The following layers are intentionally reusable: evidence-chain rendering, story reconstruction, causal-integrity gates, rejection receipts, opportunity memory, source-learning memory, evidence sufficiency, decision compression, durability, interaction auditing, and the production UI shell.

The hunter and published-opportunity scoring paths now accept deployment policy for jurisdiction, project ceiling, registry path, and cache path rather than requiring those values to be embedded in the app entry point.

## What still changes for a new company or state
Pass 19 does **not** claim that this exact Illinois deployment is automatically nationwide. A new deployment still requires authoritative inputs for the new company and jurisdiction, including:
- company capability and qualification evidence;
- operator/business-development judgment calibration;
- state/local/federal procurement rule packs;
- source-well registries;
- state-specific or portal-specific procurement collectors where required;
- review of any engine module whose legal or qualification logic is explicitly jurisdiction-specific.

That is the factory contract: instantiate or replace the deployment-specific packs, do not fork the trusted core casually.

## Source/board reconciliation
Source Health and the five-story executive board answer different questions. A source hypothesis can fail while a different, independently supported story for the same owner remains active. When that occurs, Sources now states that distinction explicitly and says that the failed source does not support the active story.

## Release doctrine
A clean interface is not permission to weaken the audit trail. Every visible conclusion still keeps its proof path, unknown states remain visible, and rejected hypotheses remain inspectable off-board.

**Human Go/No-Go remains authoritative.**
