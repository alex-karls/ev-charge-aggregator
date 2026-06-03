from fastapi import Depends, Request

from ..container import AccountsContainer
from ..application.use_cases.get_current_user import GetCurrentUserUseCase
from ..application.use_cases.google_consumer_auth import GoogleConsumerAuthUseCase
from ..application.use_cases.issue_token import IssueTokenUseCase
from ..application.use_cases.register_consumer import RegisterConsumerUseCase
from ..application.use_cases.register_operator import RegisterOperatorUseCase
from ..application.use_cases.register_provider import RegisterProviderUseCase


def get_container(request: Request) -> AccountsContainer:
    return request.app.state.container


def get_register_consumer_use_case(
    container: AccountsContainer = Depends(get_container),
) -> RegisterConsumerUseCase:
    return container.register_consumer_use_case()


def get_register_operator_use_case(
    container: AccountsContainer = Depends(get_container),
) -> RegisterOperatorUseCase:
    return container.register_operator_use_case()


def get_google_consumer_auth_use_case(
    container: AccountsContainer = Depends(get_container),
) -> GoogleConsumerAuthUseCase:
    return container.google_consumer_auth_use_case()


def get_issue_token_use_case(
    container: AccountsContainer = Depends(get_container),
) -> IssueTokenUseCase:
    return container.issue_token_use_case()


def get_register_provider_use_case(
    container: AccountsContainer = Depends(get_container),
) -> RegisterProviderUseCase:
    return container.register_provider_use_case()


def get_current_user_use_case(
    container: AccountsContainer = Depends(get_container),
) -> GetCurrentUserUseCase:
    return container.get_current_user_use_case()
