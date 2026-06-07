from __future__ import annotations

from app.domain.entities import EndpointCache


class InMemoryEndpointCacheRepository:
    def __init__(self) -> None:
        self._store: dict[int, EndpointCache] = {}

    def get_by_endpoint_id(self, endpoint_id: int) -> EndpointCache | None:
        return self._store.get(endpoint_id)

    def save(self, cache: EndpointCache) -> EndpointCache:
        self._store[cache.endpoint_id] = cache
        return cache
