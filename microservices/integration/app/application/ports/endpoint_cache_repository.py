from __future__ import annotations

from typing import Protocol

from app.domain.entities import EndpointCache


class EndpointCacheRepository(Protocol):
    def get_by_endpoint_id(self, endpoint_id: int) -> EndpointCache | None: ...
    def save(self, cache: EndpointCache) -> EndpointCache: ...
