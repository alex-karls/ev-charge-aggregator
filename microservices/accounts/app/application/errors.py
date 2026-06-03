class UseCaseError(Exception):
    pass


class AccountAlreadyExists(UseCaseError):
    pass


class AccountNotFound(UseCaseError):
    pass


class InvalidCredentials(UseCaseError):
    pass


class Forbidden(UseCaseError):
    pass


class RoleConflict(UseCaseError):
    pass


class GoogleTokenInvalid(UseCaseError):
    pass


class UnsupportedGrantType(UseCaseError):
    pass


class TokenServiceError(UseCaseError):
    pass


class EventPublishError(UseCaseError):
    pass
