from __future__ import annotations

from app.api.schemas import RecordPointClickRequest, RecordPointClickResponse
from app.application.ports import AnalyticsRepository
from app.application.use_cases import RecordPointClickInput, RecordPointClickUseCase


def record_point_click(
    repository: AnalyticsRepository,
    body: RecordPointClickRequest,
) -> RecordPointClickResponse:
    use_case = RecordPointClickUseCase(repository)
    click = use_case.execute(
        RecordPointClickInput(
            point_id=body.point_id,
            provider_id=body.provider_id,
            clicked_at=body.clicked_at,
        )
    )
    return RecordPointClickResponse.from_entity(click)
