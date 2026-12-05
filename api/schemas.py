"""Validation for non-GET requests."""
from typing import Any
from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    top_k: int = Field(default=3, ge=1, le=5)


class EventCreate(BaseModel):
    event_id: str = Field(min_length=5, max_length=64, pattern=r"^[A-Za-z0-9_.-]+$")
    event_type: str = Field(min_length=2, max_length=50, pattern=r"^[A-Za-z0-9_]+$")
    customer_id: str | None = Field(default=None, max_length=24)
    metadata: dict[str, Any] = Field(default_factory=dict)
