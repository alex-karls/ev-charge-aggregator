from __future__ import annotations

from dataclasses import dataclass

from app.application.ports import AnalyticsRepository
from app.domain.entities import Analytics
from app.domain.value_objects import TimeWindow


@dataclass(frozen=True, slots=True)
class GetPointClicksInput:
    """Query point clicks, optionally filtered by time window.

    period=None returns every stored click (no date filter).
    provider_id=None returns clicks for all providers (operator view).
    """

    period: TimeWindow | None = None
    provider_id: str | None = None


class GetPointClicksUseCase:
    """List point-click rows for one provider or all providers."""

    def __init__(self, repository: AnalyticsRepository) -> None:
        self._repository = repository

    def execute(self, data: GetPointClicksInput) -> list[Analytics]:
        if data.provider_id is None:
            candidates = self._repository.list_all()
        else:
            candidates = self._repository.list_by_provider_id(data.provider_id)

        if data.period is None:
            return list(candidates)

        return [
            click
            for click in candidates
            if data.period.contains(click.date)
        ]
