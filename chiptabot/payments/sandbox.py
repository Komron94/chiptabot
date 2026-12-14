import hmac
from uuid import UUID

from pydantic import BaseModel, Field

from chiptabot.payments.provider import PaymentConfirmation


class SandboxEvent(BaseModel):
    order_id: UUID
    amount_minor: int = Field(gt=0, le=9_223_372_036_854_775_807)


def confirm(order_id: UUID, amount_minor: int) -> PaymentConfirmation:
    return PaymentConfirmation("sandbox", order_id, f"sandbox-{order_id.hex}", amount_minor)


def verify_callback(body: bytes, signature: str, secret: str) -> bool:
    expected = hmac.digest(secret.encode(), body, "sha256").hex()
    return hmac.compare_digest(expected.encode(), signature.encode())
