from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx
from fastapi import Request, Response

from app.config import GatewaySettings
from app.infrastructure.errors import GatewayError, code_for_status, error_body


HOP_BY_HOP_HEADERS = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
    "host",
    "content-length",
}


@dataclass(frozen=True, slots=True)
class ServiceTarget:
    name: str
    base_url: str


def target_for(settings: GatewaySettings, service_name: str) -> ServiceTarget:
    targets = {
        "accounts": settings.accounts_base_url,
        "catalog": settings.catalog_base_url,
        "reservation": settings.reservation_base_url,
        "integration": settings.integration_base_url,
        "analytics_billing": settings.analytics_billing_base_url,
    }
    return ServiceTarget(name=service_name, base_url=targets[service_name])


class ProxyClient:
    def __init__(self, timeout_seconds: float) -> None:
        self._timeout_seconds = timeout_seconds

    async def request(
        self,
        request: Request,
        *,
        target: ServiceTarget,
        method: str,
        path: str,
        json_body: Any | None = None,
        data: Any | None = None,
        files: Any | None = None,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> Response:
        request.state.service_target = target.name
        url = f"{target.base_url.rstrip('/')}/{path.lstrip('/')}"
        outbound_headers = _forward_headers(request)
        if headers:
            outbound_headers.update(headers)

        try:
            async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
                upstream = await client.request(
                    method,
                    url,
                    json=json_body,
                    data=data,
                    files=files,
                    params=params,
                    headers=outbound_headers,
                )
        except httpx.TimeoutException as exc:
            raise GatewayError(
                status_code=504,
                code="UPSTREAM_TIMEOUT",
                message=f"{target.name} service timed out.",
            ) from exc
        except httpx.HTTPError as exc:
            raise GatewayError(
                status_code=502,
                code="UPSTREAM_UNAVAILABLE",
                message=f"{target.name} service is unavailable.",
            ) from exc

        if upstream.status_code >= 400:
            return Response(
                content=_normalized_upstream_error(upstream),
                status_code=upstream.status_code,
                media_type="application/json",
                headers=_response_headers(upstream),
            )

        return Response(
            content=upstream.content,
            status_code=upstream.status_code,
            media_type=upstream.headers.get("content-type"),
            headers=_response_headers(upstream),
        )

    async def health(self, target: ServiceTarget) -> str:
        url = f"{target.base_url.rstrip('/')}/health"
        try:
            async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
                response = await client.get(url)
        except httpx.HTTPError:
            return "DOWN"
        return "UP" if response.status_code < 500 else "DOWN"


def get_proxy(request: Request) -> ProxyClient:
    proxy = getattr(request.app.state, "proxy_client", None)
    if proxy is None:
        proxy = ProxyClient(request.app.state.settings.request_timeout_seconds)
        request.app.state.proxy_client = proxy
    return proxy


def _forward_headers(request: Request) -> dict[str, str]:
    headers: dict[str, str] = {
        "X-Request-ID": request.state.request_id,
    }
    authorization = request.headers.get("authorization")
    if authorization:
        headers["Authorization"] = authorization
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        headers["X-Forwarded-For"] = forwarded_for
    forwarded_proto = request.headers.get("x-forwarded-proto")
    if forwarded_proto:
        headers["X-Forwarded-Proto"] = forwarded_proto
    return headers


def _response_headers(response: httpx.Response) -> dict[str, str]:
    return {
        name: value
        for name, value in response.headers.items()
        if name.lower() not in HOP_BY_HOP_HEADERS and name.lower() != "content-type"
    }


def _normalized_upstream_error(response: httpx.Response) -> bytes:
    message = response.reason_phrase or "Upstream request failed."
    try:
        body = response.json()
    except ValueError:
        body = None
    if isinstance(body, dict):
        detail = body.get("detail")
        if isinstance(detail, str):
            message = detail
        elif isinstance(detail, list):
            message = _validation_detail_message(detail)
        error = body.get("error")
        if isinstance(error, dict) and isinstance(error.get("message"), str):
            message = error["message"]

    import json

    return json.dumps(error_body(code_for_status(response.status_code), message)).encode()


def _validation_detail_message(detail: list[Any]) -> str:
    if not detail:
        return "Upstream request validation failed."
    first = detail[0]
    if not isinstance(first, dict):
        return "Upstream request validation failed."
    location = ".".join(str(part) for part in first.get("loc", []) if part != "body")
    message = first.get("msg", "Upstream request validation failed.")
    if location:
        return f"{location}: {message}"
    return str(message)
