from __future__ import annotations

from app.domain.entities import Analytics


class InMemoryAnalyticsRepository:
    """In-memory repository for tests and local dev until Step 3 DB adapter."""

    def __init__(self) -> None:
        self._store: dict[int, Analytics] = {}

    def save(self, click: Analytics) -> Analytics:
        if click.analytics_id <= 0:
            click.analytics_id = self._next_id()
        self._store[click.analytics_id] = click
        return click

    def list_all(self) -> list[Analytics]:
        return list(self._store.values())

    def list_by_provider_id(self, provider_id: str) -> list[Analytics]:
        return [
            click for click in self._store.values() if click.provider_id == provider_id
        ]

    def _next_id(self) -> int:
        if not self._store:
            return 1
        return max(self._store.keys()) + 1
