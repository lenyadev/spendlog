import secrets
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

from spendlog.core.uow import UnitOfWork
from spendlog.domain.enums import TransactionType
from spendlog.domain.exceptions import (
    BusinessRuleError,
    ForbiddenError,
    NotFoundError,
)
from spendlog.domain.transactions import TransactionFilter
from spendlog.models import (
    Category,
    GoalContribution,
    SavingsGoal,
    Tag,
    TelegramLink,
    TelegramLinkCode,
    Transaction,
    TransactionTemplate,
    User,
)
from spendlog.repositories.category import CategoryRepository
from spendlog.repositories.tag import TagRepository
from spendlog.repositories.telegram import TelegramRepository
from spendlog.repositories.template import TemplateRepository
from spendlog.repositories.transaction import TransactionRepository
from spendlog.repositories.user import UserRepository
from spendlog.schemas.budget import BudgetsOverview
from spendlog.schemas.category import CategorySuggestResponse
from spendlog.schemas.goal import ContributionCreate
from spendlog.schemas.report import CategoryReport, ReportFilters
from spendlog.schemas.telegram import (
    BotDigestResponse,
    WeeklyCategoryBreakdown,
    WeeklySummaryItem,
)
from spendlog.schemas.transaction import TransactionCreate
from spendlog.services.analytics import AnalyticsService
from spendlog.services.budget import BudgetService
from spendlog.services.category_suggest import CategorySuggestService
from spendlog.services.goal import GoalService
from spendlog.services.report_exporter import (
    ExportArtifact,
    ExportFormat,
    ReportExportService,
)
from spendlog.services.transaction import TransactionService

LINK_CODE_TTL_MINUTES = 10


