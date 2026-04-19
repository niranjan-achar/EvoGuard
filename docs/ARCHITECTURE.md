# Aegis-AI Architecture (Phase 1)

## Design Principles
- Modular monorepo with strict separation of concerns
- Async backend boundaries and background-job decoupling
- Cloud-native deployment and immutable artifacts
- Security-first defaults for file handling and access control

## Backend High-Level Modules
- api: FastAPI endpoints and request contracts
- core: configuration, logging, shared runtime concerns
- analyzers: static and dynamic analysis engines (next phases)
- ml: training, inference, export, model lifecycle
- worker: asynchronous retraining and long-running tasks

## Frontend High-Level Modules
- layout and navigation shell
- upload and analysis views
- threat intelligence charts and model evolution graphs
- API integration layer and websocket update channel (next phases)

## Runtime Services
- FastAPI API server
- Celery worker for asynchronous jobs
- Redis for broker, results, and cache
- React dashboard for operators

## Security Baseline
- Environment-driven secrets and settings
- Strict upload controls and extension whitelist (implemented in next phases)
- Sandbox simulation only, no arbitrary process execution
- IAM role-based cloud access (no hardcoded credentials)
