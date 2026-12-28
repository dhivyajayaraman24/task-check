"""FastAPI application entrypoint for Pulse Fit."""

from __future__ import annotations

import json
import logging
import sys
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware

from api.auth import (
    CurrentSession,
    IdentityAdapter,
    IdentityProviderUnavailable,
    SignInRequest,
    SignInSession,
    TypedError,
    audit_event,
    extract_correlation_id,
    get_identity_adapter,
    require_user,
    unavailable_error,
)
from api.work import WorkerMetrics


class JsonFormatter(logging.Formatter):
    """Small JSON-ish formatter using stdlib logging fields."""

    extra_fields = (
        "request_id",
        "correlation_id",
        "action",
        "outcome",
        "provider",
        "audience",
    )

    def format(self, record: logging.LogRecord) -> str:
        fields = {
            "level": record.levelname.lower(),
            "time": datetime.now(UTC).isoformat(),
            "message": record.getMessage(),
        }
        for field in self.extra_fields:
            if hasattr(record, field):
                fields[field] = str(getattr(record, field))
        return json.dumps(fields)


def configure_logging() -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=logging.INFO, handlers=[handler], force=True)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    logging.getLogger("pulse_fit.api").info("api_starting")
    yield
    logging.getLogger("pulse_fit.api").info("api_stopping")


app = FastAPI(
    title="Pulse Fit API",
    version="0.1.0",
    openapi_url="/api/v1/openapi.json",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=[
        "Content-Type",
        "X-Correlation-Id",
        "X-User-Subject",
        "X-User-Roles",
        "X-Branch-Ids",
    ],
)

router = APIRouter(prefix="/api/v1")


@app.middleware("http")
async def request_id_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    request_id = extract_correlation_id(request)
    response = await call_next(request)
    response.headers["X-Correlation-Id"] = request_id
    return response


@app.get("/api/health", tags=["operations"])
async def health() -> dict[str, str]:
    """Public liveness endpoint required by preview."""
    return {"status": "ok"}


@app.get("/api/ready", tags=["operations"])
async def ready() -> dict[str, str]:
    """Public readiness endpoint for operational probes."""
    return {"status": "ready"}


@router.post(
    "/session/sign-in",
    response_model=SignInSession,
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"model": TypedError}},
    tags=["session"],
)
async def begin_sign_in(
    payload: SignInRequest,
    request: Request,
    adapter: Annotated[IdentityAdapter, Depends(get_identity_adapter)],
) -> SignInSession:
    """Begin a backend-managed OIDC sign-in session."""
    correlation_id = extract_correlation_id(request)
    try:
        session = adapter.begin_sign_in(payload)
    except IdentityProviderUnavailable as exc:
        audit_event("session.sign_in", "unavailable", correlation_id=correlation_id)
        raise unavailable_error(correlation_id) from exc
    audit_event(
        "session.sign_in",
        "started",
        correlation_id=correlation_id,
        provider=session.provider,
        audience=payload.audience,
    )
    return session


@router.get("/session", response_model=CurrentSession, tags=["session"])
async def current_session(
    session: Annotated[CurrentSession, Depends(require_user)],
) -> CurrentSession:
    """Return the current server-derived identity and grants."""
    return session


@router.get("/metrics/worker", response_model=WorkerMetrics, tags=["operations"])
async def worker_metrics(
    _session: Annotated[CurrentSession, Depends(require_user)],
) -> WorkerMetrics:
    """Expose worker freshness metrics for preview operations."""
    return WorkerMetrics(
        oldest_pending_job_age_seconds=0,
        queue_lag_seconds=0,
        api_error_count=0,
        api_latency_ms_p95=0,
    )


app.include_router(router)
