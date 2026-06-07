from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities import EndpointCache
from app.infrastructure.db.write_models import EndpointCacheModel


class SqlAlchemyEndpointCacheRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_endpoint_id(self, endpoint_id: int) -> EndpointCache | None:
        row = self._session.scalar(
            select(EndpointCacheModel).where(EndpointCacheModel.endpoint_id == endpoint_id)
        )
        if row is None:
            return None
        return _to_entity(row)

    def save(self, cache: EndpointCache) -> EndpointCache:
        row = self._session.scalar(
            select(EndpointCacheModel).where(EndpointCacheModel.endpoint_id == cache.endpoint_id)
        )
        if row is None:
            row = EndpointCacheModel()
            self._session.add(row)
        row.endpoint_id = cache.endpoint_id
        row.endpoint_name = cache.endpoint_name
        row.last_attempt = cache.last_attempt
        row.last_successful_sync = cache.last_successful_sync
        row.response_code = cache.response_code
        row.message = cache.message
        row.last_payload = cache.last_payload
        row.last_payload_hash = cache.last_payload_hash
        self._session.commit()
        self._session.refresh(row)
        return _to_entity(row)


def _to_entity(row: EndpointCacheModel) -> EndpointCache:
    return EndpointCache(
        id=row.id,
        endpoint_id=row.endpoint_id,
        endpoint_name=row.endpoint_name,
        last_attempt=row.last_attempt,
        last_successful_sync=row.last_successful_sync,
        response_code=row.response_code,
        message=row.message or "",
        last_payload=row.last_payload,
        last_payload_hash=row.last_payload_hash,
    )
