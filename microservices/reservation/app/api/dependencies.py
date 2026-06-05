from __future__ import annotations

import os
from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.ports import EventPublisher, GatewayClient, IntegrationClient, ReservationRepository
from app.infrastructure.db.repositories import SqlAlchemyReservationRepository
from app.infrastructure.db.session import get_session
from app.infrastructure.gateway_client import HttpGatewayClient
from app.infrastructure.integration_client import HttpIntegrationClient
from app.infrastructure.messaging import (
    BackgroundEventPublisher,
    NullEventPublisher,
    RabbitMqEventPublisher,
)


def get_db() -> Generator[Session, None, None]:
    session = get_session()
    try:
        yield session
    finally:
        session.close()


def get_reservation_repository(
    session: Session = Depends(get_db),
) -> ReservationRepository:
    return SqlAlchemyReservationRepository(session)


def get_integration_client() -> IntegrationClient:
    return HttpIntegrationClient()


def get_gateway_client() -> GatewayClient:
    return HttpGatewayClient()


def get_event_publisher() -> EventPublisher:
    if os.getenv("RESERVATION_RABBITMQ_DISABLED", "").lower() in {"1", "true", "yes"}:
        delegate: EventPublisher = NullEventPublisher()
    else:
        delegate = RabbitMqEventPublisher.from_env()
    return BackgroundEventPublisher(delegate)
