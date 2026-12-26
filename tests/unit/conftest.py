from datetime import UTC, datetime
from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.core.uow import UnitOfWork
from spendlog.models import Category, Tag, Transaction, User
from spendlog.models.transaction import TransactionType
from spendlog.repositories.category import CategoryRepository
from spendlog.repositories.tag import TagRepository
from spendlog.repositories.transaction import TransactionRepository
from spendlog.repositories.user import UserRepository
from spendlog.services.analytics import AnalyticsService
from spendlog.services.auth import AuthService
from spendlog.services.budget import BudgetService
from spendlog.services.category import CategoryService
from spendlog.services.goal import GoalService
from spendlog.services.recurring_payment import RecurringPaymentService
from spendlog.services.tag import TagService
from spendlog.services.template import TemplateService
from spendlog.services.transaction import TransactionService
from spendlog.services.user import UserService


@pytest.fixture
async def other_category(session: AsyncSession, other_user: User) -> Category:
    cat = Category(user_id=other_user.id, name="Other")
    CategoryRepository(session).add(cat)
    await session.flush()
    return cat


@pytest.fixture
async def other_tag(session: AsyncSession, other_user: User) -> Tag:
    tag = Tag(user_id=other_user.id, name="чужой")
    TagRepository(session).add(tag)
    await session.flush()
    return tag


@pytest.fixture
async def transaction(
    session: AsyncSession, user: User, category: Category
) -> Transaction:
    tx = Transaction(
        user_id=user.id,
        type=TransactionType.EXPENSE,
        amount=Decimal("10.50"),
        date=datetime(2026, 11, 5, 12, tzinfo=UTC),
        category_id=category.id,
        comment="lunch",
    )
    TransactionRepository(session).add(tx)
    await session.flush()
    return tx


@pytest.fixture
def uow(session: AsyncSession) -> UnitOfWork:
    return UnitOfWork(session)


@pytest.fixture
def tag_service(uow: UnitOfWork) -> TagService:
    return TagService(uow)


@pytest.fixture
def transaction_service(uow: UnitOfWork) -> TransactionService:
    return TransactionService(uow)


@pytest.fixture
def category_service(uow: UnitOfWork) -> CategoryService:
    return CategoryService(uow)


@pytest.fixture
def template_service(uow: UnitOfWork) -> TemplateService:
    return TemplateService(uow)


@pytest.fixture
def goal_service(uow: UnitOfWork) -> GoalService:
    return GoalService(uow)


@pytest.fixture
def budget_service(uow: UnitOfWork) -> BudgetService:
    return BudgetService(uow)


@pytest.fixture
def analytics_service(uow: UnitOfWork) -> AnalyticsService:
    return AnalyticsService(uow)


@pytest.fixture
def auth_service(uow: UnitOfWork, settings) -> AuthService:
    return AuthService(uow, settings)


@pytest.fixture
def user_service(uow: UnitOfWork) -> UserService:
    return UserService(uow)


@pytest.fixture
async def user(session: AsyncSession) -> User:
    user = User(email="user@test.com", password_hash="x")
    UserRepository(session).add(user)
    await session.flush()
    return user


@pytest.fixture
async def other_user(session: AsyncSession) -> User:
    user = User(email="other@test.com", password_hash="x")
    UserRepository(session).add(user)
    await session.flush()
    return user


@pytest.fixture
async def category(session: AsyncSession, user: User) -> Category:
    cat = Category(user_id=user.id, name="Food")
    CategoryRepository(session).add(cat)
    await session.flush()
    return cat


@pytest.fixture
async def tag(session: AsyncSession, user: User) -> Tag:
    tag = Tag(user_id=user.id, name="кофе")
    TagRepository(session).add(tag)
    await session.flush()
    return tag


@pytest.fixture
def recurring_payment_service(uow: UnitOfWork) -> RecurringPaymentService:
    return RecurringPaymentService(uow)
