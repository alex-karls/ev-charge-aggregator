from dataclasses import dataclass
import os

from .application.interfaces import (
    EventPublisher,
    GoogleTokenVerifier,
    PasswordHasher,
    TokenService,
    TokenVerifier,
    UserRepository,
)
from .application.use_cases.get_current_user import GetCurrentUserUseCase
from .application.use_cases.google_consumer_auth import GoogleConsumerAuthUseCase
from .application.use_cases.issue_token import IssueTokenUseCase
from .application.use_cases.register_consumer import RegisterConsumerUseCase
from .application.use_cases.register_operator import RegisterOperatorUseCase
from .application.use_cases.register_provider import RegisterProviderUseCase
from .config import accounts_events_enabled, operator_signup_open
from .infrastructure.auth.password_hasher import PasslibPasswordHasher
from .infrastructure.db.repositories import SqlAlchemyUserRepository
from .infrastructure.db.session import (
    create_engine_from_env,
    create_session_factory,
)
from .infrastructure.messaging import NullEventPublisher, RabbitMqEventPublisher
from .infrastructure.oauth.google_token_verifier import (
    GoogleIdTokenVerifier,
    StubGoogleTokenVerifier,
)
from .infrastructure.tokens.jwt_service import JwtTokenService
from .infrastructure.tokens.jwt_verifier import JwtTokenVerifier


@dataclass(frozen=True)
class AccountsContainer:
    user_repo: UserRepository
    password_hasher: PasswordHasher
    token_service: TokenService
    token_verifier: TokenVerifier
    google_verifier: GoogleTokenVerifier
    event_publisher: EventPublisher

    @classmethod
    def create_default(cls) -> "AccountsContainer":
        return cls(
            user_repo=cls._build_user_repo(),
            password_hasher=PasslibPasswordHasher(),
            token_service=JwtTokenService.from_env(),
            token_verifier=JwtTokenVerifier.from_env(),
            google_verifier=cls._build_google_verifier(),
            event_publisher=cls._build_event_publisher(),
        )

    @staticmethod
    def _build_user_repo() -> UserRepository:
        engine = create_engine_from_env()
        session_factory = create_session_factory(engine)
        return SqlAlchemyUserRepository(session_factory)

    @staticmethod
    def _build_google_verifier() -> GoogleTokenVerifier:
        client_id = os.getenv("ACCOUNTS_GOOGLE_CLIENT_ID")
        if client_id:
            return GoogleIdTokenVerifier(client_id)
        return StubGoogleTokenVerifier()

    @staticmethod
    def _build_event_publisher() -> EventPublisher:
        if not accounts_events_enabled():
            return NullEventPublisher()
        return RabbitMqEventPublisher.from_env()

    def register_consumer_use_case(self) -> RegisterConsumerUseCase:
        return RegisterConsumerUseCase(
            self.user_repo,
            self.password_hasher,
            self.event_publisher,
        )

    def register_operator_use_case(self) -> RegisterOperatorUseCase:
        return RegisterOperatorUseCase(
            self.user_repo,
            self.password_hasher,
            self.event_publisher,
            required_secret=os.getenv("ACCOUNTS_OPERATOR_SIGNUP_SECRET"),
            allow_open_signup=operator_signup_open(),
        )

    def register_provider_use_case(self) -> RegisterProviderUseCase:
        return RegisterProviderUseCase(
            self.user_repo,
            self.password_hasher,
            self.event_publisher,
        )

    def google_consumer_auth_use_case(self) -> GoogleConsumerAuthUseCase:
        return GoogleConsumerAuthUseCase(
            self.user_repo,
            self.google_verifier,
            self.token_service,
            self.event_publisher,
        )

    def issue_token_use_case(self) -> IssueTokenUseCase:
        return IssueTokenUseCase(
            self.user_repo,
            self.password_hasher,
            self.token_service,
            self.google_verifier,
        )

    def get_current_user_use_case(self) -> GetCurrentUserUseCase:
        return GetCurrentUserUseCase(self.user_repo, self.token_verifier)
