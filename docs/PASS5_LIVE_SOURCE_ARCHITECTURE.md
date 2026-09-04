# Pass 5 — Live Source Architecture

## Mission
Turn official public procurement sources into a normalized PSI decision surface without making the interface feel like a crawler dashboard.

## Adapters in this pass
- **City of Chicago Solicitation Search** — live official municipal adapter; deduplicates active City rows and normalizes PSI-relevant solicitations.
- **Illinois BidBuy** — live public open-bid adapter, relevance filter, detail normalization.
- **Illinois Capital Development Board** — live future-solicitation monitor.
- **Illinois Higher Education** — live upcoming-opportunity monitor; detailed bulletin search remains a later source-specific refinement.
- **SAM.gov** — official Opportunities v2 API adapter. A SAM API key is required for the local live call; without it, the source health panel says `needs key` and the verified snapshot remains available.

## Reliability design
The dashboard always opens from a small verified public-source snapshot. A live refresh supplements or replaces cached records when adapters succeed. One broken portal therefore does not blank the application, and a failed adapter is never silently presented as live.

## Normalized decision object
Every collector is translated into the same opportunity object before scoring:

buyer, government level, market, title, scope text, location, deadline, source type, source URL, capability tags, qualification risks, horizon, need signals and provenance.

That normalized object is then passed through the PSI evidence engine and the Tom-style decision surface.

## Municipal strategy
There is no single Illinois municipal procurement feed. Pass 5 proves the adapter pattern with the City of Chicago. Counties, school districts, park districts, libraries, water authorities and individual municipal portals can be added as source adapters without redesigning the decision engine.

## Guardrail
Live retrieval is not equivalent to complete statewide coverage. Source health is visible on demand. The system must never claim a source was checked successfully when its adapter failed, required credentials, or exposed no machine-readable records.
