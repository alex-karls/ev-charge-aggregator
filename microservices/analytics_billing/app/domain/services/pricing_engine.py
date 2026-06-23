from __future__ import annotations

from ..entities import Billing
from ..value_objects import TariffRates, TimeWindow, UsageTotals


class PricingEngine:
    """Placeholder tariff calculation — swap rates when product defines pricing."""

    def __init__(self, rates: TariffRates | None = None) -> None:
        self._rates = rates or TariffRates.defaults()

    @property
    def rates(self) -> TariffRates:
        return self._rates

    def calculate_price(self, totals: UsageTotals) -> float:
        return self._rates.calculate_total(totals)

    def create_billing(
        self,
        *,
        provider_id: str,
        period: TimeWindow,
        totals: UsageTotals,
    ) -> Billing:
        return Billing.create(
            provider_id=provider_id,
            price=self.calculate_price(totals),
            start_time=period.from_,
            end_time=period.to,
        )
