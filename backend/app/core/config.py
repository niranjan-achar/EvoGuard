from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = Field(default="Aegis-AI API", alias="APP_NAME")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")

    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    celery_broker_url: str = Field(default="redis://localhost:6379/1", alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(default="redis://localhost:6379/2", alias="CELERY_RESULT_BACKEND")

    aws_region: str = Field(default="us-east-1", alias="AWS_REGION")
    s3_bucket_dataset: str = Field(default="aegis-ai-dataset", alias="S3_BUCKET_DATASET")
    s3_bucket_models: str = Field(default="aegis-ai-models", alias="S3_BUCKET_MODELS")

    model_onnx_path: Path = Field(default=Path("artifacts/models/mobilenetv2.onnx"), alias="MODEL_ONNX_PATH")
    model_checkpoint_path: Path = Field(default=Path("artifacts/models/mobilenetv2.pt"), alias="MODEL_CHECKPOINT_PATH")
    model_metadata_path: Path = Field(default=Path("artifacts/models/model_metadata.json"), alias="MODEL_METADATA_PATH")
    model_version: str = Field(default="0.0.1", alias="MODEL_VERSION")
    model_dataset_dir: Path = Field(default=Path("datasets/images"), alias="MODEL_DATASET_DIR")
    model_input_size: int = Field(default=224, alias="MODEL_INPUT_SIZE")
    model_batch_size: int = Field(default=16, alias="MODEL_BATCH_SIZE")
    model_learning_rate: float = Field(default=1e-3, alias="MODEL_LEARNING_RATE")
    model_epochs_frozen: int = Field(default=3, alias="MODEL_EPOCHS_FROZEN")
    model_epochs_finetune: int = Field(default=2, alias="MODEL_EPOCHS_FINETUNE")
    onnx_use_gpu: bool = Field(default=True, alias="ONNX_USE_GPU")

    upload_max_mb: int = Field(default=50, alias="UPLOAD_MAX_MB")
    allowed_extensions: str = Field(default=".exe,.dll,.bin,.dat", alias="ALLOWED_EXTENSIONS")
    upload_dir: Path = Field(default=Path("uploads"), alias="UPLOAD_DIR")
    static_image_dir: Path = Field(default=Path("artifacts/static-images"), alias="STATIC_IMAGE_DIR")
    static_image_width: int = Field(default=256, alias="STATIC_IMAGE_WIDTH")
    dynamic_sandbox_dir: Path = Field(default=Path("artifacts/dynamic-sandbox"), alias="DYNAMIC_SANDBOX_DIR")
    dynamic_log_dir: Path = Field(default=Path("artifacts/dynamic-logs"), alias="DYNAMIC_LOG_DIR")
    dynamic_sim_duration_seconds: int = Field(default=4, alias="DYNAMIC_SIM_DURATION_SECONDS")
    dynamic_poll_interval_ms: int = Field(default=500, alias="DYNAMIC_POLL_INTERVAL_MS")
    dynamic_risk_threshold: float = Field(default=0.7, alias="DYNAMIC_RISK_THRESHOLD")
    yara_rules_path: Path = Field(default=Path("rules/malware_rules.yar"), alias="YARA_RULES_PATH")

    rate_limit_requests: int = Field(default=60, alias="RATE_LIMIT_REQUESTS")
    rate_limit_window_seconds: int = Field(default=60, alias="RATE_LIMIT_WINDOW_SECONDS")

    hash_cache_ttl_seconds: int = Field(default=3600, alias="HASH_CACHE_TTL_SECONDS")

    @property
    def allowed_extension_set(self) -> set[str]:
        return {ext.strip().lower() for ext in self.allowed_extensions.split(",") if ext.strip()}


@lru_cache
def get_settings() -> Settings:
    return Settings()
