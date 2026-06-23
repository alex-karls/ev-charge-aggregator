from __future__ import annotations

from dataclasses import dataclass

from app.application.ports import ChargingPointRepository
from app.domain.entities import ChargingPoint
from app.domain.enums import PointStatus


@dataclass(frozen=True, slots=True)
class PointSearchParams:
    """Filters for catalog point search (maps to GET /points query params)."""

    status: PointStatus | str | None = None
    provider_id: str | None = None
    lat: float | None = None
    lon: float | None = None
    radius_km: float | None = None


class SearchPointsUseCase:
    """Search charging points by status, provider, and optional map radius."""

    def __init__(self, repository: ChargingPointRepository) -> None:
        self._repository = repository

    def execute(self, params: PointSearchParams) -> list[ChargingPoint]:
        status = _resolve_status_filter(params.status)
        return self._repository.search(
            status=status,
            provider_id=params.provider_id,
            lat=params.lat,
            lon=params.lon,
            radius_km=params.radius_km,
        )


def _resolve_status_filter(
    status: PointStatus | str | None,
) -> PointStatus | None:
    if status is None:
        return None
    if isinstance(status, PointStatus):
        return status
    return PointStatus.return_status(status)
