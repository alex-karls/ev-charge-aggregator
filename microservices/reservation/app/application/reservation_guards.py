from __future__ import annotations

from datetime import datetime, timezone

from app.application.ports import ReservationRepository
from app.domain.entities import Reservation
from app.domain.enums import ReservationStatus


def find_active_confirmed_for_account(
    repository: ReservationRepository,
    account_id: str,
    *,
    exclude_reservation_id: int | None = None,
    at: datetime | None = None,
) -> Reservation | None:
    """Return a confirmed reservation that has not ended yet, if one exists."""
    now = at or datetime.now(timezone.utc)
    for existing in repository.list_by_account_id(account_id):
        if exclude_reservation_id is not None and existing.reservation_id == exclude_reservation_id:
            continue
        if existing.status != ReservationStatus.CONFIRMED:
            continue
        if existing.reservation_end_time > now:
            return existing
    return None
