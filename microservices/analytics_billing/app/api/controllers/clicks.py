from __future__ import annotations

from app.api.schemas import ClickListResponse
from app.application.ports import AnalyticsRepository
from app.application.use_cases import GetPointClicksInput, GetPointClicksUseCase
from app.domain.value_objects import TimeWindow


def list_clicks(
    repository: AnalyticsRepository,
    *,
    period: TimeWindow | None,
    provider_id: int | None,
) -> ClickListResponse:
    clicks = GetPointClicksUseCase(repository).execute(
        GetPointClicksInput(period=period, provider_id=provider_id)
    )
    items = ClickListResponse.from_entities(clicks)
    return items
