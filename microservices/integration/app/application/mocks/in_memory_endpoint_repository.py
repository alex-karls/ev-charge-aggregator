from __future__ import annotations

from app.domain.entities import ProviderEndpoint


class InMemoryEndpointRepository:
    def __init__(self) -> None:
        self._store: dict[int, ProviderEndpoint] = {}

    def get_by_provider_id(self, provider_id: str) -> ProviderEndpoint | None:
        return self._store.get(provider_id)

    def list_all(self) -> list[ProviderEndpoint]:
        return list(self._store.values())

    def save(self, endpoint: ProviderEndpoint) -> ProviderEndpoint:
        self._store[endpoint.provider_id] = endpoint
        return endpoint
