import hmac
import json
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

from chiptabot.api.buyer import verified_init_data
from chiptabot.api.main import create_app
from chiptabot.bot.main import build_router
from chiptabot.bot.ui import SeatChoice, money
from chiptabot.config import Settings


async def test_bot_and_api_entrypoints():
    router = build_router()
    assert len(router.sub_routers) == 4
    assert build_router().sub_routers[0] is not router.sub_routers[0]
    assert len(SeatChoice(seat_id=2**31 - 1, tariff_id=2**31 - 1, version=2**31 - 1, intent="a" * 12).pack()) <= 64
    assert money("5000000") == "50 000 so‘m"
    app = create_app(Settings(_env_file=None, sandbox_enabled=False))
    async with app.router.lifespan_context(app), AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test",
    ) as client:
        assert (await client.get("/openapi.json")).status_code == 200
        assert (await client.get("/v1/me/orders")).status_code == 401
        assert (await client.post("/webhooks/payments/sandbox", json={})).status_code == 404


def test_telegram_auth_validates_signature_time_and_identity():
    now = datetime.now(UTC)
    token = "test-bot-token"
    data = {"auth_date": str(int(now.timestamp())), "user": json.dumps({"id": 123})}
    message = "\n".join(f"{key}={data[key]}" for key in sorted(data))
    secret = hmac.digest(b"WebAppData", token.encode(), "sha256")
    data["hash"] = hmac.digest(secret, message.encode(), "sha256").hex()
    assert verified_init_data(urlencode(data), token, now)[0] == 123
    with pytest.raises(ValueError, match="expired"):
        verified_init_data(urlencode(data), token, now + timedelta(minutes=6))
    with pytest.raises(ValueError, match="invalid Telegram hash"):
        verified_init_data(urlencode({**data, "user": '{"id": 456}'}), token, now)
    with pytest.raises(ValueError, match="duplicate"):
        verified_init_data(urlencode(data) + "&auth_date=123", token, now)


def test_sandbox_is_disabled_in_production():
    with pytest.raises(ValidationError, match="sandbox payments cannot run in production"):
        Settings(_env_file=None, app_env="production", sandbox_enabled=True, qr_secret="q" * 32)
