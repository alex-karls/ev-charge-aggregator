class ReservationError(Exception):
    """Base class for reservation domain failures."""


class ReservationNotFoundError(ReservationError):
    """Raised when a reservation id does not exist."""

    def __init__(self, reservation_id: int) -> None:
        self.reservation_id = reservation_id
        super().__init__(f"Reservation {reservation_id} not found")


class InvalidReservationStatusTransitionError(ReservationError):
    """Raised when confirm/fail is called from a non-requested state."""

    def __init__(
        self,
        reservation_id: int,
        current_status: str,
        action: str,
    ) -> None:
        self.reservation_id = reservation_id
        self.current_status = current_status
        self.action = action
        super().__init__(
            f"Cannot {action} reservation {reservation_id} "
            f"while status is {current_status!r}"
        )


class InvalidTimeWindowError(ReservationError):
    """Raised when start/end times are invalid."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


class ActiveUserReservationError(ReservationError):
    """Raised when the account already has a confirmed reservation that has not ended."""

    def __init__(self, account_id: str, conflicting_reservation_id: int) -> None:
        self.account_id = account_id
        self.conflicting_reservation_id = conflicting_reservation_id
        super().__init__(
            f"Account {account_id} already has active confirmed reservation "
            f"{conflicting_reservation_id}"
        )


class ReservationOverlapError(ReservationError):
    """Raised when a new window overlaps an active reservation on the same point.

    conflicting_reservation_id is None when the overlap is detected by the
    database exclusion constraint (the conflicting row id is not known).
    """

    def __init__(
        self,
        point_id: int,
        conflicting_reservation_id: int | None = None,
    ) -> None:
        self.point_id = point_id
        self.conflicting_reservation_id = conflicting_reservation_id
        if conflicting_reservation_id is None:
            message = f"Point {point_id} already has an overlapping active reservation"
        else:
            message = (
                f"Point {point_id} already has active reservation "
                f"{conflicting_reservation_id}"
            )
        super().__init__(message)

class InvalidReservationStatusError(ReservationError):
    """Raised when a status value is not a valid ReservationStatus."""

    def __init__(self, status: str) -> None:
        self.status = status
        super().__init__(f"Invalid reservation status: {status!r}")
