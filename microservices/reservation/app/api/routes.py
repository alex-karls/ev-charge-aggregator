from fastapi import APIRouter, Depends

from app.api.controllers import reservations as reservations_controller
from app.api.dependencies import (
    get_event_publisher,
    get_integration_client,
    get_reservation_repository,
)
from app.api.schemas import CreateReservationRequest, HealthResponse, ReservationResponse
from app.application.ports import (
    EventPublisher,
    IntegrationClient,
    ReservationRepository,
)

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["health"])
def health() -> HealthResponse:
    return HealthResponse()


@router.post("/reservations", response_model=ReservationResponse, tags=["reservations"])
def create_reservation(
    body: CreateReservationRequest,
    repository: ReservationRepository = Depends(get_reservation_repository),
    integration: IntegrationClient = Depends(get_integration_client),
    publisher: EventPublisher = Depends(get_event_publisher),
) -> ReservationResponse:
    return reservations_controller.create_reservation(
        repository, integration, publisher, body
    )


@router.get(
    "/reservations/{reservation_id}",
    response_model=ReservationResponse,
    tags=["reservations"],
)
def get_reservation_by_id(
    reservation_id: int,
    repository: ReservationRepository = Depends(get_reservation_repository),
) -> ReservationResponse:
    return reservations_controller.get_reservation_by_id(repository, reservation_id)


@router.delete(
    "/reservations/{reservation_id}",
    response_model=ReservationResponse,
    tags=["reservations"],
)
def cancel_reservation(
    reservation_id: int,
    repository: ReservationRepository = Depends(get_reservation_repository),
) -> ReservationResponse:
    return reservations_controller.cancel_reservation(repository, reservation_id)
