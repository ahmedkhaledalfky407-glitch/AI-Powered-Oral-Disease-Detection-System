"""Central configuration for the App V2 backend.

Path contract (same as the rest of the project):
- the repository root holds ``models/`` (trained ``*.keras``/``*.h5`` files,
  git-ignored) and ``artifacts/class_mapping.json`` (the 6 class names).
- ``ORAL_REPO_ROOT`` may override the repository root (used in tests);
  by default it is the parent of the ``app_v2/`` folder.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
APP_V2_DIR = BACKEND_DIR.parent
REPO_ROOT = Path(os.environ.get("ORAL_REPO_ROOT", APP_V2_DIR.parent)).resolve()
MODELS_DIR = REPO_ROOT / "models"
ARTIFACTS_DIR = REPO_ROOT / "artifacts"
FRONTEND_DIR = APP_V2_DIR / "frontend"

INPUT_SIZE = 224
INPUT_SHAPE = (224, 224, 3)
INPUT_CONTRACT = "224 × 224 × 3"
MAX_UPLOAD_BYTES = 12 * 1024 * 1024  # 12 MB upload guard

FALLBACK_CLASSES = [
    "Calculus",
    "Caries",
    "Gingivitis",
    "Ulcers",
    "Tooth Discoloration",
    "Hypodontia",
]


def load_classes() -> list[str]:
    """Class names from the project's own artifacts, with a literal fallback
    identical to ``artifacts/class_mapping.json``."""
    try:
        data = json.loads((ARTIFACTS_DIR / "class_mapping.json").read_text(encoding="utf-8"))
        classes = data.get("classes") or []
        if classes:
            return [str(c) for c in classes]
    except Exception:
        pass
    return list(FALLBACK_CLASSES)


CLASSES: list[str] = load_classes()
