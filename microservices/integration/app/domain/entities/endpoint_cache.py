from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class EndpointCache:
    """Record of the last poll attempt for a provider endpoint."""

    endpoint_id: int
    endpoint_name: str
    last_attempt: datetime
    id: int = 0
    last_successful_sync: datetime | None = None
    response_code: int | None = None
    message: str = ""
    last_payload: dict | None = None
    last_payload_hash: str | None = None
