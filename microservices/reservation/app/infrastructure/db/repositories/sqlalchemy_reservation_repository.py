from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.entities import Reservation
from app.domain.enums import ReservationStatus
from app.domain.errors import ReservationOverlapError
from app.infrastructure.db.write_models import ReservationModel

NO_OVERLAP_CONSTRAINT = "reservations_no_overlap"


class SqlAlchemyReservationRepository:
    """Postgres-backed repository implementing ReservationRepository."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_reservation_id(self, reservation_id: int) -> Reservation | None:
        row = self._session.scalar(
            select(ReservationModel).where(
                ReservationModel.reservation_id == reservation_id
            )
        )
        if row is None:
            return None
        return _to_entity(row)

    def save(self, reservation: Reservation) -> Reservation:
        row = self._session.scalar(
            select(ReservationModel).where(
                ReservationModel.reservation_id == reservation.reservation_id
            )
        )

        if row is None:
            row = ReservationModel()
            self._session.add(row)
        _apply_entity_to_row(reservation, row)
        try:
            self._session.commit()
        except IntegrityError as exc:
            self._session.rollback()
            if NO_OVERLAP_CONSTRAINT in str(exc.orig):
                raise ReservationOverlapError(reservation.point_id) from exc
            raise
        self._session.refresh(row)
        return _to_entity(row)

    def list_by_point_id(self, point_id: int) -> list[Reservation]:
        rows = select(ReservationModel).where(ReservationModel.point_id == point_id)
        rows = self._session.scalars(rows).all()
        return [_to_entity(row) for row in rows]

    def list_by_account_id(self, account_id: str) -> list[Reservation]:
        rows = select(ReservationModel).where(ReservationModel.account_id == account_id)
        rows = self._session.scalars(rows).all()
        return [_to_entity(row) for row in rows]

def _to_entity(row: ReservationModel) -> Reservation:
    return Reservation(
        reservation_id=row.reservation_id,
        point_id=row.point_id,
        provider_id=row.provider_id,
        account_id=row.account_id,
        reservation_start_time=row.reservation_start_time,
        reservation_end_time=row.reservation_end_time,
        status=ReservationStatus.return_status(row.status),
    )

def _apply_entity_to_row(reservation: Reservation, row: ReservationModel) -> None:
    row.point_id = reservation.point_id
    row.provider_id = reservation.provider_id
    row.status = reservation.status.value
    row.account_id = reservation.account_id
    row.reservation_end_time = reservation.reservation_end_time
    row.reservation_start_time = reservation.reservation_start_time
    if reservation.reservation_id > 0:
        row.reservation_id = reservation.reservation_id