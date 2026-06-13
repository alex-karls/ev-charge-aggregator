from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Billing:
    """Provider invoice for a billing period (UML Billing table).

    Total charge =
        (clicks × click rate)
        + (confirmed reservations × confirmed rate)
        + (failed reservations × failed rate).

    Only final outcomes (`confirmed` / `failed`) reach analytics from the bus.
    The price is computed by PricingEngine before persisting.
    """

    provider_id: int
    price: float
    start_time: datetime
    end_time: datetime
    invoice_id: int = 0

    def __post_init__(self) -> None:
        if self.provider_id <= 0:
            raise ValueError("provider_id must be positive")
        if self.price < 0:
            raise ValueError("price cannot be negative")
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")

    @classmethod
    def create(
        cls,
        *,
        provider_id: int,
        price: float,
        start_time: datetime,
        end_time: datetime,
    ) -> Billing:
        """New invoice row (invoice_id assigned on first save)."""
        return cls(
            invoice_id=0,
            provider_id=provider_id,
            price=price,
            start_time=start_time,
            end_time=end_time,
        )
