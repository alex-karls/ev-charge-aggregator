from __future__ import annotations

from app.api.schemas import CreateReservationRequest, ReservationResponse
from app.application.ports import (
    EventPublisher,
    GatewayClient,
    IntegrationClient,
    ReservationRepository,
)
from app.application.use_cases import (
    ApplyReservationConfirmedUseCase,
    ApplyReservationFailedUseCase,
    CreateReservationInput,
    CreateReservationUseCase,
    GetReservationByIdUseCase,
)


def get_reservation_by_id(
    repository: ReservationRepository,
    reservation_id: int,
) -> ReservationResponse:
    use_case = GetReservationByIdUseCase(repository)
    reservation = use_case.execute(reservation_id)
    return ReservationResponse.from_entity(reservation)


def apply_reservation_confirmed(
    repository: ReservationRepository,
    publisher: EventPublisher,
    gateway: GatewayClient,
    reservation_id: int,
) -> ReservationResponse:
    use_case = ApplyReservationConfirmedUseCase(repository)
    reservation = use_case.execute(reservation_id)
    publisher.publish(
        "reservation.confirmed",
        reservation.to_confirmed_event().to_payload(),
    )
    gateway.notify_reservation_confirmed(reservation)
    return ReservationResponse.from_entity(reservation)


def apply_reservation_failed(
    repository: ReservationRepository,
    publisher: EventPublisher,
    gateway: GatewayClient,
    reservation_id: int,
) -> ReservationResponse:
    use_case = ApplyReservationFailedUseCase(repository)
    reservation = use_case.execute(reservation_id)
    publisher.publish(
        "reservation.failed",
        reservation.to_failed_event().to_payload(),
    )
    gateway.notify_reservation_failed(reservation)
    return ReservationResponse.from_entity(reservation)


def create_reservation(
    repository: ReservationRepository,
    integration: IntegrationClient,
    publisher: EventPublisher,
    body: CreateReservationRequest,
) -> ReservationResponse:
    use_case = CreateReservationUseCase(repository)
    result = use_case.execute(
        CreateReservationInput(
            point_id=body.point_id,
            provider_id=body.provider_id,
            account_id=body.account_id,
            reservation_start_time=body.reservation_start_time,
            reservation_end_time=body.reservation_end_time,
        )
    )
    integration.notify_reservation_requested(result.reservation)
    publisher.publish(
        "reservation.requested",
        result.event.to_payload(),
    )
    return ReservationResponse.from_entity(result.reservation)
