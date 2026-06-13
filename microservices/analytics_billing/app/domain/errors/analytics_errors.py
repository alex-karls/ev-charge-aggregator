class AnalyticsError(Exception):
    """Base class for analytics & billing domain failures."""


class InvalidReservationStatusError(AnalyticsError):
    """Raised when a status value is not `confirmed` or `failed`."""

    def __init__(self, status: str) -> None:
        self.status = status
        super().__init__(f"Invalid reservation status: {status!r}")


class InvalidTimeWindowError(AnalyticsError):
    """Raised when a time window has `from` ≥ `to`."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
