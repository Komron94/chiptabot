from datetime import datetime
from uuid import UUID

from sqlalchemy import and_, exists, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from chiptabot.models import Match, Order, Seat, Sector, Tariff
from chiptabot.schemas import Offer


def sale_is_open(now: datetime):
    return and_(Match.on_sale.is_(True), Match.sale_opens_at <= now, Match.sale_closes_at > now)


def live_order(now: datetime):
    return or_(
        Order.status.in_(("PAYMENT_PENDING", "PAID")),
        and_(Order.status == "HELD", Order.expires_at > now),
    )


async def public_offers(
    db: AsyncSession, match_id: int, now: datetime, sector_id: int | None = None,
) -> list[Offer]:
    occupied = exists().where(Order.seat_id == Seat.id, live_order(now))
    query = (
        select(Seat, Sector, Tariff)
        .join(Sector, Seat.sector_id == Sector.id)
        .join(Match, Sector.match_id == Match.id)
        .join(Tariff, Tariff.sector_id == Sector.id)
        .where(Match.id == match_id, sale_is_open(now), ~occupied)
        .order_by(Sector.code, Seat.row, Seat.number, Tariff.id)
        .limit(250)
    )
    if sector_id is not None:
        query = query.where(Sector.id == sector_id)
    return [offer_view(seat, sector, tariff) for seat, sector, tariff in await db.execute(query)]


def offer_view(seat: Seat, sector: Sector, tariff: Tariff) -> Offer:
    return Offer(
        match_id=sector.match_id, sector_id=sector.id, sector_code=sector.code,
        seat_id=seat.id, row=seat.row, number=seat.number, tariff_id=tariff.id,
        tariff_version=tariff.version, ticket_type=tariff.ticket_type,
        amount_minor=str(tariff.amount_minor),
    )


async def order_details(db: AsyncSession, order_id: UUID, buyer_id: int | None = None):
    statement = (
        select(Order, Match, Seat, Sector)
        .join(Match, Order.match_id == Match.id)
        .join(Seat, Order.seat_id == Seat.id)
        .join(Sector, Seat.sector_id == Sector.id)
        .where(Order.id == order_id)
    )
    if buyer_id is not None:
        statement = statement.where(Order.buyer_id == buyer_id)
    return (await db.execute(statement)).one_or_none()


async def expire_holds(db: AsyncSession, now: datetime, seat_id: int | None = None) -> int:
    candidates = select(Order.id).where(Order.status == "HELD", Order.expires_at <= now)
    if seat_id is None:
        candidates = candidates.order_by(Order.expires_at).limit(100).with_for_update(skip_locked=True)
    else:
        candidates = candidates.where(Order.seat_id == seat_id)
    result = await db.execute(
        update(Order).where(
            Order.id.in_(candidates), Order.status == "HELD", Order.expires_at <= now,
        ).values(status="EXPIRED")
    )
    return result.rowcount
