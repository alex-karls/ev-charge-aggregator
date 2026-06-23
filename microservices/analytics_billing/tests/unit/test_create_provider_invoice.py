from datetime import datetime, timezone

from app.application.use_cases import (
    ApplyReservationAddedUseCase,
    CreateProviderInvoiceInput,
    RecordPointClickInput,
)
from app.domain.events import ReservationAdded
from app.domain.value_objects import (
    DEFAULT_CLICK_RATE,
    DEFAULT_CONFIRMED_RATE,
    DEFAULT_FAILED_RATE,
    TimeWindow,
)


def _june_window() -> TimeWindow:
    return TimeWindow(
        from_=datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc),
        to=datetime(2026, 7, 1, 0, 0, tzinfo=timezone.utc),
    )


def test_create_provider_invoice_uses_placeholder_pricing(
    record_click_use_case,
    apply_reservation_added_use_case: ApplyReservationAddedUseCase,
    create_invoice_use_case,
):
    record_click_use_case.execute(
        RecordPointClickInput(
            point_id=10,
            provider_id="2",
            clicked_at=datetime(2026, 6, 10, 9, 0, tzinfo=timezone.utc),
        )
    )
    record_click_use_case.execute(
        RecordPointClickInput(
            point_id=11,
            provider_id="2",
            clicked_at=datetime(2026, 6, 10, 10, 0, tzinfo=timezone.utc),
        )
    )
    start = datetime(2026, 6, 12, 10, 0, tzinfo=timezone.utc)
    apply_reservation_added_use_case.execute(
        ReservationAdded(
            reservation_id=1,
            point_id=10,
            provider_id="2",
            reservation_start_time=start,
            reservation_end_time=start.replace(hour=11),
            status="confirmed",
        )
    )
    apply_reservation_added_use_case.execute(
        ReservationAdded(
            reservation_id=2,
            point_id=10,
            provider_id="2",
            reservation_start_time=start.replace(day=13),
            reservation_end_time=start.replace(day=13, hour=11),
            status="failed",
        )
    )

    invoice = create_invoice_use_case.execute(
        CreateProviderInvoiceInput(provider_id="2", period=_june_window())
    )

    expected = (
        2 * DEFAULT_CLICK_RATE
        + 1 * DEFAULT_CONFIRMED_RATE
        + 1 * DEFAULT_FAILED_RATE
    )
    assert invoice.provider_id == "2"
    assert invoice.price == expected
    assert invoice.start_time == _june_window().from_
    assert invoice.end_time == _june_window().to
    assert invoice.invoice_id == 1
