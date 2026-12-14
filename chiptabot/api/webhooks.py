import hmac
from typing import Annotated

from aiogram.types import Update
from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import ValidationError

from chiptabot.payments import sandbox

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/telegram")
async def telegram(request: Request, secret_token: Annotated[
    str, Header(alias="X-Telegram-Bot-Api-Secret-Token")
] = ""):
    state = request.app.state
    secret = state.service.settings.telegram_webhook_secret
    if state.bot is None or secret is None:
        raise HTTPException(503, "Telegram webhook is not configured")
    if not hmac.compare_digest(secret_token.encode(), secret.get_secret_value().encode()):
        raise HTTPException(401, "Invalid webhook authentication")
    try:
        body = await limited_body(request, 1_048_576)
        update = Update.model_validate_json(body, context={"bot": state.bot})
    except ValidationError as error:
        raise HTTPException(422, "Invalid Telegram update") from error
    await state.dispatcher.feed_update(state.bot, update)
    return {"ok": True}


@router.post("/payments/sandbox")
async def sandbox_payment(request: Request, signature: Annotated[str, Header(alias="X-Sandbox-Signature")] = ""):
    service = request.app.state.service
    secret = service.settings.sandbox_webhook_secret
    if not service.settings.sandbox_enabled or secret is None:
        raise HTTPException(404, "Payment webhook is not configured")
    body = await limited_body(request, 8192)
    if not sandbox.verify_callback(body, signature, secret.get_secret_value()):
        raise HTTPException(401, "Invalid webhook authentication")
    try:
        event = sandbox.SandboxEvent.model_validate_json(body)
    except ValidationError as error:
        raise HTTPException(422, "Invalid sandbox event") from error
    order = await service.confirm_payment(sandbox.confirm(event.order_id, event.amount_minor))
    return {"orderId": order.id, "status": order.status}


async def limited_body(request: Request, max_bytes: int) -> bytes:
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > max_bytes:
            raise HTTPException(413, "Webhook payload too large")
        body.extend(chunk)
    return bytes(body)
