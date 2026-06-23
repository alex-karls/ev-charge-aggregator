from __future__ import annotations

from sqlalchemy import Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.db.base import Base


class ApiInfoModel(Base):
    __tablename__ = "api_info"

    endpoint_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    api_key: Mapped[str] = mapped_column(String(512), nullable=False)
    api_base_url: Mapped[str] = mapped_column(String(512), nullable=False)
    endpoint_name: Mapped[str] = mapped_column(String(128), nullable=False)
    provider_id: Mapped[str] = mapped_column(String(40), nullable=False)

    parameters: Mapped[list["EndpointParametersModel"]] = relationship(
        "EndpointParametersModel",
        back_populates="api_info",
        cascade="all, delete-orphan",
    )
    cache: Mapped[list["EndpointCacheModel"]] = relationship(
        "EndpointCacheModel",
        back_populates="api_info",
        cascade="all, delete-orphan",
    )

    __table_args__ = (Index("ix_api_info_provider_id", "provider_id", unique=True),)
