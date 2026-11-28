"""Prediction endpoint — real inference only, honest 503 otherwise."""
from __future__ import annotations

from fastapi import APIRouter, File, Form, UploadFile

from ..services import image_service, model_service

router = APIRouter(tags=["predict"])


@router.post("/api/predict")
async def api_predict(
    file: UploadFile = File(...), model_id: str = Form(...)
) -> dict:
    raw = await file.read()
    image = image_service.decode_image(raw, file.filename or "upload")
    array = image_service.to_array(image)
    return model_service.predict(array, model_id)
