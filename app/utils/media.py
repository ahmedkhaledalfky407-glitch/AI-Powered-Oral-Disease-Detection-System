from __future__ import annotations

import base64
from io import BytesIO
from pathlib import Path

from PIL import Image


def media_image(path: Path):
    """Return a displayable image for a local media path.

    Prefers the real image file when it exists. Otherwise falls back to a
    base64 text companion (``<name>.b64``) stored next to it and decoded in
    memory: the GitHub connector used to publish this repository transfers
    UTF-8 text only, so the generated media ships as base64 text and is
    decoded locally at runtime. No external URLs are ever used.
    """
    if path.exists():
        return str(path)
    b64_path = path.with_name(path.name + ".b64")
    if b64_path.exists():
        raw = base64.b64decode(b64_path.read_text(encoding="ascii"))
        return Image.open(BytesIO(raw))
    return str(path)
