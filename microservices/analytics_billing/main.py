from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.domain.errors import AnalyticsError, InvalidTimeWindowError
from app.infrastructure.messaging import create_event_consumer
from app.infrastructure.scheduling import create_monthly_billing_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler = create_monthly_billing_scheduler()
    event_consumer = create_event_consumer()
    scheduler.start()
    event_consumer.start()
    yield
    event_consumer.stop()
    scheduler.shutdown()


app = FastAPI(
    title="Analytics & Billing Service",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(router)


@app.exception_handler(InvalidTimeWindowError)
async def invalid_time_window_handler(
    _request: Request, exc: InvalidTimeWindowError
) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(AnalyticsError)
async def analytics_error_handler(
    _request: Request, exc: AnalyticsError
) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})
