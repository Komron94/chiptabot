from datetime import datetime
from zoneinfo import ZoneInfo

from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from chiptabot.schemas import OrderView


class MatchChoice(CallbackData, prefix="match"):
    match_id: int


class SectorChoice(CallbackData, prefix="sector"):
    match_id: int
    sector_id: int


class SeatChoice(CallbackData, prefix="seat"):
    seat_id: int
    tariff_id: int
    version: int
    intent: str


class OrderAction(CallbackData, prefix="order"):
    action: str
    order_id: str


def keyboard(buttons: list[tuple[str, str]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=label, callback_data=data)] for label, data in buttons
    ])


def money(amount_minor: str) -> str:
    whole, fraction = divmod(int(amount_minor), 100)
    base = f"{whole:,}".replace(",", " ")
    return f"{base},{fraction:02d} so‘m" if fraction else f"{base} so‘m"


def local_time(value: datetime) -> str:
    return value.astimezone(ZoneInfo("Asia/Tashkent")).strftime("%d.%m.%Y %H:%M")


def order_text(order: OrderView) -> str:
    status = {
        "HELD": f"Band {local_time(order.expires_at)} gacha amal qiladi.",
        "PAYMENT_PENDING": "To‘lov tekshirilmoqda.",
        "PAID": "To‘lov tasdiqlandi.",
        "EXPIRED": "Band muddati tugadi.",
    }[order.status]
    return (
        f"{order.match_title}\n{order.sector} sektor · {order.ticket_type}\n"
        f"{order.row}-qator · {order.number}-joy · {order.gate} darvoza\n"
        f"Jami {money(order.amount_minor)}\n{status}"
    )


def order_buttons(order: OrderView) -> InlineKeyboardMarkup:
    buttons = []
    if "sandboxPay" in order.allowed_actions:
        buttons.append(("Test to‘lovini tasdiqlash", OrderAction(action="pay", order_id=order.id.hex).pack()))
    if "openTicket" in order.allowed_actions:
        buttons.append(("QR chiptani ochish", OrderAction(action="qr", order_id=order.id.hex).pack()))
    buttons.append(("O‘yinlar", "games"))
    return keyboard(buttons)
