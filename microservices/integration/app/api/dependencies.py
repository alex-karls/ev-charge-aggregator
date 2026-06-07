from __future__ import annotations

from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.ports import EndpointCacheRepository, EndpointRepository
from app.infrastructure.db.repositories import (
    SqlAlchemyEndpointCacheRepository,
    SqlAlchemyEndpointRepository,
)
from app.infrastructure.db.session import get_session


def get_db() -> Generator[Session, None, None]:
    session = get_session()
    try:
        yield session
    finally:
        session.close()


def get_endpoint_repository(
    session: Session = Depends(get_db),
) -> EndpointRepository:
    return SqlAlchemyEndpointRepository(session)


def get_endpoint_cache_repository(
    session: Session = Depends(get_db),
) -> EndpointCacheRepository:
    return SqlAlchemyEndpointCacheRepository(session)
