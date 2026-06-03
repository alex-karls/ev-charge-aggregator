from enum import StrEnum


class PointStatus(StrEnum):
    """Last-known status of a charging point."""

    AVAILABLE = "available"
    CHARGING = "charging"
    RESERVED = "reserved"
    MALFUNCTION = "malfunction"
    OFFLINE = "offline"
    UNKNOWN = "unknown"

    @classmethod
    def return_status(cls, value: str | None) -> "PointStatus":
        """Map a provider status string to a catalog status.

        Returns UNKNOWN when the value is missing, empty, or unrecognized.
        """
        if value is None:
            return cls.UNKNOWN

        normalized = value.strip().lower()
        if not normalized:
            return cls.UNKNOWN

        try:
            return cls(normalized)
        except ValueError:
            return cls.UNKNOWN
