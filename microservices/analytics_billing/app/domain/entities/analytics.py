from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Analytics:
    """Point click recorded for provider billing (UML Analytics table)."""

    provider_id: int
    point_id: int
    date: datetime
    analytics_id: int = 0

    def __post_init__(self) -> None:
        if self.provider_id <= 0:
            raise ValueError("provider_id must be positive")
        if self.point_id <= 0:
            raise ValueError("point_id must be positive")

    @classmethod
    def record_click(
        cls,
        *,
        provider_id: int,
        point_id: int,
        clicked_at: datetime,
    ) -> Analytics:
        """New click row (analytics_id assigned on first save)."""
        return cls(
            analytics_id=0,
            provider_id=provider_id,
            point_id=point_id,
            date=clicked_at,
        )
