from __future__ import annotations

import logging

import httpx

from app.domain.entities import ProviderEndpoint
from app.domain.errors import ProviderError

logger = logging.getLogger(__name__)
_TIMEOUT = 30.0


class GreenPlugAdapter:
    """
    GreenPlug provider adapter.
    GET  {base}/greenPlug/api/chargingPoints
    GET  {base}/greenPlug/api/chargingPoints/{id}
    POST {base}/greenPlug/api/chargingPoints/{id}/reservations  body: {"duration": minutes}
    Fields: id, coords.long, coords.lat, state, cap, kwhRateEur, connector, locationName, address
    """

    def fetch_points(self, endpoint: ProviderEndpoint) -> list[dict]:
        url = f"{endpoint.base}/greenPlug/api/chargingPoints"
        resp = _get(url, endpoint.api_key, endpoint.provider_id)
        data = resp.json()
        return data if isinstance(data, list) else []

    def fetch_point(self, endpoint: ProviderEndpoint, point_id: int) -> dict:
        url = f"{endpoint.base}/greenPlug/api/chargingPoints/{point_id}"
        return _get(url, endpoint.api_key, endpoint.provider_id).json()

    def reserve(self, endpoint: ProviderEndpoint, point_id: int, minutes: int) -> dict:
        url = f"{endpoint.base}/greenPlug/api/chargingPoints/{point_id}/reservations"
        resp = _post_json(url, {"duration": minutes}, endpoint.api_key, endpoint.provider_id)
        data = resp.json()
        if data.get("state") not in ("reserved", "held"):
            raise ProviderError(endpoint.provider_id, 200, f"greenPlug declined: state={data.get('state')}")
        return {"reservation_end_time": data.get("reservedUntil")}

    def normalize_point(self, raw: dict, provider_id: str) -> dict:
        coords = raw.get("coords") or {}
        return {
            "point_id": raw.get("id"),
            "provider_id": provider_id,
            "lon": _f(coords.get("long")),
            "lat": _f(coords.get("lat")),
            "status": raw.get("state", ""),
            "location_name": raw.get("locationName") or "",
            "address": raw.get("address") or "",
            "connector_type": raw.get("connector") or None,
            "capacity": raw.get("cap"),
            "kwhprice": _f(raw.get("kwhRateEur")),
            "provider_name": raw.get("providerName") or "greenPlug",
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


def _post_json(url: str, body: dict, api_key: str, provider_id: str) -> httpx.Response:
    try:
        resp = httpx.post(url, json=body, headers=_headers(api_key), timeout=_TIMEOUT)
        resp.raise_for_status()
        return resp
    except httpx.HTTPStatusError as exc:
        raise ProviderError(provider_id, exc.response.status_code, exc.response.text) from exc
    except httpx.RequestError as exc:
        raise ProviderError(provider_id, 0, str(exc)) from exc


def _headers(api_key: str) -> dict:
    return {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}


def _f(v: object) -> float | None:
    try:
        return float(v) if v is not None else None
    except (ValueError, TypeError):
        return None
