from google.auth.transport import requests
from google.oauth2 import id_token as google_id_token

from ...application.errors import GoogleTokenInvalid
from ...application.interfaces import GoogleTokenVerifier


class GoogleIdTokenVerifier(GoogleTokenVerifier):
    def __init__(self, client_id: str) -> None:
        self._client_id = client_id
        self._request = requests.Request()

    def verify(self, id_token: str) -> dict:
        if not id_token:
            raise GoogleTokenInvalid("Google id_token is required.")

        try:
            return google_id_token.verify_oauth2_token(
                id_token,
                self._request,
                self._client_id,
            )
        except Exception as exc:
            raise GoogleTokenInvalid("Google token validation failed.") from exc


class StubGoogleTokenVerifier(GoogleTokenVerifier):
    def verify(self, id_token: str) -> dict:
        if not id_token:
            raise GoogleTokenInvalid("Google id_token is required.")
        return {
            "sub": "google-local-sub",
            "email": "google.consumer@example.com",
            "email_verified": True,
            "name": "Google Consumer",
        }
