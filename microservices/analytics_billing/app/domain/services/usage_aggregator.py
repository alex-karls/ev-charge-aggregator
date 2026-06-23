from __future__ import annotations

from collections.abc import Iterable

from ..entities import Analytics, ReservationReadModel
from ..enums import ReservationStatus
from ..value_objects import TimeWindow, UsageTotals


class UsageAggregator:
    """Roll up clicks and reservation outcomes for one provider in a period."""

    def aggregate(
        self,
        *,
        provider_id: str,
        period: TimeWindow,
        clicks: Iterable[Analytics],
        reservations: Iterable[ReservationReadModel],
    ) -> UsageTotals:
        click_count = sum(
            1
            for click in clicks
            if click.provider_id == provider_id and period.contains(click.date)
        )

        confirmed_count = 0
        failed_count = 0
        for reservation in reservations:
            if reservation.provider_id != provider_id:
                continue
            if not period.contains(reservation.reservation_start_time):
                continue
            if reservation.status == ReservationStatus.CONFIRMED:
                confirmed_count += 1
            elif reservation.status == ReservationStatus.FAILED:
                failed_count += 1

        return UsageTotals(
            click_count=click_count,
            confirmed_count=confirmed_count,
            failed_count=failed_count,
        )
