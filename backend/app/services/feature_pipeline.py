from __future__ import annotations

from pathlib import Path

from app.services.binary_image import binary_to_grayscale_image
from app.services.pe_features import extract_pe_features


def build_static_feature_bundle(
    file_path: Path,
    image_output_dir: Path,
    image_width: int,
) -> dict[str, object]:
    image_path, width, height = binary_to_grayscale_image(file_path, image_output_dir, image_width)
    pe_features = extract_pe_features(file_path)

    feature_vector = {
        "file_size_kb": round(file_path.stat().st_size / 1024.0, 3),
        "is_pe": float(1.0 if bool(pe_features.get("is_pe", False)) else 0.0),
        "number_of_sections": float(pe_features.get("number_of_sections", 0)),
        "import_count": float(pe_features.get("import_count", 0)),
        "export_count": float(pe_features.get("export_count", 0)),
        "section_entropy_mean": float(pe_features.get("section_entropy_mean", 0.0)),
        "section_entropy_max": float(pe_features.get("section_entropy_max", 0.0)),
    }

    return {
        "image_path": str(image_path),
        "image_width": width,
        "image_height": height,
        "pe_features": pe_features,
        "feature_vector": feature_vector,
    }
