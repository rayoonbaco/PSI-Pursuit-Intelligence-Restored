# Pass 18.1 — Durable Memory + State Migration

## Why this pass exists
A fresh ZIP, redeploy, or server restart must not make PSI forget what it learned. Opportunity change history and source-learning history are operational state, not source code.

## Local Windows rule
`RUN_PASS18_1.bat` stores runtime state under `%LOCALAPPDATA%\PSI_Pursuit_Intelligence\runtime`, outside the unzipped project folder. Replacing the project folder therefore does not reset learning.

## Render rule
`render.yaml` mounts a persistent disk at `/var/data` and points `PSI_RUNTIME_DIR` to `/var/data/psi_runtime`. A deployment without durable storage must not be described as preserving learning across restarts.

## Migration and safety
- State has an explicit schema version.
- Existing valid state is reused.
- `PSI_STATE_IMPORT_DIR` can seed a new durable store from an older runtime folder.
- Invalid JSON is preserved in backups and fails soft to a clean state rather than crashing the product.
- Writes remain atomic and keep a previous-file backup.
- Tom calibration is version-tracked by hash; public configuration is never silently rewritten.
- A decision-model version change is labeled `MODEL RECALIBRATION`, not misrepresented as a real-world opportunity change.
- Cold Start remains non-writing for opportunity and source-learning history.

## Authority
Memory observes prior decisions. It never strengthens evidence, changes funding proof, rescues a failed hypothesis, or overrides human Go/No-Go. Human Go/No-Go remains authoritative.
