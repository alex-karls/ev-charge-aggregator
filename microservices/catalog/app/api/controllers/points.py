from __future__ import annotations

from app.api.schemas import PointListResponse, PointResponse
from app.application.ports import ChargingPointRepository
from app.application.use_cases import (
    GetPointByIdUseCase,
    PointSearchParams,
    SearchPointsUseCase,
)


def search_points(
    repository: ChargingPointRepository,
    *,
    status: str | None = None,
    provider_id: str | None = None,
    lat: float | None = None,
    lon: float | None = None,
    radius_km: float | None = None,
) -> PointListResponse:
    use_case = SearchPointsUseCase(repository)
    params = PointSearchParams(
        status=status,
        provider_id=provider_id,
        lat=lat,
        lon=lon,
        radius_km=radius_km,
    )
    points = use_case.execute(params)
    items = [PointResponse.from_entity(p) for p in points]
    return PointListResponse(items=items, count=len(items))


def get_point_by_id(
    repository: ChargingPointRepository,
    point_id: int,
) -> PointResponse:
    use_case = GetPointByIdUseCase(repository)
    point = use_case.execute(point_id)
    return PointResponse.from_entity(point)
