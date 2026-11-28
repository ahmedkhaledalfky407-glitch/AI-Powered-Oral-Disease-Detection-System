"""Standalone web interface for the AI-Powered Oral Disease Detection System.

Added 2026-11-28 as a self-contained entrypoint that works with what is
actually present in this repository:

- It reuses the project's own model discovery (``app.utils.prediction``),
  class mapping (``artifacts/class_mapping.json``) and image utilities.
- If a trained model file exists in ``models/`` *and* TensorFlow is
  installed, it runs the project's real inference pipeline.
- If the trained model is missing (the current state of this repo: the
  ``*.keras`` weights were never committed -- they are excluded by
  ``.gitignore``), it says so plainly and does NOT fabricate a diagnosis.
  The upload, preview and preprocessing checks still work.

Run from the repository root:

    pip install -r requirements.txt
    streamlit run web_interface/app.py

This is a research/educational prototype. Its output is not a medical
diagnosis.
"""
from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import streamlit as st
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.utils.prediction import list_available_models, CLASS_MAPPING  # noqa: E402
from app.utils.image_utils import resize_for_display  # noqa: E402
from app.utils.preprocessing import load_image_to_array  # noqa: E402

CLASSES: list[str] = CLASS_MAPPING["classes"]
MODELS_DIR = ROOT / "models"

st.set_page_config(page_title="Oral Disease Detection", page_icon="🦷", layout="wide")

st.title("🦷 AI-Powered Oral Disease Detection")
st.caption(
    "Research / educational prototype — not a medical diagnosis. "
    "Always consult a qualified dentist or physician."
)

# ---------------------------------------------------------------------------
# Model status (uses the project's own discovery logic)
# ---------------------------------------------------------------------------
def tensorflow_available() -> bool:
    try:
        import tensorflow  # noqa: F401
        return True
    except Exception:
        return False


models = list_available_models()
available_models = [m for m in models if m["available"]]
tf_ok = tensorflow_available()
detection_ready = bool(available_models) and tf_ok

st.subheader("Model status")
cols = st.columns(len(models))
for col, m in zip(cols, models):
    with col:
        if m["available"]:
            st.success(f"**{m['name']}**\n\nTrained file found")
        else:
            st.error(f"**{m['name']}**\n\nNo trained file in `models/`")

if detection_ready:
    st.success(
        "Detection is ready: a trained model file was found and TensorFlow is installed."
    )
else:
    reasons = []
    if not available_models:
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
    st.warning(
        "**Detection is currently unavailable** — " + "; ".join(reasons) + ".\n\n"
        "To enable it: place the trained model file (e.g. the EfficientNetB0 "
        "`*.keras` produced by `notebooks/03_Model_Training.ipynb`) into a "
        "`models/` folder at the repository root and install TensorFlow "
        "(`pip install tensorflow`). The upload and image checks below work "
        "either way; no result is shown without a real trained model."
    )

st.divider()

# ---------------------------------------------------------------------------
# Upload + image checks (work without TensorFlow / model)
# ---------------------------------------------------------------------------
st.subheader("Upload an oral image")
uploaded = st.file_uploader(
    "Oral image", type=["png", "jpg", "jpeg", "webp"],
    help="Accepted formats: PNG, JPG, JPEG, WEBP.",
)

if uploaded is not None:
    image = Image.open(uploaded).convert("RGB")
    array = load_image_to_array(image)

    left, right = st.columns([1.1, 1])
    with left:
        st.image(resize_for_display(image), caption="Uploaded image", width="stretch")
    with right:
        st.markdown("**Image checks**")
        st.write(f"- File: `{uploaded.name}`")
        st.write(f"- Size: {image.width} × {image.height} px")
        st.write(f"- Channels: RGB ({array.shape[2]})")
        # Same input contract as the training pipeline: 224x224 RGB tensor.
        preview = np.asarray(image.resize((224, 224)), dtype=np.float32)
        st.write("- Model input preview: 224 × 224 × 3 (project preprocessing contract)")
        st.write(f"- Pixel mean / std: {preview.mean():.1f} / {preview.std():.1f}")
        st.success("Image received and passed the input checks.")

    st.divider()
    st.subheader("Detection result")

    if detection_ready:
        model_ids = [m["id"] for m in available_models]
        selected = st.selectbox("Trained model", model_ids)
        if st.button("Run detection", type="primary"):
            from app.utils.prediction import build_model_from_catalog, predict_with_model
            from app.utils.preprocessing import preprocess_and_time

            with st.spinner("Running inference with the trained model..."):
                model, model_path, loaded = build_model_from_catalog(selected)
                tensor, preprocess_ms = preprocess_and_time(array, selected)
                result = predict_with_model(model, tensor, selected)
            if not loaded:
                st.error(
                    "The selected entry did not load a trained file from disk, "
                    "so no result is shown."
                )
            else:
                st.metric("Predicted class (model output)", result["predicted_label"])
                st.metric("Confidence", f"{result['confidence'] * 100:.2f}%")
                st.caption(
                    f"Model source: {model_path} · Inference: {result['inference_ms']} ms · "
                    f"Preprocessing: {preprocess_ms:.1f} ms"
                )
                st.markdown("**Top-3**")
                for label, score in result["top_predictions"]:
                    st.progress(float(score), text=f"{label}: {score:.2%}")
                st.caption(
                    "Model output only — not a medical diagnosis. Consult a qualified dentist."
                )
    else:
        st.info(
            "No detection result can be produced right now because the trained "
            "model is not available in this repository (see Model status above). "
            "This interface deliberately does not invent a result."
        )
else:
    st.info("Upload an image to run the image checks.")

st.divider()
st.subheader("Classes the trained model was built for")
st.write(", ".join(CLASSES))
st.caption(
    "Source: artifacts/class_mapping.json · Architecture: EfficientNetB0 "
    "(artifacts/model_summary.txt, artifacts/training_config.json)"
)
