"""Health and model-status endpoints."""
from __future__ import annotations

from fastapi import APIRouter

from ..services import model_service

router = APIRouter(tags=["status"])


@router.get("/healthz")
def healthz() -> dict:
    return {"ok": True, "service": "oral-disease-app-v2"}


@router.get("/api/status")
def api_status() -> dict:
    return model_service.status()
