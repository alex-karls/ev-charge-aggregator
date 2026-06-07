from __future__ import annotations

from typing import Any

from fastapi import UploadFile

from app.infrastructure.errors import GatewayError


def validate_openapi_upload(
    yaml_file: UploadFile,
    raw: bytes,
    *,
    max_bytes: int,
) -> None:
    if not yaml_file.filename:
        raise GatewayError(
            status_code=422,
            code="VALIDATION_ERROR",
            message="yaml_file is required.",
        )
    if len(raw) > max_bytes:
        raise GatewayError(
            status_code=413,
            code="PAYLOAD_TOO_LARGE",
            message="OpenAPI file is too large.",
        )
    try:
        parsed = _load_yaml(raw)
    except ValueError as exc:
        raise GatewayError(
            status_code=422,
            code="VALIDATION_ERROR",
            message="yaml_file must contain valid YAML.",
        ) from exc
    if not isinstance(parsed, dict):
        raise GatewayError(
            status_code=422,
            code="VALIDATION_ERROR",
            message="yaml_file must contain an OpenAPI object.",
        )
    openapi_version = parsed.get("openapi")
    if not isinstance(openapi_version, str) or not openapi_version.startswith("3."):
        raise GatewayError(
            status_code=422,
            code="VALIDATION_ERROR",
            message="yaml_file must be an OpenAPI 3.x specification.",
        )


def _load_yaml(raw: bytes) -> Any:
    try:
        import yaml
    except ModuleNotFoundError:
        return _minimal_openapi_yaml_load(raw)

    try:
        return yaml.safe_load(raw)
    except yaml.YAMLError as exc:
        raise ValueError("invalid YAML") from exc


def _minimal_openapi_yaml_load(raw: bytes) -> dict[str, str]:
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("invalid UTF-8 YAML") from exc
    result: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            continue
        key, value = stripped.split(":", 1)
        if key == "openapi":
            result["openapi"] = value.strip().strip("'\"")
            break
    if not result:
        raise ValueError("missing OpenAPI version")
    return result
