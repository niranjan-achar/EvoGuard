from __future__ import annotations

from pathlib import Path

from app.core.config import get_settings
from app.ml.inference import OnnxInferenceService

_service: OnnxInferenceService | None = None


def get_inference_service() -> OnnxInferenceService:
    global _service
    if _service is None:
        settings = get_settings()
        _service = OnnxInferenceService(
            model_path=Path(settings.model_onnx_path),
            metadata_path=Path(settings.model_metadata_path),
            use_gpu=settings.onnx_use_gpu,
        )
    return _service


def reload_inference_service() -> bool:
    service = get_inference_service()
    service.reload()
    return service.model_path.exists()


def run_onnx_prediction(image_path: Path) -> dict[str, float | str] | None:
    service = get_inference_service()
    return service.predict(image_path)
