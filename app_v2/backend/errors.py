"""Uniform API error handling for App V2."""
from __future__ import annotations

from fastapi import Request
from fastapi.responses import JSONResponse


class ApiError(Exception):
    """An error that maps directly onto a JSON API response."""

    def __init__(self, status_code: int, message: str, reasons: list[str] | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.message = message
        self.reasons = reasons or []


async def api_error_handler(_: Request, exc: ApiError) -> JSONResponse:
    body: dict = {"error": exc.message}
    if exc.reasons:
        body["reasons"] = exc.reasons
    return JSONResponse(body, status_code=exc.status_code)
