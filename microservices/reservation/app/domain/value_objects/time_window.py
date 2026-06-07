from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
from zoneinfo import ZoneInfo

from ..errors import InvalidTimeWindowError


@dataclass(frozen=True, slots=True)
class TimeWindow:
    """Inclusive charging window [start, end] for overlap checks."""

    start: datetime
    end: datetime

    def __post_init__(self) -> None:
        start = ensure_utc(self.start)
        end = ensure_utc(self.end)
        if start >= end:
            raise InvalidTimeWindowError(
                "reservation_start_time must be before reservation_end_time"
            )
        object.__setattr__(self, "start", start)
        object.__setattr__(self, "end", end)

    def overlaps(self, other: TimeWindow) -> bool:
        """True when the two windows share any instant (adjacent windows do not overlap)."""
        return self.start < other.end and other.start < self.end


def ensure_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=_local_timezone()).astimezone(timezone.utc)
    return value.astimezone(timezone.utc)


@lru_cache(maxsize=1)
def _local_timezone() -> ZoneInfo:
    return ZoneInfo(os.getenv("TZ", "Europe/Athens"))
