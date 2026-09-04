# PASS 9 — Illinois Public-Record Signal Hunter

## Objective
Prove that PSI Pursuit Intelligence can start with public-owner record surfaces rather than hand-picked opportunities, detect PSI-relevant needs, distinguish early from already-hardened procurement, preserve provenance, and assemble repeated owner/theme records into one developing story.

## Live action
`Hunt Illinois` calls `/api/hunt`. The hunter reads a bounded registry of Illinois public-record sources using standard HTTP requests, converts visible HTML to text, looks for facility/infrastructure themes plus timing/funding/procurement signals, and writes the latest results to `data/hunt_cache/latest_hunt.json`.

## Important boundary
The hunter is a prototype triage layer. It does not claim exhaustive Illinois coverage, legal qualification, or validated probability of win. A human Go/No-Go remains authoritative.

## Architecture
source registry -> fetch -> visible text -> event detection -> stage/competitor checks -> source record -> story assembly -> Emerging Opportunity scoring -> Tom surface

## Pass 9 acceptance
A live source can create a candidate, be rejected as too late, or produce no signal. A candidate must retain the public URL and source excerpt. Related records should consolidate by public owner and opportunity theme.
