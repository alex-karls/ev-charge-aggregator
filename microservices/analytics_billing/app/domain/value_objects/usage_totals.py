from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UsageTotals:
    """Roll-up counts for one provider over a TimeWindow."""

    click_count: int
    confirmed_count: int
    failed_count: int

    def __post_init__(self) -> None:
        if self.click_count < 0:
            raise ValueError("click_count cannot be negative")
        if self.confirmed_count < 0:
            raise ValueError("confirmed_count cannot be negative")
        if self.failed_count < 0:
            raise ValueError("failed_count cannot be negative")

    @classmethod
    def zero(cls) -> UsageTotals:
        return cls(click_count=0, confirmed_count=0, failed_count=0)

    @property
    def reservation_count(self) -> int:
        return self.confirmed_count + self.failed_count
