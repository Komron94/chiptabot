from uuid import UUID

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from chiptabot.bot.ui import OrderAction, SeatChoice, keyboard, order_buttons, order_text
from chiptabot.schemas import ReserveRequest
from chiptabot.service import ServiceError, TicketService

ERRORS = {
    "INVENTORY_CONFLICT": "Bu joy band bo‘ldi. Boshqa joy tanlang.",
    "PRICE_CHANGED": "Narx yangilandi. Yangilangan tarifni tanlang.",
    "SALE_CLOSED": "Bu o‘yin uchun sotuv yopilgan.",
    "BUYER_LIMIT": "Bu o‘yin uchun chipta limitingizga yetdingiz.",
    "HOLD_EXPIRED": "Band muddati tugadi. Joyni qayta tanlang.",
    "PAYMENT_DISABLED": "Test to‘lovi o‘chiq.",
    "NOT_FOUND": "Buyurtma topilmadi.",
}


def build_router() -> Router:
    router = Router(name="booking")
    router.callback_query.register(reserve, SeatChoice.filter())
    router.callback_query.register(pay, OrderAction.filter(F.action == "pay"))
    return router


async def reserve(callback: CallbackQuery, callback_data: SeatChoice, service: TicketService) -> None:
    await callback.answer()
    if not isinstance(callback.message, Message):
        return
    try:
        order = await service.band_qil(
            callback.from_user.id,
            ReserveRequest(seat_id=callback_data.seat_id, tariff_id=callback_data.tariff_id,
                           tariff_version=callback_data.version),
            callback_data.intent,
        )
    except (ServiceError, ValueError) as error:
        code = error.code if isinstance(error, ServiceError) else ""
        await callback.message.answer(ERRORS.get(code, "Tanlovni qayta oching."), reply_markup=keyboard([("O‘yinlar", "games")]))
        return
    await callback.message.answer(order_text(order), reply_markup=order_buttons(order))


async def pay(callback: CallbackQuery, callback_data: OrderAction, service: TicketService) -> None:
    await callback.answer()
    if not isinstance(callback.message, Message):
        return
    try:
        order = await service.pay_in_sandbox(callback.from_user.id, UUID(callback_data.order_id))
    except (ServiceError, ValueError) as error:
        code = error.code if isinstance(error, ServiceError) else ""
        await callback.message.answer(ERRORS.get(code, "Buyurtmani qayta oching."), reply_markup=keyboard([("Chiptalarim", "tickets")]))
        return
    await callback.message.answer(f"Test to‘lovi\n{order_text(order)}", reply_markup=order_buttons(order))
