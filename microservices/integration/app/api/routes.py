from fastapi import APIRouter, Depends, Query

from app.api.controllers import points as points_controller
from app.api.controllers import reservations as reservations_controller
from app.api.dependencies import get_endpoint_repository
from app.api.schemas import (
    HealthResponse,
    PointListResponse,
    PointResponse,
    ReservationRequestBody,
    ReservationResultResponse,
)
from app.application.ports import EndpointRepository

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["health"])
def health() -> HealthResponse:
    return HealthResponse()


@router.get("/points", response_model=PointListResponse, tags=["points"])
def list_points(
    status: str | None = Query(default=None, description="Filter by point status"),
    endpoint_repo: EndpointRepository = Depends(get_endpoint_repository),
) -> PointListResponse:
    return points_controller.list_points(endpoint_repo, status=status)


@router.get("/points/{point_id}", response_model=PointResponse, tags=["points"])
def get_point(
    point_id: int,
    provider_id: int = Query(..., description="Provider ID owning this point"),
    endpoint_repo: EndpointRepository = Depends(get_endpoint_repository),
) -> PointResponse:
    return points_controller.get_point(endpoint_repo, provider_id=provider_id, point_id=point_id)


@router.post("/reservation_requested", response_model=ReservationResultResponse, tags=["reservations"])
def reservation_requested(
    body: ReservationRequestBody,
    endpoint_repo: EndpointRepository = Depends(get_endpoint_repository),
) -> ReservationResultResponse:
    return reservations_controller.handle_reservation_requested(endpoint_repo, body)
