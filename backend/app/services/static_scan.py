from __future__ import annotations

import hashlib
import json
from pathlib import Path
from uuid import uuid4

from app.core.config import get_settings
from app.schemas.analysis import StaticScanResponse
from app.services.feature_pipeline import build_static_feature_bundle
from app.services.model_inference import run_onnx_prediction
from app.services.redis_client import redis_get, redis_setex
from app.services.yara_scanner import scan_file
from fastapi import HTTPException, UploadFile
from pydantic import ValidationError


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


def _threat_score_from_yara(match_count: int) -> float:
    if match_count <= 0:
        return 0.03
    return min(0.15 + (0.18 * match_count), 0.99)


def _combine_threat_score(yara_score: float, model_prediction: dict[str, float | str] | None) -> float:
    if model_prediction is None:
        return yara_score

    label = str(model_prediction.get("label", "")).lower()
    confidence = float(model_prediction.get("confidence", 0.0))

    if label in {"malicious", "malware", "trojan", "ransomware", "worm"}:
        return min(0.45 * yara_score + 0.55 * confidence, 0.999)

    return min(0.65 * yara_score + 0.35 * (1.0 - confidence), 0.999)


async def run_static_scan(upload: UploadFile) -> StaticScanResponse:
    settings = get_settings()

    if not upload.filename:
        raise HTTPException(status_code=400, detail="File name is required")

    file_extension = Path(upload.filename).suffix.lower()
    if file_extension not in settings.allowed_extension_set:
        raise HTTPException(status_code=400, detail=f"Unsupported extension: {file_extension}")

    settings.upload_dir.mkdir(parents=True, exist_ok=True)

    safe_name = Path(upload.filename).name
    file_id = uuid4().hex
    stored_file = settings.upload_dir / f"{file_id}_{safe_name}"

    try:
        sha256, size_bytes = await _stream_save_upload(upload, stored_file, settings.upload_max_mb * 1024 * 1024)
    finally:
        await upload.close()

    cache_key = f"scan:static:{sha256}"
    cached = await redis_get(cache_key)
    if cached:
        try:
            cached_payload = json.loads(cached)
            cached_response = StaticScanResponse.model_validate(cached_payload)
            cached_response.from_cache = True
            return cached_response
        except (ValidationError, json.JSONDecodeError):
            pass

    yara_matches = scan_file(stored_file)
    static_features = build_static_feature_bundle(
        file_path=stored_file,
        image_output_dir=settings.static_image_dir,
        image_width=settings.static_image_width,
    )
    model_prediction = run_onnx_prediction(Path(static_features["image_path"]))
    yara_score = _threat_score_from_yara(len(yara_matches))

    response = StaticScanResponse(
        sha256=sha256,
        filename=safe_name,
        size_bytes=size_bytes,
        yara_matches=yara_matches,
        static_features=static_features,
        model_prediction=model_prediction,
        threat_score=_combine_threat_score(yara_score, model_prediction),
        from_cache=False,
    )

    await redis_setex(cache_key, settings.hash_cache_ttl_seconds, json.dumps(response.model_dump()))
    return response
