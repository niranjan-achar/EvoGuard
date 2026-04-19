# Aegis-AI

A cloud-native malware detection platform with hybrid static and dynamic analysis, deep learning inference, and a self-evolving retraining pipeline.

## Current Status
- Phase 1 complete: Monorepo setup, backend and frontend scaffolding, environment configuration, and documentation.
- Phase 2 complete: secure upload API, SHA-256 hashing, Redis cache, YARA scan integration, and rate limiting.
- Phase 3 complete: binary-to-image conversion, PE feature extraction, and static feature pipeline integration.
- Phase 4 complete: MobileNetV2 transfer learning pipeline, ONNX export flow, and ONNX Runtime inference integration.
- Phase 5 complete: safe dynamic sandbox simulation with psutil monitoring and watchdog behavior logging.

## Monorepo Layout
- backend: FastAPI API, Celery worker, model and analysis engines
- frontend: React + Vite + Tailwind dashboard
- docs: implementation and operations notes

## Quick Start
1. Copy environment templates:
   - backend/.env.example to backend/.env
   - frontend/.env.example to frontend/.env
2. Start local stack:
   - docker compose up --build
3. Open:
   - API docs: http://localhost:8000/docs
   - Dashboard: http://localhost:5173

## Phase Roadmap
- Phase 1: Setup and architecture
- Phase 2: FastAPI core upload, hashing, Redis caching, YARA
- Phase 3: Static analysis engine
- Phase 4: AI model and ONNX inference
- Phase 5: Dynamic behavior simulation
- Phase 6: Self-evolving retraining pipeline
- Phase 7: Real-time dashboard
- Phase 8: AWS deployment
- Phase 9: Optimization and hardening
