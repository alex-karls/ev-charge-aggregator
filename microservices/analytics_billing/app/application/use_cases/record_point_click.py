from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from app.application.ports import AnalyticsRepository
from app.domain.entities import Analytics


@dataclass(frozen=True, slots=True)
class RecordPointClickInput:
    """Input from gateway sync call on point detail view."""

    point_id: int
    provider_id: str
    clicked_at: datetime


class RecordPointClickUseCase:
    """Persist one point click for provider billing analytics."""

    def __init__(self, repository: AnalyticsRepository) -> None:
        self._repository = repository

    def execute(self, data: RecordPointClickInput) -> Analytics:
        click = Analytics.record_click(
            provider_id=data.provider_id,
            point_id=data.point_id,
            clicked_at=data.clicked_at,
        )
        return self._repository.save(click)
