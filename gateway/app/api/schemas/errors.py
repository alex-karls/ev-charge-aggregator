from pydantic import BaseModel


class ErrorEnvelope(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorEnvelope


DEFAULT_ERROR_RESPONSES = {
    400: {"model": ErrorResponse, "description": "Bad request."},
    401: {"model": ErrorResponse, "description": "Authentication required or invalid."},
    403: {"model": ErrorResponse, "description": "Authenticated user is not authorized."},
    404: {"model": ErrorResponse, "description": "Resource not found."},
    413: {"model": ErrorResponse, "description": "Payload too large."},
    422: {"model": ErrorResponse, "description": "Request validation failed."},
    502: {"model": ErrorResponse, "description": "Upstream service unavailable."},
    504: {"model": ErrorResponse, "description": "Upstream service timed out."},
}
