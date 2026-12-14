from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message

from chiptabot.bot.ui import keyboard


def build_router() -> Router:
    router = Router(name="start")
    router.message.register(start, CommandStart())
    router.callback_query.register(help_message, F.data == "help")
    return router


async def start(message: Message) -> None:
    await message.answer(
        "Futbol o‘yiniga chipta tanlang.",
        reply_markup=keyboard([("O‘yinlar", "games"), ("Chiptalarim", "tickets"), ("Yordam", "help")]),
    )


async def help_message(callback: CallbackQuery) -> None:
    await callback.answer()
    if isinstance(callback.message, Message):
        await callback.message.answer("O‘yinlar menyusidan sektor va joy tanlang. Buyurtmalar Chiptalarim bo‘limida.")
