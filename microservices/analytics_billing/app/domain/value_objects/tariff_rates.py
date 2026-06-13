from __future__ import annotations

from dataclasses import dataclass

from .usage_totals import UsageTotals

# Placeholder tariffs until product defines real pricing.
DEFAULT_CLICK_RATE = 0.01
DEFAULT_CONFIRMED_RATE = 0.50
DEFAULT_FAILED_RATE = 0.20


@dataclass(frozen=True, slots=True)
class TariffRates:
    """Per-unit placeholder rates charged to providers."""

    click_rate: float
    confirmed_rate: float
    failed_rate: float

    def __post_init__(self) -> None:
        if self.click_rate < 0:
            raise ValueError("click_rate cannot be negative")
        if self.confirmed_rate < 0:
            raise ValueError("confirmed_rate cannot be negative")
        if self.failed_rate < 0:
            raise ValueError("failed_rate cannot be negative")

    @classmethod
    def defaults(cls) -> TariffRates:
        return cls(
            click_rate=DEFAULT_CLICK_RATE,
            confirmed_rate=DEFAULT_CONFIRMED_RATE,
            failed_rate=DEFAULT_FAILED_RATE,
        )

    def calculate_total(self, totals: UsageTotals) -> float:
        return (
            totals.click_count * self.click_rate
            + totals.confirmed_count * self.confirmed_rate
            + totals.failed_count * self.failed_rate
        )
