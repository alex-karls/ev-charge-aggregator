from __future__ import annotations

from app.application.ports import ReservationReadModelRepository
from app.domain.entities import ReservationReadModel
from app.domain.events import ReservationAdded


class ApplyReservationAddedUseCase:
    """Persist a final reservation outcome from reservation.added."""

    def __init__(self, repository: ReservationReadModelRepository) -> None:
        self._repository = repository

    def execute(self, event: ReservationAdded) -> ReservationReadModel:
        read_model = event.to_read_model()
        return self._repository.save(read_model)
