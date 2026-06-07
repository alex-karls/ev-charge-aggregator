from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.db.base import Base


class EndpointCacheModel(Base):
    __tablename__ = "endpoint_cache"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    endpoint_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("api_info.endpoint_id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    endpoint_name: Mapped[str] = mapped_column(String(128), nullable=False)
    last_attempt: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    last_successful_sync: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    response_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    message: Mapped[str] = mapped_column(Text, nullable=False, default="")
    last_payload: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    last_payload_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)

    api_info: Mapped["ApiInfoModel"] = relationship("ApiInfoModel", back_populates="cache")
