from __future__ import annotations

from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.db.base import Base


class EndpointParametersModel(Base):
    __tablename__ = "endpoint_parameters"

    param_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    endpoint_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("api_info.endpoint_id", ondelete="CASCADE"), nullable=False
    )
    param_name: Mapped[str] = mapped_column(String(128), nullable=False)
    param_type: Mapped[str] = mapped_column(String(32), nullable=False)
    required: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    api_info: Mapped["ApiInfoModel"] = relationship("ApiInfoModel", back_populates="parameters")
