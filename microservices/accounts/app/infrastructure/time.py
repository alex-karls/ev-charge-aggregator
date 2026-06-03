import os
from datetime import datetime
from functools import lru_cache
from zoneinfo import ZoneInfo


@lru_cache(maxsize=1)
def _get_timezone() -> ZoneInfo:
    tz_name = os.getenv("TZ", "Europe/Athens")
    return ZoneInfo(tz_name)


def now_local() -> datetime:
    return datetime.now(_get_timezone())
