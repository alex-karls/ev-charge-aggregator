from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base


class ReservationReadModelRow(Base):
    """SQLAlchemy model for bus-sourced reservation outcomes (domain ReservationReadModel)."""

    __tablename__ = "reservations_read_model"

    reservation_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    point_id: Mapped[int] = mapped_column(Integer, nullable=False)
    provider_id: Mapped[str] = mapped_column(String(40), nullable=False)
    reservation_start_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    reservation_end_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    status: Mapped[str] = mapped_column(String(32), nullable=False)

    __table_args__ = (Index("ix_reservations_read_model_provider_id", "provider_id"),)
