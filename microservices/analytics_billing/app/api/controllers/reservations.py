from __future__ import annotations

from app.api.schemas import ReservationListResponse
from app.application.ports import ReservationReadModelRepository
from app.application.use_cases import GetReservationsInput, GetReservationsUseCase
from app.domain.enums import ReservationStatus
from app.domain.value_objects import TimeWindow


def list_reservations(
    repository: ReservationReadModelRepository,
    *,
    period: TimeWindow | None,
    provider_id: str | None,
    status: ReservationStatus | None,
) -> ReservationListResponse:
    rows = GetReservationsUseCase(repository).execute(
        GetReservationsInput(
            period=period,
            provider_id=provider_id,
            status=status,
        )
    )
    return ReservationListResponse.from_entities(rows)
