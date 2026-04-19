from __future__ import annotations

import json
from pathlib import Path
from threading import Lock

import numpy as np
import onnxruntime as ort
from PIL import Image


class OnnxInferenceService:
    def __init__(self, model_path: Path, metadata_path: Path, use_gpu: bool = True) -> None:
        self.model_path = model_path
        self.metadata_path = metadata_path
        self.use_gpu = use_gpu
        self._session: ort.InferenceSession | None = None
        self._input_name: str | None = None
        self._class_names: list[str] = ["benign", "malicious"]
        self._image_size = 224
        self._lock = Lock()

    def _providers(self) -> list[str]:
        available = ort.get_available_providers()
        if self.use_gpu and "CUDAExecutionProvider" in available:
            return ["CUDAExecutionProvider", "CPUExecutionProvider"]
        return ["CPUExecutionProvider"]

    def _load_metadata(self) -> None:
        if not self.metadata_path.exists():
            return
        raw = json.loads(self.metadata_path.read_text(encoding="utf-8"))
        classes = raw.get("class_names")
        if isinstance(classes, list) and classes:
            self._class_names = [str(item) for item in classes]
        self._image_size = int(raw.get("image_size", self._image_size))

    def _ensure_session(self) -> None:
        with self._lock:
            if self._session is not None:
                return
            if not self.model_path.exists():
                return

            self._load_metadata()
            self._session = ort.InferenceSession(str(self.model_path), providers=self._providers())
            self._input_name = self._session.get_inputs()[0].name

    def reload(self) -> None:
        with self._lock:
            self._session = None
            self._input_name = None
        self._ensure_session()

    def _preprocess(self, image_path: Path) -> np.ndarray:
        image = Image.open(image_path).convert("L")
        image = image.resize((self._image_size, self._image_size))

        arr = np.asarray(image, dtype=np.float32) / 255.0
        arr = np.stack([arr, arr, arr], axis=0)

        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(3, 1, 1)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(3, 1, 1)
        arr = (arr - mean) / std

        return np.expand_dims(arr, axis=0).astype(np.float32)

    def predict(self, image_path: Path) -> dict[str, float | str] | None:
        self._ensure_session()
        if self._session is None or self._input_name is None:
            return None

        input_tensor = self._preprocess(image_path)
        outputs = self._session.run(None, {self._input_name: input_tensor})

        logits = outputs[0][0]
        logits = logits - np.max(logits)
        exp = np.exp(logits)
        probs = exp / np.sum(exp)

        class_idx = int(np.argmax(probs))
        confidence = float(probs[class_idx])
        label = self._class_names[class_idx] if class_idx < len(self._class_names) else str(class_idx)

        return {
            "label": label,
            "confidence": confidence,
        }
