from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities import ReservationReadModel
from app.domain.enums import ReservationStatus
from app.infrastructure.db.write_models import ReservationReadModelRow


class SqlAlchemyReservationReadModelRepository:
    """Postgres-backed repository implementing ReservationReadModelRepository."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, reservation: ReservationReadModel) -> ReservationReadModel:
        row = self._session.scalar(
            select(ReservationReadModelRow).where(
                ReservationReadModelRow.reservation_id == reservation.reservation_id
            )
        )
        if row is None:
            row = ReservationReadModelRow()
            self._session.add(row)
        _apply_entity_to_row(reservation, row)
        self._session.commit()
        self._session.refresh(row)
        return _to_entity(row)

    def list_all(self) -> list[ReservationReadModel]:
        rows = self._session.scalars(select(ReservationReadModelRow)).all()
        return [_to_entity(row) for row in rows]

    def list_by_provider_id(self, provider_id: int) -> list[ReservationReadModel]:
        rows = self._session.scalars(
            select(ReservationReadModelRow).where(
                ReservationReadModelRow.provider_id == provider_id
            )
        ).all()
        return [_to_entity(row) for row in rows]


def _to_entity(row: ReservationReadModelRow) -> ReservationReadModel:
    return ReservationReadModel(
        reservation_id=row.reservation_id,
        point_id=row.point_id,
        provider_id=row.provider_id,
        reservation_start_time=row.reservation_start_time,
        reservation_end_time=row.reservation_end_time,
        status=ReservationStatus.return_status(row.status),
    )


def _apply_entity_to_row(
    reservation: ReservationReadModel, row: ReservationReadModelRow
) -> None:
    row.reservation_id = reservation.reservation_id
    row.point_id = reservation.point_id
    row.provider_id = reservation.provider_id
    row.reservation_start_time = reservation.reservation_start_time
    row.reservation_end_time = reservation.reservation_end_time
    row.status = reservation.status.value
