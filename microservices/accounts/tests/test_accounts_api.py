from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.routes import router
from app.container import AccountsContainer
from app.application.errors import TokenServiceError
from app.application.errors import GoogleTokenInvalid
from app.infrastructure.repositories import InMemoryUserRepository
from app.infrastructure.tokens import JwtTokenService, JwtTokenVerifier


class PlainPasswordHasher:
    def hash(self, raw_password: str) -> str:
        return f"hashed:{raw_password}"

    def verify(self, raw_password: str, password_hash: str) -> bool:
        return password_hash == self.hash(raw_password)


class AcceptingGoogleVerifier:
    def __init__(
        self,
        *,
        email: str = "google.consumer@example.com",
        name: str = "Google Consumer",
        email_verified: bool = True,
    ) -> None:
        self.email = email
        self.name = name
        self.email_verified = email_verified

    def verify(self, id_token: str) -> dict:
        if id_token == "invalid":
            raise GoogleTokenInvalid("Google token validation failed.")
        return {
            "sub": "google-sub-123",
            "email": self.email,
            "email_verified": self.email_verified,
            "name": self.name,
        }


class CapturingPublisher:
    def __init__(self) -> None:
        self.messages: list[tuple[str, dict]] = []

    def publish(self, topic: str, payload: dict) -> None:
        self.messages.append((topic, payload))


def make_client(
    monkeypatch,
    *,
    operator_secret: str | None = "ops-secret",
    google_verifier: AcceptingGoogleVerifier | None = None,
):
    monkeypatch.setenv("ENVIRONMENT", "test")
    if operator_secret is None:
        monkeypatch.delenv("ACCOUNTS_OPERATOR_SIGNUP_SECRET", raising=False)
    else:
        monkeypatch.setenv("ACCOUNTS_OPERATOR_SIGNUP_SECRET", operator_secret)
    monkeypatch.delenv("ACCOUNTS_OPERATOR_SIGNUP_OPEN", raising=False)

    publisher = CapturingPublisher()
    container = AccountsContainer(
        user_repo=InMemoryUserRepository(),
        password_hasher=PlainPasswordHasher(),
        token_service=JwtTokenService(
            secret="test-secret-for-accounts-suite-32-bytes",
            issuer="accounts",
            algorithm="HS256",
            ttl_seconds=3600,
        ),
        token_verifier=JwtTokenVerifier(
            secret="test-secret-for-accounts-suite-32-bytes",
            issuer="accounts",
            algorithm="HS256",
        ),
        google_verifier=google_verifier or AcceptingGoogleVerifier(),
        event_publisher=publisher,
    )

    app = FastAPI()
    app.state.container = container
    app.include_router(router)
    return TestClient(app), publisher


