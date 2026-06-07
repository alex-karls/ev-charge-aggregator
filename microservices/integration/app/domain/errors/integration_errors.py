from __future__ import annotations


class IntegrationError(Exception):
    """Base for all integration domain errors."""


class EndpointNotFoundError(IntegrationError):
    def __init__(self, provider_id: int) -> None:
        super().__init__(f"No endpoint configured for provider_id={provider_id}")


class ProviderError(IntegrationError):
    def __init__(self, provider_id: int, status_code: int, message: str = "") -> None:
        detail = f"Provider {provider_id} returned HTTP {status_code}"
        if message:
            detail += f": {message}"
        super().__init__(detail)
        self.provider_id = provider_id
        self.status_code = status_code
