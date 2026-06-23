from datetime import datetime, timezone

from app.application.use_cases import RecordPointClickInput
from app.domain.entities import Analytics


def test_record_point_click_persists_click(
    record_click_use_case,
    analytics_repository,
):
    clicked_at = datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc)

    click = record_click_use_case.execute(
        RecordPointClickInput(
            point_id=10,
            provider_id="2",
            clicked_at=clicked_at,
        )
    )

    assert isinstance(click, Analytics)
    assert click.analytics_id == 1
    assert click.point_id == 10
    assert click.provider_id == "2"
    assert click.date == clicked_at
    assert len(analytics_repository.list_all()) == 1
