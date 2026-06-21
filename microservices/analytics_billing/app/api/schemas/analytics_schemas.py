from __future__ import annotations

import os
from datetime import datetime, timezone
from functools import lru_cache
from zoneinfo import ZoneInfo

from pydantic import BaseModel, Field, field_serializer

from app.domain.entities import Analytics, Billing, ReservationReadModel


class HealthResponse(BaseModel):
    status: str = "ok"


class RecordPointClickRequest(BaseModel):
    point_id: int = Field(gt=0)
    provider_id: int = Field(gt=0)
    clicked_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ClickResponse(BaseModel):
    """One point-click row — used by POST /usage/point-clicked and GET /clicks items."""

    analytics_id: int
    point_id: int
    provider_id: int
    date: datetime

    @field_serializer("date")
    def serialize_date(self, value: datetime) -> str:
        return _to_local(value).isoformat()

    @classmethod
    def from_entity(cls, click: Analytics) -> ClickResponse:
        return cls(
            analytics_id=click.analytics_id,
            point_id=click.point_id,
            provider_id=click.provider_id,
            date=click.date,
        )


RecordPointClickResponse = ClickResponse


class ClickListResponse(BaseModel):
    items: list[ClickResponse]
    count: int

    @classmethod
    def from_entities(cls, clicks: list[Analytics]) -> ClickListResponse:
        items = [ClickResponse.from_entity(click) for click in clicks]
        return cls(items=items, count=len(items))


class ReservationResponse(BaseModel):
    reservation_id: int
    point_id: int
    provider_id: int
    reservation_start_time: datetime
    reservation_end_time: datetime
    status: str

    @field_serializer("reservation_start_time", "reservation_end_time")
    def serialize_datetime(self, value: datetime) -> str:
        return _to_local(value).isoformat()

    @classmethod
    def from_entity(cls, row: ReservationReadModel) -> ReservationResponse:
        return cls(
            reservation_id=row.reservation_id,
            point_id=row.point_id,
            provider_id=row.provider_id,
            reservation_start_time=row.reservation_start_time,
            reservation_end_time=row.reservation_end_time,
            status=row.status.value,
        )


class ReservationListResponse(BaseModel):
    items: list[ReservationResponse]
    count: int

    @classmethod
    def from_entities(cls, rows: list[ReservationReadModel]) -> ReservationListResponse:
        items = [ReservationResponse.from_entity(row) for row in rows]
        return cls(items=items, count=len(items))


class BillingResponse(BaseModel):
    invoice_id: int
    provider_id: int
    price: float
    start_time: datetime
    end_time: datetime

    @field_serializer("start_time", "end_time")
    def serialize_datetime(self, value: datetime) -> str:
        return _to_local(value).isoformat()

    @classmethod
    def from_entity(cls, invoice: Billing) -> BillingResponse:
        return cls(
            invoice_id=invoice.invoice_id,
            provider_id=invoice.provider_id,
            price=invoice.price,
            start_time=invoice.start_time,
            end_time=invoice.end_time,
        )


def _to_local(value: datetime) -> datetime:
    if value.tzinfo is None:
        value = value.replace(tzinfo=ZoneInfo("UTC"))
    return value.astimezone(_local_timezone())


@lru_cache(maxsize=1)
def _local_timezone() -> ZoneInfo:
    return ZoneInfo(os.getenv("TZ", "Europe/Athens"))
