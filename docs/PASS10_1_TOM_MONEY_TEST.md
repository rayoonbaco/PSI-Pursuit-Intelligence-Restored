# Pass 10.1 — Tom Money Test + Judgment Layer

## Why this pass exists
Tom clarified the highest-value call-now heuristic in a live text conversation: **does the public owner have money dedicated or credibly moving to execute the project?** He also clarified that execution capital can come from public or private financing, that Open Meetings Act records and committee minutes can expose projects early, that five-year rolling capital plans matter, and that PSI is especially interested in multi-facility deferred maintenance and growth-driven capital needs.

## Product change
Funding is now a first-class intelligence layer, not a minor score input.

Funding states:
- **MONEY COMMITTED** — execution money is authorized, allocated, secured, or paired with a concrete financing vehicle.
- **MONEY FORMING** — budget, bond, loan, financing, referendum, or committee activity is visibly moving.
- **FUNDING PATH IDENTIFIED** — a plausible mechanism is visible, but commitment is not established.
- **UNFUNDED NEED** — need is real, but no execution-money evidence is visible.
- **UNKNOWN** — insufficient evidence.

`MOVE EARLY` now requires the current Tom call-now gate to clear: strong need, credible money movement, PSI fit, open competitive field, and early timing. A strong but unfunded need normally remains `WATCH` or `INVESTIGATE`.

## Tom judgment profile
The heuristics live in `config/tom_judgment_profile.json`, separate from the evidence engines. This allows future Tom/Brian feedback to recalibrate judgment without rewriting collection, regulatory, or PSI capability logic.

Current judgment signals include:
- five-year planning horizon
- funding/execution readiness
- multi-facility deferred maintenance
- mechanical replacement programs
- demographic/population growth and capacity pressure
- private as well as public financing paths
- Open Meetings Act / committee / board actions as first-class sources
- architecture + engineering + project management + trades + labor as a design-build program

## UI rule
No new dashboard was added. The opportunity board shows the funding state quietly in **WHY NOW**. The detail brief replaces the old Value tile with **TOM'S MONEY TEST**, while preserving value as supporting context. Deeper funding evidence is available behind `Money test ›`.

## Guardrail
Funding intelligence is evidence-based decision support. A mention of a budget, grant, loan, or financing vehicle is not automatically proof that all funds needed for execution are committed.
