from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class PaymentConfirmation:
    provider: str
    order_id: UUID
    reference: str
    amount_minor: int
