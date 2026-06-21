from __future__ import annotations

from app.api.schemas import CreateReservationRequest, ReservationResponse
from app.application.ports import (
    EventPublisher,
    IntegrationClient,
    ReservationRepository,
)
from app.application.use_cases import (
    ApplyReservationConfirmedUseCase,
    ApplyReservationFailedUseCase,
    CancelReservationUseCase,
    CreateReservationInput,
    CreateReservationUseCase,
    GetReservationByIdUseCase,
)


def cancel_reservation(
    repository: ReservationRepository,
    reservation_id: int,
) -> ReservationResponse:
    use_case = CancelReservationUseCase(repository)
    reservation = use_case.execute(reservation_id)
    return ReservationResponse.from_entity(reservation)


def get_reservation_by_id(
    repository: ReservationRepository,
    reservation_id: int,
) -> ReservationResponse:
    use_case = GetReservationByIdUseCase(repository)
    reservation = use_case.execute(reservation_id)
    return ReservationResponse.from_entity(reservation)


def create_reservation(
    repository: ReservationRepository,
    integration: IntegrationClient,
    publisher: EventPublisher,
    body: CreateReservationRequest,
) -> ReservationResponse:
    reservation = CreateReservationUseCase(repository).execute(
        CreateReservationInput(
            point_id=body.point_id,
            provider_id=body.provider_id,
            account_id=body.account_id,
            reservation_start_time=body.reservation_start_time,
            reservation_end_time=body.reservation_end_time,
        )
    )

    confirmed = integration.request_reservation(reservation)

    if confirmed:
        reservation = ApplyReservationConfirmedUseCase(repository).execute(
            reservation.reservation_id
        )
    else:
        reservation = ApplyReservationFailedUseCase(repository).execute(
            reservation.reservation_id
        )

    publisher.publish(
        "reservation.added",
        reservation.to_added_event().to_payload(),
    )

    return ReservationResponse.from_entity(reservation)
