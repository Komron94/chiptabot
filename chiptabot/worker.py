import asyncio
import logging
from datetime import UTC, datetime, timedelta

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from sqlalchemy import delete, select, update

from chiptabot.crud import expire_holds
from chiptabot.config import Settings
from chiptabot.database import create_database
from chiptabot.models import Order, Outbox, TelegramExchange

logger = logging.getLogger(__name__)


async def process_batch(sessions, bot: Bot | None) -> None:
    now = datetime.now(UTC)
    async with sessions.begin() as db:
        await expire_holds(db, now)
        await db.execute(delete(TelegramExchange).where(TelegramExchange.expires_at < now))
        if bot is None:
            return
        jobs = (await db.execute(
            select(Outbox, Order.buyer_id).join(Order, Outbox.order_id == Order.id)
            .where(Outbox.sent_at.is_(None), Outbox.available_at <= now)
            .order_by(Outbox.available_at).limit(5).with_for_update(of=Outbox, skip_locked=True)
        )).all()
        for job, _ in jobs:
            job.attempts += 1
            job.available_at = now + timedelta(minutes=5)

    for job, buyer_id in jobs:
        try:
            await asyncio.wait_for(
                bot.send_message(buyer_id, "Chiptangiz tayyor. Uni Chiptalarim bo‘limida oching."), timeout=15,
            )
            values = {"sent_at": datetime.now(UTC)}
        except (TelegramAPIError, TimeoutError) as error:
            logger.warning("Ticket notification failed for outbox job %s (%s)", job.id, type(error).__name__)
            values = {"available_at": datetime.now(UTC) + timedelta(seconds=min(30 * job.attempts, 3600))}
        async with sessions.begin() as db:
            await db.execute(update(Outbox).where(Outbox.id == job.id, Outbox.attempts == job.attempts).values(**values))


async def run_worker() -> None:
    settings = Settings()
    engine, sessions = create_database(settings.database_url)
    bot = Bot(settings.bot_token.get_secret_value()) if settings.bot_token is not None else None
    try:
        while True:
            await process_batch(sessions, bot)
            await asyncio.sleep(5)
    finally:
        if bot is not None:
            await bot.session.close()
        await engine.dispose()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run_worker())
