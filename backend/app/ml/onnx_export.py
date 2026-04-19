from __future__ import annotations

import json
from pathlib import Path

import torch
from app.ml.model import build_mobilenetv2_classifier


def export_pytorch_to_onnx(
    checkpoint_path: Path,
    metadata_path: Path,
    onnx_output_path: Path,
) -> Path:
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    class_names = metadata["class_names"]
    image_size = int(metadata["image_size"])

    model = build_mobilenetv2_classifier(num_classes=len(class_names), freeze_base=False)
    state = torch.load(checkpoint_path, map_location="cpu")
    model.load_state_dict(state)
    model.eval()

    dummy_input = torch.randn(1, 3, image_size, image_size)

    onnx_output_path.parent.mkdir(parents=True, exist_ok=True)
    torch.onnx.export(
        model,
        dummy_input,
        str(onnx_output_path),
        input_names=["input"],
        output_names=["logits"],
        dynamic_axes={"input": {0: "batch_size"}, "logits": {0: "batch_size"}},
        opset_version=17,
        do_constant_folding=True,
    )

    return onnx_output_path
