from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    Path,
    Query,
    Request,
    UploadFile,
    status,
)

from app.application.auth import AuthenticatedUser, require_roles, require_user
from app.api.schemas import (
    DEFAULT_ERROR_RESPONSES,
    GoogleAuthRequest,
    HealthResponse,
    OperatorSignupRequest,
    RecordClickRequest,
    ReservationRequest,
    SignupRequest,
)
from app.api.validation import validate_openapi_upload
from app.config import GatewaySettings
from app.infrastructure.proxy import ProxyClient, get_proxy, target_for


router = APIRouter(responses=DEFAULT_ERROR_RESPONSES)


def _settings(request: Request) -> GatewaySettings:
    return request.app.state.settings


async def _proxy(
    request: Request,
    service_name: str,
    method: str,
    path: str,
    *,
    json_body: Any | None = None,
    data: Any | None = None,
    files: Any | None = None,
    params: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
):
    settings = _settings(request)
    proxy: ProxyClient = get_proxy(request)
    return await proxy.request(
        request,
        target=target_for(settings, service_name),
        method=method,
        path=path,
        json_body=json_body,
        data=data,
        files=files,
        params=params,
        headers=headers,
    )


@router.get("/health/live", tags=["health"])
async def live() -> dict[str, str]:
    return {"gateway": "UP"}


@router.get("/health", response_model=HealthResponse, tags=["health"])
async def health(request: Request) -> HealthResponse:
    return await _health_status(request)


async def _health_status(request: Request) -> HealthResponse:
    settings = _settings(request)
    proxy: ProxyClient = get_proxy(request)
    statuses = {
        service_name: await proxy.health(target_for(settings, service_name))
        for service_name in (
            "accounts",
            "catalog",
            "reservation",
            "integration",
            "analytics_billing",
        )
    }
    return HealthResponse(gateway="UP", **statuses)


@router.post(
    "/consumers/signup",
    status_code=status.HTTP_201_CREATED,
    tags=["accounts"],
)
async def consumer_signup(request: Request, body: SignupRequest):
    return await _proxy(
        request, "accounts", "POST", "/consumers/signup", json_body=body.model_dump()
    )


@router.post(
    "/consumers/google",
    status_code=status.HTTP_201_CREATED,
    tags=["accounts"],
)
async def consumer_google(request: Request, body: GoogleAuthRequest):
    return await _proxy(
        request,
        "accounts",
        "POST",
        "/consumers/google",
        json_body=body.model_dump(),
    )


@router.post(
    "/providers/signup",
    status_code=status.HTTP_201_CREATED,
    tags=["accounts"],
)
async def provider_signup(request: Request, body: SignupRequest):
    return await _proxy(
        request, "accounts", "POST", "/providers/signup", json_body=body.model_dump()
    )


@router.post(
    "/operators/signup",
    status_code=status.HTTP_201_CREATED,
    tags=["accounts"],
)
async def operator_signup(request: Request, body: OperatorSignupRequest):
    return await _proxy(
        request,
        "accounts",
        "POST",
        "/operators/signup",
        json_body=body.model_dump(),
    )


@router.post("/auth/signin", tags=["auth"])
async def signin(
    request: Request,
    username: Annotated[str, Form()],
    password: Annotated[str, Form()],
):
    data = {
        "username": username,
        "password": password,
    }
    return await _proxy(
        request,
        "accounts",
        "POST",
        "/auth/signin",
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )


@router.get("/auth/me", tags=["auth"])
async def me(
    request: Request,
    _user: AuthenticatedUser = Depends(require_user),
):
    return await _proxy(request, "accounts", "GET", "/auth/me")


@router.get("/points", tags=["catalog"])
async def points(
    request: Request,
    status: str | None = Query(default=None),
    provider_id: int | None = Query(default=None, gt=0),
    lat: float | None = Query(default=None, ge=-90, le=90),
    lon: float | None = Query(default=None, ge=-180, le=180),
    radius_km: float | None = Query(default=None, gt=0),
):
    params = {
        key: value
        for key, value in {
            "status": status,
            "provider_id": provider_id,
            "lat": lat,
            "lon": lon,
            "radius_km": radius_km,
        }.items()
        if value is not None
    }
    return await _proxy(request, "catalog", "GET", "/points", params=params)


@router.get("/points/{point_id}", tags=["catalog"])
async def point_by_id(request: Request, point_id: int = Path(gt=0)):
    return await _proxy(request, "catalog", "GET", f"/points/{point_id}")


@router.post("/reservations", tags=["reservations"])
async def create_reservation(
    request: Request,
    body: ReservationRequest,
    user: AuthenticatedUser = Depends(require_roles("consumer")),
):
    payload = body.model_dump(mode="json")
    payload["account_id"] = user.user_id
    return await _proxy(
        request,
        "reservation",
        "POST",
        "/reservations",
        json_body=payload,
    )


@router.get("/reservations/{reservation_id}", tags=["reservations"])
async def reservation_by_id(
    request: Request,
    reservation_id: int = Path(gt=0),
    _user: AuthenticatedUser = Depends(require_user),
):
    return await _proxy(
        request,
        "reservation",
        "GET",
        f"/reservations/{reservation_id}",
    )


