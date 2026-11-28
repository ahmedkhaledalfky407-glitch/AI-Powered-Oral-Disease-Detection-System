"""Image inspection endpoint — real checks, no inference."""
from __future__ import annotations

from fastapi import APIRouter, File, UploadFile

from ..services import image_service

router = APIRouter(tags=["images"])


@router.post("/api/inspect")
async def api_inspect(file: UploadFile = File(...)) -> dict:
    raw = await file.read()
    image = image_service.decode_image(raw, file.filename or "upload")
    return image_service.inspect_image(image, file.filename or "upload", len(raw))