class TelegramService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.telegram = TelegramRepository(uow.session)
        self.categories = CategoryRepository(uow.session)
        self.tags = TagRepository(uow.session)
        self.transactions_repo = TransactionRepository(uow.session)
        self.transactions = TransactionService(uow)

    async def _build_budget_warning(
        self, user: User, tx_type: TransactionType, category_id: int
    ) -> str | None:
        if tx_type != TransactionType.EXPENSE:
            return None

        overview = await BudgetService(self.uow).get_overview(user, None)
        cat_limit = next(
            (c for c in overview.categories if c.category_id == category_id),
            None,
        )
        target = cat_limit or overview.overall
        if target is not None and Decimal(target.percent_used) >= Decimal("85"):
            name = target.category_name or "Общий бюджет"
            rem = Decimal(target.remaining)
            if rem < 0:
                return f"Превышен лимит «{name}» на {abs(rem)} ₽"
            return f"Остаток по лимиту «{name}»: {rem} ₽ из {target.effective_limit} ₽"
        return None

    async def _resolve_tag_ids(self, user_id: int, tag_names: list[str]) -> list[int]:
        normalized = list(
            dict.fromkeys(
                name.strip().lstrip("#").lower()
                for name in tag_names
                if name.strip().lstrip("#")
            )
        )
        if not normalized:
            return []

        tag_ids: list[int] = []
        for name in normalized:
            tag = await self.tags.get_by_name(user_id, name)
            if tag is None:
                tag = Tag(user_id=user_id, name=name)
                self.tags.add(tag)
                await self.uow.flush()
            tag_ids.append(tag.id)
        return tag_ids

    async def create_transaction_with_warning(
        self,
        chat_id: int,
        data: TransactionCreate,
        idempotency_key: str,
        tag_names: list[str] | None = None,
    ) -> tuple[Transaction, str | None]:
        user = await self._resolve_user(chat_id)

        if tag_names:
            resolved_ids = await self._resolve_tag_ids(user.id, tag_names)
            merged_ids = list(dict.fromkeys([*data.tag_ids, *resolved_ids]))
            data = data.model_copy(update={"tag_ids": merged_ids})

        tx = await self.transactions.create_from_bot(
            user_id=user.id,
            data=data,
            idempotency_key=idempotency_key,
        )
        warning = await self._build_budget_warning(user, data.type, data.category_id)
        return tx, warning

    async def get_user_timezone(self, chat_id: int, default_tz: str) -> str:
        await self._resolve_user_id(chat_id)
        return default_tz

    async def update_transaction_amount_with_warning(
        self, chat_id: int, transaction_id: int, amount: Decimal
    ) -> tuple[Transaction, str | None]:
        user = await self._resolve_user(chat_id)
        tx = await self.transactions.update_amount(user.id, transaction_id, amount)
        warning = await self._build_budget_warning(user, tx.type, tx.category_id)
        return tx, warning

    async def suggest_category(
        self,
        chat_id: int,
        comment: str,
        amount: Decimal | None = None,
        occurred_at: datetime | None = None,
        tx_type: TransactionType | None = None,
    ) -> CategorySuggestResponse:
        user_id = await self._resolve_user_id(chat_id)
        return await CategorySuggestService(self.uow).suggest(
            user_id=user_id,
            comment=comment,
            amount=amount,
            occurred_at=occurred_at,
            tx_type=tx_type,
        )

    async def list_templates(self, chat_id: int) -> list[TransactionTemplate]:
        user_id = await self._resolve_user_id(chat_id)
        return await TemplateRepository(self.uow.session).list_for_user(user_id)

    async def get_digest(self, chat_id: int) -> BotDigestResponse:
        user = await self._resolve_user(chat_id)
        analytics = AnalyticsService(self.uow)

        overview = await BudgetService(self.uow).get_overview(user, None)
        allocation = await analytics.get_allocation_report(user, None)
        comparison = await analytics.get_comparison(user)

        daily_budget: Decimal | None = None
        remaining_days: int | None = None
        overall_remaining: Decimal | None = None

        if overview.overall is not None:
            overall_remaining = Decimal(overview.overall.remaining)
            daily_budget = overview.overall.daily_budget
            remaining_days = overview.overall.remaining_days

        income_total = Decimal(allocation.income)
        expense_total = Decimal(comparison.current_amount)
        balance = income_total - expense_total

        return BotDigestResponse(
            income_total=income_total,
            expense_total=expense_total,
            balance=balance,
            daily_budget=daily_budget,
            remaining_days=remaining_days,
            overall_remaining=overall_remaining,
            allocation=allocation,
            insights=comparison.insights,
        )

    async def generate_link_code(self, user_id: int) -> TelegramLinkCode:
        code = secrets.token_hex(3).upper()
        expires_at = datetime.now(UTC) + timedelta(minutes=LINK_CODE_TTL_MINUTES)
        return await self.telegram.create_code(user_id, code, expires_at)

    async def link_chat(
        self, code: str, chat_id: int, username: str | None
    ) -> TelegramLink:
        now = datetime.now(UTC)
        normalized_code = code.strip().upper()
        link_code = await self.telegram.get_valid_code(normalized_code, now)
        if link_code is None:
            raise BusinessRuleError("Invalid or expired link code")

        link = await self.telegram.upsert_link(
            user_id=link_code.user_id,
            chat_id=chat_id,
            username=username,
        )
        await self.telegram.delete_code(link_code.code)
        return link

    async def get_status(self, user_id: int) -> TelegramLink | None:
        return await self.telegram.get_link_by_user_id(user_id)

    async def unlink_by_user(self, user_id: int) -> None:
        deleted = await self.telegram.delete_link_by_user_id(user_id)
        if not deleted:
            raise NotFoundError("Telegram account is not linked")

    async def unlink_by_chat(self, chat_id: int) -> None:
        deleted = await self.telegram.delete_link_by_chat_id(chat_id)
        if not deleted:
            raise NotFoundError("Telegram chat is not linked")

    async def _resolve_user_id(self, chat_id: int) -> int:
        link = await self.telegram.get_link_by_chat_id(chat_id)
        if link is None:
            raise ForbiddenError("Telegram chat is not linked")
        return link.user_id

    async def _resolve_user(self, chat_id: int) -> User:
        user_id = await self._resolve_user_id(chat_id)
        user = await UserRepository(self.uow.session).get_by_id(user_id)
        if user is None:
            raise ForbiddenError("User not found")
        return user

    async def get_categories_report(
        self, chat_id: int, filters: ReportFilters
    ) -> CategoryReport:
        user = await self._resolve_user(chat_id)
        return await AnalyticsService(self.uow).get_categories_report(user, filters)

    async def get_budgets_overview(
        self, chat_id: int, month: str | None = None
    ) -> BudgetsOverview:
        user = await self._resolve_user(chat_id)
        return await BudgetService(self.uow).get_overview(user, month)

    async def list_goals(self, chat_id: int) -> list[SavingsGoal]:
        user_id = await self._resolve_user_id(chat_id)
        return await GoalService(self.uow).list(user_id)

    async def list_recent_transactions(
        self, chat_id: int, limit: int = 5
    ) -> list[Transaction]:
        user_id = await self._resolve_user_id(chat_id)
        return await self.transactions_repo.list_for_user(
            user_id, TransactionFilter(), limit=limit, offset=0
        )

    async def delete_transaction(self, chat_id: int, transaction_id: int) -> None:
        user_id = await self._resolve_user_id(chat_id)
        await self.transactions.delete(user_id, transaction_id)

    async def export_report(
        self,
        chat_id: int,
        fmt: ExportFormat,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> ExportArtifact:
        user = await self._resolve_user(chat_id)
        filters = ReportFilters(date_from=date_from, date_to=date_to, type=None)
        return await ReportExportService(self.uow).export(user, filters, fmt)

    async def create_template_from_transaction(
        self, chat_id: int, transaction_id: int, name: str | None = None
    ) -> TransactionTemplate:
        user_id = await self._resolve_user_id(chat_id)
        tx = await self.transactions.get(user_id, transaction_id)

        raw_name = (name or tx.comment or "").strip()
        if not raw_name:
            category = await self.categories.get(user_id, tx.category_id)
            raw_name = category.name if category else f"Шаблон #{tx.id}"

        repo = TemplateRepository(self.uow.session)
        existing = await repo.get_by_name(user_id, raw_name)
        if existing is not None:
            raise BusinessRuleError(f"Шаблон «{raw_name}» уже существует")

        template = TransactionTemplate(
            user_id=user_id,
            name=raw_name[:100],
            type=tx.type,
            amount=tx.amount,
            category_id=tx.category_id,
            comment=tx.comment,
            tags=list(tx.tags),
        )
        repo.add(template)
        await self.uow.flush()
        await self.uow.session.refresh(template, attribute_names=["tags"])
        return template

    async def search_transactions(
        self,
        chat_id: int,
        query: str,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        limit: int = 20,
    ) -> tuple[list[Transaction], int]:
        user_id = await self._resolve_user_id(chat_id)
        filters = TransactionFilter(
            search=query.strip(),
            date_from=date_from,
            date_to=date_to,
        )
        items = await self.transactions_repo.list_for_user(
            user_id, filters, limit=limit, offset=0
        )
        total = await self.transactions_repo.count_for_user(user_id, filters)
        return items, total

    async def add_goal_contribution(
        self, chat_id: int, goal_id: int, data: ContributionCreate
    ) -> GoalContribution:
        user_id = await self._resolve_user_id(chat_id)
        return await GoalService(self.uow).add_contribution(user_id, goal_id, data)

    async def list_categories(self, chat_id: int) -> list[Category]:
        user_id = await self._resolve_user_id(chat_id)
        return await self.categories.list_for_user(user_id)

    async def undo_last_transaction(self, chat_id: int) -> Transaction:
        user_id = await self._resolve_user_id(chat_id)
        return await self.transactions.delete_last_from_bot(user_id)

    async def get_pending_weekly_summaries(
        self, week_key: str
    ) -> list[WeeklySummaryItem]:
        links = await self.telegram.get_links_pending_summary(week_key)
        end = datetime.now(UTC)
        start = end - timedelta(days=7)

        summaries: list[WeeklySummaryItem] = []
        for link in links:
            total = await self.transactions_repo.sum_expenses(link.user_id, start, end)
            by_cat = await self.transactions_repo.expense_by_category(
                link.user_id, start, end
            )
            user_categories = {
                c.id: c.name for c in await self.categories.list_for_user(link.user_id)
            }

            top_categories = [
                WeeklyCategoryBreakdown(
                    category_name=user_categories.get(cat_id, "Без категории"),
                    amount=amount,
                )
                for cat_id, amount in sorted(
                    by_cat.items(), key=lambda x: x[1], reverse=True
                )[:3]
            ]

            summaries.append(
                WeeklySummaryItem(
                    chat_id=link.chat_id,
                    total_spent=total,
                    top_categories=top_categories,
                )
            )
        return summaries

    async def ack_weekly_summary(self, chat_id: int, week_key: str) -> None:
        await self.telegram.ack_weekly_summary(chat_id, week_key)
