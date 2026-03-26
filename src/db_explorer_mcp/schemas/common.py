from __future__ import annotations

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """Stable error shape returned by tools when a request cannot be fulfilled."""

    error_code: str
    message: str
    details: dict[str, object] | None = None

