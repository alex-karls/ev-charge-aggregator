from datetime import datetime, timezone

from app.application.use_cases import (
    CreateProviderInvoiceInput,
    GetProviderInvoiceHistoryInput,
)
from app.domain.value_objects import TimeWindow


def _window(
    start_month: int,
    *,
    year: int = 2026,
) -> TimeWindow:
    if start_month == 12:
        end = datetime(year + 1, 1, 1, 0, 0, tzinfo=timezone.utc)
    else:
        end = datetime(year, start_month + 1, 1, 0, 0, tzinfo=timezone.utc)
    start = datetime(year, start_month, 1, 0, 0, tzinfo=timezone.utc)
    return TimeWindow(from_=start, to=end)


def test_get_provider_invoice_history_filters_by_overlap(
    create_invoice_use_case,
    get_invoice_history_use_case,
):
    may = _window(5)
    june = _window(6)
    create_invoice_use_case.execute(CreateProviderInvoiceInput(provider_id="2", period=may))
    create_invoice_use_case.execute(CreateProviderInvoiceInput(provider_id="2", period=june))
    create_invoice_use_case.execute(CreateProviderInvoiceInput(provider_id="3", period=june))

    query = TimeWindow(
        from_=datetime(2026, 6, 15, 0, 0, tzinfo=timezone.utc),
        to=datetime(2026, 7, 1, 0, 0, tzinfo=timezone.utc),
    )
    rows = get_invoice_history_use_case.execute(
        GetProviderInvoiceHistoryInput(provider_id="2", period=query)
    )

    assert len(rows) == 1
    assert rows[0].start_time == june.from_


def test_get_provider_invoice_history_without_filters_returns_all(
    create_invoice_use_case,
    get_invoice_history_use_case,
):
    create_invoice_use_case.execute(
        CreateProviderInvoiceInput(provider_id="2", period=_window(5))
    )
    create_invoice_use_case.execute(
        CreateProviderInvoiceInput(provider_id="3", period=_window(6))
    )

    rows = get_invoice_history_use_case.execute(GetProviderInvoiceHistoryInput())

    assert len(rows) == 2
