"""Model discovery, status and real inference for App V2.

Discovery mirrors the project's own contract (``app/utils/prediction.py``):
scan ``models/`` for ``*.keras``/``*.h5`` files and map file names onto the
project catalog. Inference is REAL ONLY: a model is loaded from disk with
TensorFlow and run on the uploaded image. Unlike the original helper, this
service NEVER builds an untrained fallback model — when no trained file (or
no TensorFlow) exists, prediction is refused with explicit reasons.
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np

from ..config import CLASSES, INPUT_CONTRACT, MODELS_DIR
from ..errors import ApiError

# The project's catalog (same ids/names as app/utils/prediction.py).
MODEL_CATALOG: list[dict] = [
    {"id": "custom_cnn", "name": "Custom CNN"},
    {"id": "mobilenetv2", "name": "MobileNetV2"},
    {"id": "efficientnetb3", "name": "EfficientNetB3"},
    {"id": "densenet121", "name": "DenseNet121"},
]

_model_cache: dict[str, object] = {}


def _catalog_entry_for(path: Path) -> dict:
    stem = path.stem.lower()
    if "custom" in stem or "cnn" in stem:
        entry = MODEL_CATALOG[0]
    elif "mobilenet" in stem:
        entry = MODEL_CATALOG[1]
    elif "densenet" in stem or "dense" in stem:
        entry = MODEL_CATALOG[3]
    else:  # efficientnet / stage1 / effnet / anything else — project default
        entry = MODEL_CATALOG[2]
    return {"id": entry["id"], "name": entry["name"]}


def discover_models() -> list[dict]:
    """Real scan of ``models/`` — the single source of truth for status."""
    files = sorted(MODELS_DIR.glob("*.keras")) + sorted(MODELS_DIR.glob("*.h5"))
    if not files:
        return [
            {**entry, "file": None, "path": None, "available": False}
            for entry in MODEL_CATALOG
        ]
    discovered = []
    for f in files:
        base = _catalog_entry_for(f)
        discovered.append(
            {**base, "file": f.name, "path": str(f), "available": True}
        )
    return discovered


def tensorflow_available() -> bool:
    try:
        import tensorflow  # noqa: F401
        return True
    except Exception:
        return False


def status() -> dict:
    models = discover_models()
    available = [m for m in models if m["available"]]
    tf_ok = tensorflow_available()
    ready = bool(available) and tf_ok
    reasons: list[str] = []
    if not available:
        reasons.append(
            "No trained model file exists in the `models/` directory — the "
            "trained weights were never committed to this repository "
            "(`.gitignore` excludes `*.keras` and `models/`)."
        )
    if not tf_ok:
        reasons.append(
            "TensorFlow is not installed in this environment (it is absent "
            "from the project's requirements)."
        )
    return {
        "models": models,
        "available_model_ids": [m["id"] for m in available],
        "tensorflow": tf_ok,
        "detection_ready": ready,
        "reasons": reasons,
        "classes": CLASSES,
        "input_contract": INPUT_CONTRACT,
    }


def _load_model(path: str):
    if path not in _model_cache:
        import tensorflow as tf

        _model_cache[path] = tf.keras.models.load_model(path, compile=False)
    return _model_cache[path]


def _preprocess(image_array: np.ndarray, model_id: str):
    """Same preprocessing contract as the project's training pipeline
    (``app/utils/preprocessing.py``): resize to 224×224 float32, then the
    backbone-specific input scaling."""
    import tensorflow as tf

    image = tf.convert_to_tensor(image_array, dtype=tf.float32)
    image = tf.image.resize(image, (224, 224))
    key = model_id.lower()
    if key.startswith("mobilenet"):
        image = tf.keras.applications.mobilenet_v2.preprocess_input(image)
    elif key.startswith("efficientnet"):
        image = tf.keras.applications.efficientnet.preprocess_input(image)
    elif key.startswith("densenet"):
        image = tf.keras.applications.densenet.preprocess_input(image)
    else:
        image = tf.cast(image / 255.0, tf.float32)
    return tf.expand_dims(image, axis=0)


def predict(image_array: np.ndarray, model_id: str) -> dict:
    """Run genuine inference — or raise ApiError(503) with the real reasons.

    ``image_array`` is an RGB uint8 numpy array of the uploaded image.
    """
    current = status()
    if not current["detection_ready"]:
        raise ApiError(
            503, "Detection is currently unavailable.", reasons=current["reasons"]
        )
    entry = next(
        (m for m in current["models"] if m["id"] == model_id and m["available"]),
        None,
    )
    if entry is None:
        raise ApiError(
            503,
            "The selected model has no trained file on disk, so no result can be produced.",
        )
    model_path = entry["path"]
    if not model_path or not Path(model_path).is_file():
        raise ApiError(503, "The model file recorded for this entry is missing on disk.")

    t0 = time.perf_counter()
    tensor = _preprocess(image_array, model_id)
    preprocess_ms = round((time.perf_counter() - t0) * 1000, 1)

    model = _load_model(model_path)
    t1 = time.perf_counter()
    logits = model(tensor, training=False)
    probs = np.asarray(logits[0]).astype(float)
    inference_ms = round((time.perf_counter() - t1) * 1000, 1)

    order = np.argsort(probs)[::-1]
    ranked = [
        {"label": CLASSES[int(i)], "probability": round(float(probs[int(i)]), 4)}
        for i in order
    ]
    return {
        "predicted_label": ranked[0]["label"],
        "confidence": ranked[0]["probability"],
        "top_predictions": ranked[:3],
        "probabilities": ranked,
        "model_id": model_id,
        "model_source": model_path,
        "preprocessing_ms": preprocess_ms,
        "inference_ms": inference_ms,
        "disclaimer": "Model output only — not a medical diagnosis.",
    }
