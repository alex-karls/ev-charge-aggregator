from enum import StrEnum

from ..errors import InvalidReservationStatusError


class ReservationStatus(StrEnum):
    """Lifecycle of a reservation (event bus: requested / confirmed / failed)."""

    REQUESTED = "requested"
    CONFIRMED = "confirmed"
    FAILED = "failed"
    CANCELLED = "cancelled"

    @classmethod
    def return_status(cls, value: str | None) -> "ReservationStatus":
        """Map a stored status string to ReservationStatus (strict — for DB reads)."""
        if value is None:
            raise InvalidReservationStatusError("null")

        normalized = value.strip().lower()
        if not normalized:
            raise InvalidReservationStatusError(value)

        try:
            return cls(normalized)
        except ValueError as exc:
            raise InvalidReservationStatusError(value) from exc
