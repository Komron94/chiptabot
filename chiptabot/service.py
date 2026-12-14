import hmac
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from chiptabot import crud
from chiptabot.config import Settings
from chiptabot.models import Match, Order, Outbox, Payment, Scan, Seat, Sector, Tariff, Ticket
from chiptabot.payments import sandbox
from chiptabot.payments.provider import PaymentConfirmation
from chiptabot.schemas import MatchView, Offer, OrderView, ReserveRequest, TicketView


class ServiceError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


class TicketService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], settings: Settings):
        self.sessions = sessions
        self.settings = settings

    async def matches(self) -> list[MatchView]:
        async with self.sessions() as db:
            rows = await db.scalars(
                select(Match).where(crud.sale_is_open(datetime.now(UTC))).order_by(Match.starts_at).limit(100)
            )
            return [MatchView.model_validate(row) for row in rows]

    async def offers(self, match_id: int, sector_id: int | None = None) -> list[Offer]:
        async with self.sessions() as db:
            return await crud.public_offers(db, match_id, datetime.now(UTC), sector_id)

    async def band_qil(self, buyer_id: int, selection: ReserveRequest, key: str) -> OrderView:
        async with self.sessions.begin() as db:
            # The buyer lock covers idempotency across all seats and the per-match limit.
            await db.execute(select(func.pg_advisory_xact_lock(buyer_id)))
            existing = await db.scalar(
                select(Order).where(Order.buyer_id == buyer_id, Order.idempotency_key == key)
            )
            if existing is not None:
                if (existing.seat_id, existing.tariff_id, existing.tariff_version) != (
                    selection.seat_id, selection.tariff_id, selection.tariff_version,
                ):
                    raise ServiceError("IDEMPOTENCY_CONFLICT")
                return self._view(*(await crud.order_details(db, existing.id)))

            selected = (await db.execute(
                select(Seat, Sector, Match)
                .join(Sector, Seat.sector_id == Sector.id)
                .join(Match, Sector.match_id == Match.id)
                .where(Seat.id == selection.seat_id).with_for_update(of=Seat)
            )).one_or_none()
            if selected is None:
                raise ServiceError("INVENTORY_CONFLICT")
            seat, sector, match = selected
            tariff = await db.scalar(
                select(Tariff).where(Tariff.id == selection.tariff_id, Tariff.sector_id == sector.id)
                .with_for_update(read=True)
            )
            now = datetime.now(UTC)
            if not match.on_sale or not match.sale_opens_at <= now < match.sale_closes_at:
                raise ServiceError("SALE_CLOSED")
            if tariff is None or tariff.version != selection.tariff_version:
                raise ServiceError("PRICE_CHANGED")

            await crud.expire_holds(db, now, seat.id)
            if await db.scalar(select(Order.id).where(Order.seat_id == seat.id, crud.live_order(now)).limit(1)):
                raise ServiceError("INVENTORY_CONFLICT")
            count = await db.scalar(select(func.count()).select_from(Order).where(
                Order.match_id == match.id, Order.buyer_id == buyer_id, crud.live_order(now),
            ))
            if count >= self.settings.tickets_per_match:
                raise ServiceError("BUYER_LIMIT")

            order = Order(
                buyer_id=buyer_id, match_id=match.id, seat_id=seat.id, tariff_id=tariff.id,
                tariff_version=tariff.version, ticket_type=tariff.ticket_type, idempotency_key=key,
                status="HELD", amount_minor=tariff.amount_minor, created_at=now,
                expires_at=now + timedelta(minutes=self.settings.hold_minutes),
            )
            db.add(order)
            await db.flush()
            return self._view(order, match, seat, sector)

    async def order(self, buyer_id: int, order_id: UUID) -> OrderView:
        async with self.sessions() as db:
            details = await crud.order_details(db, order_id, buyer_id)
            if details is None:
                raise ServiceError("NOT_FOUND")
            return self._view(*details)

    async def orders(self, buyer_id: int) -> list[OrderView]:
        async with self.sessions() as db:
            rows = await db.execute(
                select(Order, Match, Seat, Sector)
                .join(Match, Order.match_id == Match.id).join(Seat, Order.seat_id == Seat.id)
                .join(Sector, Seat.sector_id == Sector.id)
                .where(Order.buyer_id == buyer_id).order_by(Order.created_at.desc()).limit(50)
            )
            return [self._view(*row) for row in rows]

    async def pay_in_sandbox(self, buyer_id: int, order_id: UUID) -> OrderView:
        order = await self.order(buyer_id, order_id)
        return await self.confirm_payment(sandbox.confirm(order.id, int(order.amount_minor)))

    async def confirm_payment(self, event: PaymentConfirmation) -> OrderView:
        if not self.settings.sandbox_enabled or event.provider != "sandbox":
            raise ServiceError("PAYMENT_DISABLED")
        async with self.sessions.begin() as db:
            order = await db.get(Order, event.order_id, with_for_update=True)
            if order is None:
                raise ServiceError("NOT_FOUND")
            if event.amount_minor != order.amount_minor or event.reference != f"sandbox-{order.id.hex}":
                raise ServiceError("PAYMENT_MISMATCH")
            now = datetime.now(UTC)
            if order.status == "PAID":
                return self._view(*(await crud.order_details(db, order.id)))
            if order.status != "HELD" or order.expires_at <= now:
                raise ServiceError("HOLD_EXPIRED")
            order.status = "PAID"
            db.add_all([
                Payment(order_id=order.id, provider=event.provider, reference=event.reference,
                        amount_minor=order.amount_minor, recorded_at=now),
                Ticket(order_id=order.id),
                Outbox(order_id=order.id, available_at=now),
            ])
            return self._view(*(await crud.order_details(db, order.id)))

    async def ticket(self, buyer_id: int, order_id: UUID) -> TicketView:
        async with self.sessions() as db:
            details = await crud.order_details(db, order_id, buyer_id)
            if details is None:
                raise ServiceError("NOT_FOUND")
            ticket = await db.scalar(select(Ticket).where(Ticket.order_id == order_id))
            if ticket is None:
                raise ServiceError("TICKET_NOT_READY")
            return TicketView(order=self._view(*details), qr_token=self._qr(ticket.id), used=ticket.used_at is not None)

    async def scan(self, match_id: int, gate: str, scan_id: UUID, token: str) -> str:
        try:
            ticket_id = UUID(token.partition(".")[0])
        except ValueError:
            return "INVALID"
        if not hmac.compare_digest(self._qr(ticket_id).encode(), token.encode()):
            return "INVALID"
        async with self.sessions.begin() as db:
            ticket = await db.get(Ticket, ticket_id, with_for_update=True)
            if ticket is None:
                return "INVALID"
            order, match, _, sector = await crud.order_details(db, ticket.order_id)
            if order.status != "PAID" or match.id != match_id or sector.gate != gate:
                return "WRONG_GATE"
            outcome = "USED" if ticket.used_at else "ACCEPTED"
            new_scan = await db.scalar(
                insert(Scan).values(id=scan_id, ticket_id=ticket_id, result=outcome)
                .on_conflict_do_nothing(index_elements=[Scan.id]).returning(Scan.id)
            )
            if new_scan is None:
                previous = await db.get(Scan, scan_id)
                if previous.ticket_id != ticket_id:
                    raise ServiceError("IDEMPOTENCY_CONFLICT")
                return previous.result
            if outcome == "ACCEPTED":
                ticket.used_at = datetime.now(UTC)
            return outcome

    def _qr(self, ticket_id: UUID) -> str:
        if self.settings.qr_secret is None:
            raise ServiceError("PAYMENT_DISABLED")
        data = ticket_id.hex
        signature = hmac.digest(self.settings.qr_secret.get_secret_value().encode(), data.encode(), "sha256").hex()
        return f"{data}.{signature}"

    def _view(self, order: Order, match: Match, seat: Seat, sector: Sector) -> OrderView:
        now = datetime.now(UTC)
        status = order.status
        if status == "HELD" and order.expires_at <= now:
            status = "EXPIRED"
        actions = []
        if status == "HELD" and self.settings.sandbox_enabled:
            actions.append("sandboxPay")
        if status == "PAID":
            actions.append("openTicket")
        return OrderView(
            id=order.id, status=status, match_title=match.title, sector=sector.code, gate=sector.gate,
            row=seat.row, number=seat.number, ticket_type=order.ticket_type, amount_minor=str(order.amount_minor),
            expires_at=order.expires_at, server_now=now, allowed_actions=actions,
        )
