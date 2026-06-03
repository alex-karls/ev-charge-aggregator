"""Background job: release charging points past reserved_until."""

from __future__ import annotations

import logging

from app.application.use_cases import ReleaseExpiredReservationsUseCase
from app.infrastructure.db.repositories import SqlAlchemyChargingPointRepository
from app.infrastructure.db.session import get_session

logger = logging.getLogger(__name__)


def run_release_expired_job() -> int:
    """Run ReleaseExpiredReservationsUseCase. Returns number of points released."""
    session = get_session()
    try:
        repository = SqlAlchemyChargingPointRepository(session)
        use_case = ReleaseExpiredReservationsUseCase(repository)
        released = use_case.execute()
        count = len(released)
        if count:
            logger.info("Released %s expired reservation(s)", count)
        return count
    finally:
        session.close()
