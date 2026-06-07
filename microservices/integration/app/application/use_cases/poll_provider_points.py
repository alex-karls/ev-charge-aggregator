from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime, timezone

from app.application.ports import (
    EndpointCacheRepository,
    EndpointRepository,
    EventPublisher,
)
from app.domain.entities import EndpointCache, ProviderEndpoint

logger = logging.getLogger(__name__)


class PollProviderPointsUseCase:
    """Fetch all points from every registered provider, normalize, and publish snapshots."""

    def __init__(
        self,
        endpoint_repo: EndpointRepository,
        cache_repo: EndpointCacheRepository,
        publisher: EventPublisher,
    ) -> None:
        self._endpoint_repo = endpoint_repo
        self._cache_repo = cache_repo
        self._publisher = publisher

    def execute_all(self) -> None:
        from app.infrastructure.adapters import get_adapter

        endpoints = self._endpoint_repo.list_all()
        for endpoint in endpoints:
            try:
                adapter = get_adapter(endpoint.endpoint_name)
                self._poll_one(endpoint, adapter)
            except Exception:
                logger.exception(
                    "poll failed for provider_id=%s endpoint=%s",
                    endpoint.provider_id,
                    endpoint.endpoint_name,
                )

    def _poll_one(self, endpoint: ProviderEndpoint, adapter) -> None:
        now = datetime.now(timezone.utc)
        cache = self._cache_repo.get_by_endpoint_id(endpoint.endpoint_id) or EndpointCache(
            endpoint_id=endpoint.endpoint_id,
            endpoint_name=endpoint.endpoint_name,
            last_attempt=now,
        )
        cache.last_attempt = now

        try:
            raw_points = adapter.fetch_points(endpoint)
            normalized = [adapter.normalize_point(p, endpoint.provider_id) for p in raw_points]
            payload_hash = _hash(normalized)

            if payload_hash == cache.last_payload_hash:
                logger.debug("provider_id=%s: payload unchanged, skipping publish", endpoint.provider_id)
                cache.response_code = 200
                cache.message = "unchanged"
            else:
                published = 0
                for point in normalized:
                    if point.get("point_id") and point.get("lat") and point.get("lon"):
                        self._publisher.publish("points.snapshot.upserted", point)
                        published += 1
                cache.last_successful_sync = now
                cache.last_payload = {"points": normalized}
                cache.last_payload_hash = payload_hash
                cache.response_code = 200
                cache.message = f"published {published} points"
                logger.info("provider_id=%s: published %d points", endpoint.provider_id, published)

        except Exception as exc:
            cache.response_code = getattr(exc, "status_code", 0)
            cache.message = str(exc)
            logger.exception("provider_id=%s poll error: %s", endpoint.provider_id, exc)

        self._cache_repo.save(cache)


def _hash(data: list[dict]) -> str:
    serialized = json.dumps(data, sort_keys=True, default=str)
    return hashlib.sha256(serialized.encode()).hexdigest()
