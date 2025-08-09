import asyncio
from app.db.session import async_session
from app.db.repository import BalanceRepository
from app.internal.config import settings
import logging

logger = logging.getLogger(__name__)


async def expire_transactions():
    while True:
        try:
            async with async_session() as session:
                repo = BalanceRepository(session)
                await repo.expire_old_transactions()
                await session.commit()
            logger.info("Expired transactions cleanup completed")
        except Exception as e:
            logger.error(f"Transaction cleanup failed: {str(e)}")

        await asyncio.sleep(60)  # Запуск каждую минуту


async def start_background_tasks():
    asyncio.create_task(expire_transactions())