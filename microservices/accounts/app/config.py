import os


LOCAL_ENVIRONMENTS = {"local", "dev", "development", "test"}
UNSAFE_JWT_SECRETS = {"change-me", "changeme", "secret", "password", "dev-secret"}


def get_environment() -> str:
    return os.getenv("ENVIRONMENT", "local").strip().lower()


def is_local_environment() -> bool:
    return get_environment() in LOCAL_ENVIRONMENTS


def env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def validate_jwt_secret(secret: str | None) -> None:
    if not secret:
        raise ValueError("ACCOUNTS_JWT_SECRET is required")
    if secret.strip().lower() in UNSAFE_JWT_SECRETS and not is_local_environment():
        raise ValueError("ACCOUNTS_JWT_SECRET uses an unsafe default value")


def jwt_config_status() -> str:
    try:
        validate_jwt_secret(os.getenv("ACCOUNTS_JWT_SECRET"))
    except ValueError as exc:
        message = str(exc).lower()
        if "unsafe" in message:
            return "unsafe"
        return "missing"
    return "ok"


def accounts_events_enabled() -> bool:
    return env_bool("ACCOUNTS_EVENTS_ENABLED", default=True)


def accounts_events_status() -> str:
    if not accounts_events_enabled():
        return "disabled"
    if not os.getenv("ACCOUNTS_RABBITMQ_URL"):
        return "missing_url"
    return "enabled"


def operator_signup_open() -> bool:
    return env_bool("ACCOUNTS_OPERATOR_SIGNUP_OPEN", default=False) and is_local_environment()
