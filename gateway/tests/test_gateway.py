from __future__ import annotations

from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

from app.bootstrap import create_app
from app.config import GatewaySettings
from app.infrastructure.errors import GatewayError


SECRET = "gateway-test-secret-32-bytes-long"


class FakeProxy:
    def __init__(self) -> None:
        self.calls: list[dict] = []
        self.health_statuses = {
            "accounts": "UP",
            "catalog": "UP",
            "reservation": "UP",
            "integration": "DOWN",
            "analytics_billing": "DOWN",
        }

    async def request(self, request, *, target, method, path, **kwargs):
        request.state.service_target = target.name
        self.calls.append(
            {
                "service": target.name,
                "method": method,
                "path": path,
                "request_id": request.state.request_id,
                **kwargs,
            }
        )
        return JSONResponse({"ok": True, "service": target.name})

    async def health(self, target):
        return self.health_statuses[target.name]


class UnavailableProxy(FakeProxy):
    async def request(self, request, *, target, method, path, **kwargs):
        request.state.service_target = target.name
        raise GatewayError(
            status_code=502,
            code="UPSTREAM_UNAVAILABLE",
            message=f"{target.name} service is unavailable.",
        )


@pytest.fixture
def fake_proxy() -> FakeProxy:
    return FakeProxy()


@pytest.fixture
def client(fake_proxy: FakeProxy) -> TestClient:
    app = create_app(_settings())
    app.state.proxy_client = fake_proxy
    return TestClient(app)


def _settings() -> GatewaySettings:
    return GatewaySettings(
        environment="test",
        accounts_base_url="http://accounts.test",
        catalog_base_url="http://catalog.test",
        reservation_base_url="http://reservation.test",
        integration_base_url="http://integration.test",
        analytics_billing_base_url="http://analytics.test",
        jwt_secret=SECRET,
        jwt_issuer="accounts",
        jwt_algorithm="HS256",
        request_timeout_seconds=0.1,
        max_openapi_upload_bytes=256,
    )


def _token(roles: list[str], *, subject: str = "usr_test") -> str:
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {
            "iss": "accounts",
            "sub": subject,
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(minutes=5)).timestamp()),
            "jti": "test-jti",
            "roles": roles,
        },
        SECRET,
        algorithm="HS256",
    )


def test_public_signup_proxies_without_jwt(client: TestClient, fake_proxy: FakeProxy):
    response = client.post(
        "/consumers/signup",
        json={
            "email": "alice@example.com",
            "password": "Passw0rd123",
            "full_name": "Alice",
        },
    )

    assert response.status_code == 200
    assert fake_proxy.calls[0]["service"] == "accounts"
    assert fake_proxy.calls[0]["path"] == "/consumers/signup"


def test_google_consumer_auth_proxies_only_id_token(
    client: TestClient, fake_proxy: FakeProxy
):
    response = client.post(
        "/consumers/google",
        json={"id_token": "google-token"},
    )

    assert response.status_code == 200
    assert fake_proxy.calls[0]["service"] == "accounts"
    assert fake_proxy.calls[0]["path"] == "/consumers/google"
    assert fake_proxy.calls[0]["json_body"] == {"id_token": "google-token"}


def test_google_consumer_auth_rejects_email_and_full_name(client: TestClient):
    response = client.post(
        "/consumers/google",
        json={
            "id_token": "google-token",
            "email": "ignored@example.com",
            "full_name": "Ignored Name",
        },
    )

    assert response.status_code == 422


def test_signin_requires_only_username_and_password(
    client: TestClient, fake_proxy: FakeProxy
):
    response = client.post(
        "/auth/signin",
        data={
            "username": "alice@example.com",
            "password": "wrong-password",
        },
    )

    assert response.status_code == 200
    assert fake_proxy.calls[0]["service"] == "accounts"
    assert fake_proxy.calls[0]["path"] == "/auth/signin"
    assert "grant_type" not in fake_proxy.calls[0]["data"]
    assert "client_id" not in fake_proxy.calls[0]["data"]
    assert "client_secret" not in fake_proxy.calls[0]["data"]
    assert "scope" not in fake_proxy.calls[0]["data"]
    assert fake_proxy.calls[0]["data"]["username"] == "alice@example.com"


def test_openapi_uses_oauth2_password_authorize_flow(client: TestClient):
    schema = client.get("/openapi.json").json()

    security_schemes = schema["components"]["securitySchemes"]
    oauth = security_schemes["OAuth2PasswordBearer"]
    assert oauth["type"] == "oauth2"
    assert oauth["flows"]["password"]["tokenUrl"] == "/auth/signin"


def test_protected_route_rejects_missing_token(client: TestClient):
    response = client.get("/auth/me")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTHENTICATION_REQUIRED"


def test_protected_route_rejects_wrong_role(client: TestClient):
    response = client.post(
        "/reservations",
        headers={"Authorization": f"Bearer {_token(['provider'])}"},
        json={
            "point_id": 101,
            "provider_id": "1",
            "account_id": "usr_test",
            "reservation_start_time": "2026-06-15T10:00:00Z",
            "reservation_end_time": "2026-06-15T12:00:00Z",
        },
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_reservation_uses_jwt_subject_as_account_id(
    client: TestClient, fake_proxy: FakeProxy
):
    response = client.post(
        "/reservations",
        headers={"Authorization": f"Bearer {_token(['consumer'], subject='usr_abc')}"},
        json={
            "point_id": 101,
            "provider_id": "1",
            "account_id": "ignored-by-gateway",
            "reservation_start_time": "2026-06-15T10:00:00Z",
            "reservation_end_time": "2026-06-15T12:00:00Z",
        },
    )

    assert response.status_code == 200
    assert fake_proxy.calls[0]["service"] == "reservation"
    assert fake_proxy.calls[0]["json_body"]["account_id"] == "usr_abc"


def test_correlation_id_is_returned_and_available_to_proxy(
    client: TestClient, fake_proxy: FakeProxy
):
    response = client.get("/points", headers={"X-Request-ID": "req-123"})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "req-123"
    assert fake_proxy.calls[0]["request_id"] == "req-123"


def test_health_aggregates_dependency_statuses(client: TestClient):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "gateway": "UP",
        "accounts": "UP",
        "catalog": "UP",
        "reservation": "UP",
        "integration": "DOWN",
        "analytics_billing": "DOWN",
    }

def test_invalid_openapi_upload_is_rejected(client: TestClient):
    response = client.post(
        "/integrations/openapi",
        headers={"Authorization": f"Bearer {_token(['provider'])}"},
        files={"yaml_file": ("bad.yaml", b"openapi: '2.0'\ninfo:\n  title: Bad\n")},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_future_service_unavailable_is_normalized():
    app = create_app(_settings())
    app.state.proxy_client = UnavailableProxy()
    client = TestClient(app)

    response = client.get(
        "/provider/dashboard",
        headers={"Authorization": f"Bearer {_token(['provider'])}"},
    )

    assert response.status_code == 502
    assert response.json() == {
        "error": {
            "code": "UPSTREAM_UNAVAILABLE",
            "message": "analytics_billing service is unavailable.",
        }
    }
