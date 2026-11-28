# App V2 — Oral Disease Detection (full rebuild, 2026-11-28)

A complete rebuild of the project's app — new backend **and** new frontend —
created after the previous designs were rejected. Nothing existing was
deleted or replaced: `app/`, `web_interface/` and `fast_interface/` are all
still in the repository; this is an additional, self-contained app.

## Visual identity — "OralScan Clinic"

A clean clinical/medical theme, deliberately unlike the earlier navy→teal
gradient look:

- fresh white/off-white surfaces with a subtle dotted clinical grid,
- medical blue (`#1d6fb8`) as the primary color, calm status colors
  (green = ready, amber = unavailable, red = error),
- a tooth brand mark, a pulse (ECG) line in the header, ✚ motifs,
- card-based clinic dashboard: **1 · Patient image → 2 · Image check →
  3 · Screening result**, plus live model board and the six conditions.

## Structure

```
app_v2/
  backend/
    main.py            FastAPI app factory: routers + error handling + static frontend
    config.py          paths (models/, artifacts/), input contract, classes
    errors.py          uniform JSON API errors
    routers/
      status.py        GET /healthz · GET /api/status
      images.py        POST /api/inspect  (real image checks)
      predict.py       POST /api/predict  (real inference only)
    services/
      model_service.py model discovery, status, disk-only model loading, inference
      image_service.py decoding + 224×224×3 contract checks
  frontend/
    index.html  styles.css  app.js     (no build step)
  requirements.txt     minimal stack (FastAPI, uvicorn, numpy, Pillow)
  Dockerfile           port 7860, build from the repository root
```

## Honesty contract (unchanged, enforced in code)

- Model status is a **real scan** of `models/` at request time, mapped onto
  the project catalog (Custom CNN, MobileNetV2, EfficientNetB3, DenseNet121).
- Image inspection performs real decoding and contract checks.
- Prediction runs **only** when a trained model file exists in `models/`
  **and** TensorFlow is installed. Otherwise the API returns **503 with the
  explicit reasons** and the UI shows them. Unlike the original project
  helper, this backend **never** builds an untrained fallback model and
  never fabricates a result.

Current real status of this repository: no trained model file exists in
`models/` (weights were never committed — `.gitignore` excludes them), so
screening is unavailable until a trained file is added; inspection works.

## Run locally

```bash
pip install -r app_v2/requirements.txt
uvicorn app_v2.backend.main:app --host 0.0.0.0 --port 7860
# open http://localhost:7860
```

## Measured performance & verification (2026-11-28, this machine)

- Startup to first HTTP 200 (`/healthz`), median of 3 runs: **1.21s**
  (runs: 1.22 / 1.18 / 1.21) — same class as `fast_interface/` (documented
  1.10s median) and about half the Streamlit local median (2.18s).
- Endpoint tests actually executed against the running server:
  `/healthz` 200 · `/` 200 with the new UI · `/styles.css` & `/app.js` 200 ·
  `/api/status` 200 (real repo: all 4 models unavailable, both reasons
  listed) · `/api/inspect` 200 with a real PNG (640×480, passed) ·
  `/api/inspect` 400 for a non-image file · `/api/predict` 503 with reasons
  (no model / no TensorFlow) · discovery test with a dummy file in a scratch
  `models/` correctly reported that entry as available while still refusing
  prediction without TensorFlow.

## Activate real screening

1. Place the trained model file (output of `notebooks/03_Model_Training.ipynb`,
   e.g. `*.keras`) into the project's `models/` folder.
2. Run the app in an environment with TensorFlow installed
   (`pip install tensorflow` — CPU build is fine).
3. Reload — status flips to "Screening ready" automatically.

## Deploy live (needs Ahmed's own account)

The app is deploy-ready but **not deployed live** — creating the service is
a step only the account owner can do:

- **Docker hosts (Railway / Render / Fly.io):** create a service from this
  repository with the Dockerfile at `app_v2/Dockerfile` (build context =
  repository root), port **7860**.
- **Hugging Face Spaces:** create a Docker Space from this repo with the
  same Dockerfile and port 7860.
- Free tiers on most hosts also sleep when idle; the win here is the light
  image and ~1s boot after wake. Always-on needs a paid tier or a small VPS.

---

**ملخص بالعربية:** نسخة جديدة بالكامل (باك إند FastAPI منظم + واجهة طبية
نظيفة بهوية «OralScan Clinic») دون حذف أي ملف قائم. حالة النماذج حقيقية من
مسح مجلد `models/`، وفحص الصور حقيقي، والتنبؤ لا يعمل إلا بوجود ملف نموذج
مدرّب فعلي + TensorFlow وإلا يرجع 503 بالأسباب صراحة — لا نتائج مختلقة.
زمن الإقلاع المقاس محلياً ~1.21 ثانية (وسيط 3 تشغيلات). النشر الحي يحتاج
إنشاء الخدمة من حساب أحمد على المنصة التي يختارها.

*Research/educational prototype — output is not a medical diagnosis.*
