from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from ..errors import InvalidTimeWindowError


@dataclass(frozen=True, slots=True)
class TimeWindow:
    """Half-open window [from_, to) for analytics queries and billing periods."""

    from_: datetime
    to: datetime

    def __post_init__(self) -> None:
        if self.from_ >= self.to:
            raise InvalidTimeWindowError(
                "Time window `from` must be before `to`"
            )

    def contains(self, moment: datetime) -> bool:
        """True when moment falls inside [from_, to).

        Handles mixed tz-aware / tz-naive datetimes: if ``moment`` has no
        tzinfo (e.g. stored in Postgres as UTC without zone info) it is
        treated as UTC so comparison with the always-UTC ``from_`` / ``to``
        bounds does not raise TypeError and silently return nothing.
        """
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=timezone.utc)
        return self.from_ <= moment < self.to


def previous_calendar_month(reference: datetime | None = None) -> TimeWindow:
    """Half-open window for the calendar month before `reference` (default: now UTC).

    Example: reference in June 2026 → [May 1 00:00, Jun 1 00:00).
    """
    moment = reference or datetime.now(timezone.utc)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)

    start_of_current_month = moment.replace(
        day=1, hour=0, minute=0, second=0, microsecond=0
    )
    if start_of_current_month.month == 1:
        start_of_previous_month = start_of_current_month.replace(
            year=start_of_current_month.year - 1,
            month=12,
        )
    else:
        start_of_previous_month = start_of_current_month.replace(
            month=start_of_current_month.month - 1,
        )
    return TimeWindow(from_=start_of_previous_month, to=start_of_current_month)
