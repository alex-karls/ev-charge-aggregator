from fastapi import APIRouter, Depends, Query

from app.api.controllers import billing as billing_controller
from app.api.controllers import clicks as clicks_controller
from app.api.controllers import reservations as reservations_controller
from app.api.controllers import usage as usage_controller
from app.api.dependencies import (
    get_analytics_repository,
    get_billing_repository,
    get_reservation_read_model_repository,
    resolve_optional_period,
    resolve_required_period,
)
from app.api.schemas import (
    BillingResponse,
    ClickListResponse,
    HealthResponse,
    RecordPointClickRequest,
    RecordPointClickResponse,
    ReservationListResponse,
)

from app.application.ports import (
    AnalyticsRepository,
    BillingRepository,
    ReservationReadModelRepository,
)
from app.domain.enums import ReservationStatus
from app.domain.value_objects import TimeWindow

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["health"])
def health() -> HealthResponse:
    return HealthResponse()


@router.post(
    "/usage/point-clicked",
    response_model=RecordPointClickResponse,
    tags=["usage"],
)
def record_point_click(
    body: RecordPointClickRequest,
    repository: AnalyticsRepository = Depends(get_analytics_repository),
) -> RecordPointClickResponse:
    return usage_controller.record_point_click(repository, body)


@router.get("/clicks", response_model=ClickListResponse, tags=["analytics"])
def list_clicks(
    period: TimeWindow | None = Depends(resolve_optional_period),
    provider_id: int | None = Query(default=None, gt=0),
    repository: AnalyticsRepository = Depends(get_analytics_repository),
) -> ClickListResponse:
    return clicks_controller.list_clicks(
        repository,
        period=period,
        provider_id=provider_id,
    )


@router.get("/reservations", response_model=ReservationListResponse, tags=["analytics"])
def list_reservations(
    period: TimeWindow | None = Depends(resolve_optional_period),
    provider_id: int | None = Query(default=None, gt=0),
    status: ReservationStatus | None = Query(default=None),
    repository: ReservationReadModelRepository = Depends(
        get_reservation_read_model_repository
    ),
) -> ReservationListResponse:
    return reservations_controller.list_reservations(
        repository,
        period=period,
        provider_id=provider_id,
        status=status,
    )


@router.get("/provider/analytics", tags=["analytics"])
def provider_analytics(
    period: TimeWindow | None = Depends(resolve_optional_period),
    provider_id: int | None = Query(default=None, gt=0),
    reservation_repository: ReservationReadModelRepository = Depends(get_reservation_read_model_repository),
    analytics_repository: AnalyticsRepository = Depends(get_analytics_repository),
) -> dict:
    return {
        "reservations": reservations_controller.list_reservations(reservation_repository, period=period, provider_id=provider_id).model_dump(),
        "clicks": clicks_controller.list_clicks(analytics_repository, period=period, provider_id=provider_id).model_dump(),
    }


@router.get("/provider/invoices", tags=["billing"])
def provider_invoices(
    billing_repository: BillingRepository = Depends(get_billing_repository),
) -> dict:
    invoices = billing_repository.list_all()
    items = [BillingResponse.from_entity(inv).model_dump() for inv in invoices]
    return {"items": items, "count": len(items)}


@router.get("/operator/dashboard", tags=["analytics"])
def operator_dashboard(
    period: TimeWindow | None = Depends(resolve_optional_period),
    provider_id: int | None = Query(default=None, gt=0),
    reservation_repository: ReservationReadModelRepository = Depends(get_reservation_read_model_repository),
    analytics_repository: AnalyticsRepository = Depends(get_analytics_repository),
) -> dict:
    return {
        "reservations": reservations_controller.list_reservations(reservation_repository, period=period, provider_id=provider_id).model_dump(),
        "clicks": clicks_controller.list_clicks(analytics_repository, period=period, provider_id=provider_id).model_dump(),
    }


@router.get("/billing", response_model=BillingResponse, tags=["billing"])
def get_or_create_invoice(
    provider_id: int = Query(..., gt=0),
    period: TimeWindow = Depends(resolve_required_period),
    analytics_repository: AnalyticsRepository = Depends(get_analytics_repository),
    reservation_repository: ReservationReadModelRepository = Depends(
        get_reservation_read_model_repository
    ),
    billing_repository: BillingRepository = Depends(get_billing_repository),
) -> BillingResponse:
    return billing_controller.get_or_create_invoice(
        analytics_repository,
        reservation_repository,
        billing_repository,
        provider_id=provider_id,
        period=period,
    )
