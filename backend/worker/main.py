"""Independent worker runtime scaffold for transactional outbox jobs."""

from __future__ import annotations

import json
import logging
import os
import time
from datetime import UTC, datetime

from api.work import JobState

LOGGER = logging.getLogger("pulse_fit.worker")


def configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s", force=True)


def run_once() -> None:
    """Poll and process one batch of work when persistence is connected."""
    LOGGER.info(
        json.dumps(
            {
                "level": "info",
                "time": datetime.now(UTC).isoformat(),
                "message": "worker_poll",
                "state": JobState.PENDING,
                "processed": 0,
            },
        ),
    )


def main() -> None:
    """Run the worker loop with bounded sleep and structured outcomes."""
    configure_logging()
    interval_seconds = int(os.getenv("WORKER_POLL_INTERVAL_SECONDS", "30"))
    run_forever = os.getenv("WORKER_RUN_FOREVER", "false").lower() == "true"
    run_once()
    while run_forever:
        time.sleep(interval_seconds)
        run_once()


if __name__ == "__main__":
    main()
