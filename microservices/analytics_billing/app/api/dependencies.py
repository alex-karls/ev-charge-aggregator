from __future__ import annotations

from collections.abc import Generator
from datetime import datetime, timezone

from fastapi import Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.application.ports import (
    AnalyticsRepository,
    BillingRepository,
    ReservationReadModelRepository,
)
from app.domain.value_objects import TimeWindow
from app.infrastructure.db.repositories import (
    SqlAlchemyAnalyticsRepository,
    SqlAlchemyBillingRepository,
    SqlAlchemyReservationReadModelRepository,
)
from app.infrastructure.db.session import get_session


def get_db() -> Generator[Session, None, None]:
    session = get_session()
    try:
        yield session
    finally:
        session.close()


def get_analytics_repository(
    session: Session = Depends(get_db),
) -> AnalyticsRepository:
    return SqlAlchemyAnalyticsRepository(session)


def get_reservation_read_model_repository(
    session: Session = Depends(get_db),
) -> ReservationReadModelRepository:
    return SqlAlchemyReservationReadModelRepository(session)


def get_billing_repository(
    session: Session = Depends(get_db),
) -> BillingRepository:
    return SqlAlchemyBillingRepository(session)


def _as_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def resolve_optional_period(
    from_: datetime | None = Query(default=None, alias="from"),
    to: datetime | None = Query(default=None),
) -> TimeWindow | None:
    if from_ is None and to is None:
        return None
    if from_ is not None and to is not None:
        return TimeWindow(from_=_as_utc(from_), to=_as_utc(to))
    raise HTTPException(
        status_code=400,
        detail="Both `from` and `to` query params are required together",
    )


def resolve_required_period(
    from_: datetime = Query(alias="from"),
    to: datetime = Query(),
) -> TimeWindow:
    return TimeWindow(from_=_as_utc(from_), to=_as_utc(to))
