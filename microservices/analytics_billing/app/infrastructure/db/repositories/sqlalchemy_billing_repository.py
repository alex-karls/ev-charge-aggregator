from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities import Billing
from app.infrastructure.db.write_models import BillingModel


class SqlAlchemyBillingRepository:
    """Postgres-backed repository implementing BillingRepository."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, invoice: Billing) -> Billing:
        row = BillingModel()
        self._session.add(row)
        _apply_entity_to_row(invoice, row)
        self._session.commit()
        self._session.refresh(row)
        return _to_entity(row)

    def list_all(self) -> list[Billing]:
        rows = self._session.scalars(select(BillingModel)).all()
        return [_to_entity(row) for row in rows]

    def list_by_provider_id(self, provider_id: int) -> list[Billing]:
        rows = self._session.scalars(
            select(BillingModel).where(BillingModel.provider_id == provider_id)
        ).all()
        return [_to_entity(row) for row in rows]


def _to_entity(row: BillingModel) -> Billing:
    return Billing(
        invoice_id=row.invoice_id,
        provider_id=row.provider_id,
        price=row.price,
        start_time=row.start_time,
        end_time=row.end_time,
    )


def _apply_entity_to_row(invoice: Billing, row: BillingModel) -> None:
    row.provider_id = invoice.provider_id
    row.price = invoice.price
    row.start_time = invoice.start_time
    row.end_time = invoice.end_time
