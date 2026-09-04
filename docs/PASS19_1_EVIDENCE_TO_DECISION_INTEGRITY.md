# PASS 19.1 — Evidence-to-Decision Integrity

## Purpose
Pass 19 proved the Golden Master software surface. The AI-Tom torture test then found a more important failure class: the underlying public record could be correct while the executive label became more certain than the evidence.

The triggering case was Buckley. A March 17 ballot asked voters whether the Village **may** increase Illinois EPA Water Pollution Loan Program borrowing authority from $8.0M to $16.7M. The previous engine could promote that language to `MONEY COMMITTED / CALL NOW` because `borrowing authorization` matched a commitment keyword. That was semantically wrong.

Pass 19.1 adds a truth-enforcement layer with one governing rule:

> **No downstream conclusion may be more certain than the evidence supporting it.**

## Semantic integrity rules
These are hard regression rules, not style preferences:

- **Proposed ≠ approved**
- **A ballot question ≠ a passed referendum**
- **Borrowing authority ≠ borrowed funds**
- **Grant application ≠ award**
- **Budget request ≠ appropriation**
- **Capital plan ≠ committed execution funding**
- **Consultant not found ≠ no consultant**
- **Delivery method not found ≠ open field**
- **One authoritative document ≠ corroborated story**

## Buckley expected behavior
The Buckley record may remain strategically interesting, but its executive state is bounded:

- Funding: **MONEY FORMING**, not MONEY COMMITTED.
- Funding language: approval/availability for execution is not yet verified.
- Tom heuristic: **INVESTIGATE**, not CALL NOW.
- Decision integrity: **VERIFY BEFORE CALL**.
- Priority: capped below 8.0 while the decision-critical evidence gap remains.
- Evidence-confidence factor: capped below corroborated-story territory when only one primary public source supports the story.

The system may still say that Tom should spend time verifying the opportunity. It may not claim that execution money is committed simply because authorization is proposed.

## Deep Dive consequence
Deep Dive remains an evidence-gathering tool, not a confidence generator. If it finishes with decision-critical dimensions unresolved, the result must explicitly say:

`NO UPGRADE — CRITICAL UNKNOWNS REMAIN`

An unsuccessful public search is not negative evidence, but it also cannot be transformed into positive certainty. New Deep Dive evidence requires human review before changing priority or recommendation.

## Scope
This pass changes decision semantics and visible integrity explanations. It does not weaken causal-integrity gates, qualification boundaries, procurement rules, source provenance, durable memory, or production/QA isolation.

**Human Go/No-Go remains authoritative.**
