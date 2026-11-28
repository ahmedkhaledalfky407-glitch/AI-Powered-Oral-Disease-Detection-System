"""App V2 — Oral Disease Detection, full rebuild (2026-11-28).

A clean FastAPI backend (routers + services) serving a brand-new medical
frontend. Honesty contract, unchanged from the project's other interfaces:
real model status, real image checks, and real inference ONLY when a trained
model file exists in ``models/`` and TensorFlow is installed — otherwise an
explicit 503 with the reasons. No fabricated results, ever.

Run from the repository root:

    pip install -r app_v2/requirements.txt
    uvicorn app_v2.backend.main:app --host 0.0.0.0 --port 7860

Research/educational prototype — output is not a medical diagnosis.
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .config import FRONTEND_DIR
from .errors import ApiError, api_error_handler
from .routers import images, predict, status

app = FastAPI(title="Oral Disease Detection — App V2", version="2.0.0")
app.add_exception_handler(ApiError, api_error_handler)
app.include_router(status.router)
app.include_router(images.router)
app.include_router(predict.router)

# The new frontend (plain HTML/CSS/JS, no build step) is served at /.
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
