# Phase 2 - Backend Core (FastAPI)

## Purpose
Implement secure file upload and static scanning baseline with SHA-256 hashing, Redis response caching, YARA rule scanning, and request rate limiting.

## Folder Structure (Phase 2 additions)

```text
backend/
  app/
    api/v1/router.py
    middleware/
      __init__.py
      rate_limit.py
    schemas/
      __init__.py
      analysis.py
    services/
      __init__.py
      redis_client.py
      static_scan.py
      yara_scanner.py
    main.py
    core/config.py
  rules/
    malware_rules.yar
  uploads/
  .env.example
```

## Run Instructions

1. Copy backend env template:

```powershell
cd backend
Copy-Item .env.example .env
```

2. Start with Docker:

```powershell
cd ..
docker compose up --build
```

3. Or local backend only:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

- GET /api/v1/health
- POST /api/v1/scan/static (multipart file)

## Example Test Request

```powershell
curl -X POST "http://localhost:8000/api/v1/scan/static" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@C:/path/to/sample.exe"
```

## What To Test

1. Upload valid sample with allowed extension and verify response includes:
- sha256
- threat_score
- yara_matches
- from_cache

2. Repeat same sample and confirm from_cache is true.

3. Upload disallowed extension (e.g. .txt) and confirm HTTP 400.

4. Upload oversized file and confirm HTTP 413.

5. Send rapid repeated requests and confirm rate limiter returns HTTP 429.

## Security Notes

- No execution of uploaded binaries.
- Strict extension allowlist.
- Size-capped stream upload handling.
- Redis-backed rate limiting by client IP and fixed window.
- YARA scanning is signature-based and read-only.
