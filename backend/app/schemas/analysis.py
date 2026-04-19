from pydantic import BaseModel, Field


class PEFeatureSet(BaseModel):
    is_pe: bool
    machine: int
    number_of_sections: int
    time_date_stamp: int
    entry_point: int
    image_base: int
    subsystem: int
    dll_characteristics: int
    size_of_image: int
    import_count: int
    export_count: int
    section_entropy_mean: float
    section_entropy_max: float


class StaticFeatureBundle(BaseModel):
    image_path: str = Field(..., description="Path to generated grayscale image from binary bytes")
    image_width: int = Field(..., description="Width used in byte-to-image conversion")
    image_height: int = Field(..., description="Height inferred from sample size")
    pe_features: PEFeatureSet
    feature_vector: dict[str, float] = Field(..., description="Compact numeric features for ML pipeline")


class ModelPrediction(BaseModel):
    label: str = Field(..., description="Predicted class label from MobileNetV2 ONNX model")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Softmax confidence for predicted label")


class StaticScanResponse(BaseModel):
    sha256: str = Field(..., description="SHA-256 hash of submitted sample")
    filename: str = Field(..., description="Original uploaded filename")
    size_bytes: int = Field(..., description="Uploaded file size in bytes")
    yara_matches: list[str] = Field(default_factory=list, description="Matched YARA rule names")
    static_features: StaticFeatureBundle
    model_prediction: ModelPrediction | None = None
    threat_score: float = Field(..., ge=0.0, le=1.0, description="Static threat score")
    from_cache: bool = Field(default=False, description="True if returned from Redis hash cache")


class DynamicSystemMetric(BaseModel):
    cpu_percent: float
    memory_percent: float
    process_count: int
    bytes_sent: int
    bytes_recv: int
    timestamp: float


class DynamicScanResponse(BaseModel):
    simulation_id: str
    sha256: str
    filename: str
    size_bytes: int
    behavior_flags: list[str] = Field(default_factory=list)
    watchdog_events: list[str] = Field(default_factory=list)
    system_metrics: list[DynamicSystemMetric] = Field(default_factory=list)
    risk_score: float = Field(..., ge=0.0, le=1.0)
    verdict: str
    duration_ms: int
    log_path: str
    from_cache: bool = False
