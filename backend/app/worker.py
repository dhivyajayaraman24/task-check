from __future__ import annotations

import logging

from app.config import get_settings
from app.db.session import verify_database_connectivity
from app.logging import configure_structured_logging

logger = logging.getLogger("pulse_fit.worker")


def run_once() -> None:
    configure_structured_logging()
    settings = get_settings()
    verify_database_connectivity()

    if settings.restore_mode:
        logger.info(
            "worker_started_restore_isolated",
            extra={
                "correlation_id": "worker",
                "database_backend": settings.database_backend,
                "environment": settings.app_env,
            },
        )
        return

    logger.info(
        "worker_started",
        extra={
            "correlation_id": "worker",
            "database_backend": settings.database_backend,
            "environment": settings.app_env,
        },
    )


def main() -> None:
    configure_structured_logging()
    run_once()


if __name__ == "__main__":
    main()
