from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class JobStatus(StrEnum):
    queued = "queued"
    running = "running"
    completed = "completed"
    failed = "failed"


class AIJob(BaseModel):
    job_id: str
    job_type: str
    product_id: str | None = None
    status: JobStatus
    provider: str
    model: str | None = None
    result: dict[str, Any] | None = None
    error: str | None = None
    created_at: datetime
    updated_at: datetime


class JobEnvelope(BaseModel):
    job: AIJob
    data: dict[str, Any] | None = Field(default=None)
