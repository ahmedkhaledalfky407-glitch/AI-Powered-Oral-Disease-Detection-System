# Fast interface (FastAPI) — Oral Disease Detection

Added 2026-11-28 as an **additional, faster-to-boot** entrypoint with the
same honest behaviour as `web_interface/` (Streamlit). Nothing in the
original project was removed or replaced.

## Why the hosted Streamlit app boots slowly (diagnosis)

1. **Free-tier sleep.** Streamlit Cloud's free tier puts idle apps to
   sleep; the first visit then pays a full environment restore + reboot.
2. **Dependency weight.** The root `requirements.txt` installs far more
   than the interface uses — it even lists Streamlit twice, plus pandas,
   matplotlib, seaborn, plotly and scikit-learn. Measured locally:
   a Streamlit-stack environment is **483 MB**, while this fast
   interface's minimal stack is **118 MB**. Heavier environments build
   and restore more slowly on every cold start.
3. **Framework overhead.** Streamlit serves a JS shell first, then runs
   the whole Python script per session/interaction over a websocket.
   Measured locally (this machine, medians of 3 runs): server boot to
   first HTTP 200 — Streamlit **2.18 s** vs FastAPI **1.10 s** (first-ever
   cold runs: 8.88 s vs 6.54 s), and Streamlit then needs a further
   ~0.8 s script run before content is usable. Per-request, the FastAPI
   version answers `/api/status` in ~21 ms.

## What this interface does

`fast_interface/main.py` (FastAPI + uvicorn + numpy + Pillow only) reuses
the project's own model discovery, class mapping and preprocessing, and:

- shows the real availability status of every catalog model;
- accepts an image upload and runs the same real input checks
  (format, size, 224×224×3 preprocessing contract);
- runs the project's genuine inference pipeline **only** when a trained
  model file is present in `models/` *and* TensorFlow is installed;
- otherwise returns an honest `503` with the reasons — it never
  fabricates a diagnosis.

Endpoints: `GET /` (page), `GET /api/status`, `POST /api/check`
(image checks), `POST /api/predict` (real inference when ready),
`GET /healthz`.

## Run locally

```bash
pip install -r fast_interface/requirements.txt
uvicorn fast_interface.main:app --host 0.0.0.0 --port 7860
# open http://127.0.0.1:7860
```

## Deploy (fast cold start)

A ready-made `Dockerfile` is included (build context = repository root):

```bash
docker build -f fast_interface/Dockerfile -t oral-disease-fast .
docker run -p 7860:7860 oral-disease-fast
```

- **Railway / Render / Fly.io:** create a service from this GitHub repo,
  set the Dockerfile path to `fast_interface/Dockerfile`, port `7860`.
  (Creating the service is a step in Ahmed's own account.)
- **Hugging Face Spaces (Docker SDK):** create a Docker Space in Ahmed's
  account, add this repo's `app/`, `artifacts/` and `fast_interface/`
  folders, and place the same Dockerfile at the Space root.
- **Honest caveat:** free tiers of most hosts also sleep when idle.
  The win here is a much lighter image and a server that answers in
  ~1 s once awake; a truly always-on deployment needs an always-on
  plan or a small VPS.

## To enable real detection

Same as the Streamlit interface: put the trained `*.keras` file into
`models/` at the repository root and `pip install tensorflow`
(or add it to the image), then restart.

> Research/educational prototype — not a medical diagnosis.
