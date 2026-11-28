"""Fast alternative interface for the Oral Disease Detection System.

Why this exists (2026-11-28): the Streamlit interfaces work, but the hosted
Streamlit deployment boots slowly -- ``requirements.txt`` pulls a heavy
stack (pandas, matplotlib, seaborn, plotly, scikit-learn, Streamlit itself)
that the interface never uses, and free Streamlit hosting sleeps when idle,
so the first visit pays a full cold start.

This FastAPI version serves the same honest interface with a minimal stack
(FastAPI + uvicorn + numpy + Pillow). It reuses the project's own model
discovery (``app.utils.prediction``), class mapping and preprocessing, and:

- shows the real availability status of every catalog model;
- accepts an image upload and runs the same real input checks
  (format, size, 224x224x3 preprocessing contract);
- runs the project's genuine inference pipeline **only** when a trained
  model file is present in ``models/`` *and* TensorFlow is installed;
- otherwise states plainly that detection is unavailable and why --
  it never fabricates a diagnosis.

Run from the repository root:

    pip install -r fast_interface/requirements.txt
    uvicorn fast_interface.main:app --host 0.0.0.0 --port 7860

This is a research/educational prototype. Its output is not a medical
diagnosis.
"""
from __future__ import annotations

from io import BytesIO
from pathlib import Path
import sys

import numpy as np
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.utils.prediction import list_available_models, CLASS_MAPPING  # noqa: E402
from app.utils.preprocessing import load_image_to_array  # noqa: E402

CLASSES: list[str] = CLASS_MAPPING["classes"]
STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Oral Disease Detection — Fast Interface")


def tensorflow_available() -> bool:
    try:
        import tensorflow  # noqa: F401
        return True
    except Exception:
        return False


def status_payload() -> dict:
    models = list_available_models()
    available = [m for m in models if m["available"]]
    tf_ok = tensorflow_available()
    ready = bool(available) and tf_ok
    reasons: list[str] = []
    if not available:
        reasons.append(
            "no trained model file exists in the `models/` directory "
            "(the trained `*.keras` weights were never committed to this "
            "repository — `.gitignore` excludes `*.keras`/`models/`)"
        )
    if not tf_ok:
        reasons.append(
            "TensorFlow is not installed in this environment "
            "(it is missing from `requirements.txt`)"
        )
    return {
        "models": [
            {"id": m["id"], "name": m["name"], "available": bool(m["available"])}
            for m in models
        ],
        "available_model_ids": [m["id"] for m in available],
        "tensorflow": tf_ok,
        "detection_ready": ready,
        "reasons": reasons,
        "classes": CLASSES,
    }


@app.get("/healthz")
def healthz() -> dict:
    return {"ok": True}


@app.get("/api/status")
def api_status() -> dict:
    return status_payload()


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


def _checks(image: Image.Image, filename: str) -> dict:
    array = load_image_to_array(image)
    preview = np.asarray(image.resize((224, 224)), dtype=np.float32)
    return {
        "file": filename,
        "width": image.width,
        "height": image.height,
        "channels": int(array.shape[2]),
        "model_input": "224 × 224 × 3",
        "pixel_mean": round(float(preview.mean()), 1),
        "pixel_std": round(float(preview.std()), 1),
        "passed": True,
    }


@app.post("/api/check")
async def api_check(file: UploadFile = File(...)) -> JSONResponse:
    raw = await file.read()
    try:
        image = Image.open(BytesIO(raw)).convert("RGB")
    except Exception:
        return JSONResponse(
            {"passed": False, "error": "The uploaded file could not be read as an image."},
            status_code=400,
        )
    return JSONResponse(_checks(image, file.filename or "upload"))


@app.post("/api/predict")
async def api_predict(
    file: UploadFile = File(...), model_id: str = Form(...)
) -> JSONResponse:
    status = status_payload()
    if not status["detection_ready"]:
        return JSONResponse(
            {
                "error": "Detection is currently unavailable.",
                "reasons": status["reasons"],
            },
            status_code=503,
        )
    raw = await file.read()
    image = Image.open(BytesIO(raw)).convert("RGB")
    array = load_image_to_array(image)

    from app.utils.prediction import build_model_from_catalog, predict_with_model
    from app.utils.preprocessing import preprocess_and_time

    model, model_path, loaded = build_model_from_catalog(model_id)
    if not loaded:
        return JSONResponse(
            {"error": "The selected entry did not load a trained file from disk, so no result is shown."},
            status_code=503,
        )
    tensor, preprocess_ms = preprocess_and_time(array, model_id)
    result = predict_with_model(model, tensor, model_id)
    return JSONResponse(
        {
            "predicted_label": result["predicted_label"],
            "confidence": result["confidence"],
            "top_predictions": result["top_predictions"],
            "model_source": str(model_path),
            "inference_ms": result["inference_ms"],
            "preprocessing_ms": round(float(preprocess_ms), 1),
            "disclaimer": "Model output only — not a medical diagnosis.",
        }
    )
