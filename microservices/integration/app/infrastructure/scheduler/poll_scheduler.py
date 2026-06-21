from __future__ import annotations

import logging
import os
from datetime import datetime, timezone

from apscheduler.schedulers.background import BackgroundScheduler

logger = logging.getLogger(__name__)

DEFAULT_INTERVAL_MINUTES = 5


def _interval_minutes() -> int:
    raw = os.environ.get("INTEGRATION_POLL_INTERVAL_MINUTES", str(DEFAULT_INTERVAL_MINUTES))
    return max(1, int(raw))


def _run_poll_job() -> None:
    """Called by APScheduler on each tick; creates its own DB session."""
    from app.application.use_cases import PollProviderPointsUseCase
    from app.infrastructure.db.repositories import (
        SqlAlchemyEndpointCacheRepository,
        SqlAlchemyEndpointRepository,
    )
    from app.infrastructure.db.session import get_session
    from app.infrastructure.messaging.publisher_factory import get_publisher

    session = get_session()
    try:
        use_case = PollProviderPointsUseCase(
            endpoint_repo=SqlAlchemyEndpointRepository(session),
            cache_repo=SqlAlchemyEndpointCacheRepository(session),
            publisher=get_publisher(),
        )
        use_case.execute_all()
        logger.info("Poll completed successfully")
    except Exception:
        logger.exception("Poll job failed")
    finally:
        session.close()


def create_poll_scheduler() -> BackgroundScheduler:
    interval = _interval_minutes()
    scheduler = BackgroundScheduler(
        job_defaults={"misfire_grace_time": interval * 60, "coalesce": True}
    )
    scheduler.add_job(
        _run_poll_job,
        trigger="interval",
        minutes=interval,
        id="poll_provider_points",
        replace_existing=True,
        next_run_time=datetime.now(timezone.utc),
    )
    logger.info("Scheduled poll_provider_points every %s minute(s)", interval)
    return scheduler
