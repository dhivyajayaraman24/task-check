from __future__ import annotations

import logging
import time
import uuid
from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from api.routes.identity import router as identity_router
from app.config import Settings, get_settings
from app.db.migrations.identity import run_identity_migrations
from app.db.session import close_engine, verify_database_connectivity
from app.logging import configure_structured_logging

logger = logging.getLogger("pulse_fit.api")


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Attach a correlation ID to each request and response."""

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        correlation_id = request.headers.get("x-correlation-id") or str(uuid.uuid4())
        request.state.correlation_id = correlation_id
        started_at = time.perf_counter()

        response = await call_next(request)
        response.headers["x-correlation-id"] = correlation_id

        logger.info(
            "request_completed",
            extra={
                "correlation_id": correlation_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round((time.perf_counter() - started_at) * 1000, 2),
            },
        )
        return response


def _correlation_id(request: Request) -> str:
    return str(getattr(request.state, "correlation_id", "unavailable"))


def error_response(
    request: Request,
    *,
    status_code: int,
    code: str,
    message: str,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "correlation_id": _correlation_id(request),
            }
        },
        headers={"x-correlation-id": _correlation_id(request)},
    )


def create_v1_router() -> APIRouter:
    router = APIRouter(prefix="/api/v1")

    @router.get("/runtime")
    async def runtime(settings: Annotated[Settings, Depends(get_settings)]) -> dict[str, str]:
        return {
            "environment": settings.app_env,
            "restore_mode": "isolated" if settings.restore_mode else "live",
        }

    return router


def create_app() -> FastAPI:
    configure_structured_logging()
    settings = get_settings()
    app = FastAPI(title=settings.app_name)
    app.add_middleware(CorrelationIdMiddleware)

    @app.on_event("startup")
    async def startup() -> None:
        verify_database_connectivity()
        run_identity_migrations()
        logger.info(
            "api_started",
            extra={
                "correlation_id": "startup",
                "database_backend": settings.database_backend,
                "environment": settings.app_env,
                "restore_mode": settings.restore_mode,
            },
        )

    @app.on_event("shutdown")
    async def shutdown() -> None:
        close_engine()
        logger.info("api_stopped", extra={"correlation_id": "shutdown"})

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        request: Request,
        exc: StarletteHTTPException,
    ) -> JSONResponse:
        return error_response(
            request,
            status_code=exc.status_code,
            code="HTTP_ERROR",
            message=str(exc.detail),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        logger.warning(
            "request_validation_failed",
            extra={"correlation_id": _correlation_id(request), "error_count": len(exc.errors())},
        )
        return error_response(
            request,
            status_code=422,
            code="VALIDATION_ERROR",
            message="Request validation failed.",
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception(
            "unhandled_exception",
            extra={"correlation_id": _correlation_id(request), "error_type": type(exc).__name__},
        )
        return error_response(
            request,
            status_code=500,
            code="INTERNAL_ERROR",
            message="An internal service error occurred.",
        )

    @app.get("/api/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/health")
    async def liveness() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/ready")
    async def readiness() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(identity_router)
    app.include_router(create_v1_router())
    return app


app = create_app()
