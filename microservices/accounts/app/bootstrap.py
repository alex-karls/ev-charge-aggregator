from fastapi import FastAPI

from .api.routes import router as api_router
from .container import AccountsContainer
from .infrastructure.db.session import check_database_connection
from .infrastructure.db.write_models import user_model


def create_app() -> FastAPI:
    tags_metadata = [
        {"name": "health", "description": "Service health and dependency checks."},
        {"name": "auth", "description": "Token issuance and authentication flows."},
        {"name": "consumers", "description": "Consumer registration and profile endpoints."},
        {"name": "providers", "description": "Provider account endpoints."},
        {"name": "operators", "description": "Operator registration and profile endpoints."},
    ]

    app = FastAPI(
        title="Accounts Service",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_tags=tags_metadata,
    )

    _ = (user_model,)

    @app.on_event("startup")
    def validate_dependencies() -> None:
        check_database_connection()
        app.state.container = AccountsContainer.create_default()

    app.include_router(api_router)
    return app
