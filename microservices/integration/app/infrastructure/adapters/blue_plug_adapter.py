from __future__ import annotations

import logging

import httpx

from app.domain.entities import ProviderEndpoint
from app.domain.errors import ProviderError

logger = logging.getLogger(__name__)
_TIMEOUT = 30.0


class BluePlugAdapter:
    """
    BluePlug provider adapter.
    GET  {base}/bluePlug/api/locations
    GET  {base}/bluePlug/api/location/{id}/status
    POST {base}/bluePlug/api/location/{id}/hold?minutes=N
    Fields: chargerId, geo:[lat,lon], currentStatus, cap, pricePerKwh, connector, locationName, address
    """

    def fetch_points(self, endpoint: ProviderEndpoint) -> list[dict]:
        url = f"{endpoint.base}/bluePlug/api/locations"
        resp = _get(url, endpoint.api_key, endpoint.provider_id)
        data = resp.json()
        return data if isinstance(data, list) else []

    def fetch_point(self, endpoint: ProviderEndpoint, point_id: int) -> dict:
        url = f"{endpoint.base}/bluePlug/api/location/{point_id}/status"
        return _get(url, endpoint.api_key, endpoint.provider_id).json()

    def reserve(self, endpoint: ProviderEndpoint, point_id: int, minutes: int) -> dict:
        url = f"{endpoint.base}/bluePlug/api/location/{point_id}/hold"
        resp = _post(url, {"minutes": minutes}, endpoint.api_key, endpoint.provider_id)
        data = resp.json()
        if data.get("currentStatus") != "reserved":
            raise ProviderError(endpoint.provider_id, 200, f"bluePlug declined: status={data.get('currentStatus')}")
        return {"reservation_end_time": data.get("reservationEnd")}

    def normalize_point(self, raw: dict, provider_id: str) -> dict:
        # geo is [lon, lat] — confirmed from live data matching redPlug long/lat
        geo = raw.get("geo") or []
        lon = _f(geo[0]) if len(geo) > 0 else None
        lat = _f(geo[1]) if len(geo) > 1 else None
        return {
            "point_id": raw.get("chargerId"),
            "provider_id": provider_id,
            "lon": lon,
            "lat": lat,
            "status": raw.get("currentStatus", ""),
            "location_name": raw.get("locationName") or "",
            "address": raw.get("address") or "",
            "connector_type": raw.get("connector") or None,
            "capacity": raw.get("cap"),
            "kwhprice": _f(raw.get("pricePerKwh")),
            "provider_name": raw.get("providerName") or "bluePlug",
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


def _post(url: str, params: dict, api_key: str, provider_id: str) -> httpx.Response:
    try:
        resp = httpx.post(url, params=params, headers=_headers(api_key), timeout=_TIMEOUT)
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
