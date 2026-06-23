from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class PointSnapshotUpserted:
    """Inbound payload for points.snapshot.upserted (integration → catalog)."""

    point_id: int
    provider_id: str
    lon: float
    lat: float
    status: str | None = None
    location_name: str = ""
    address: str = ""
    connector_type: str | None = None
    capacity: int | None = None
    kwhprice: float | None = None
    provider_name: str = ""
    last_update: datetime | None = None
