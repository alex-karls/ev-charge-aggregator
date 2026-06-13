from datetime import datetime, timezone

import pytest

from app.domain.errors import InvalidTimeWindowError
from app.domain.value_objects import TimeWindow, previous_calendar_month


def test_time_window_rejects_inverted_bounds():
    start = datetime(2026, 6, 2, tzinfo=timezone.utc)
    end = datetime(2026, 6, 1, tzinfo=timezone.utc)

    with pytest.raises(InvalidTimeWindowError):
        TimeWindow(from_=start, to=end)


def test_time_window_contains_is_half_open():
    window = TimeWindow(
        from_=datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc),
        to=datetime(2026, 7, 1, 0, 0, tzinfo=timezone.utc),
    )

    assert window.contains(datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc))
    assert window.contains(datetime(2026, 6, 30, 23, 59, tzinfo=timezone.utc))
    assert not window.contains(datetime(2026, 7, 1, 0, 0, tzinfo=timezone.utc))


def test_previous_calendar_month_from_june():
    window = previous_calendar_month(datetime(2026, 6, 15, tzinfo=timezone.utc))

    assert window.from_ == datetime(2026, 5, 1, 0, 0, tzinfo=timezone.utc)
    assert window.to == datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc)


def test_previous_calendar_month_from_january():
    window = previous_calendar_month(datetime(2026, 1, 10, tzinfo=timezone.utc))

    assert window.from_ == datetime(2025, 12, 1, 0, 0, tzinfo=timezone.utc)
    assert window.to == datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc)
