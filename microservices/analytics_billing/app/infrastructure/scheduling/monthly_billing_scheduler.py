from __future__ import annotations

import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.domain.value_objects import TimeWindow, previous_calendar_month

logger = logging.getLogger(__name__)


def _provider_ids_with_usage_in_period(
    analytics_repository,
    reservation_repository,
    period: TimeWindow,
) -> set[str]:
    provider_ids: set[str] = set()
    for click in analytics_repository.list_all():
        if period.contains(click.date):
            provider_ids.add(click.provider_id)
    for reservation in reservation_repository.list_all():
        if period.contains(reservation.reservation_start_time):
            provider_ids.add(reservation.provider_id)
    return provider_ids


def _run_monthly_billing_job() -> None:
    """Bill every provider for the calendar month that just ended."""
    from app.application.use_cases import (
        CreateProviderInvoiceInput,
        CreateProviderInvoiceUseCase,
    )
    from app.infrastructure.db.repositories import (
        SqlAlchemyAnalyticsRepository,
        SqlAlchemyBillingRepository,
        SqlAlchemyReservationReadModelRepository,
    )
    from app.infrastructure.db.session import get_session

    session = get_session()
    try:
        analytics_repository = SqlAlchemyAnalyticsRepository(session)
        reservation_repository = SqlAlchemyReservationReadModelRepository(session)
        billing_repository = SqlAlchemyBillingRepository(session)

        period = previous_calendar_month()
        provider_ids = _provider_ids_with_usage_in_period(
            analytics_repository,
            reservation_repository,
            period,
        )
        create_invoice = CreateProviderInvoiceUseCase(
            analytics_repository,
            reservation_repository,
            billing_repository,
        )

        for provider_id in sorted(provider_ids):
            create_invoice.execute(
                CreateProviderInvoiceInput(
                    provider_id=provider_id,
                    period=period,
                )
            )

        logger.info(
            "Monthly billing completed: %s invoice(s) for prior calendar month",
            len(provider_ids),
        )
    finally:
        session.close()


def create_monthly_billing_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        _run_monthly_billing_job,
        trigger="cron",
        day=1,
        hour=0,
        minute=0,
        id="generate_monthly_invoices",
        replace_existing=True,
    )
    logger.info(
        "Scheduled generate_monthly_invoices on day 1 of each month at 00:00"
    )
    return scheduler
