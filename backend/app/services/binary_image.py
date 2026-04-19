from __future__ import annotations

from math import ceil
from pathlib import Path

import numpy as np
from PIL import Image


def binary_to_grayscale_image(
    binary_path: Path,
    output_dir: Path,
    image_width: int = 256,
) -> tuple[Path, int, int]:
    """Convert binary bytes to a grayscale PNG image for CNN-friendly static representation."""
    data = binary_path.read_bytes()
    array = np.frombuffer(data, dtype=np.uint8)

    if array.size == 0:
        array = np.zeros((image_width,), dtype=np.uint8)

    image_height = ceil(array.size / image_width)
    padded_size = image_width * image_height

    if array.size < padded_size:
        array = np.pad(array, (0, padded_size - array.size), mode="constant", constant_values=0)

    matrix = array.reshape((image_height, image_width))

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{binary_path.stem}.png"

    image = Image.fromarray(matrix, mode="L")
    image.save(output_path, format="PNG", optimize=True)

    return output_path, image_width, image_height
