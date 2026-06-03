"""In-process scheduler: run release_expired job every N minutes while the API is up."""

from __future__ import annotations

import logging
import os

from apscheduler.schedulers.background import BackgroundScheduler

from app.jobs import run_release_expired_job

logger = logging.getLogger(__name__)

DEFAULT_INTERVAL_MINUTES = 2


def _interval_minutes() -> int:
    raw = os.environ.get("CATALOG_RELEASE_INTERVAL_MINUTES", str(DEFAULT_INTERVAL_MINUTES))
    return max(1, int(raw))


def create_release_expired_scheduler() -> BackgroundScheduler:
    """Build a BackgroundScheduler with the release-expired job registered."""
    interval = _interval_minutes()
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        run_release_expired_job,
        trigger="interval",
        minutes=interval,
        id="release_expired_reservations",
        replace_existing=True,
    )
    logger.info(
        "Scheduled release_expired_reservations every %s minute(s)", interval
    )
    return scheduler
