from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from .dependencies import (
    get_current_user_use_case,
    get_google_consumer_auth_use_case,
    get_issue_token_use_case,
    get_register_consumer_use_case,
    get_register_provider_use_case,
    get_register_operator_use_case,
)
from .schemas import (
    ConsumerAccountResponse,
    ConsumerGoogleAuthRequest,
    ConsumerGoogleAuthResponse,
    ConsumerProfile,
    ConsumerRegisterRequest,
    HealthResponse,
    OperatorAccountResponse,
    OperatorCreateRequest,
    OperatorProfile,
    ProviderAccountResponse,
    ProviderProfile,
    ProviderSignupRequest,
    TokenClaims,
    TokenResponse,
    UserMeResponse,
)
from ..application.errors import (
    AccountAlreadyExists,
    AccountNotFound,
    EventPublishError,
    Forbidden,
    GoogleTokenInvalid,
    InvalidCredentials,
    RoleConflict,
    TokenServiceError,
    UnsupportedGrantType,
    UseCaseError,
)
from ..application.use_cases.get_current_user import GetCurrentUserUseCase
from ..application.use_cases.google_consumer_auth import GoogleConsumerAuthUseCase
from ..application.use_cases.issue_token import IssueTokenUseCase
from ..application.use_cases.register_consumer import RegisterConsumerUseCase
from ..application.use_cases.register_provider import RegisterProviderUseCase
from ..application.use_cases.register_operator import RegisterOperatorUseCase
from ..domain.entities.user import User
from ..config import accounts_events_status, jwt_config_status
from ..infrastructure.db.session import check_database_connection
from ..infrastructure.time import now_local

auth_router = APIRouter(prefix="/auth", tags=["auth"])
consumer_router = APIRouter(prefix="/consumers", tags=["consumers"])
provider_router = APIRouter(prefix="/providers", tags=["providers"])
operator_router = APIRouter(prefix="/operators", tags=["operators"])
health_router = APIRouter(tags=["health"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/signin")


def _handle_use_case_error(exc: UseCaseError) -> None:
    if isinstance(exc, (AccountAlreadyExists, RoleConflict)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    if isinstance(exc, InvalidCredentials):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))
    if isinstance(exc, AccountNotFound):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))
    if isinstance(exc, Forbidden):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))
    if isinstance(exc, (GoogleTokenInvalid, UnsupportedGrantType)):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    if isinstance(exc, (EventPublishError, TokenServiceError)):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))
    raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Unhandled error.")


def _profile_fields(user: User) -> dict:
    return {
        "user_id": user.user_id,
        "email": user.email,
        "role": user.role,
        "full_name": user.full_name,
        "created_at": user.created_at,
    }


def _to_consumer_profile(user: User) -> ConsumerProfile:
    return ConsumerProfile(**_profile_fields(user))


def _to_operator_profile(user: User) -> OperatorProfile:
    return OperatorProfile(**_profile_fields(user))


def _to_provider_profile(user: User) -> ProviderProfile:
    return ProviderProfile(**_profile_fields(user))


@health_router.get(
    "/health",
    response_model=HealthResponse,
    summary="Service health check",
)
def get_health() -> HealthResponse:
    database_status = "ok"
    try:
        check_database_connection()
    except Exception:
        database_status = "down"

    jwt_status = jwt_config_status()
    events_status = accounts_events_status()
    status_value = "ok"
    if database_status != "ok" or jwt_status != "ok" or events_status == "missing_url":
        status_value = "degraded"

    return HealthResponse(
        status=status_value,
        database=database_status,
        jwt=jwt_status,
        events=events_status,
        timestamp=now_local(),
    )


@consumer_router.post(
    "/signup",
    response_model=ConsumerAccountResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Signup consumer with email/password",
)
def register_consumer(
    payload: ConsumerRegisterRequest,
    use_case: RegisterConsumerUseCase = Depends(get_register_consumer_use_case),
) -> ConsumerAccountResponse:
    """Registers a consumer, hashing the password with bcrypt and assigning role=consumer."""
    try:
        result = use_case.execute(payload.email, payload.password, payload.full_name)
    except UseCaseError as exc:
        _handle_use_case_error(exc)
    return ConsumerAccountResponse(user=_to_consumer_profile(result.user), is_new=result.is_new)


@consumer_router.post(
    "/google",
    response_model=ConsumerGoogleAuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register or sign in with Google OAuth",
)
def google_signin(
    payload: ConsumerGoogleAuthRequest,
    use_case: GoogleConsumerAuthUseCase = Depends(get_google_consumer_auth_use_case),
) -> ConsumerGoogleAuthResponse:
    """Registers or signs in a consumer using a Google ID token."""
    try:
        result = use_case.execute(payload.id_token)
    except UseCaseError as exc:
        _handle_use_case_error(exc)
    return ConsumerGoogleAuthResponse(
        user=_to_consumer_profile(result.user),
        is_new=result.is_new,
        access_token=result.access_token,
        expires_in=result.expires_in,
        claims=TokenClaims(**result.claims),
    )


@auth_router.get(
    "/me",
    response_model=UserMeResponse,
    summary="Get current authenticated user",
)
def get_me(
    token: str = Depends(oauth2_scheme),
    use_case: GetCurrentUserUseCase = Depends(get_current_user_use_case),
) -> UserMeResponse:
    try:
        user = use_case.execute(token)
    except UseCaseError as exc:
        _handle_use_case_error(exc)
    return UserMeResponse(
        user_id=user.user_id,
        email=user.email,
        role=user.role,
        full_name=user.full_name,
        created_at=user.created_at,
    )


@provider_router.post(
    "/signup",
    response_model=ProviderAccountResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Signup provider with email/password",
)
def register_provider(
    payload: ProviderSignupRequest,
    use_case: RegisterProviderUseCase = Depends(get_register_provider_use_case),
) -> ProviderAccountResponse:
    try:
        result = use_case.execute(payload.email, payload.password, payload.full_name)
    except UseCaseError as exc:
        _handle_use_case_error(exc)
    return ProviderAccountResponse(user=_to_provider_profile(result.user), is_new=result.is_new)



@operator_router.post(
    "/signup",
    response_model=OperatorAccountResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Signup operator with email/password",
)
def register_operator(
    payload: OperatorCreateRequest,
    use_case: RegisterOperatorUseCase = Depends(get_register_operator_use_case),
) -> OperatorAccountResponse:
    """Registers an operator, hashing the password with bcrypt and assigning role=operator."""
    try:
        result = use_case.execute(
            payload.email,
            payload.password,
            payload.full_name,
            signup_secret=payload.signup_secret,
        )
    except UseCaseError as exc:
        _handle_use_case_error(exc)
    return OperatorAccountResponse(user=_to_operator_profile(result.user), is_new=result.is_new)




@auth_router.post(
    "/signin",
    response_model=TokenResponse,
    summary="Signin with credentials and get JWT",
)
def signin(
    form: OAuth2PasswordRequestForm = Depends(),
    use_case: IssueTokenUseCase = Depends(get_issue_token_use_case),
) -> TokenResponse:
    try:
        result = use_case.execute(
            grant_type="password",
            email=form.username,
            password=form.password,
            id_token=None,
        )
    except UseCaseError as exc:
        _handle_use_case_error(exc)
    return TokenResponse(
        access_token=result.access_token,
        expires_in=result.expires_in,
        claims=TokenClaims(**result.claims),
    )


router = APIRouter()
router.include_router(health_router)
router.include_router(auth_router)
router.include_router(consumer_router)
router.include_router(provider_router)
router.include_router(operator_router)
