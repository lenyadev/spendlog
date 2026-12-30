from datetime import datetime

from sqlalchemy import delete, func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.ml.categorizer import MIN_CLASSES, MIN_SAMPLES
from spendlog.models import Transaction, UserCategoryModel

RETRAIN_DELTA = 10


class MlModelRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_user_id(self, user_id: int) -> UserCategoryModel | None:
        stmt = select(UserCategoryModel).where(UserCategoryModel.user_id == user_id)
        return await self.session.scalar(stmt)

    async def get_users_needing_retrain(
        self, retrain_delta: int = RETRAIN_DELTA
    ) -> list[int]:
        valid_comment = Transaction.comment.is_not(None) & (
            func.trim(Transaction.comment) != ""
        )
        changed_since_train = func.count(Transaction.id).filter(
            or_(
                UserCategoryModel.trained_at.is_(None),
                Transaction.updated_at > UserCategoryModel.trained_at,
                Transaction.created_at > UserCategoryModel.trained_at,
            )
        )

        stmt = (
            select(Transaction.user_id)
            .outerjoin(
                UserCategoryModel, UserCategoryModel.user_id == Transaction.user_id
            )
            .where(valid_comment)
            .group_by(Transaction.user_id, UserCategoryModel.user_id)
            .having(
                func.count(Transaction.id) >= MIN_SAMPLES,
                func.count(func.distinct(Transaction.category_id)) >= MIN_CLASSES,
                changed_since_train >= retrain_delta,
            )
        )
        result = await self.session.scalars(stmt)
        return list(result.all())

    async def upsert_model(
        self, user_id: int, model_blob: bytes, samples_count: int, trained_at: datetime
    ) -> None:
        stmt = (
            insert(UserCategoryModel)
            .values(
                user_id=user_id,
                model_blob=model_blob,
                samples_count=samples_count,
                trained_at=trained_at,
            )
            .on_conflict_do_update(
                index_elements=[UserCategoryModel.user_id],
                set_={
                    "model_blob": model_blob,
                    "samples_count": samples_count,
                    "trained_at": trained_at,
                },
            )
        )
        await self.session.execute(stmt)

    async def delete_by_user_id(self, user_id: int) -> None:
        stmt = delete(UserCategoryModel).where(UserCategoryModel.user_id == user_id)
        await self.session.execute(stmt)
