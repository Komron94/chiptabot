from aiogram import Bot, Dispatcher, F, Router

from chiptabot.bot import booking, catalog, start, tickets
from chiptabot.config import Settings
from chiptabot.database import create_database
from chiptabot.service import TicketService


def build_router() -> Router:
    router = Router(name="chiptabot")
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")
    for module in (start, catalog, booking, tickets):
        router.include_router(module.build_router())
    return router


def build_dispatcher(service: TicketService) -> Dispatcher:
    dispatcher = Dispatcher(service=service)
    dispatcher.include_router(build_router())
    return dispatcher


async def run_polling() -> None:
    settings = Settings()
    if settings.bot_token is None:
        raise SystemExit("BOT_TOKEN qiymatini .env fayliga kiriting.")
    if settings.app_env == "production":
        raise SystemExit("Production Telegram yangilanishlari uchun HTTPS webhookni ishga tushiring.")
    engine, sessions = create_database(settings.database_url)
    dispatcher = build_dispatcher(TicketService(sessions, settings))
    try:
        async with Bot(settings.bot_token.get_secret_value()) as bot:
            await dispatcher.start_polling(bot, close_bot_session=False)
    finally:
        await engine.dispose()
