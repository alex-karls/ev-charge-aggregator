from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from ..enums import PointStatus
from ..errors import InvalidPointStatusError


def _validate_coordinates(lat: float, lon: float) -> None:
    if not -90 <= lat <= 90:
        raise ValueError(f"lat must be between -90 and 90, got {lat}")
    if not -180 <= lon <= 180:
        raise ValueError(f"lon must be between -180 and 180, got {lon}")


@dataclass
class ChargingPoint:
    """Charging point in the catalog (v0.1 class diagram / draft.md)."""

    point_id: int
    provider_id: int
    lon: float
    lat: float
    status: PointStatus
    location_name: str = ""
    address: str = ""
    connector_type: str | None = None
    capacity: int | None = None
    kwhprice: float | None = None
    provider_name: str = ""
    last_update: datetime | None = None
    catalog_id: int | None = None
    reserved_until: datetime | None = None

    def __post_init__(self) -> None:
        _validate_coordinates(self.lat, self.lon)
        if self.capacity is not None and self.capacity < 0:
            raise ValueError("capacity cannot be negative")
        if self.kwhprice is not None and self.kwhprice < 0:
            raise ValueError("kwhprice cannot be negative")

    def update_status(self, status: PointStatus | str) -> None:
        """Set last-known status from a catalog status or provider string.

        Unrecognized status strings raise InvalidPointStatusError.
        Use update_snapshot for lenient provider mapping (unknown → UNKNOWN).
        """
        if isinstance(status, str):
            status = _parse_status_strict(status)
        self.status = status
        if status != PointStatus.RESERVED:
            self.reserved_until = None
        self._touch()

    def update_snapshot(
        self,
        *,
        provider_id: int | None = None,
        lon: float | None = None,
        lat: float | None = None,
        location_name: str | None = None,
        address: str | None = None,
        connector_type: str | None = None,
        status: str | PointStatus | None = None,
        capacity: int | None = None,
        kwhprice: float | None = None,
        provider_name: str | None = None,
        last_update: datetime | None = None,
    ) -> None:
        """Apply fields from a points.snapshot.upserted payload (partial updates allowed)."""
        if provider_id is not None:
            self.provider_id = provider_id

        new_lat = lat if lat is not None else self.lat
        new_lon = lon if lon is not None else self.lon
        if lat is not None or lon is not None:
            _validate_coordinates(new_lat, new_lon)
            self.lat = new_lat
            self.lon = new_lon

        if location_name is not None:
            self.location_name = location_name
        if address is not None:
            self.address = address
        if connector_type is not None:
            self.connector_type = connector_type or None
        if status is not None:
            resolved = (
                PointStatus.return_status(status)
                if isinstance(status, str)
                else status
            )
            self.status = resolved
            if resolved != PointStatus.RESERVED:
                self.reserved_until = None
        if capacity is not None:
            if capacity < 0:
                raise ValueError("capacity cannot be negative")
            self.capacity = capacity
        if kwhprice is not None:
            if kwhprice < 0:
                raise ValueError("kwhprice cannot be negative")
            self.kwhprice = kwhprice
        if provider_name is not None:
            self.provider_name = provider_name

        if last_update is not None:
            self.last_update = last_update
        else:
            self._touch()

    def apply_reservation(self, reserved_until: datetime) -> None:
        """Mark reserved until the given end time (from reservation.confirmed)."""
        self.status = PointStatus.RESERVED
        self.reserved_until = _ensure_utc(reserved_until)
        self._touch()

    def release_reservation(self) -> None:
        """Clear reservation hold and return point to available."""
        self.status = PointStatus.AVAILABLE
        self.reserved_until = None
        self._touch()

    def _touch(self) -> None:
        self.last_update = datetime.now(timezone.utc)


def _ensure_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _parse_status_strict(value: str) -> PointStatus:
    normalized = value.strip().lower()
    if not normalized:
        raise InvalidPointStatusError(value, reason="empty status")
    try:
        return PointStatus(normalized)
    except ValueError as exc:
        raise InvalidPointStatusError(value) from exc
