from __future__ import annotations

import logging

from app.api.schemas import PointListResponse, PointResponse
from app.application.ports import EndpointRepository
from app.infrastructure.adapters import get_adapter

logger = logging.getLogger(__name__)


def list_points(
    endpoint_repo: EndpointRepository,
    status: str | None = None,
) -> PointListResponse:
    endpoints = endpoint_repo.list_all()
    items: list[PointResponse] = []

    for endpoint in endpoints:
        try:
            adapter = get_adapter(endpoint.endpoint_name)
            raw_points = adapter.fetch_points(endpoint)
            for raw in raw_points:
                normalized = adapter.normalize_point(raw, endpoint.provider_id)
                if status and normalized.get("status") != status:
                    continue
                items.append(PointResponse.from_dict(normalized))
        except Exception:
            logger.exception("failed to fetch points from provider_id=%s", endpoint.provider_id)

    return PointListResponse(items=items, count=len(items))


def get_point(
    endpoint_repo: EndpointRepository,
    provider_id: str,
    point_id: int,
) -> PointResponse:
    from app.domain.errors import EndpointNotFoundError

    endpoint = endpoint_repo.get_by_provider_id(provider_id)
    if endpoint is None:
        raise EndpointNotFoundError(provider_id)

    adapter = get_adapter(endpoint.endpoint_name)
    raw = adapter.fetch_point(endpoint, point_id)
    normalized = adapter.normalize_point(raw, provider_id)
    return PointResponse.from_dict(normalized)
