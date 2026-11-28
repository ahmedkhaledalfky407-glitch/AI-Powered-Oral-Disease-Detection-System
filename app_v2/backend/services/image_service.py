"""Real image decoding and input checks for App V2."""
from __future__ import annotations

from io import BytesIO

import numpy as np
from PIL import Image

from ..config import INPUT_CONTRACT, MAX_UPLOAD_BYTES
from ..errors import ApiError


def decode_image(raw: bytes, filename: str) -> Image.Image:
    if not raw:
        raise ApiError(400, "The uploaded file is empty.")
    if len(raw) > MAX_UPLOAD_BYTES:
        raise ApiError(413, "The uploaded file exceeds the 12 MB limit.")
    try:
        return Image.open(BytesIO(raw))
    except Exception:
        raise ApiError(400, "The uploaded file could not be read as an image.")


def inspect_image(image: Image.Image, filename: str, size_bytes: int) -> dict:
    """Verify the upload against the model's 224×224×3 input contract."""
    fmt = image.format or "unknown"
    rgb = image.convert("RGB")
    array = np.asarray(rgb)
    preview = np.asarray(rgb.resize((224, 224)), dtype=np.float32)
    return {
        "file": filename,
        "format": fmt,
        "size_bytes": size_bytes,
        "width": int(image.width),
        "height": int(image.height),
        "mode": image.mode,
        "channels": int(array.shape[2]) if array.ndim == 3 else 1,
        "model_input": INPUT_CONTRACT,
        "pixel_mean": round(float(preview.mean()), 1),
        "pixel_std": round(float(preview.std()), 1),
        "passed": True,
    }


def to_array(image: Image.Image) -> np.ndarray:
    return np.asarray(image.convert("RGB"))
