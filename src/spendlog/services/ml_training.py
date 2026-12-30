import asyncio
from datetime import UTC, datetime

from sqlalchemy import func, select

from spendlog.core.uow import UnitOfWork
from spendlog.ml.categorizer import TrainingSample, train_model
from spendlog.models import Transaction
from spendlog.repositories.ml_model import MlModelRepository

MAX_TRAINING_SAMPLES = 1000


class MlTrainingService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow
        self.repo = MlModelRepository(uow.session)

    async def train_for_user(self, user_id: int) -> bool:
        stmt = (
            select(
                Transaction.comment,
                Transaction.amount,
                Transaction.date,
                Transaction.category_id,
            )
            .where(
                Transaction.user_id == user_id,
                Transaction.comment.is_not(None),
                func.trim(Transaction.comment) != "",
            )
            .order_by(Transaction.date.desc(), Transaction.id.desc())
            .limit(MAX_TRAINING_SAMPLES)
        )
        rows = (await self.uow.session.execute(stmt)).all()
        samples = [
            TrainingSample(
                comment=row.comment,
                amount=row.amount,
                occurred_at=row.date,
                category_id=row.category_id,
            )
            for row in rows
        ]

        model_blob = await asyncio.to_thread(train_model, samples)
        if model_blob is None:
            await self.repo.delete_by_user_id(user_id)
            return False

        await self.repo.upsert_model(
            user_id=user_id,
            model_blob=model_blob,
            samples_count=len(samples),
            trained_at=datetime.now(UTC),
        )
        return True
