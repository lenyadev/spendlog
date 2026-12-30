import asyncio
import signal
from datetime import UTC, datetime

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from spendlog.core.db import session_factory
from spendlog.core.logging_config import setup_logging
from spendlog.core.settings import get_settings
from spendlog.core.uow import UnitOfWork
from spendlog.repositories.recurring_payment import RecurringPaymentRepository
from spendlog.services.recurring_payment import RecurringPaymentService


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

    logger.info("Worker started, interval {s}s", s=settings.worker_interval_seconds)

    while not stop_event.is_set():
        try:
            processed = await run_once(session_factory)
            if processed:
                logger.info("Processed {n} recurring payments", n=processed)
        except Exception:
            logger.exception("Worker iteration failed")

        try:
            await asyncio.wait_for(
                stop_event.wait(), timeout=settings.worker_interval_seconds
            )
        except TimeoutError:
            pass

    logger.info("Worker stopped")


if __name__ == "__main__":
    asyncio.run(main())
