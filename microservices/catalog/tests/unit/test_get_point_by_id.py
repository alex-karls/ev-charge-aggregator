import pytest

from app.application.use_cases import UpsertPointSnapshotUseCase
from app.domain.enums import PointStatus
from app.domain.errors import PointNotFoundError


def test_get_by_id_returns_point(
    upsert_use_case: UpsertPointSnapshotUseCase,
    get_by_id_use_case,
    sample_snapshot,
):
    upsert_use_case.execute(sample_snapshot)

    point = get_by_id_use_case.execute(1)

    assert point.point_id == 1
    assert point.status == PointStatus.AVAILABLE


def test_get_by_id_raises_when_missing(get_by_id_use_case):
    with pytest.raises(PointNotFoundError) as exc_info:
        get_by_id_use_case.execute(999)

    assert exc_info.value.point_id == 999
