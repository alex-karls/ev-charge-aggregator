from unittest.mock import MagicMock, patch

from app.application.mocks import InMemoryEndpointRepository
from app.application.use_cases import PollProviderPointsUseCase
from app.domain.entities import ProviderEndpoint

_PATCH = "app.infrastructure.adapters.get_adapter"


def _mock_adapter(raw_points: list[dict]) -> MagicMock:
    adapter = MagicMock()
    adapter.fetch_points.return_value = raw_points
    adapter.normalize_point.side_effect = lambda raw, pid: {
        "point_id": raw.get("id") or raw.get("point_id"),
        "provider_id": pid,
        "lat": raw.get("lat"),
        "lon": raw.get("lon"),
        "status": raw.get("status", ""),
        "location_name": "",
        "address": "",
        "connector_type": None,
        "capacity": None,
        "kwhprice": None,
        "provider_name": "redPlug",
        "last_update": None,
    }
    return adapter


def test_publishes_snapshot_for_each_valid_point(endpoint_repo, cache_repo):
    raw = [
        {"id": 1, "lat": 37.9, "lon": 23.7, "status": "available"},
        {"id": 2, "lat": 38.0, "lon": 23.8, "status": "charging"},
    ]
    adapter = _mock_adapter(raw)
    publisher = MagicMock()
    uc = PollProviderPointsUseCase(endpoint_repo, cache_repo, publisher)

    with patch(_PATCH, return_value=adapter):
        uc.execute_all()

    assert publisher.publish.call_count == 2
    assert all(c[0][0] == "points.snapshot.upserted" for c in publisher.publish.call_args_list)


def test_published_payload_has_required_fields(endpoint_repo, cache_repo):
    adapter = _mock_adapter([{"id": 5, "lat": 37.9, "lon": 23.7, "status": "available"}])
    publisher = MagicMock()
    uc = PollProviderPointsUseCase(endpoint_repo, cache_repo, publisher)

    with patch(_PATCH, return_value=adapter):
        uc.execute_all()

    _, payload = publisher.publish.call_args[0]
    assert payload["point_id"] == 5
    assert payload["provider_id"] == "1"
    assert payload["lat"] == 37.9
    assert payload["lon"] == 23.7


def test_skips_point_missing_lat_lon(endpoint_repo, cache_repo):
    adapter = MagicMock()
    adapter.fetch_points.return_value = [{"id": 1}]
    adapter.normalize_point.return_value = {"point_id": 1, "provider_id": "1", "lat": None, "lon": None}
    publisher = MagicMock()
    uc = PollProviderPointsUseCase(endpoint_repo, cache_repo, publisher)

    with patch(_PATCH, return_value=adapter):
        uc.execute_all()

    publisher.publish.assert_not_called()


def test_skips_publish_when_payload_unchanged(endpoint_repo, cache_repo):
    adapter = _mock_adapter([{"id": 1, "lat": 37.9, "lon": 23.7, "status": "available"}])
    publisher = MagicMock()
    uc = PollProviderPointsUseCase(endpoint_repo, cache_repo, publisher)

    with patch(_PATCH, return_value=adapter):
        uc.execute_all()
    assert publisher.publish.call_count == 1

    publisher.reset_mock()
    with patch(_PATCH, return_value=adapter):
        uc.execute_all()
    publisher.publish.assert_not_called()


def test_publishes_again_when_payload_changes(endpoint_repo, cache_repo):
    adapter = _mock_adapter([{"id": 1, "lat": 37.9, "lon": 23.7, "status": "available"}])
    publisher = MagicMock()
    uc = PollProviderPointsUseCase(endpoint_repo, cache_repo, publisher)

    with patch(_PATCH, return_value=adapter):
        uc.execute_all()
    publisher.reset_mock()

    adapter.fetch_points.return_value = [{"id": 1, "lat": 37.9, "lon": 23.7, "status": "charging"}]
    with patch(_PATCH, return_value=adapter):
        uc.execute_all()

    publisher.publish.assert_called_once()


def test_provider_error_does_not_crash_loop(endpoint_repo, cache_repo):
    adapter = MagicMock()
    adapter.fetch_points.side_effect = Exception("provider timeout")
    publisher = MagicMock()
    uc = PollProviderPointsUseCase(endpoint_repo, cache_repo, publisher)

    with patch(_PATCH, return_value=adapter):
        uc.execute_all()  # must not raise

    publisher.publish.assert_not_called()


def test_cache_is_written_even_on_provider_error(endpoint_repo, cache_repo):
    adapter = MagicMock()
    adapter.fetch_points.side_effect = Exception("timeout")
    publisher = MagicMock()
    uc = PollProviderPointsUseCase(endpoint_repo, cache_repo, publisher)

    with patch(_PATCH, return_value=adapter):
        uc.execute_all()

    cached = cache_repo.get_by_endpoint_id(1)
    assert cached is not None
    assert cached.message == "timeout"


def test_polls_all_registered_providers(cache_repo):
    repo = InMemoryEndpointRepository()
    repo.save(ProviderEndpoint(1, "key1", "https://davinci.softlab.ntua.gr/saas26", "redPlug", "1"))
    repo.save(ProviderEndpoint(2, "key2", "https://davinci.softlab.ntua.gr/saas26", "greenPlug", "2"))

    adapter = _mock_adapter([{"id": 1, "lat": 37.9, "lon": 23.7}])
    publisher = MagicMock()
    uc = PollProviderPointsUseCase(repo, cache_repo, publisher)

    with patch(_PATCH, return_value=adapter):
        uc.execute_all()

    assert adapter.fetch_points.call_count == 2
