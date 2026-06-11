from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.application.use_cases import UpsertPointSnapshotUseCase
from app.domain.events import PointSnapshotUpserted
from app.infrastructure.db.repositories import SqlAlchemyChargingPointRepository
from app.infrastructure.db.session import get_session

logger = logging.getLogger(__name__)

ROUTING_KEY = "points.snapshot.upserted"


def parse_point_snapshot_payload(payload: dict) -> PointSnapshotUpserted:
    """Map bus JSON (shared contract) to the catalog domain event."""
    try:
        return PointSnapshotUpserted(
            point_id=int(payload["point_id"]),
            provider_id=int(payload["provider_id"]),
            lon=float(payload["lon"]),
            lat=float(payload["lat"]),
            status=payload.get("status"),
            location_name=payload.get("location_name") or "",
            address=payload.get("address") or "",
            connector_type=payload.get("connector_type"),
            capacity=payload.get("capacity"),
            kwhprice=payload.get("kwhprice"),
            provider_name=payload.get("provider_name") or "",
            last_update=_parse_optional_datetime(payload.get("last_update")),
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("invalid points.snapshot.upserted payload") from exc


def handle_point_snapshot_upserted(payload: dict) -> None:
    """Apply a provider snapshot: create or update the charging point."""
    event = parse_point_snapshot_payload(payload)
    session = get_session()
    try:
        repository = SqlAlchemyChargingPointRepository(session)
        use_case = UpsertPointSnapshotUseCase(repository)
        point = use_case.execute(event)
        logger.debug(
            "Applied snapshot for point_id=%s (status=%s)",
            point.point_id,
            point.status.value,
        )
    finally:
        session.close()


def _parse_optional_datetime(value: object) -> datetime | None:
    if value is None:
        return None
    normalized = str(value).replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)
