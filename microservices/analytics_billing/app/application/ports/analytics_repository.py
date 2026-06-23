from __future__ import annotations

from typing import Protocol

from app.domain.entities import Analytics


class AnalyticsRepository(Protocol):
    """Persistence port for point-click rows."""

    def save(self, click: Analytics) -> Analytics:
        """Insert a click row and return it with assigned id."""

    def list_all(self) -> list[Analytics]:
        """Return every stored click row."""

    def list_by_provider_id(self, provider_id: str) -> list[Analytics]:
        """Return click rows for one provider."""
