import hmac
import json
from datetime import UTC, datetime, timedelta
from typing import Annotated
from urllib.parse import parse_qsl
from uuid import UUID

import jwt
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.dialects.postgresql import insert

from chiptabot.models import TelegramExchange
from chiptabot.schemas import MatchView, Offer, OrderView, ReserveRequest, SessionRequest, TicketView

router = APIRouter(prefix="/v1", tags=["buyer"])
bearer = HTTPBearer(auto_error=False)
AUDIENCE = "chiptabot-buyer"


def verified_init_data(value: str, bot_token: str, now: datetime) -> tuple[int, str, int]:
    fields = parse_qsl(value, strict_parsing=True, keep_blank_values=True, max_num_fields=30)
    data = dict(fields)
    if len(data) != len(fields):
        raise ValueError("duplicate Telegram fields")
    supplied_hash = data.pop("hash")
    message = "\n".join(f"{key}={data[key]}" for key in sorted(data)).encode()
    secret = hmac.digest(b"WebAppData", bot_token.encode(), "sha256")
    expected_hash = hmac.digest(secret, message, "sha256").hex()
    if not hmac.compare_digest(expected_hash.encode(), supplied_hash.encode()):
        raise ValueError("invalid Telegram hash")
    auth_date = int(data["auth_date"])
    if not -30 <= now.timestamp() - auth_date <= 300:
        raise ValueError("Telegram authentication expired")
    user_id = json.loads(data["user"])["id"]
    if type(user_id) is not int or not 0 < user_id < 2**63:
        raise ValueError("invalid Telegram identity")
    return user_id, expected_hash, auth_date


@router.post("/session/telegram")
async def open_session(payload: SessionRequest, request: Request):
    service = request.app.state.service
    settings = service.settings
    if not settings.bot_token or not settings.session_secret:
        raise HTTPException(503, "Telegram session is not configured")
    now = datetime.now(UTC)
    try:
        buyer_id, digest, auth_date = verified_init_data(payload.init_data, settings.bot_token.get_secret_value(), now)
    except (KeyError, ValueError, TypeError) as error:
        raise HTTPException(401, "Invalid Telegram session") from error
    expiry = datetime.fromtimestamp(auth_date + 300, UTC)
    async with service.sessions.begin() as db:
        exchange = await db.scalar(insert(TelegramExchange).values(digest=digest, expires_at=expiry)
                                   .on_conflict_do_nothing().returning(TelegramExchange.digest))
        if exchange is None:
            raise HTTPException(401, "Telegram session was already exchanged")
    token = jwt.encode(
        {"sub": str(buyer_id), "aud": AUDIENCE, "iat": now, "exp": now + timedelta(minutes=15)},
        settings.session_secret.get_secret_value(), algorithm="HS256",
    )
    return {"accessToken": token, "tokenType": "Bearer", "expiresIn": 900}


def current_buyer(
    request: Request, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> int:
    secret = request.app.state.service.settings.session_secret
    if credentials is None or secret is None:
        raise HTTPException(401, "Buyer session required", headers={"WWW-Authenticate": "Bearer"})
    try:
        claims = jwt.decode(credentials.credentials, secret.get_secret_value(), algorithms=["HS256"],
                            audience=AUDIENCE, options={"require": ["sub", "aud", "iat", "exp"]})
        buyer_id = int(claims["sub"])
        if not 0 < buyer_id < 2**63:
            raise ValueError("invalid buyer")
        return buyer_id
    except (jwt.InvalidTokenError, ValueError) as error:
        raise HTTPException(401, "Invalid buyer session", headers={"WWW-Authenticate": "Bearer"}) from error


BuyerID = Annotated[int, Depends(current_buyer)]


@router.get("/matches", response_model=list[MatchView])
async def matches(request: Request):
    return await request.app.state.service.matches()


@router.get("/matches/{match_id}/availability", response_model=list[Offer])
async def availability(request: Request, match_id: int):
    if not 0 < match_id <= 2_147_483_647:
        raise HTTPException(404, "Unknown match")
    return await request.app.state.service.offers(match_id)


@router.post("/orders", response_model=OrderView)
async def create_order(
    request: Request, payload: ReserveRequest, buyer_id: BuyerID,
    idempotency_key: Annotated[str, Header(min_length=8, max_length=100, pattern=r"^[A-Za-z0-9_-]+$")],
):
    return await request.app.state.service.band_qil(buyer_id, payload, idempotency_key)


@router.get("/orders/{order_id}", response_model=OrderView)
async def order(request: Request, order_id: UUID, buyer_id: BuyerID):
    return await request.app.state.service.order(buyer_id, order_id)


@router.get("/me/orders", response_model=list[OrderView])
async def orders(request: Request, buyer_id: BuyerID):
    return await request.app.state.service.orders(buyer_id)


@router.get("/orders/{order_id}/ticket", response_model=TicketView)
async def ticket(request: Request, order_id: UUID, buyer_id: BuyerID):
    return await request.app.state.service.ticket(buyer_id, order_id)


@router.post("/orders/{order_id}/sandbox-payment", response_model=OrderView)
async def sandbox_payment(request: Request, order_id: UUID, buyer_id: BuyerID):
    return await request.app.state.service.pay_in_sandbox(buyer_id, order_id)
