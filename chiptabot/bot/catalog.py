from secrets import token_urlsafe

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from chiptabot.bot.ui import MatchChoice, SeatChoice, SectorChoice, keyboard, local_time, money
from chiptabot.service import TicketService


def build_router() -> Router:
    router = Router(name="catalog")
    router.callback_query.register(games, F.data == "games")
    router.callback_query.register(sectors, MatchChoice.filter())
    router.callback_query.register(seats, SectorChoice.filter())
    return router


async def games(callback: CallbackQuery, service: TicketService) -> None:
    await callback.answer()
    if not isinstance(callback.message, Message):
        return
    matches = await service.matches()
    buttons = [
        (f"{match.title} · {local_time(match.starts_at)}", MatchChoice(match_id=match.id).pack())
        for match in matches
    ]
    await callback.message.answer(
        "O‘yinni tanlang." if buttons else "Hozir sotuvdagi o‘yinlar yo‘q.",
        reply_markup=keyboard(buttons) if buttons else None,
    )


async def sectors(callback: CallbackQuery, callback_data: MatchChoice, service: TicketService) -> None:
    await callback.answer()
    if not isinstance(callback.message, Message):
        return
    offers = await service.offers(callback_data.match_id)
    buttons = {
        offer.sector_id: (
            f"{offer.sector_code} sektor",
            SectorChoice(match_id=offer.match_id, sector_id=offer.sector_id).pack(),
        ) for offer in offers
    }
    await callback.message.answer(
        "Sektorni tanlang." if buttons else "Bu o‘yinda hozir bo‘sh joy yo‘q.",
        reply_markup=keyboard([*buttons.values(), ("O‘yinlar", "games")]),
    )


async def seats(callback: CallbackQuery, callback_data: SectorChoice, service: TicketService) -> None:
    await callback.answer()
    if not isinstance(callback.message, Message):
        return
    offers = await service.offers(callback_data.match_id, callback_data.sector_id)
    buttons = [
        (f"{offer.row}-qator · {offer.number}-joy · {offer.ticket_type} · {money(offer.amount_minor)}",
         SeatChoice(seat_id=offer.seat_id, tariff_id=offer.tariff_id,
                    version=offer.tariff_version, intent=token_urlsafe(9)).pack())
        for offer in offers[:30]
    ]
    text = "Band qilish uchun joy va tarifni tanlang." if buttons else "Sektorda bo‘sh joy qolmadi."
    await callback.message.answer(text, reply_markup=keyboard([*buttons, ("O‘yinlar", "games")]))
