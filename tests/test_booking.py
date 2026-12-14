import asyncio
import hmac
import json
import os
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select, update

from chiptabot.api.main import create_app
from chiptabot.config import Settings
from chiptabot.database import create_database
from chiptabot.models import Match, Order, Outbox, Payment, Seat, Sector, Tariff, Ticket
from chiptabot.payments import sandbox
from chiptabot.schemas import ReserveRequest
from chiptabot.service import ServiceError, TicketService
from chiptabot.worker import process_batch


@pytest.fixture
async def inventory():
    database_url = os.environ.get("CHIPTABOT_TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("CHIPTABOT_TEST_DATABASE_URL is required for PostgreSQL tests")
    settings = Settings(
        _env_file=None, app_env="test", database_url=database_url,
        sandbox_enabled=True, qr_secret="q" * 32, tickets_per_match=1,
    )
    engine, sessions = create_database(database_url)
    now = datetime.now(UTC)
    try:
        async with sessions.begin() as db:
            match = Match(slug=f"test-{uuid4().hex}", title="Test match", stadium="Test stadium",
                          starts_at=now + timedelta(days=1), sale_opens_at=now - timedelta(minutes=1),
                          sale_closes_at=now + timedelta(days=1), on_sale=True)
            db.add(match)
            await db.flush()
            sector = Sector(match_id=match.id, code="A1", name="East", gate="A")
            db.add(sector)
            await db.flush()
            seat = Seat(sector_id=sector.id, row=1, number=1)
            extra_seat = Seat(sector_id=sector.id, row=1, number=2)
            regular = Tariff(sector_id=sector.id, ticket_type="Oddiy", amount_minor=5_000_000, version=1)
            vip = Tariff(sector_id=sector.id, ticket_type="VIP", amount_minor=30_000_000, version=1)
            db.add_all([seat, extra_seat, regular, vip])
        yield TicketService(sessions, settings), match, seat, extra_seat, regular, vip
    finally:
        await engine.dispose()


def selection(seat, tariff, version=1):
    return ReserveRequest(seat_id=seat.id, tariff_id=tariff.id, tariff_version=version)


async def test_100_buyers_cannot_double_book_one_seat(inventory):
    service, match, seat, _, regular, vip = inventory
    outcomes = await asyncio.gather(*[
        service.band_qil(match.id * 1000 + buyer, selection(seat, regular if buyer % 2 else vip), f"intent-{buyer}")
        for buyer in range(1, 101)
    ], return_exceptions=True)
    assert len([result for result in outcomes if not isinstance(result, Exception)]) == 1
    failures = [result for result in outcomes if isinstance(result, Exception)]
    assert all(isinstance(result, ServiceError) and result.code == "INVENTORY_CONFLICT" for result in failures)


async def test_price_snapshot_idempotency_and_buyer_limit(inventory):
    service, match, first, second, regular, _ = inventory
    buyer = match.id * 1000 + 1
    first_order, duplicate = await asyncio.gather(*[
        service.band_qil(buyer, selection(first, regular), "same-intent") for _ in range(2)
    ])
    assert first_order.id == duplicate.id
    async with service.sessions.begin() as db:
        await db.execute(update(Tariff).where(Tariff.id == regular.id).values(version=2, amount_minor=7_000_000))
    assert (await service.order(buyer, first_order.id)).amount_minor == "5000000"
    for buyer_id, version, key, expected in [
        (buyer, 2, "same-intent", "IDEMPOTENCY_CONFLICT"),
        (buyer + 1, 1, "stale-price", "PRICE_CHANGED"),
        (buyer, 2, "buyer-limit", "BUYER_LIMIT"),
    ]:
        with pytest.raises(ServiceError, match=expected):
            await service.band_qil(buyer_id, selection(second, regular, version), key)


async def test_sandbox_payment_replay_ownership_and_online_scan(inventory):
    service, match, seat, _, regular, _ = inventory
    buyer = match.id * 1000 + 1
    order = await service.band_qil(buyer, selection(seat, regular), "sandbox-1")
    with pytest.raises(ServiceError, match="TICKET_NOT_READY"):
        await service.ticket(buyer, order.id)
    with pytest.raises(ServiceError, match="NOT_FOUND"):
        await service.pay_in_sandbox(buyer + 1, order.id)
    with pytest.raises(ServiceError, match="PAYMENT_MISMATCH"):
        await service.confirm_payment(sandbox.confirm(order.id, 1))
    outcomes = await asyncio.gather(*[service.pay_in_sandbox(buyer, order.id) for _ in range(5)])
    assert all(result.status == "PAID" for result in outcomes)
    async with service.sessions() as db:
        for model in (Payment, Ticket, Outbox):
            assert await db.scalar(select(func.count()).select_from(model).where(model.order_id == order.id)) == 1
    ticket = await service.ticket(buyer, order.id)
    assert await service.scan(match.id, "B", uuid4(), ticket.qr_token) == "WRONG_GATE"
    assert await service.scan(match.id, "A", uuid4(), ticket.qr_token[:-1] + "z") == "INVALID"
    scan_ids = [uuid4(), uuid4()]
    results = await asyncio.gather(*[service.scan(match.id, "A", scan_id, ticket.qr_token) for scan_id in scan_ids])
    assert sorted(results) == ["ACCEPTED", "USED"]
    assert await service.scan(match.id, "A", scan_ids[0], ticket.qr_token) == results[0]


async def test_worker_releases_only_expired_unpaid_hold(inventory):
    service, match, first, second, regular, _ = inventory
    buyer = match.id * 1000 + 1
    expired = await service.band_qil(buyer, selection(first, regular), "expires")
    pending = await service.band_qil(buyer + 1, selection(second, regular), "pending")
    now = datetime.now(UTC)
    async with service.sessions.begin() as db:
        await db.execute(update(Order).where(Order.id.in_([expired.id, pending.id])).values(
            created_at=now - timedelta(minutes=20), expires_at=now - timedelta(minutes=1),
        ))
        await db.execute(update(Order).where(Order.id == pending.id).values(status="PAYMENT_PENDING"))
    await process_batch(service.sessions, None)
    assert (await service.order(buyer, expired.id)).status == "EXPIRED"
    assert (await service.order(buyer + 1, pending.id)).status == "PAYMENT_PENDING"
    replacement = await service.band_qil(buyer + 2, selection(first, regular), "replacement")
    assert replacement.id != expired.id
    with pytest.raises(ServiceError, match="INVENTORY_CONFLICT"):
        await service.band_qil(buyer + 2, selection(second, regular), "unavailable")


async def test_http_checkout_with_signed_telegram_session_and_sandbox_webhook(inventory):
    service, match, seat, _, regular, _ = inventory
    bot_token = "test-token"
    webhook_secret = "w" * 32
    settings = Settings(
        _env_file=None, app_env="test", database_url=service.settings.database_url,
        bot_token=bot_token, session_secret="s" * 32, qr_secret="q" * 32,
        sandbox_enabled=True, sandbox_webhook_secret=webhook_secret,
    )
    app = create_app(settings)
    fields = {"auth_date": str(int(datetime.now(UTC).timestamp())), "user": json.dumps({"id": match.id * 1000 + 1})}
    secret = hmac.digest(b"WebAppData", bot_token.encode(), "sha256")
    message = "\n".join(f"{key}={fields[key]}" for key in sorted(fields)).encode()
    fields["hash"] = hmac.digest(secret, message, "sha256").hex()
    async with app.router.lifespan_context(app), AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test",
    ) as client:
        assert (await client.get("/health")).json() == {"status": "ok"}
        available = await client.get(f"/v1/matches/{match.id}/availability")
        assert any(item["seatId"] == seat.id for item in available.json())
        session_request = {"initData": urlencode(fields)}
        auth = await client.post("/v1/session/telegram", json=session_request)
        assert auth.status_code == 200
        assert (await client.post("/v1/session/telegram", json=session_request)).status_code == 401
        headers = {"Authorization": f"Bearer {auth.json()['accessToken']}", "Idempotency-Key": "api-intent"}
        held = await client.post("/v1/orders", headers=headers, json={
            "seatId": seat.id, "tariffId": regular.id, "tariffVersion": 1,
        })
        assert held.status_code == 200 and held.json()["status"] == "HELD"
        assert held.headers["Cache-Control"] == "no-store"
        order_id = held.json()["orderId"]
        body = json.dumps({"order_id": order_id, "amount_minor": 5_000_000}).encode()
        signature = hmac.digest(webhook_secret.encode(), body, "sha256").hex()
        endpoint = "/webhooks/payments/sandbox"
        assert (await client.post(endpoint, content=body)).status_code == 401
        for _ in range(2):
            result = await client.post(endpoint, content=body, headers={"X-Sandbox-Signature": signature})
            assert result.json() == {"orderId": order_id, "status": "PAID"}
        ticket = await client.get(f"/v1/orders/{order_id}/ticket", headers=headers)
        assert ticket.status_code == 200 and ticket.json()["qrToken"]
