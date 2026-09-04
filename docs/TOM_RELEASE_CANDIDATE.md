# PSI Pursuit Intelligence — Tom Release Candidate

## Frozen product doctrine

PSI finds public need before procurement defines the game. Bill X-Ray explains the legal rules; PSI must still prove owner-specific facts. Legal authority never substitutes for opportunity evidence. Tom Carey remains the Human Intelligence Director and owns the final Go/No-Go decision.

## Release-candidate scope

This package preserves the fully validated Pass 23.1 system. It adds only two final legibility repairs: Decision Coverage separates its numeric coverage from source breadth, and Competitive Position no longer clips the final source-boundary wording.

## Exact GitHub/Render source

The complete extracted folder is the deployment source. Do not mix files from older passes. GitHub must contain the folder contents with `app.py`, `render.yaml`, `requirements.txt`, `config`, `data`, `engine`, `collectors`, `tests`, and `web` at the repository root.

Render uses `render.yaml`, starts with `python app.py`, checks `/api/health`, disables QA controls, does not open a server-side browser, and stores durable operating state at `/var/data/psi_runtime`.

## Release rule

The build is eligible for GitHub only after `RUN_TOM_RELEASE_CANDIDATE.bat` ends with `TOM RELEASE CANDIDATE GREEN`. After Render deployment, `/api/health`, `/api/readiness`, the board, Buckley, Opportunity Clock, Bill X-Ray, and one bounded Deep Dive must pass a live smoke test before Tom receives the URL.
