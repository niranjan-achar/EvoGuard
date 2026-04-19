# Phase 1 - Project Setup and Architecture

## Purpose
Establish a production-ready monorepo foundation for Aegis-AI with isolated backend and frontend services, shared deployment orchestration, and documented environment configuration.

## Folder Structure

```text
EvoGuard/
  backend/
    app/
      api/v1/
      core/
      main.py
      worker.py
    tests/
    .env.example
    Dockerfile
    requirements.txt
  frontend/
    src/
      components/layout/
      lib/
      App.tsx
      main.tsx
      index.css
    .env.example
    Dockerfile
    index.html
    package.json
    tailwind.config.ts
    vite.config.ts
  docs/
    PHASE_1_SETUP.md
    AWS_MANUAL_SETUP.md
  docker-compose.yml
  README.md
```

## Manual Setup (Local)

1. Backend environment

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

2. Frontend environment

```powershell
cd ..\frontend
npm install
Copy-Item .env.example .env
```

3. Run with Docker Compose

```powershell
cd ..
docker compose up --build
```

4. Run without Docker

```powershell
# Terminal 1
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2
cd frontend
npm run dev
```

## What To Test

1. API health endpoint returns success:

```powershell
curl http://localhost:8000/api/v1/health
```

2. FastAPI docs load:
- http://localhost:8000/docs

3. Dashboard loads:
- http://localhost:5173

4. Docker services start:

```powershell
docker compose ps
```
