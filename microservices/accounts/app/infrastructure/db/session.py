import os
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker


class DatabaseConfigError(RuntimeError):
    pass


def get_database_url() -> str:
    url = os.getenv("ACCOUNTS_DATABASE_URL")
    if not url:
        raise DatabaseConfigError("ACCOUNTS_DATABASE_URL is required")
    return url


def create_engine_from_env() -> Engine:
    url = get_database_url()
    return create_engine(url, pool_pre_ping=True, future=True)


def create_session_factory(engine: Engine) -> sessionmaker:
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False, future=True)


def check_database_connection() -> None:
    engine = create_engine_from_env()
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    finally:
        engine.dispose()
