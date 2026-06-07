from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.domain.errors import IntegrationError, EndpointNotFoundError
from app.infrastructure.messaging import create_event_consumer
from app.infrastructure.scheduler import create_poll_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler = create_poll_scheduler()
    event_consumer = create_event_consumer()
    scheduler.start()
    event_consumer.start()
    yield
    event_consumer.stop()
    scheduler.shutdown()


app = FastAPI(title="Integration Service", version="0.1.0", lifespan=lifespan)
app.include_router(router)


@app.exception_handler(EndpointNotFoundError)
async def endpoint_not_found_handler(
    _request: Request, exc: EndpointNotFoundError
) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(IntegrationError)
async def integration_error_handler(
    _request: Request, exc: IntegrationError
) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})
