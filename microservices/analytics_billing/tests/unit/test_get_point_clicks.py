from datetime import datetime, timezone

from app.application.use_cases import GetPointClicksInput, RecordPointClickInput
from app.domain.value_objects import TimeWindow


def _june_window() -> TimeWindow:
    return TimeWindow(
        from_=datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc),
        to=datetime(2026, 7, 1, 0, 0, tzinfo=timezone.utc),
    )


def _june_moment(hour: int = 10) -> datetime:
    return datetime(2026, 6, 15, hour, 0, tzinfo=timezone.utc)


def test_get_clicks_filters_by_provider_and_period(
    record_click_use_case,
    get_clicks_use_case,
):
    record_click_use_case.execute(
        RecordPointClickInput(point_id=10, provider_id="2", clicked_at=_june_moment())
    )
    record_click_use_case.execute(
        RecordPointClickInput(point_id=11, provider_id="3", clicked_at=_june_moment())
    )
    record_click_use_case.execute(
        RecordPointClickInput(
            point_id=12,
            provider_id="2",
            clicked_at=datetime(2026, 5, 31, 23, 0, tzinfo=timezone.utc),
        )
    )

    clicks = get_clicks_use_case.execute(
        GetPointClicksInput(period=_june_window(), provider_id="2")
    )

    assert len(clicks) == 1
    assert clicks[0].point_id == 10


def test_get_clicks_without_filters_returns_all(
    record_click_use_case,
    get_clicks_use_case,
):
    record_click_use_case.execute(
        RecordPointClickInput(point_id=10, provider_id="2", clicked_at=_june_moment())
    )
    record_click_use_case.execute(
        RecordPointClickInput(point_id=11, provider_id="3", clicked_at=_june_moment())
    )

    clicks = get_clicks_use_case.execute(GetPointClicksInput())

    assert len(clicks) == 2
