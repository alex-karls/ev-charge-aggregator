from __future__ import annotations

from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.ports import ChargingPointRepository
from app.infrastructure.db.repositories import SqlAlchemyChargingPointRepository
from app.infrastructure.db.session import get_session


def get_db() -> Generator[Session, None, None]:
    session = get_session()
    try:
        yield session
    finally:
        session.close()


def get_charging_point_repository(
    session: Session = Depends(get_db),
) -> ChargingPointRepository:
    return SqlAlchemyChargingPointRepository(session)
