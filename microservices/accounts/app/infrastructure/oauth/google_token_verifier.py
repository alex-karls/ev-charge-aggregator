from google.auth.transport import requests
from google.oauth2 import id_token as google_id_token

from ...application.errors import GoogleTokenInvalid
from ...application.interfaces import GoogleTokenVerifier


class GoogleIdTokenVerifier(GoogleTokenVerifier):
    def __init__(self, client_id: str) -> None:
        self._client_id = client_id
        self._request = requests.Request()

    def verify(self, id_token: str, email: str) -> None:
        if not id_token or not email:
            raise GoogleTokenInvalid("Google id_token and email are required.")

        try:
            payload = google_id_token.verify_oauth2_token(
                id_token,
                self._request,
                self._client_id,
            )
        except Exception as exc:
            raise GoogleTokenInvalid("Google token validation failed.") from exc

        token_email = payload.get("email")
        if token_email and token_email.lower() != email.lower():
            raise GoogleTokenInvalid("Google token email mismatch.")


class StubGoogleTokenVerifier(GoogleTokenVerifier):
    def verify(self, id_token: str, email: str) -> None:
        if not id_token or not email:
            raise GoogleTokenInvalid("Google id_token and email are required.")