@router.delete("/reservations/{reservation_id}", tags=["reservations"])
async def cancel_reservation(
    request: Request,
    reservation_id: int = Path(gt=0),
    _user: AuthenticatedUser = Depends(require_user),
):
    return await _proxy(
        request,
        "reservation",
        "DELETE",
        f"/reservations/{reservation_id}",
    )


@router.post(
    "/integrations/openapi",
    tags=["integrations"],
)
async def upload_integration_openapi(
    request: Request,
    yaml_file: UploadFile = File(...),
    api_key: str = Form(...),
    provider_id: int = Form(..., gt=0),
    endpoint_name: str = Form(...),
    _user: AuthenticatedUser = Depends(require_roles("provider")),
):
    raw = await yaml_file.read()
    validate_openapi_upload(
        yaml_file,
        raw,
        max_bytes=_settings(request).max_openapi_upload_bytes,
    )
    return await _proxy(
        request,
        "integration",
        "POST",
        "/integrations/openapi",
        data={
            "api_key": api_key,
            "provider_id": str(provider_id),
            "endpoint_name": endpoint_name,
        },
        files={
            "yaml_file": (
                yaml_file.filename,
                raw,
                yaml_file.content_type or "application/yaml",
            )
        },
    )


@router.delete(
    "/integrations/{integration_id}",
    tags=["integrations"],
    description=(
        "Provisional contract. TODO: ownership rules are enforced by the "
        "Integration service once implemented."
    ),
)
async def delete_integration(
    request: Request,
    integration_id: str = Path(min_length=1),
    _user: AuthenticatedUser = Depends(require_roles("provider")),
):
    return await _proxy(
        request,
        "integration",
        "DELETE",
        f"/integrations/{integration_id}",
    )


@router.get(
    "/provider/analytics",
    tags=["analytics"],
    description="Provisional analytics contract; fields may evolve.",
)
async def provider_analytics(
    request: Request,
    from_: datetime = Query(alias="from"),
    to: datetime = Query(),
    provider_id: int | None = Query(default=None, gt=0),
    _user: AuthenticatedUser = Depends(require_roles("provider")),
):
    params: dict[str, Any] = {"from": from_.isoformat(), "to": to.isoformat()}
    if provider_id is not None:
        params["provider_id"] = provider_id
    return await _proxy(
        request,
        "analytics_billing",
        "GET",
        "/provider/analytics",
        params=params,
    )


@router.get(
    "/provider/dashboard",
    tags=["analytics"],
    description="Provisional provider dashboard contract; fields may evolve.",
)
async def provider_dashboard(
    request: Request,
    _user: AuthenticatedUser = Depends(require_roles("provider")),
):
    return await _proxy(
        request, "analytics_billing", "GET", "/provider/dashboard"
    )


@router.get(
    "/provider/invoices",
    tags=["analytics"],
    description="Provisional invoice contract. TODO: invoice schema may change.",
)
async def provider_invoices(
    request: Request,
    _user: AuthenticatedUser = Depends(require_roles("provider")),
):
    return await _proxy(request, "analytics_billing", "GET", "/provider/invoices")


@router.get(
    "/operator/dashboard",
    tags=["analytics"],
    description="Provisional operator dashboard contract; fields may evolve.",
)
async def operator_dashboard(
    request: Request,
    from_: datetime | None = Query(default=None, alias="from"),
    to: datetime | None = Query(default=None),
    provider_id: int | None = Query(default=None, gt=0),
    _user: AuthenticatedUser = Depends(require_roles("operator")),
):
    params: dict[str, Any] = {}
    if from_ is not None:
        params["from"] = from_.isoformat()
    if to is not None:
        params["to"] = to.isoformat()
    if provider_id is not None:
        params["provider_id"] = provider_id
    return await _proxy(
        request, "analytics_billing", "GET", "/operator/dashboard", params=params
    )


@router.post(
    "/usage/point-clicked",
    tags=["analytics"],
)
async def record_click(request: Request, body: RecordClickRequest):
    return await _proxy(
        request,
        "analytics_billing",
        "POST",
        "/usage/point-clicked",
        json_body=body.model_dump(),
    )


@router.get(
    "/provider/billing",
    tags=["billing"],
    description="Generate or retrieve an invoice for the provider's current period.",
)
async def provider_billing(
    request: Request,
    from_: datetime = Query(alias="from"),
    to: datetime = Query(),
    provider_id: int = Query(gt=0),
    _user: AuthenticatedUser = Depends(require_roles("provider")),
):
    params: dict[str, Any] = {
        "from": from_.isoformat(),
        "to": to.isoformat(),
        "provider_id": provider_id,
    }
    return await _proxy(request, "analytics_billing", "GET", "/billing", params=params)


@router.get("/operator/system-health", tags=["analytics"])
async def operator_system_health(
    request: Request,
    _user: AuthenticatedUser = Depends(require_roles("operator")),
):
    return await _health_status(request)