def test_consumer_signup_publishes_event_and_rejects_duplicate(monkeypatch):
    client, publisher = make_client(monkeypatch)

    response = client.post(
        "/consumers/signup",
        json={
            "email": "Alice@Example.com",
            "password": "Passw0rd123",
            "full_name": "Alice Rivera",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["user"]["email"] == "alice@example.com"
    assert body["user"]["role"] == "consumer"
    assert publisher.messages[0][0] == "accounts.user.registered"
    assert publisher.messages[0][1]["role"] == "consumer"

    duplicate = client.post(
        "/consumers/signup",
        json={
            "email": "alice@example.com",
            "password": "Passw0rd123",
            "full_name": "Alice Rivera",
        },
    )

    assert duplicate.status_code == 409


def test_provider_signup_publishes_provider_event(monkeypatch):
    client, publisher = make_client(monkeypatch)

    response = client.post(
        "/providers/signup",
        json={
            "email": "provider@example.com",
            "password": "Passw0rd123",
            "full_name": "Provider Admin",
        },
    )

    assert response.status_code == 201
    assert response.json()["user"]["role"] == "provider"
    assert publisher.messages[0][1]["role"] == "provider"


def test_google_consumer_auth_creates_user_and_returns_platform_token(monkeypatch):
    client, publisher = make_client(
        monkeypatch,
        google_verifier=AcceptingGoogleVerifier(
            email="GoogleUser@Example.com",
            name="Trusted Google Name",
        ),
    )

    response = client.post(
        "/consumers/google",
        json={"id_token": "valid-google-token"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["is_new"] is True
    assert body["user"]["email"] == "googleuser@example.com"
    assert body["user"]["full_name"] == "Trusted Google Name"
    assert body["user"]["role"] == "consumer"
    assert body["access_token"]
    assert body["token_type"] == "bearer"
    assert body["claims"]["sub"] == body["user"]["user_id"]
    assert body["claims"]["roles"] == ["consumer"]
    assert publisher.messages[0][0] == "accounts.user.registered"
    assert publisher.messages[0][1]["email"] == "googleuser@example.com"


def test_google_consumer_auth_rejects_client_supplied_profile_fields(monkeypatch):
    client, _publisher = make_client(monkeypatch)

    response = client.post(
        "/consumers/google",
        json={
            "id_token": "valid-google-token",
            "email": "ignored@example.com",
            "full_name": "Ignored Name",
        },
    )

    assert response.status_code == 422


def test_google_consumer_auth_signs_in_existing_consumer_without_event(monkeypatch):
    client, publisher = make_client(
        monkeypatch,
        google_verifier=AcceptingGoogleVerifier(email="alice@example.com"),
    )
    created = client.post(
        "/consumers/google",
        json={"id_token": "valid-google-token"},
    )
    publisher.messages.clear()

    signin = client.post(
        "/consumers/google",
        json={"id_token": "valid-google-token"},
    )

    assert signin.status_code == 201
    assert signin.json()["is_new"] is False
    assert signin.json()["user"]["user_id"] == created.json()["user"]["user_id"]
    assert signin.json()["access_token"]
    assert publisher.messages == []


def test_google_consumer_auth_rejects_unverified_email(monkeypatch):
    client, _publisher = make_client(
        monkeypatch,
        google_verifier=AcceptingGoogleVerifier(email_verified=False),
    )

    response = client.post(
        "/consumers/google",
        json={"id_token": "valid-google-token"},
    )

    assert response.status_code == 400


def test_google_consumer_auth_rejects_existing_provider_email(monkeypatch):
    client, _publisher = make_client(
        monkeypatch,
        google_verifier=AcceptingGoogleVerifier(email="provider@example.com"),
    )
    client.post(
        "/providers/signup",
        json={
            "email": "provider@example.com",
            "password": "Passw0rd123",
            "full_name": "Provider Admin",
        },
    )

    response = client.post(
        "/consumers/google",
        json={"id_token": "valid-google-token"},
    )

    assert response.status_code == 409


def test_google_consumer_auth_rejects_invalid_token(monkeypatch):
    client, _publisher = make_client(monkeypatch)

    response = client.post(
        "/consumers/google",
        json={"id_token": "invalid"},
    )

    assert response.status_code == 400


def test_signin_and_me_return_lean_jwt_claims(monkeypatch):
    client, _publisher = make_client(monkeypatch)
    client.post(
        "/consumers/signup",
        json={
            "email": "alice@example.com",
            "password": "Passw0rd123",
            "full_name": "Alice Rivera",
        },
    )

    response = client.post(
        "/auth/signin",
        data={"username": "alice@example.com", "password": "Passw0rd123"},
    )

    assert response.status_code == 200
    token_body = response.json()
    assert token_body["claims"]["roles"] == ["consumer"]
    assert "provider_id" not in token_body["claims"]
    assert "tenant_id" not in token_body["claims"]

    me = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token_body['access_token']}"},
    )

    assert me.status_code == 200
    assert me.json()["email"] == "alice@example.com"


def test_operator_signup_requires_configured_secret(monkeypatch):
    client, _publisher = make_client(monkeypatch, operator_secret=None)

    disabled = client.post(
        "/operators/signup",
        json={
            "email": "ops@example.com",
            "password": "Str0ngPassw0rd!",
            "full_name": "Ops Manager",
        },
    )

    assert disabled.status_code == 403

    client, _publisher = make_client(monkeypatch, operator_secret="ops-secret")
    wrong_secret = client.post(
        "/operators/signup",
        json={
            "email": "ops@example.com",
            "password": "Str0ngPassw0rd!",
            "signup_secret": "wrong",
            "full_name": "Ops Manager",
        },
    )

    assert wrong_secret.status_code == 403

    created = client.post(
        "/operators/signup",
        json={
            "email": "ops@example.com",
            "password": "Str0ngPassw0rd!",
            "signup_secret": "ops-secret",
            "full_name": "Ops Manager",
        },
    )

    assert created.status_code == 201
    assert created.json()["user"]["role"] == "operator"


def test_jwt_service_rejects_unsafe_secret_outside_local(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    service = JwtTokenService(
        secret="change-me",
        issuer="accounts",
        algorithm="HS256",
        ttl_seconds=3600,
    )

    try:
        service.issue(subject="usr_123", roles=["consumer"])
    except TokenServiceError as exc:
        assert "unsafe" in str(exc)
    else:
        raise AssertionError("unsafe JWT secret should be rejected")
