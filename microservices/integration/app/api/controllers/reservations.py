from __future__ import annotations

from app.api.schemas import ReservationRequestBody, ReservationResultResponse
from app.application.ports import EndpointRepository
from app.application.use_cases import HandleReservationRequestedUseCase
from app.domain.events import ReservationRequested



def handle_reservation_requested(
    endpoint_repo: EndpointRepository,
    body: ReservationRequestBody,
) -> ReservationResultResponse:
    event = ReservationRequested(
        reservation_id=body.reservation_id,
        point_id=body.point_id,
        provider_id=body.provider_id,
        account_id=body.account_id,
        reservation_start_time=body.reservation_start_time,
        reservation_end_time=body.reservation_end_time,
    )

    use_case = HandleReservationRequestedUseCase(
        endpoint_repo=endpoint_repo,
    )
    confirmed = use_case.execute(event)
    status = "confirmed" if confirmed else "failed"

    return ReservationResultResponse(
        reservation_id=body.reservation_id,
        status=status,
        message="Provider confirmed." if confirmed else "Provider declined or unreachable.",
    )
