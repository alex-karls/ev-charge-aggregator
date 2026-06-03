from fastapi import APIRouter, Depends, Query

from app.api.controllers import points as points_controller
from app.api.dependencies import get_charging_point_repository
from app.api.schemas import HealthResponse, PointListResponse, PointResponse
from app.application.ports import ChargingPointRepository

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["health"])
def health() -> HealthResponse:
    return HealthResponse()


@router.get("/points", response_model=PointListResponse, tags=["points"])
def search_points(
    status: str | None = Query(default=None, description="Filter by point status"),
    provider_id: int | None = Query(default=None),
    lat: float | None = Query(default=None, ge=-90, le=90),
    lon: float | None = Query(default=None, ge=-180, le=180),
    radius_km: float | None = Query(default=None, gt=0),
    repository: ChargingPointRepository = Depends(get_charging_point_repository),
) -> PointListResponse:
    return points_controller.search_points(
        repository,
        status=status,
        provider_id=provider_id,
        lat=lat,
        lon=lon,
        radius_km=radius_km,
    )


@router.get("/points/{point_id}", response_model=PointResponse, tags=["points"])
def get_point_by_id(
    point_id: int,
    repository: ChargingPointRepository = Depends(get_charging_point_repository),
) -> PointResponse:
    return points_controller.get_point_by_id(repository, point_id)
