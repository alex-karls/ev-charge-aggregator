import pytest

from app.application.mocks import InMemoryEndpointCacheRepository, InMemoryEndpointRepository
from app.domain.entities import ProviderEndpoint

SERVER = "https://davinci.softlab.ntua.gr/saas26"


@pytest.fixture
def red_endpoint() -> ProviderEndpoint:
    return ProviderEndpoint(
        endpoint_id=1,
        api_key="test-key",
        api_base_url=SERVER,
        endpoint_name="redPlug",
        provider_id="1",
    )


@pytest.fixture
def endpoint_repo(red_endpoint: ProviderEndpoint) -> InMemoryEndpointRepository:
    repo = InMemoryEndpointRepository()
    repo.save(red_endpoint)
    return repo


@pytest.fixture
def cache_repo() -> InMemoryEndpointCacheRepository:
    return InMemoryEndpointCacheRepository()
