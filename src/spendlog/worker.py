import asyncio
import logging
import signal
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from spendlog.core.db import session_factory
from spendlog.core.logging_config import setup_logging
from spendlog.core.settings import get_settings
from spendlog.core.uow import UnitOfWork
from spendlog.repositories.ml_model import MlModelRepository
from spendlog.repositories.recurring_payment import RecurringPaymentRepository
from spendlog.services.ml_training import MlTrainingService
from spendlog.services.recurring_payment import RecurringPaymentService

logger = logging.getLogger(__name__)


async def retrain_models(session_factory: async_sessionmaker[AsyncSession]) -> int:
    async with session_factory() as session:
        user_ids = await MlModelRepository(session).get_users_needing_retrain()

    trained = 0
    for user_id in user_ids:
        try:
            async with session_factory() as session:
                async with UnitOfWork(session) as uow:
                    service = MlTrainingService(uow)
                    if await service.train_for_user(user_id):
                        trained += 1
                        logger.info("Trained ML model for user {uid}", uid=user_id)
                    else:
                        logger.debug(
                            "Skipped ML model for user {uid}: insufficient data",
                            uid=user_id,
                        )
        except Exception:
            logger.exception("Failed to train ML model", extra={"user_id": user_id})

    return trained


async def run_once(session_factory: async_sessionmaker[AsyncSession]) -> int:
    today = datetime.now(UTC).date()

    async with session_factory() as session:
        due_ids = await RecurringPaymentRepository(session).get_due_ids(today)

    processed = 0
    for recurring_id in due_ids:
        try:
            async with session_factory() as session:
                async with UnitOfWork(session) as uow:
                    service = RecurringPaymentService(uow)
                    await service.process_due(recurring_id, today)
            processed += 1
        except Exception:
            logger.exception(
                "Failed to process recurring payment",
                recurring_id=recurring_id,
            )

    return processed


async def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)

    stop_event = asyncio.Event()

    def _stop(signum: int, frame: object) -> None:
        stop_event.set()

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, stop_event.set)

    logger.info("Worker started, interval %ss", settings.worker_interval_seconds)

    while not stop_event.is_set():
        try:
            processed = await run_once(session_factory)
            if processed:
                logger.info("Processed {n} recurring payments", n=processed)
        except Exception:
            logger.exception("Worker iteration failed")

        try:
            trained = await retrain_models(session_factory)
            if trained:
                logger.info("Trained {n} ML category models", n=trained)
        except Exception:
            logger.exception("ML retraining iteration failed")

        try:
            await asyncio.wait_for(
                stop_event.wait(), timeout=settings.worker_interval_seconds
            )
        except TimeoutError:
            pass

    logger.info("Worker stopped")


if __name__ == "__main__":
    asyncio.run(main())
