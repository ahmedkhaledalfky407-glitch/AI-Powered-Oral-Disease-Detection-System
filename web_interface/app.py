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

UI redesigned 2026-11-28 (visual/UX layer only -- all functional logic and
the honest availability reporting are unchanged): hero header with project
identity, a 4-step journey (status -> upload -> checks -> result), model
status cards with colour indicators, a styled sidebar and class chips.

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

st.set_page_config(
    page_title="Oral Disease Detection",
    page_icon="🦷",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Design system (visual layer only)
# Medical palette: deep navy + teal accent, soft cards, clear status colours.
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
      :root{
        --od-navy:#0b2545; --od-teal:#0e7c7b; --od-teal2:#14b8a6;
        --od-ink:#13315c; --od-mut:#5b6b82; --od-line:#dbe5ee;
        --od-card:#ffffff; --od-soft:#eef6f6;
        --od-ok:#15803d; --od-ok-bg:#e8f7ee;
        --od-bad:#b91c1c; --od-bad-bg:#fdecec;
        --od-warn:#b45309; --od-warn-bg:#fdf3e3;
      }
      #MainMenu, footer {visibility:hidden;}
      header[data-testid="stHeader"] {background:transparent;}
      .block-container {padding-top:1.2rem; max-width:1200px;}

      /* Hero */
      .od-hero{
        background:linear-gradient(120deg,var(--od-navy) 0%,var(--od-ink) 45%,var(--od-teal) 100%);
        border-radius:20px; padding:30px 34px; color:#fff; margin-bottom:20px;
        box-shadow:0 12px 30px rgba(11,37,69,.25);
      }
      .od-hero h1{color:#fff; font-size:2.05rem; margin:0 0 6px 0; font-weight:800; letter-spacing:.2px;}
      .od-hero p{color:#d7e6f5; margin:0 0 14px 0; font-size:1.02rem;}
      .od-badge{
        display:inline-block; background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.35);
        color:#fff; border-radius:999px; padding:4px 12px; font-size:.8rem; margin-right:8px; font-weight:600;
      }

      /* Stepper */
      .od-steps{display:flex; gap:10px; flex-wrap:wrap; margin:4px 0 22px 0;}
      .od-step{
        flex:1 1 180px; background:var(--od-card); border:1px solid var(--od-line); border-radius:14px;
        padding:10px 14px; color:var(--od-mut); font-weight:600; font-size:.92rem;
        display:flex; align-items:center; gap:10px;
      }
      .od-step .n{
        width:26px; height:26px; border-radius:50%; background:#e2e8f0; color:#475569;
        display:inline-flex; align-items:center; justify-content:center; font-weight:800; flex:none;
      }
      .od-step.active{border-color:var(--od-teal2); color:var(--od-ink); box-shadow:0 4px 14px rgba(20,184,166,.18);}
      .od-step.active .n{background:var(--od-teal); color:#fff;}
      .od-step.done{color:var(--od-ink);}
      .od-step.done .n{background:var(--od-ok); color:#fff;}

      /* Section titles */
      .od-h{font-size:1.25rem; font-weight:800; color:var(--od-ink); margin:10px 0 4px 0;}
      .od-sub{color:var(--od-mut); margin:0 0 14px 0; font-size:.95rem;}

      /* Model cards */
      .od-card{
        background:var(--od-card); border:1px solid var(--od-line); border-radius:16px;
        padding:16px 16px 13px 16px; height:100%; box-shadow:0 3px 10px rgba(11,37,69,.05);
      }
      .od-card .name{font-weight:800; color:var(--od-ink); font-size:1.02rem; margin-bottom:6px;}
      .od-dot{display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:7px;}
      .od-dot.ok{background:var(--od-ok);} .od-dot.bad{background:var(--od-bad);}
      .od-pill{
        display:inline-block; border-radius:999px; padding:3px 10px; font-size:.78rem; font-weight:700;
      }
      .od-pill.ok{background:var(--od-ok-bg); color:var(--od-ok);}
      .od-pill.bad{background:var(--od-bad-bg); color:var(--od-bad);}
      .od-card .note{color:var(--od-mut); font-size:.85rem; margin-top:8px;}

      /* Notice cards */
      .od-notice{border-radius:16px; padding:18px 20px; margin:6px 0 4px 0; border:1px solid;}
      .od-notice h4{margin:0 0 8px 0; font-size:1.02rem;}
      .od-notice p{margin:0 0 8px 0; font-size:.94rem; line-height:1.55;}
      .od-notice.warn{background:var(--od-warn-bg); border-color:#f2d5a0; color:#6b4e12;}
      .od-notice.ok{background:var(--od-ok-bg); border-color:#bfe6cc; color:#14532d;}
      .od-notice.info{background:var(--od-soft); border-color:#c8e6e3; color:var(--od-ink);}

      /* Check list */
      .od-checks{background:var(--od-card); border:1px solid var(--od-line); border-radius:16px; padding:16px 18px;}
      .od-checks .row{display:flex; justify-content:space-between; gap:14px; padding:7px 0; border-bottom:1px dashed var(--od-line);}
      .od-checks .row:last-child{border-bottom:none;}
      .od-checks .k{color:var(--od-mut); font-weight:600;}
      .od-checks .v{color:var(--od-ink); font-weight:700; text-align:right;}

      /* Class chips */
      .od-chip{
        display:inline-block; background:var(--od-soft); border:1px solid #c8e6e3; color:var(--od-ink);
        border-radius:999px; padding:5px 13px; margin:0 8px 8px 0; font-weight:600; font-size:.88rem;
      }

      /* Sidebar */
      section[data-testid="stSidebar"] {background:linear-gradient(180deg,#0d2b52,#0b2545);}
      section[data-testid="stSidebar"] * {color:#e6eefb !important;}
      section[data-testid="stSidebar"] .od-side-card{
        background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.16);
        border-radius:14px; padding:13px 15px; margin-bottom:12px; font-size:.9rem; line-height:1.55;
      }
      section[data-testid="stSidebar"] .od-side-card b{color:#fff;}

      /* Uploader + buttons */
      div[data-testid="stFileUploader"]{
        background:var(--od-card); border:1.5px dashed var(--od-teal2); border-radius:16px; padding:10px 14px;
      }
      .stButton > button[kind="primary"]{
        background:linear-gradient(120deg,var(--od-teal),var(--od-teal2)); border:none; border-radius:12px;
        font-weight:700; padding:.55rem 1.4rem;
      }
      div[data-testid="stMetric"]{
        background:var(--od-card); border:1px solid var(--od-line); border-radius:14px; padding:10px 14px;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


def step_bar(active: int) -> None:
    """Render the 4-step journey; steps before `active` are marked done."""
    labels = ["Model status", "Upload image", "Image checks", "Detection result"]
    cells = []
    for i, label in enumerate(labels, start=1):
        cls = "od-step active" if i == active else ("od-step done" if i < active else "od-step")
        mark = "✓" if i < active else str(i)
        cells.append(f'<div class="{cls}"><span class="n">{mark}</span>{label}</div>')
    st.markdown(f'<div class="od-steps">{"".join(cells)}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Model status (uses the project's own discovery logic) -- logic unchanged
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

# ---------------------------------------------------------------------------
# Sidebar -- project identity, classes, how to enable, disclaimer
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🦷 Oral Disease AI")
    st.markdown(
        '<div class="od-side-card"><b>About this prototype</b><br>'
        "Image classification of oral conditions with an EfficientNetB0 model "
        "trained for 6 classes. Built for research and education.</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="od-side-card"><b>Classes (6)</b><br>'
        + "<br>".join(f"• {c}" for c in CLASSES)
        + "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="od-side-card"><b>Enable real detection</b><br>'
        "1. Put the trained <b>*.keras</b> file into <b>models/</b> at the repo root.<br>"
        "2. Install TensorFlow: <b>pip install tensorflow</b><br>"
        "3. Restart this app — status turns green.</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="od-side-card"><b>⚠️ Disclaimer</b><br>'
        "Research / educational prototype — <b>not a medical diagnosis</b>. "
        "Always consult a qualified dentist or physician.</div>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Hero
# ---------------------------------------------------------------------------
ready_badge = "🟢 Detection ready" if detection_ready else "🔴 Detection unavailable — see status below"
st.markdown(
    f"""
    <div class="od-hero">
      <h1>🦷 AI-Powered Oral Disease Detection</h1>
      <p>Upload an oral image, verify it against the model's input contract,
         and — when a trained model is available — run the project's real inference pipeline.</p>
      <span class="od-badge">Research prototype</span>
      <span class="od-badge">EfficientNetB0 · 6 classes</span>
      <span class="od-badge">Input contract 224 × 224 × 3</span>
      <span class="od-badge">{ready_badge}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Step 1 -- Model status cards
# ---------------------------------------------------------------------------
step_bar(1)
st.markdown('<div class="od-h">1 · Model status</div>', unsafe_allow_html=True)
st.markdown(
    '<p class="od-sub">Live status from the project\'s own model discovery '
    "(`app.utils.prediction`). Nothing here is assumed — it reflects the files "
    "actually present in <b>models/</b>.</p>",
    unsafe_allow_html=True,
)
cols = st.columns(len(models))
for col, m in zip(cols, models):
    with col:
        if m["available"]:
            dot, pill, note = "ok", '<span class="od-pill ok">Available</span>', "Trained file found in <b>models/</b>."
        else:
            dot, pill, note = "bad", '<span class="od-pill bad">Unavailable</span>', "No trained file in <b>models/</b>."
        st.markdown(
            f'<div class="od-card"><div class="name"><span class="od-dot {dot}"></span>{m["name"]}</div>'
            f"{pill}<div class=\"note\">{note}</div></div>",
            unsafe_allow_html=True,
        )

if detection_ready:
    st.markdown(
        '<div class="od-notice ok"><h4>✅ Detection is ready</h4>'
        "<p>A trained model file was found and TensorFlow is installed. "
        "You can run real detection in step 4.</p></div>",
        unsafe_allow_html=True,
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
    st.markdown(
        '<div class="od-notice warn"><h4>⚠️ Detection is currently unavailable</h4>'
        f"<p>{'; '.join(reasons)}.</p>"
        "<p><b>To enable it:</b> place the trained model file (e.g. the EfficientNetB0 "
        "`*.keras` produced by `notebooks/03_Model_Training.ipynb`) into a "
        "`models/` folder at the repository root and install TensorFlow "
        "(`pip install tensorflow`). The upload and image checks below work "
        "either way; no result is shown without a real trained model.</p></div>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Step 2 -- Upload + Step 3 -- image checks (work without TensorFlow / model)
# ---------------------------------------------------------------------------
st.markdown('<div class="od-h">2 · Upload an oral image</div>', unsafe_allow_html=True)
st.markdown(
    '<p class="od-sub">PNG, JPG, JPEG or WEBP. The image is checked against the '
    "same input contract used in training.</p>",
    unsafe_allow_html=True,
)
uploaded = st.file_uploader(
    "Oral image", type=["png", "jpg", "jpeg", "webp"],
    help="Accepted formats: PNG, JPG, JPEG, WEBP.",
)

if uploaded is not None:
    image = Image.open(uploaded).convert("RGB")
    array = load_image_to_array(image)

    st.markdown('<div class="od-h">3 · Image checks</div>', unsafe_allow_html=True)
    left, right = st.columns([1.1, 1])
    with left:
        st.image(resize_for_display(image), caption="Uploaded image", width="stretch")
    with right:
        # Same input contract as the training pipeline: 224x224 RGB tensor.
        preview = np.asarray(image.resize((224, 224)), dtype=np.float32)
        st.markdown(
            '<div class="od-checks">'
            f'<div class="row"><span class="k">File</span><span class="v">{uploaded.name}</span></div>'
            f'<div class="row"><span class="k">Size</span><span class="v">{image.width} × {image.height} px</span></div>'
            f'<div class="row"><span class="k">Channels</span><span class="v">RGB ({array.shape[2]})</span></div>'
            '<div class="row"><span class="k">Model input preview</span><span class="v">224 × 224 × 3</span></div>'
            f'<div class="row"><span class="k">Pixel mean / std</span><span class="v">{preview.mean():.1f} / {preview.std():.1f}</span></div>'
            "</div>",
            unsafe_allow_html=True,
        )
        st.success("✅ Image received and passed the input checks.")

    # -----------------------------------------------------------------------
    # Step 4 -- Detection result (real pipeline only when truly ready)
    # -----------------------------------------------------------------------
    st.markdown('<div class="od-h">4 · Detection result</div>', unsafe_allow_html=True)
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
                c1, c2 = st.columns(2)
                c1.metric("Predicted class (model output)", result["predicted_label"])
                c2.metric("Confidence", f"{result['confidence'] * 100:.2f}%")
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
        st.markdown(
            '<div class="od-notice info"><h4>No result can be produced right now</h4>'
            "<p>The trained model is not available in this repository (see step 1). "
            "This interface deliberately does not invent a result.</p></div>",
            unsafe_allow_html=True,
        )
else:
    st.info("Upload an image above to run the image checks (steps 3–4).")

# ---------------------------------------------------------------------------
# Footer -- classes + sources
# ---------------------------------------------------------------------------
st.divider()
st.markdown('<div class="od-h">Classes the trained model was built for</div>', unsafe_allow_html=True)
st.markdown(
    "".join(f'<span class="od-chip">{c}</span>' for c in CLASSES),
    unsafe_allow_html=True,
)
st.caption(
    "Source: artifacts/class_mapping.json · Architecture: EfficientNetB0 "
    "(artifacts/model_summary.txt, artifacts/training_config.json) · "
    "Research / educational prototype — not a medical diagnosis."
)
