from __future__ import annotations

from typing import Protocol

from app.domain.entities import ProviderEndpoint


class EndpointRepository(Protocol):
    def get_by_provider_id(self, provider_id: int) -> ProviderEndpoint | None: ...
    def list_all(self) -> list[ProviderEndpoint]: ...
    def save(self, endpoint: ProviderEndpoint) -> ProviderEndpoint: ...
