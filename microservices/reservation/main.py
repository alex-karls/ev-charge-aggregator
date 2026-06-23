from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.domain.errors import (
    ActiveUserReservationError,
    ReservationNotFoundError, InvalidReservationStatusTransitionError, 
    InvalidTimeWindowError, ReservationOverlapError, InvalidReservationStatusError
    )


app = FastAPI(title="Reservation Service", version="0.1.0")
app.include_router(router)


@app.exception_handler(ReservationNotFoundError)
async def reservation_not_found_handler(
    _request: Request, exc: ReservationNotFoundError
) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(InvalidReservationStatusTransitionError)
async def reservation_error_handler(_request: Request, exc: InvalidReservationStatusTransitionError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})

@app.exception_handler(InvalidTimeWindowError)
async def time_window_error_handler(_request: Request, exc: InvalidTimeWindowError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})

@app.exception_handler(ReservationOverlapError)
async def reservation_overlap_error_handler(_request: Request, exc: ReservationOverlapError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})

@app.exception_handler(ActiveUserReservationError)
async def active_user_reservation_error_handler(
    _request: Request, exc: ActiveUserReservationError
) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})

@app.exception_handler(InvalidReservationStatusError)
async def invalid_reservation_status_error_handler(_request: Request, exc: InvalidReservationStatusError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})