from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.core.db import get_session
from spendlog.core.security import decode_access_token
from spendlog.core.settings import Settings, get_settings
from spendlog.core.uow import UnitOfWork
from spendlog.domain.exceptions import UnauthorizedError
from spendlog.models import User
from spendlog.repositories.user import UserRepository
from spendlog.services.analytics import AnalyticsService
from spendlog.services.auth import AuthService
from spendlog.services.budget import BudgetService
from spendlog.services.category import CategoryService
from spendlog.services.goal import GoalService
from spendlog.services.tag import TagService
from spendlog.services.template import TemplateService
from spendlog.services.transaction import TransactionService
from spendlog.services.user import UserService

SessionDep = Annotated[AsyncSession, Depends(get_session)]
SettingsDep = Annotated[Settings, Depends(get_settings)]

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], session: SessionDep
) -> User:
    user_id = decode_access_token(token)
    if user_id is None:
        raise UnauthorizedError("Could not validate credentials")

    user = await UserRepository(session).get_by_id(user_id)
    if user is None:
        raise UnauthorizedError("Could not validate credentials")

    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]


async def get_uow(session: SessionDep) -> AsyncGenerator[UnitOfWork]:
    async with UnitOfWork(session) as uow:
        yield uow


UowDep = Annotated[UnitOfWork, Depends(get_uow)]


def get_tag_service(uow: UowDep) -> TagService:
    return TagService(uow)


TagServiceDep = Annotated[TagService, Depends(get_tag_service)]


def get_transaction_service(uow: UowDep) -> TransactionService:
    return TransactionService(uow)


TransactionServiceDep = Annotated[TransactionService, Depends(get_transaction_service)]


def get_category_service(uow: UowDep) -> CategoryService:
    return CategoryService(uow)


CategoryServiceDep = Annotated[CategoryService, Depends(get_category_service)]


def get_template_service(uow: UowDep) -> TemplateService:
    return TemplateService(uow)


TemplateServiceDep = Annotated[TemplateService, Depends(get_template_service)]


def get_goal_service(uow: UowDep) -> GoalService:
    return GoalService(uow)


GoalServiceDep = Annotated[GoalService, Depends(get_goal_service)]


def get_budget_service(uow: UowDep) -> BudgetService:
    return BudgetService(uow)


BudgetServiceDep = Annotated[BudgetService, Depends(get_budget_service)]


def get_analytics_service(uow: UowDep) -> AnalyticsService:
    return AnalyticsService(uow)


AnalyticsServiceDep = Annotated[AnalyticsService, Depends(get_analytics_service)]


def get_auth_service(uow: UowDep, settings: SettingsDep) -> AuthService:
    return AuthService(uow, settings)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


def get_user_service(uow: UowDep) -> UserService:
    return UserService(uow)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]
