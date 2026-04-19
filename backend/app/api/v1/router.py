from app.schemas.analysis import DynamicScanResponse, StaticScanResponse
from app.services.dynamic_analysis import run_dynamic_sandbox_scan
from app.services.model_inference import get_inference_service, reload_inference_service
from app.services.static_scan import run_static_scan
from fastapi import APIRouter, File, UploadFile

router = APIRouter()


@router.get("/health", tags=["system"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "aegis-ai-api"}


@router.post("/scan/static", tags=["analysis"], response_model=StaticScanResponse)
async def static_scan(file: UploadFile = File(...)) -> StaticScanResponse:
    return await run_static_scan(file)


@router.post("/scan/dynamic", tags=["analysis"], response_model=DynamicScanResponse)
async def dynamic_scan(file: UploadFile = File(...)) -> DynamicScanResponse:
    return await run_dynamic_sandbox_scan(file)


@router.get("/model/status", tags=["model"])
async def model_status() -> dict[str, str | bool]:
    service = get_inference_service()
    return {
        "onnx_model_path": str(service.model_path),
        "metadata_path": str(service.metadata_path),
        "model_exists": service.model_path.exists(),
    }


@router.post("/model/reload", tags=["model"])
async def model_reload() -> dict[str, bool]:
    return {"reloaded": reload_inference_service()}
