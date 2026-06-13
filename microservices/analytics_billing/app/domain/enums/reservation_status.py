from enum import StrEnum

from ..errors import InvalidReservationStatusError


class ReservationStatus(StrEnum):
    """Final reservation outcomes received from the bus."""

    CONFIRMED = "confirmed"
    FAILED = "failed"

    @classmethod
    def return_status(cls, value: str | None) -> "ReservationStatus":
        """Map a status string to ReservationStatus (strict — for DB reads and bus payloads)."""
        if value is None:
            raise InvalidReservationStatusError("null")

        normalized = value.strip().lower()
        if not normalized:
            raise InvalidReservationStatusError(value)

        try:
            return cls(normalized)
        except ValueError as exc:
            raise InvalidReservationStatusError(value) from exc
