from __future__ import annotations

import os
from dataclasses import dataclass


def _float_env(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or raw == "":
        return default
    return float(raw)


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw == "":
        return default
    return int(raw)


@dataclass(frozen=True, slots=True)
class GatewaySettings:
    environment: str
    accounts_base_url: str
    catalog_base_url: str
    reservation_base_url: str
    integration_base_url: str
    analytics_billing_base_url: str
    jwt_secret: str | None
    jwt_issuer: str
    jwt_algorithm: str
    request_timeout_seconds: float
    max_openapi_upload_bytes: int


def get_settings() -> GatewaySettings:
    return GatewaySettings(
        environment=os.getenv("ENVIRONMENT", "local"),
        accounts_base_url=os.getenv("ACCOUNTS_BASE_URL", "http://accounts:8001"),
        catalog_base_url=os.getenv("CATALOG_BASE_URL", "http://catalog:8002"),
        reservation_base_url=os.getenv(
            "RESERVATION_BASE_URL", "http://reservation:8003"
        ),
        integration_base_url=os.getenv(
            "INTEGRATION_BASE_URL", "http://integration:8004"
        ),
        analytics_billing_base_url=os.getenv(
            "ANALYTICS_BILLING_BASE_URL",
            "http://analytics-billing:8005",
        ),
        jwt_secret=os.getenv("ACCOUNTS_JWT_SECRET"),
        jwt_issuer=os.getenv("ACCOUNTS_JWT_ISSUER", "accounts"),
        jwt_algorithm=os.getenv("ACCOUNTS_JWT_ALGORITHM", "HS256"),
        request_timeout_seconds=_float_env("GATEWAY_REQUEST_TIMEOUT_SECONDS", 5.0),
        max_openapi_upload_bytes=_int_env("GATEWAY_MAX_OPENAPI_UPLOAD_BYTES", 1048576),
    )
