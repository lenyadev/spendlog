import logging
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import select

from spendlog.core.uow import UnitOfWork
from spendlog.domain.enums import TransactionType
from spendlog.ml.categorizer import CorruptedModelError, predict_category
from spendlog.models.category import Category
from spendlog.repositories.ml_model import MlModelRepository
from spendlog.repositories.transaction import TransactionRepository
from spendlog.schemas.category import CategorySuggestResponse

logger = logging.getLogger(__name__)


class CategorySuggestService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.ml_repo = MlModelRepository(uow.session)
        self.tx_repo = TransactionRepository(uow.session)

    async def suggest(
        self,
        user_id: int,
        comment: str,
        amount: Decimal | None = None,
        occurred_at: datetime | None = None,
        tx_type: TransactionType | None = None,
    ) -> CategorySuggestResponse:
        normalized = comment.strip().lower()
        if not normalized:
            return CategorySuggestResponse()

        categories = await self._get_user_categories(user_id, tx_type)
        if not categories:
            return CategorySuggestResponse()

        # 1. Точное совпадение по имени категории
        for cat in categories:
            if cat.name.strip().lower() == normalized:
                return CategorySuggestResponse(category_id=cat.id, source="exact")

        # 2. Персональная ML-модель
        model_record = await self.ml_repo.get_by_user_id(user_id)
        if model_record is not None:
            allowed_ids = {cat.id for cat in categories}
            try:
                prediction = predict_category(
                    model_blob=model_record.model_blob,
                    comment=comment,
                    amount=amount if amount is not None else Decimal("0"),
                    occurred_at=occurred_at
                    if occurred_at is not None
                    else datetime.now(UTC),
                    allowed_category_ids=allowed_ids,
                )
            except CorruptedModelError:
                logger.warning("Corrupted ML model deleted", extra={"user_id": user_id})
                await self.ml_repo.delete_by_user_id(user_id)
                prediction = None

            if prediction is not None:
                return CategorySuggestResponse(
                    category_id=prediction.category_id,
                    source="ml",
                    confidence=prediction.confidence,
                )

        # 3. Точное совпадение из истории операций
        history_cat_id = await self.tx_repo.suggest_category_by_comment(
            user_id, comment
        )
        if history_cat_id is not None and any(
            c.id == history_cat_id for c in categories
        ):
            return CategorySuggestResponse(category_id=history_cat_id, source="history")

        return CategorySuggestResponse()

    async def _get_user_categories(
        self, user_id: int, tx_type: TransactionType | None
    ) -> list[Category]:
        stmt = select(Category).where(Category.user_id == user_id)
        if tx_type is not None and hasattr(Category, "type"):
            stmt = stmt.where(Category.type == tx_type)
        result = await self.uow.session.scalars(stmt)
        return list(result.all())
