# Phase 5 - Dynamic Analysis (Safe Sandbox Simulation)

## Purpose
Provide dynamic behavior analysis without executing real malware. This phase uses deterministic safe simulation, local system telemetry via psutil, and file-activity monitoring via watchdog.

## Safety Guardrails
- No uploaded binary execution.
- No shelling out to suspicious payloads.
- Simulation is performed through controlled file operations only.
- Logs explicitly mark mode as safe-simulation-only.

## Folder Structure (Phase 5 additions)

```text
backend/
  app/
    services/
      dynamic_analysis.py
    schemas/
      analysis.py
    api/v1/
      router.py
    core/
      config.py
  .env.example
  artifacts/
    dynamic-sandbox/
    dynamic-logs/
docs/
  PHASE_5_DYNAMIC_ANALYSIS.md
```

## Endpoint

- POST /api/v1/scan/dynamic
  - multipart field: file

## Response Highlights
- simulation_id
- behavior_flags
- watchdog_events
- system_metrics (cpu/memory/process/network snapshots)
- risk_score
- verdict
- log_path
- from_cache

## Run Instructions

1. Ensure backend env is present:

```powershell
cd backend
Copy-Item .env.example .env
```

2. Start API:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

3. Call dynamic scan endpoint:

```powershell
curl -X POST "http://localhost:8000/api/v1/scan/dynamic" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@C:/path/to/sample.exe"
```

## What To Test

1. Upload valid file and confirm dynamic response fields are populated.
2. Confirm logs are written to DYNAMIC_LOG_DIR as JSON.
3. Confirm repeated upload returns from_cache true.
4. Confirm no process execution occurs (simulation only).
5. Confirm verdict changes when behavior flags differ across different hashes.

## Tuning
- DYNAMIC_SIM_DURATION_SECONDS: total simulation time window
- DYNAMIC_POLL_INTERVAL_MS: telemetry sampling interval
- DYNAMIC_RISK_THRESHOLD: verdict boundary
