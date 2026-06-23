from __future__ import annotations

import os
from cryptography.fernet import Fernet
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities import EndpointParameter, ProviderEndpoint
from app.infrastructure.db.write_models import ApiInfoModel, EndpointParametersModel

# Default key for development only. In production, provide via INTEGRATION_API_SECRET_KEY
_SECRET_KEY_ENV = os.environ.get("INTEGRATION_API_SECRET_KEY", "b" + "A" * 42 + "=")
try:
    _fernet = Fernet(_SECRET_KEY_ENV)
except Exception:
    _fernet = Fernet(Fernet.generate_key())

def encrypt_api_key(key: str) -> str:
    if not key:
        return key
    return _fernet.encrypt(key.encode("utf-8")).decode("utf-8")

def decrypt_api_key(encrypted: str) -> str:
    if not encrypted:
        return encrypted
    try:
        return _fernet.decrypt(encrypted.encode("utf-8")).decode("utf-8")
    except Exception:
        # If decryption fails (e.g., plain text from old DB), return as-is
        return encrypted


class SqlAlchemyEndpointRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_provider_id(self, provider_id: str) -> ProviderEndpoint | None:
        row = self._session.scalar(
            select(ApiInfoModel).where(ApiInfoModel.provider_id == provider_id)
        )
        if row is None:
            return None
        return _to_entity(row)

    def list_all(self) -> list[ProviderEndpoint]:
        rows = self._session.scalars(select(ApiInfoModel)).all()
        return [_to_entity(row) for row in rows]

    def save(self, endpoint: ProviderEndpoint) -> ProviderEndpoint:
        row = self._session.scalar(
            select(ApiInfoModel).where(ApiInfoModel.provider_id == endpoint.provider_id)
        )
        if row is None:
            row = ApiInfoModel()
            self._session.add(row)
        row.api_key = encrypt_api_key(endpoint.api_key)
        row.api_base_url = endpoint.api_base_url
        row.endpoint_name = endpoint.endpoint_name
        row.provider_id = endpoint.provider_id

        existing_params = {p.param_name: p for p in row.parameters}
        seen = set()
        for param in endpoint.parameters:
            seen.add(param.param_name)
            if param.param_name in existing_params:
                p = existing_params[param.param_name]
                p.param_type = param.param_type
                p.required = param.required
            else:
                row.parameters.append(
                    EndpointParametersModel(
                        param_name=param.param_name,
                        param_type=param.param_type,
                        required=param.required,
                    )
                )
        for name, p in existing_params.items():
            if name not in seen:
                self._session.delete(p)

        self._session.commit()
        self._session.refresh(row)
        return _to_entity(row)


def _to_entity(row: ApiInfoModel) -> ProviderEndpoint:
    params = [
        EndpointParameter(
            param_id=p.param_id,
            endpoint_id=p.endpoint_id,
            param_name=p.param_name,
            param_type=p.param_type,
            required=p.required,
        )
        for p in row.parameters
    ]
    return ProviderEndpoint(
        endpoint_id=row.endpoint_id,
        api_key=decrypt_api_key(row.api_key),
        api_base_url=row.api_base_url,
        endpoint_name=row.endpoint_name,
        provider_id=row.provider_id,
        parameters=params,
    )
