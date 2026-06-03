class CatalogError(Exception):
    """Base class for catalog domain failures."""


class PointNotFoundError(CatalogError):
    """Raised when a charging point id does not exist in the catalog."""

    def __init__(self, point_id: int) -> None:
        self.point_id = point_id
        super().__init__(f"Charging point {point_id} not found")


class InvalidPointStatusError(CatalogError):
    """Raised when a status value is not allowed for an explicit catalog update."""

    def __init__(self, status: str, *, reason: str | None = None) -> None:
        self.status = status
        self.reason = reason
        message = f"Invalid point status: {status!r}"
        if reason:
            message = f"{message} ({reason})"
        super().__init__(message)
