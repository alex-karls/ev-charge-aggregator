from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities import Analytics
from app.infrastructure.db.write_models import AnalyticsModel


class SqlAlchemyAnalyticsRepository:
    """Postgres-backed repository implementing AnalyticsRepository."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, click: Analytics) -> Analytics:
        row = AnalyticsModel()
        self._session.add(row)
        _apply_entity_to_row(click, row)
        self._session.commit()
        self._session.refresh(row)
        return _to_entity(row)

    def list_all(self) -> list[Analytics]:
        rows = self._session.scalars(select(AnalyticsModel)).all()
        return [_to_entity(row) for row in rows]

    def list_by_provider_id(self, provider_id: str) -> list[Analytics]:
        rows = self._session.scalars(
            select(AnalyticsModel).where(AnalyticsModel.provider_id == provider_id)
        ).all()
        return [_to_entity(row) for row in rows]


def _to_entity(row: AnalyticsModel) -> Analytics:
    return Analytics(
        analytics_id=row.analytics_id,
        provider_id=row.provider_id,
        point_id=row.point_id,
        date=row.date,
    )


def _apply_entity_to_row(click: Analytics, row: AnalyticsModel) -> None:
    row.provider_id = click.provider_id
    row.point_id = click.point_id
    row.date = click.date
