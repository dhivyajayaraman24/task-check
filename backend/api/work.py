"""Transactional outbox and worker contract scaffolding."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class JobState(StrEnum):
    """Durable worker state values."""

    PENDING = "pending"
    PROCESSING = "processing"
    RETRYING = "retrying"
    NEEDS_ATTENTION = "needs_attention"
    COMPLETED = "completed"
    FAILED = "failed"


class OutboxEvent(BaseModel):
    """Proposed transactional outbox envelope."""

    event_id: UUID = Field(default_factory=uuid4)
    resource: str = Field(min_length=1, max_length=128)
    resource_id: str = Field(min_length=1, max_length=128)
    version: int = Field(ge=1)
    event_type: str = Field(min_length=1, max_length=128)
    correlation_id: str = Field(min_length=1, max_length=128)
    occurred_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class JobEnvelope(BaseModel):
    """Durable job metadata consumed by independent workers."""

    job_id: UUID = Field(default_factory=uuid4)
    event: OutboxEvent
    state: JobState = JobState.PENDING
    attempts: int = 0
    max_attempts: int = 5
    next_attempt_at: datetime | None = None
    last_error_type: str | None = None
    locked_at: datetime | None = None


class WorkerMetrics(BaseModel):
    """Worker lag and API metric snapshot."""

    oldest_pending_job_age_seconds: int
    queue_lag_seconds: int
    api_error_count: int
    api_latency_ms_p95: int
