from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError

from app.api.middleware.request_context import RequestContextMiddleware
from app.api.routes import router
from app.config import GatewaySettings, get_settings
from app.infrastructure.errors import (
    GatewayError,
    gateway_error_handler,
    unhandled_error_handler,
    validation_error_handler,
)


def create_app(settings: GatewaySettings | None = None) -> FastAPI:
    settings = settings or get_settings()

    app = FastAPI(
        title="EV Charging API Gateway",
        version="0.1.0",
        description=(
            "Public API edge for the EV Charging SaaS platform. "
            "The gateway authenticates, authorizes, validates, and proxies "
            "requests to private internal services."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_tags=[
            {"name": "health", "description": "Gateway and dependency health."},
            {"name": "auth", "description": "Authentication and current-user routes."},
            {"name": "accounts", "description": "Public account registration routes."},
            {"name": "catalog", "description": "Charging point discovery routes."},
            {"name": "reservations", "description": "Reservation facade routes."},
            {
                "name": "integrations",
                "description": "Provisional provider integration contracts.",
            },
            {
                "name": "analytics",
                "description": "Provisional analytics and billing contracts.",
            },
        ],
    )
    app.state.settings = settings
    app.add_middleware(RequestContextMiddleware)
    app.include_router(router)

    app.add_exception_handler(GatewayError, gateway_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(Exception, unhandled_error_handler)

    @app.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        return response

    return app
