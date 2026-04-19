from __future__ import annotations

import asyncio
import hashlib
import json
import random
import time
from pathlib import Path
from uuid import uuid4

import psutil
from app.core.config import get_settings
from app.schemas.analysis import DynamicScanResponse
from app.services.redis_client import redis_get, redis_setex
from fastapi import HTTPException, UploadFile
from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer


class _SandboxEventCollector(FileSystemEventHandler):
    def __init__(self) -> None:
        self.events: list[str] = []

    def on_any_event(self, event: FileSystemEvent) -> None:
        if len(self.events) >= 64:
            return
        self.events.append(f"{event.event_type}:{Path(event.src_path).name}")


def _risk_templates() -> list[tuple[str, float]]:
    return [
        ("simulated_process_injection_pattern", 0.34),
        ("simulated_persistence_registry_pattern", 0.26),
        ("simulated_network_beacon_pattern", 0.22),
        ("simulated_rapid_file_churn_pattern", 0.18),
    ]


def _behavior_from_hash(sha256: str) -> tuple[list[str], float]:
    rng = random.Random(int(sha256[:12], 16))
    selected: list[str] = []
    score = 0.0

    for pattern, weight in _risk_templates():
        if rng.random() > 0.45:
            selected.append(pattern)
            score += weight

    return selected, min(score, 0.99)


async def _capture_system_metrics(duration_seconds: int, poll_interval_ms: int) -> list[dict[str, float | int]]:
    samples: list[dict[str, float | int]] = []
    loop_count = max(1, int((duration_seconds * 1000) / max(100, poll_interval_ms)))

    for _ in range(loop_count):
        cpu = float(psutil.cpu_percent(interval=None))
        mem = float(psutil.virtual_memory().percent)
        process_count = int(len(psutil.pids()))
        net = psutil.net_io_counters()

        samples.append(
            {
                "cpu_percent": cpu,
                "memory_percent": mem,
                "process_count": process_count,
                "bytes_sent": int(net.bytes_sent),
                "bytes_recv": int(net.bytes_recv),
                "timestamp": time.time(),
            }
        )
        await asyncio.sleep(max(0.1, poll_interval_ms / 1000.0))

    return samples


def _simulate_safe_file_activity(sandbox_dir: Path, simulation_id: str, steps: int = 4) -> None:
    sandbox_dir.mkdir(parents=True, exist_ok=True)
    session_file = sandbox_dir / f"session_{simulation_id}.log"

    for idx in range(steps):
        temp_file = sandbox_dir / f"artifact_{idx}.tmp"
        temp_file.write_text(f"safe-simulation-step={idx}\n", encoding="utf-8")
        session_file.write_text(
            (session_file.read_text(encoding="utf-8") if session_file.exists() else "")
            + f"step:{idx}:write:{temp_file.name}\n",
            encoding="utf-8",
        )
        if idx % 2 == 1 and temp_file.exists():
            temp_file.unlink()


def _verdict_from_score(score: float, threshold: float) -> str:
    if score >= threshold:
        return "malicious-simulated"
    if score >= threshold * 0.65:
        return "suspicious-simulated"
    return "benign-simulated"


async def _stream_save_upload(upload: UploadFile, destination: Path, max_size_bytes: int) -> tuple[str, int]:
    size_bytes = 0
    hasher = hashlib.sha256()

    with destination.open("wb") as file_handle:
        while True:
            chunk = await upload.read(1024 * 1024)
            if not chunk:
                break

            size_bytes += len(chunk)
            if size_bytes > max_size_bytes:
                raise HTTPException(status_code=413, detail="Uploaded file exceeds allowed size")

            hasher.update(chunk)
            file_handle.write(chunk)

    return hasher.hexdigest(), size_bytes


async def run_dynamic_sandbox_scan(upload: UploadFile) -> DynamicScanResponse:
    settings = get_settings()

    if not upload.filename:
        raise HTTPException(status_code=400, detail="File name is required")

    extension = Path(upload.filename).suffix.lower()
    if extension not in settings.allowed_extension_set:
        raise HTTPException(status_code=400, detail=f"Unsupported extension: {extension}")

    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.dynamic_log_dir.mkdir(parents=True, exist_ok=True)
    settings.dynamic_sandbox_dir.mkdir(parents=True, exist_ok=True)

    safe_name = Path(upload.filename).name
    stored_file = settings.upload_dir / f"dynamic_{uuid4().hex}_{safe_name}"

    try:
        sha256, size_bytes = await _stream_save_upload(upload, stored_file, settings.upload_max_mb * 1024 * 1024)
    finally:
        await upload.close()

    cache_key = f"scan:dynamic:{sha256}"
    cached = await redis_get(cache_key)
    if cached:
        payload = json.loads(cached)
        payload["from_cache"] = True
        return DynamicScanResponse.model_validate(payload)

    simulation_id = uuid4().hex
    sandbox_dir = settings.dynamic_sandbox_dir / simulation_id

    collector = _SandboxEventCollector()
    observer = Observer()
    observer.schedule(collector, str(sandbox_dir), recursive=True)
    observer.start()

    started_at = time.time()
    try:
        _simulate_safe_file_activity(sandbox_dir=sandbox_dir, simulation_id=simulation_id, steps=4)
        system_metrics = await _capture_system_metrics(
            duration_seconds=settings.dynamic_sim_duration_seconds,
            poll_interval_ms=settings.dynamic_poll_interval_ms,
        )
    finally:
        observer.stop()
        observer.join(timeout=2.0)

    behavior_flags, risk_score = _behavior_from_hash(sha256)
    if len(collector.events) >= 5:
        behavior_flags.append("simulated_high_file_activity")
        risk_score = min(0.99, risk_score + 0.08)

    verdict = _verdict_from_score(risk_score, settings.dynamic_risk_threshold)
    duration_ms = int((time.time() - started_at) * 1000)

    log_path = settings.dynamic_log_dir / f"{simulation_id}.json"
    log_payload = {
        "simulation_id": simulation_id,
        "sha256": sha256,
        "filename": safe_name,
        "size_bytes": size_bytes,
        "behavior_flags": behavior_flags,
        "watchdog_events": collector.events,
        "system_metrics": system_metrics,
        "risk_score": risk_score,
        "verdict": verdict,
        "duration_ms": duration_ms,
        "mode": "safe-simulation-only",
    }
    log_path.write_text(json.dumps(log_payload, indent=2), encoding="utf-8")

    response = DynamicScanResponse(
        simulation_id=simulation_id,
        sha256=sha256,
        filename=safe_name,
        size_bytes=size_bytes,
        behavior_flags=behavior_flags,
        watchdog_events=collector.events,
        system_metrics=system_metrics,
        risk_score=risk_score,
        verdict=verdict,
        duration_ms=duration_ms,
        log_path=str(log_path),
        from_cache=False,
    )

    await redis_setex(cache_key, settings.hash_cache_ttl_seconds, json.dumps(response.model_dump()))
    return response
