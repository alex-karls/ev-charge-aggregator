from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile

from app.api.controllers import points as points_controller
from app.api.controllers import reservations as reservations_controller
from app.api.dependencies import get_endpoint_repository
from app.api.schemas import (
    HealthResponse,
    PointListResponse,
    PointResponse,
    RegisterEndpointResponse,
    ReservationRequestBody,
    ReservationResultResponse,
)
from app.application.ports import EndpointRepository
from app.domain.entities import ProviderEndpoint
from app.infrastructure.adapters.adapter_factory import _ADAPTERS

router = APIRouter()

_VALID_ADAPTER_NAMES = set(_ADAPTERS.keys())


def _parse_base_url(raw: bytes) -> str:
    try:
        import yaml
        parsed = yaml.safe_load(raw)
    except Exception:
        parsed = None
    if isinstance(parsed, dict):
        servers = parsed.get("servers")
        if isinstance(servers, list) and servers and isinstance(servers[0], dict):
            url = servers[0].get("url")
            if isinstance(url, str) and url:
                return url.rstrip("/")
    raise HTTPException(status_code=422, detail="OpenAPI spec must contain a servers[0].url entry.")


@router.get("/health", response_model=HealthResponse, tags=["health"])
def health() -> HealthResponse:
    return HealthResponse()


@router.get("/points", response_model=PointListResponse, tags=["points"])
def list_points(
    status: str | None = Query(default=None, description="Filter by point status"),
    endpoint_repo: EndpointRepository = Depends(get_endpoint_repository),
) -> PointListResponse:
    return points_controller.list_points(endpoint_repo, status=status)


@router.get("/points/{point_id}", response_model=PointResponse, tags=["points"])
def get_point(
    point_id: int,
    provider_id: int = Query(..., description="Provider ID owning this point"),
    endpoint_repo: EndpointRepository = Depends(get_endpoint_repository),
) -> PointResponse:
    return points_controller.get_point(endpoint_repo, provider_id=provider_id, point_id=point_id)


@router.post("/reservation_requested", response_model=ReservationResultResponse, tags=["reservations"])
def reservation_requested(
    body: ReservationRequestBody,
    endpoint_repo: EndpointRepository = Depends(get_endpoint_repository),
) -> ReservationResultResponse:
    return reservations_controller.handle_reservation_requested(endpoint_repo, body)


@router.post("/integrations/openapi", response_model=RegisterEndpointResponse, tags=["integrations"])
def register_openapi(
    yaml_file: UploadFile = File(...),
    api_key: str = Form(...),
    provider_id: int = Form(..., gt=0),
    endpoint_name: str = Form(...),
    endpoint_repo: EndpointRepository = Depends(get_endpoint_repository),
) -> RegisterEndpointResponse:
    if endpoint_name not in _VALID_ADAPTER_NAMES:
        raise HTTPException(
            status_code=422,
            detail=f"endpoint_name must be one of: {sorted(_VALID_ADAPTER_NAMES)}",
        )
    raw = yaml_file.file.read()
    api_base_url = _parse_base_url(raw)
    saved = endpoint_repo.save(
        ProviderEndpoint(
            endpoint_id=0,
            api_key=api_key,
            api_base_url=api_base_url,
            endpoint_name=endpoint_name,
            provider_id=provider_id,
        )
    )
    return RegisterEndpointResponse(
        endpoint_id=saved.endpoint_id,
        provider_id=saved.provider_id,
        endpoint_name=saved.endpoint_name,
        api_base_url=saved.api_base_url,
    )
