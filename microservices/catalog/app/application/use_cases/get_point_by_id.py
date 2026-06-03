from __future__ import annotations

from app.application.ports import ChargingPointRepository
from app.domain.entities import ChargingPoint
from app.domain.errors import PointNotFoundError


class GetPointByIdUseCase:
    """Return a single charging point by business id."""

    def __init__(self, repository: ChargingPointRepository) -> None:
        self._repository = repository

    def execute(self, point_id: int) -> ChargingPoint:
        point = self._repository.get_by_point_id(point_id)
        if point is None:
            raise PointNotFoundError(point_id)
        return point
