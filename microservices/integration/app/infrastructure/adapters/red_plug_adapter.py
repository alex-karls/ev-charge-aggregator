from __future__ import annotations

import logging

import httpx

from app.domain.entities import ProviderEndpoint
from app.domain.errors import ProviderError

logger = logging.getLogger(__name__)
_TIMEOUT = 30.0

_EPOCH = "1970-01-01 00:00"


class RedPlugAdapter:
    """
    RedPlug provider adapter.
    GET  {base}/redPlug/api/points
    GET  {base}/redPlug/api/point/{id}
    POST {base}/redPlug/api/reserve/{id}/{minutes}
    Fields: pointid, long, lat, status, cap, connector, locationName, address, providerName
    """

    def fetch_points(self, endpoint: ProviderEndpoint) -> list[dict]:
        url = f"{endpoint.base}/redPlug/api/points"
        resp = _get(url, endpoint.api_key, endpoint.provider_id)
        data = resp.json()
        return data if isinstance(data, list) else []

    def fetch_point(self, endpoint: ProviderEndpoint, point_id: int) -> dict:
        url = f"{endpoint.base}/redPlug/api/point/{point_id}"
        return _get(url, endpoint.api_key, endpoint.provider_id).json()

    def reserve(self, endpoint: ProviderEndpoint, point_id: int, minutes: int) -> dict:
        url = f"{endpoint.base}/redPlug/api/reserve/{point_id}/{minutes}"
        resp = _post(url, endpoint.api_key, endpoint.provider_id)
        data = resp.json()
        end_time = data.get("reservationendtime", "")
        if data.get("status") != "reserved" or end_time == _EPOCH:
            raise ProviderError(endpoint.provider_id, 200, f"redPlug declined: status={data.get('status')}")
        return {"reservation_end_time": end_time}

    def normalize_point(self, raw: dict, provider_id: str) -> dict:
        return {
            "point_id": raw.get("pointid"),
            "provider_id": provider_id,
            "lon": _f(raw.get("long")),
            "lat": _f(raw.get("lat")),
            "status": raw.get("status", ""),
            "location_name": raw.get("locationName") or "",
            "address": raw.get("address") or "",
            "connector_type": raw.get("connector") or None,
            "capacity": raw.get("cap"),
            "kwhprice": raw.get("kwhprice") or None,
            "provider_name": raw.get("providerName") or "redPlug",
            "last_update": None,
        }


def _get(url: str, api_key: str, provider_id: str) -> httpx.Response:
    try:
        resp = httpx.get(url, headers=_headers(api_key), timeout=_TIMEOUT)
        resp.raise_for_status()
        return resp
    except httpx.HTTPStatusError as exc:
        raise ProviderError(provider_id, exc.response.status_code, exc.response.text) from exc
    except httpx.RequestError as exc:
        raise ProviderError(provider_id, 0, str(exc)) from exc


def _post(url: str, api_key: str, provider_id: str) -> httpx.Response:
    try:
        resp = httpx.post(url, headers=_headers(api_key), timeout=_TIMEOUT)
        resp.raise_for_status()
        return resp
    except httpx.HTTPStatusError as exc:
        raise ProviderError(provider_id, exc.response.status_code, exc.response.text) from exc
    except httpx.RequestError as exc:
        raise ProviderError(provider_id, 0, str(exc)) from exc


def _headers(api_key: str) -> dict:
    return {"Authorization": f"Bearer {api_key}"}


def _f(v: object) -> float | None:
    try:
        return float(v) if v is not None else None
    except (ValueError, TypeError):
        return None
