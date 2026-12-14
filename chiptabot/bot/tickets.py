from io import BytesIO
from uuid import UUID

import qrcode
from aiogram import F, Router
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from chiptabot.bot.ui import OrderAction, keyboard, order_buttons, order_text
from chiptabot.service import ServiceError, TicketService


def build_router() -> Router:
    router = Router(name="tickets")
    router.callback_query.register(list_orders, F.data == "tickets")
    router.callback_query.register(details, OrderAction.filter(F.action == "view"))
    router.callback_query.register(open_qr, OrderAction.filter(F.action == "qr"))
    return router


async def list_orders(callback: CallbackQuery, service: TicketService) -> None:
    await callback.answer()
    if not isinstance(callback.message, Message):
        return
    orders = await service.orders(callback.from_user.id)
    buttons = [
        (f"{order.match_title} · {order.sector}/{order.row}/{order.number}",
         OrderAction(action="view", order_id=order.id.hex).pack()) for order in orders
    ]
    await callback.message.answer(
        "Buyurtmani oching." if buttons else "Buyurtmalar hali yo‘q.",
        reply_markup=keyboard([*buttons, ("O‘yinlar", "games")]),
    )


async def details(callback: CallbackQuery, callback_data: OrderAction, service: TicketService) -> None:
    await callback.answer()
    if not isinstance(callback.message, Message):
        return
    try:
        order = await service.order(callback.from_user.id, UUID(callback_data.order_id))
    except (ServiceError, ValueError):
        await callback.message.answer("Buyurtma topilmadi.")
        return
    await callback.message.answer(order_text(order), reply_markup=order_buttons(order))


async def open_qr(callback: CallbackQuery, callback_data: OrderAction, service: TicketService) -> None:
    await callback.answer()
    if not isinstance(callback.message, Message):
        return
    try:
        ticket = await service.ticket(callback.from_user.id, UUID(callback_data.order_id))
    except (ServiceError, ValueError):
        await callback.message.answer("Chipta hali tayyor emas yoki topilmadi.")
        return
    if ticket.used:
        await callback.message.answer("Bu chipta ishlatilgan.")
        return
    with BytesIO() as buffer:
        qrcode.make(ticket.qr_token).save(buffer, format="PNG")
        photo = BufferedInputFile(buffer.getvalue(), filename="chipta.png")
    await callback.message.answer_photo(photo, caption=order_text(ticket.order), protect_content=True)
