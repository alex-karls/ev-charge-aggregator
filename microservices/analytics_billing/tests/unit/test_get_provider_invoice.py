from datetime import datetime, timezone

from app.application.use_cases import (
    CreateProviderInvoiceInput,
    GetProviderInvoiceInput,
)
from app.domain.value_objects import TimeWindow


def _june_window() -> TimeWindow:
    return TimeWindow(
        from_=datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc),
        to=datetime(2026, 7, 1, 0, 0, tzinfo=timezone.utc),
    )


def test_get_provider_invoice_returns_exact_period_match(
    create_invoice_use_case,
    get_invoice_use_case,
):
    period = _june_window()
    created = create_invoice_use_case.execute(
        CreateProviderInvoiceInput(provider_id="2", period=period)
    )

    found = get_invoice_use_case.execute(
        GetProviderInvoiceInput(provider_id="2", period=period)
    )

    assert found is not None
    assert found.invoice_id == created.invoice_id


def test_get_provider_invoice_returns_none_when_period_differs(
    create_invoice_use_case,
    get_invoice_use_case,
):
    create_invoice_use_case.execute(
        CreateProviderInvoiceInput(provider_id="2", period=_june_window())
    )

    other_period = TimeWindow(
        from_=datetime(2026, 5, 1, 0, 0, tzinfo=timezone.utc),
        to=datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc),
    )
    found = get_invoice_use_case.execute(
        GetProviderInvoiceInput(provider_id="2", period=other_period)
    )

    assert found is None
