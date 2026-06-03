from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from ....domain.entities.user import User
from ....domain.enums.role import RoleName
from ...time import now_local
from ..write_models.user_model import UserModel


class SqlAlchemyUserRepository:
    def __init__(self, session_factory: sessionmaker) -> None:
        self._session_factory = session_factory

    def get_by_email(self, email: str) -> User | None:
        normalized = email.strip().lower()
        with self._session_factory() as session:
            result = session.execute(select(UserModel).where(UserModel.email == normalized))
            model = result.scalar_one_or_none()
            if not model:
                return None
            return User(
                user_id=model.user_id,
                email=model.email,
                role=RoleName(model.role),
                password_hash=model.password_hash,
                full_name=model.full_name,
                created_at=model.created_at,
                auth_provider=model.auth_provider,
            )

    def get_by_id(self, user_id: str) -> User | None:
        with self._session_factory() as session:
            result = session.execute(select(UserModel).where(UserModel.user_id == user_id))
            model = result.scalar_one_or_none()
            if not model:
                return None
            return User(
                user_id=model.user_id,
                email=model.email,
                role=RoleName(model.role),
                password_hash=model.password_hash,
                full_name=model.full_name,
                created_at=model.created_at,
                auth_provider=model.auth_provider,
            )

    def create(
        self,
        email: str,
        role: RoleName,
        password_hash: str | None,
        full_name: str | None = None,
        auth_provider: str | None = None,
    ) -> User:
        normalized = email.strip().lower()
        user_id = f"usr_{uuid4().hex}"
        with self._session_factory() as session:
            model = UserModel(
                user_id=user_id,
                email=normalized,
                role=role.value,
                password_hash=password_hash,
                full_name=full_name,
                auth_provider=auth_provider,
                created_at=now_local(),
            )
            session.add(model)
            session.commit()
            session.refresh(model)
            return User(
                user_id=model.user_id,
                email=model.email,
                role=RoleName(model.role),
                password_hash=model.password_hash,
                full_name=model.full_name,
                created_at=model.created_at,
                auth_provider=model.auth_provider,
            )
